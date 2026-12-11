"""Lector de mercado para opciones binarias (educativo).

Dos configuraciones, definidas igual para el análisis en vivo y para la prueba histórica:
  1. Rebote: el precio toca el piso (o techo) de las últimas ~5 horas y deja una vela de rechazo.
  2. Continuación: tendencia clara (medias 20 > 50) y el precio retrocede a la media de 20 y vuelve a salir.
Una "señal" solo cuenta si la prueba de los últimos días supera el punto de equilibrio del pago.
"""
import numpy as np
import pandas as pd

VENTANA = 60      # velas de 5 min (~5 horas) para el piso y techo del rango
MIN_CASOS = 25


def ema(s, n):
    return s.ewm(span=n, adjust=False, min_periods=n).mean()


def rsi(c, n=14):
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return (100 - 100 / (1 + up / dn.replace(0, np.nan))).fillna(50)


def atr(df, n=14):
    pc = df["close"].shift()
    tr = pd.concat([df.high - df.low, (df.high - pc).abs(), (df.low - pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def preparar(m5: pd.DataFrame) -> pd.DataFrame:
    df = m5[["open", "high", "low", "close"]].astype(float).copy()
    df["ema20"], df["ema50"] = ema(df.close, 20), ema(df.close, 50)
    df["rsi"], df["atr"] = rsi(df.close), atr(df)
    df["piso"] = df["low"].shift(3).rolling(VENTANA - 2).min()
    df["techo"] = df["high"].shift(3).rolling(VENTANA - 2).max()
    rango = (df.high - df.low).replace(0, np.nan)
    df["mecha_inf"] = (df[["open", "close"]].min(axis=1) - df.low) / rango
    df["mecha_sup"] = (df.high - df[["open", "close"]].max(axis=1)) / rango
    df["pendiente20"] = df["ema20"] - df["ema20"].shift(6)
    return df


def señales(df: pd.DataFrame) -> pd.DataFrame:
    """Columna por configuración: +1 = CALL, -1 = PUT, 0 = nada (evaluado en vela cerrada)."""
    a = df["atr"]
    espacio = (df.techo - df.piso) >= 3 * a
    reb_call = (df.low <= df.piso + 0.2 * a) & (df.close > df.piso) & (df.mecha_inf >= 0.5) & (df.rsi < 45) & espacio
    reb_put = (df.high >= df.techo - 0.2 * a) & (df.close < df.techo) & (df.mecha_sup >= 0.5) & (df.rsi > 55) & espacio
    alcista = (df.ema20 > df.ema50) & (df.pendiente20 > 0.3 * a)
    bajista = (df.ema20 < df.ema50) & (df.pendiente20 < -0.3 * a)
    con_call = alcista & (df.low <= df.ema20) & (df.close > df.ema20) & (df.close > df.open) & df.rsi.between(40, 65)
    con_put = bajista & (df.high >= df.ema20) & (df.close < df.ema20) & (df.close < df.open) & df.rsi.between(35, 60)
    out = pd.DataFrame(index=df.index)
    out["rebote"] = np.where(reb_call, 1, np.where(reb_put, -1, 0))
    out["continuacion"] = np.where(con_call, 1, np.where(con_put, -1, 0))
    return out


def limite_bajo(acierto_pct, n, z=1.2816):
    """Límite inferior de Wilson (90% una cola) del % de acierto."""
    p = acierto_pct / 100
    c = (p + z * z / (2 * n) - z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)
    return 100 * c


def prueba_historica(df, sen, columna, minutos):
    """% de acierto si se hubiera abierto al cierre de la vela de señal con vencimiento `minutos`.
    Empate = pérdida. Se excluyen las señales sin suficientes velas después (las más recientes)."""
    k = minutos // 5
    futuro = df["close"].shift(-k)
    s = sen[columna]
    m = (s != 0) & futuro.notna()
    # hueco de fin de semana: el vencimiento debe caer exactamente k velas después
    llega = (pd.Series(df.index, index=df.index).shift(-k) - pd.Series(df.index, index=df.index)) == pd.Timedelta(minutes=minutos)
    m &= llega
    if m.sum() == 0:
        return {"n": 0, "acierto": None}
    gana = np.where(s[m] > 0, futuro[m] > df.close[m], futuro[m] < df.close[m])
    return {"n": int(m.sum()), "acierto": round(100 * float(gana.mean()), 1)}


VENCIMIENTOS = (5, 10, 15, 30, 60)
Z_VARIOS = 2.054   # al comparar 5 vencimientos hay que exigir más (si no, uno "gana" por suerte)


def por_vencimiento(df, sen, columna, equilibrio):
    """Misma señal medida con cada vencimiento. Se dice cuál funcionó mejor en los últimos 20 días,
    pero solo se le llama 'ventaja' si su límite bajo (corregido por probar 5 opciones) supera el equilibrio."""
    filas = []
    for m in VENCIMIENTOS:
        s = prueba_historica(df, sen, columna, m)
        lb = limite_bajo(s["acierto"], s["n"], z=Z_VARIOS) if s["n"] else 0.0
        filas.append({"min": m, "n": s["n"], "acierto": s["acierto"], "lim": round(lb, 1),
                      "ventaja": s["n"] >= MIN_CASOS and lb > equilibrio})
    validas = [f for f in filas if f["n"] >= MIN_CASOS]
    mejor = max(validas, key=lambda f: f["lim"]) if validas else None
    return {"filas": filas, "mejor": mejor}


def niveles(df, n=3):
    """Pisos y techos para mostrar: extremos de fractales (5 velas de 15 min) agrupados."""
    m15 = df[["high", "low", "close"]].resample("15min").agg({"high": "max", "low": "min", "close": "last"}).dropna().iloc[-288:]
    a = float(df["atr"].iloc[-1]) * 0.6   # tolerancia para considerar dos toques el mismo nivel
    picos = []
    for i in range(2, len(m15) - 2):
        h, l = m15.high.iloc[i - 2:i + 3], m15.low.iloc[i - 2:i + 3]
        if m15.high.iloc[i] == h.max():
            picos.append(m15.high.iloc[i])
        if m15.low.iloc[i] == l.min():
            picos.append(m15.low.iloc[i])
    picos.sort()
    grupos = []
    for p in picos:
        if grupos and p - np.mean(grupos[-1]) <= a:
            grupos[-1].append(p)
        else:
            grupos.append([p])
    nivs = [(float(np.mean(g)), len(g)) for g in grupos if len(g) >= 2]
    precio = float(df.close.iloc[-1])
    debajo = sorted([x for x in nivs if x[0] < precio], key=lambda x: -x[0])[:n]
    encima = sorted([x for x in nivs if x[0] > precio], key=lambda x: x[0])[:n]
    return debajo, encima


def leer_mercado(m5: pd.DataFrame, minutos: int, pago_pct: float) -> dict:
    df = preparar(m5)
    sen = señales(df)
    f = df.iloc[-1]
    equilibrio = 100 / (1 + pago_pct / 100)
    stats = {c: prueba_historica(df, sen, c, minutos) for c in ("rebote", "continuacion")}
    debajo, encima = niveles(df)
    tend = "alcista" if f.ema20 > f.ema50 and f.pendiente20 > 0 else ("bajista" if f.ema20 < f.ema50 and f.pendiente20 < 0 else "lateral")
    a = f.atr
    r = {"precio": float(f.close), "tendencia": tend, "rsi": float(f.rsi), "atr": float(a), "piso": float(f.piso),
         "techo": float(f.techo), "debajo": debajo, "encima": encima, "stats": stats, "equilibrio": equilibrio,
         "df": df, "senal": None, "estado": "esperar"}

    def tiene_ventaja(c):
        # Exigimos que incluso el límite bajo (90% de confianza) supere el equilibrio:
        # con pocos casos, un 60% puede ser pura suerte.
        s = stats[c]
        return s["n"] >= MIN_CASOS and s["acierto"] is not None and limite_bajo(s["acierto"], s["n"]) > equilibrio

    for c in ("rebote", "continuacion"):
        v = int(sen[c].iloc[-1])
        if v:
            r["senal"] = {"tipo": c, "dir": "CALL" if v > 0 else "PUT", "ventaja": tiene_ventaja(c)}
            r["estado"] = "senal" if tiene_ventaja(c) else "senal_sin_ventaja"
            break
    if r["senal"] is None:
        if f.close < f.piso:
            r["estado"] = "rompio_piso"
        elif f.close > f.techo:
            r["estado"] = "rompio_techo"
        elif f.close - f.piso <= 1.0 * a:
            r["estado"] = "cerca_piso"
        elif f.techo - f.close <= 1.0 * a:
            r["estado"] = "cerca_techo"
    r["ventajas"] = {c: tiene_ventaja(c) for c in stats}
    r["vencimientos"] = {c: por_vencimiento(df, sen, c, equilibrio) for c in ("rebote", "continuacion")}
    return r


def fmt(x, mercado):
    return f"{x:.3f}" if "JPY" in mercado else (f"{x:.2f}" if "XAU" in mercado else f"{x:.5f}")


def explicar(r, mercado, minutos):
    """Texto en español: qué hace el mercado y qué sería lo más sensato ahora."""
    p = lambda x: fmt(x, mercado)
    eq = r["equilibrio"]
    t = []
    t.append({"alcista": "Las velas de 5 minutos suben: medias de 20 y 50 apuntan hacia arriba.",
              "bajista": "Las velas de 5 minutos bajan: medias de 20 y 50 apuntan hacia abajo.",
              "lateral": "Sin dirección clara: el precio se mueve de lado."}[r["tendencia"]])
    t.append(f"Rango de las últimas 5 horas: piso {p(r['piso'])}, techo {p(r['techo'])}. Precio ahora {p(r['precio'])}.")
    rs = r["rsi"]
    t.append(f"RSI {rs:.0f}: " + ("fuerza compradora alta, cuidado con comprar tarde." if rs > 65 else
                                  "fuerza vendedora alta, cuidado con vender tarde." if rs < 35 else "fuerza equilibrada."))
    s, st = r["senal"], r["stats"]
    def linea_stats(c):
        x = st[c]
        if x["n"] < MIN_CASOS:
            return f"pocos casos recientes ({x['n']}) para saber si funciona"
        lb = limite_bajo(x["acierto"], x["n"])
        return (f"en los últimos días acertó {x['acierto']}% de {x['n']} veces; contando la suerte, "
                f"lo seguro es {lb:.0f}% (necesitas más de {eq:.1f}%)")
    nombre = {"rebote": "rebote en el borde del rango", "continuacion": "continuación de tendencia"}
    if s:
        if s["ventaja"]:
            accion = (f"Se acaba de formar un {nombre[s['tipo']]} a favor de {s['dir']}. "
                      f"Lo más sensato: si el precio de Exnova está cerca de {p(r['precio'])}, considera un {s['dir']} de {minutos} minutos con un monto pequeño. "
                      f"Esta configuración {linea_stats(s['tipo'])}.")
        else:
            accion = (f"Se formó un {nombre[s['tipo']]} hacia {s['dir']}, pero esta configuración {linea_stats(s['tipo'])}. "
                      "Lo más sensato: no entrar; obsérvala como práctica.")
    elif r["estado"] == "rompio_piso":
        accion = (f"El precio rompió el piso {p(r['piso'])} hacia abajo. No compres contra esa caída. "
                  "Lo más sensato: esperar a que se forme un nuevo rango o a que vuelva a probar ese nivel desde abajo.")
    elif r["estado"] == "rompio_techo":
        accion = (f"El precio rompió el techo {p(r['techo'])} hacia arriba. No vendas contra esa subida. "
                  "Lo más sensato: esperar a que se forme un nuevo rango o a que vuelva a probar ese nivel desde arriba.")
    elif r["estado"] == "cerca_piso":
        accion = (f"El precio se acerca al piso {p(r['piso'])}. Espera: si lo toca y deja una vela con mecha larga abajo, "
                  f"podría darse un CALL de {minutos} minutos. Si lo rompe con fuerza, no compres. Rebote: {linea_stats('rebote')}.")
    elif r["estado"] == "cerca_techo":
        accion = (f"El precio se acerca al techo {p(r['techo'])}. Espera: si lo toca y deja una vela con mecha larga arriba, "
                  f"podría darse un PUT de {minutos} minutos. Si lo rompe con fuerza, no vendas. Rebote: {linea_stats('rebote')}.")
    else:
        accion = (f"El precio está en medio del rango, sin ventaja para ninguna dirección. Lo más sensato: esperar. "
                  f"Zonas a vigilar: {p(r['piso'])} abajo y {p(r['techo'])} arriba.")
    return t, accion


def proyeccion(m1: pd.DataFrame, minutos: int, sesgo_pct=None):
    """Nube de proyección honesta: no adivina un camino, muestra hasta dónde suele moverse el precio.
    Bandas del 50% y 80% según la volatilidad de los últimos 120 minutos. Si hay una señal con ventaja
    comprobada, se indica su probabilidad histórica de terminar a favor (sesgo_pct); si no, 50/50."""
    r = np.log(m1["close"]).diff().dropna().iloc[-120:]
    sigma = float(r.std()) if len(r) > 20 else 0.0
    p0 = float(m1["close"].iloc[-1])
    t0 = m1.index[-1] + pd.Timedelta(minutes=1)
    pasos = np.arange(0, minutos + 1)
    tiempos = [t0 + pd.Timedelta(minutes=int(k)) for k in pasos]
    raiz = np.sqrt(pasos)
    banda = lambda z: (p0 * np.exp(-z * sigma * raiz), p0 * np.exp(z * sigma * raiz))
    b50, b80 = banda(0.674), banda(1.2816)
    return {"tiempos": tiempos, "centro": [p0] * len(pasos), "b50": b50, "b80": b80, "sigma": sigma,
            "rango80": (b80[0][-1], b80[1][-1]), "sesgo": sesgo_pct}
