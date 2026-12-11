"""Lectura visual del mercado: probabilidades de casos parecidos, patrones de velas y razones.

Todo se mide con datos reales recientes, sin inventar: si algo no tiene suficientes casos o el
margen de error incluye el 50%, se dice así. Es análisis educativo, no una recomendación.
"""
import numpy as np
import pandas as pd
from analisis import preparar, niveles

Z90 = 1.645   # intervalo de confianza del 90% (dos colas)


def wilson(aciertos, n, z=Z90):
    """Intervalo de Wilson (en %) para una proporción."""
    if n == 0:
        return (0.0, 100.0)
    p = aciertos / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    m = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (100 * (c - m), 100 * (c + m))


def _episodios(mascara: np.ndarray, separacion: int) -> np.ndarray:
    """Posiciones donde la condición se cumple, sin que sus resultados se solapen: después de tomar
    un caso se salta `separacion` velas (si no, el mismo movimiento se contaría muchas veces y el %
    parecería más seguro de lo que es)."""
    out, ultimo = [], -10 ** 9
    for i in np.flatnonzero(mascara):
        if i - ultimo >= separacion:
            out.append(i)
            ultimo = i
    return np.array(out, dtype=int)


def _estado(df: pd.DataFrame) -> pd.DataFrame:
    tend = np.select([(df.ema20 > df.ema50) & (df.pendiente20 > 0), (df.ema20 < df.ema50) & (df.pendiente20 < 0)], [1, -1], 0)
    rsi = np.select([df.rsi < 40, df.rsi > 60], [-1, 1], 0)
    pos = (df.close - df.piso) / (df.techo - df.piso)
    lugar = np.select([pos < 0.33, pos > 0.67], [-1, 1], 0)
    return pd.DataFrame({"tend": tend, "rsi": rsi, "lugar": lugar}, index=df.index)


TXT_TEND = {1: "tendencia de 5 min alcista", -1: "tendencia de 5 min bajista", 0: "sin tendencia clara"}
TXT_RSI = {1: "fuerza compradora alta (RSI > 60)", -1: "fuerza vendedora alta (RSI < 40)", 0: "fuerza equilibrada"}
TXT_LUGAR = {1: "precio en la parte alta del rango de 5 h", -1: "precio en la parte baja del rango de 5 h", 0: "precio en medio del rango de 5 h"}


def probabilidades(m5: pd.DataFrame, minutos: int) -> dict:
    """¿Qué pasó después, en los últimos ~20 días, cuando el mercado estaba igual que ahora?
    Usa velas de 5 min. Devuelve % de veces que terminó arriba/abajo tras `minutos`, cuántas veces
    tocó el techo o el piso, y el rango típico del movimiento (medido en ATR)."""
    df = preparar(m5)
    k = max(1, minutos // 5)
    est = _estado(df)
    idx = pd.Series(df.index, index=df.index)
    llega = ((idx.shift(-k) - idx) == pd.Timedelta(minutes=5 * k)).to_numpy()
    valido = llega & df[["piso", "techo", "atr", "ema50"]].notna().all(axis=1).to_numpy()
    fut = df.close.shift(-k).to_numpy()
    c = df.close.to_numpy()
    # máximo y mínimo de las próximas k velas
    alto_fut = df.high[::-1].rolling(k, min_periods=k).max()[::-1].shift(-1).to_numpy()
    bajo_fut = df.low[::-1].rolling(k, min_periods=k).min()[::-1].shift(-1).to_numpy()
    actual = est.iloc[-1]
    usados = ["tend", "rsi", "lugar"]
    for intento in (["tend", "rsi", "lugar"], ["tend", "lugar"], ["tend"]):
        m = valido.copy()
        for col in intento:
            m &= (est[col] == actual[col]).to_numpy()
        pos = _episodios(m, k)
        usados = intento
        if len(pos) >= 30:
            break
    n = len(pos)
    base = _episodios(valido, k)
    base_sube = float(np.mean(fut[base] > c[base]) * 100) if len(base) else 50.0
    descripcion = ", ".join({"tend": TXT_TEND, "rsi": TXT_RSI, "lugar": TXT_LUGAR}[col][int(actual[col])] for col in usados)
    if n == 0:
        return {"n": 0, "minutos": minutos, "descripcion": descripcion, "base_sube": base_sube}
    sube = int(np.sum(fut[pos] > c[pos]))
    baja = int(np.sum(fut[pos] < c[pos]))
    lo, hi = wilson(sube, n)
    atr = df.atr.to_numpy()
    mov = (fut[pos] - c[pos]) / atr[pos]
    toca_techo = float(np.mean(alto_fut[pos] >= df.techo.to_numpy()[pos]) * 100)
    toca_piso = float(np.mean(bajo_fut[pos] <= df.piso.to_numpy()[pos]) * 100)
    if lo > 50:
        veredicto = "alcista"
    elif hi < 50:
        veredicto = "bajista"
    else:
        veredicto = "neutral"
    return {"n": n, "minutos": minutos, "sube": 100 * sube / n, "baja": 100 * baja / n, "ic": (lo, hi),
            "veredicto": veredicto, "descripcion": descripcion, "base_sube": base_sube,
            "q": np.percentile(mov, [10, 25, 50, 75, 90]), "atr": float(atr[-1]),
            "toca_techo": toca_techo, "toca_piso": toca_piso, "piso": float(df.piso.iloc[-1]),
            "techo": float(df.techo.iloc[-1]), "df5": df}


def nube(p0: float, t0, minutos: int, prob: dict):
    """Cono de lo que pasó en casos parecidos, escalado a la volatilidad de hoy (ATR).
    Si los casos parecidos tendieron a subir o bajar, el cono se inclina; si no, queda centrado."""
    pasos = np.arange(0, minutos + 1)
    f = np.sqrt(pasos / minutos)
    q10, q25, q50, q75, q90 = (p0 + qq * prob["atr"] * f for qq in prob["q"])
    tiempos = [t0 + pd.Timedelta(minutes=int(s)) for s in pasos]
    return {"tiempos": tiempos, "b80": (q10, q90), "b50": (q25, q75), "centro": q50}


# ---------- patrones en velas de 1 minuto ----------

NOMBRES = {
    "martillo": ("Martillo", 1, "vela con mecha larga abajo en un mínimo: los compradores rechazaron precios más bajos"),
    "estrella": ("Estrella fugaz", -1, "vela con mecha larga arriba en un máximo: los vendedores rechazaron precios más altos"),
    "envolvente_alc": ("Envolvente alcista", 1, "una vela verde grande se 'come' a la roja anterior"),
    "envolvente_baj": ("Envolvente bajista", -1, "una vela roja grande se 'come' a la verde anterior"),
    "soldados": ("Tres soldados", 1, "tres velas verdes seguidas, cada una cerrando más arriba"),
    "cuervos": ("Tres cuervos", -1, "tres velas rojas seguidas, cada una cerrando más abajo"),
}


def _atr(df, n=14):
    pc = df["close"].shift()
    tr = pd.concat([df.high - df.low, (df.high - pc).abs(), (df.low - pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def marcar_patrones(m1: pd.DataFrame) -> pd.Series:
    """Nombre del patrón de cada vela de 1 min ('' si ninguno)."""
    o, h, l, c = m1.open, m1.high, m1.low, m1.close
    rango = (h - l).replace(0, np.nan)
    cuerpo = (c - o).abs()
    mi = np.minimum(o, c) - l
    ms = h - np.maximum(o, c)
    a = _atr(m1)
    grande = rango >= 0.8 * a
    minimo10 = l <= l.rolling(10).min()
    maximo10 = h >= h.rolling(10).max()
    verde, roja = c > o, c < o
    pats = {
        "martillo": (mi >= 2 * cuerpo) & (ms <= 0.25 * rango) & minimo10 & grande,
        "estrella": (ms >= 2 * cuerpo) & (mi <= 0.25 * rango) & maximo10 & grande,
        "envolvente_alc": verde & roja.shift() & (c > o.shift()) & (o <= c.shift()) & (cuerpo >= 0.7 * a),
        "envolvente_baj": roja & verde.shift() & (c < o.shift()) & (o >= c.shift()) & (cuerpo >= 0.7 * a),
        "soldados": verde & verde.shift() & verde.shift(2) & (c > c.shift()) & (c.shift() > c.shift(2)) & (cuerpo >= 0.5 * rango) & (cuerpo.rolling(3).sum() >= 1.5 * a),
        "cuervos": roja & roja.shift() & roja.shift(2) & (c < c.shift()) & (c.shift() < c.shift(2)) & (cuerpo >= 0.5 * rango) & (cuerpo.rolling(3).sum() >= 1.5 * a),
    }
    out = pd.Series("", index=m1.index)
    for nombre, cond in pats.items():
        out[cond.fillna(False).astype(bool) & (out == "")] = nombre
    return out


def stats_patrones(m1: pd.DataFrame, minutos: int) -> dict:
    """Para cada patrón: en cuántas de sus apariciones (últimos días) el precio fue a su favor tras `minutos`."""
    pat = marcar_patrones(m1)
    idx = pd.Series(m1.index, index=m1.index)
    llega = ((idx.shift(-minutos) - idx) == pd.Timedelta(minutes=minutos)).to_numpy()
    fut = m1.close.shift(-minutos).to_numpy()
    c = m1.close.to_numpy()
    out = {}
    for clave, (_, d, _) in NOMBRES.items():
        pos = _episodios((pat == clave).to_numpy() & llega, minutos)
        if len(pos) == 0:
            out[clave] = {"n": 0}
            continue
        gana = int(np.sum((fut[pos] - c[pos]) * d > 0))
        out[clave] = {"n": len(pos), "acierto": 100 * gana / len(pos), "ic": wilson(gana, len(pos))}
    return out


def pivotes(m1: pd.DataFrame, lado=3):
    """Máximos y mínimos de giro (fractales): (tiempo, precio) en orden."""
    h, l = m1.high.to_numpy(), m1.low.to_numpy()
    altos, bajos = [], []
    for i in range(lado, len(m1) - lado):
        if h[i] == h[i - lado:i + lado + 1].max():
            altos.append((m1.index[i], h[i]))
        if l[i] == l[i - lado:i + lado + 1].min():
            bajos.append((m1.index[i], l[i]))
    return altos, bajos


def razones(m1: pd.DataFrame, prob: dict, est_pat: dict, minutos: int):
    """Listas de razones para subir y para bajar, más los dibujos que las respaldan."""
    sube, baja, dibujos = [], [], []
    vista = m1.iloc[-90:]
    a1 = float(_atr(m1).iloc[-1])
    precio = float(m1.close.iloc[-1])
    df5 = prob.get("df5")

    # 1) tendencia de 5 min
    if df5 is not None:
        f = df5.iloc[-1]
        if f.ema20 > f.ema50 and f.pendiente20 > 0:
            sube.append("**Tendencia de 5 min hacia arriba** (media 20 sobre media 50 y subiendo).")
        elif f.ema20 < f.ema50 and f.pendiente20 < 0:
            baja.append("**Tendencia de 5 min hacia abajo** (media 20 bajo media 50 y bajando).")
        # 2) cerca de piso / techo de 5 h
        a5 = float(f.atr)
        if precio - f.piso <= 0.7 * a5:
            sube.append(f"**Cerca del piso de 5 h** ({f.piso:.5g}): ahí suelen aparecer compradores.")
        if f.techo - precio <= 0.7 * a5:
            baja.append(f"**Cerca del techo de 5 h** ({f.techo:.5g}): ahí suelen aparecer vendedores.")
        if precio < f.piso:
            baja.append("**Rompió el piso de 5 h**: el que rompe hacia abajo a veces sigue bajando.")
        if precio > f.techo:
            sube.append("**Rompió el techo de 5 h**: el que rompe hacia arriba a veces sigue subiendo.")

    # 3) RSI de 1 min
    d = m1.close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rsi1 = float((100 - 100 / (1 + up / dn.replace(0, np.nan))).fillna(50).iloc[-1])
    if rsi1 < 30:
        sube.append(f"**RSI de 1 min en {rsi1:.0f} (sobreventa)**: cayó rápido; a veces rebota.")
    elif rsi1 > 70:
        baja.append(f"**RSI de 1 min en {rsi1:.0f} (sobrecompra)**: subió rápido; a veces se devuelve.")

    # 4) estructura de máximos y mínimos
    altos, bajos = pivotes(vista)
    if len(altos) >= 2 and len(bajos) >= 2:
        (ta1, a_1), (ta2, a_2) = altos[-2], altos[-1]
        (tb1, b_1), (tb2, b_2) = bajos[-2], bajos[-1]
        if a_2 > a_1 and b_2 > b_1:
            sube.append("**Máximos y mínimos cada vez más altos**: estructura de subida en 1 min.")
            dibujos.append({"tipo": "linea", "x": [tb1, tb2], "y": [b_1, b_2], "color": "#22c55e", "texto": "mínimos más altos"})
        elif a_2 < a_1 and b_2 < b_1:
            baja.append("**Máximos y mínimos cada vez más bajos**: estructura de bajada en 1 min.")
            dibujos.append({"tipo": "linea", "x": [ta1, ta2], "y": [a_1, a_2], "color": "#ef4444", "texto": "máximos más bajos"})
        # doble techo / doble suelo
        if abs(a_2 - a_1) <= 0.3 * a1 and (vista.index.get_loc(ta2) - vista.index.get_loc(ta1)) >= 8 and precio < min(a_1, a_2) - 0.3 * a1:
            baja.append("**Doble techo**: el precio chocó dos veces con el mismo máximo y no pudo pasarlo.")
            dibujos.append({"tipo": "marca", "x": [ta1, ta2], "y": [a_1, a_2], "color": "#ef4444", "texto": "doble techo"})
        if abs(b_2 - b_1) <= 0.3 * a1 and (vista.index.get_loc(tb2) - vista.index.get_loc(tb1)) >= 8 and precio > max(b_1, b_2) + 0.3 * a1:
            sube.append("**Doble suelo**: el precio rebotó dos veces en el mismo mínimo.")
            dibujos.append({"tipo": "marca", "x": [tb1, tb2], "y": [b_1, b_2], "color": "#22c55e", "texto": "doble suelo"})

    # 5) patrones de velas recientes (últimas 5 velas)
    pat = marcar_patrones(m1)
    previo = pat.shift().fillna("")
    previo2 = pat.shift(2).fillna("")
    for t, clave in pat.iloc[-40:].items():
        if not clave or clave in (previo[t], previo2[t]):   # una sola marca por racha
            continue
        nombre, direc, expl = NOMBRES[clave]
        y = float(m1.low[t]) if direc > 0 else float(m1.high[t])
        dibujos.append({"tipo": "patron", "x": t, "y": y, "dir": direc, "texto": nombre})
        if t >= pat.index[-5]:
            s = est_pat.get(clave, {"n": 0})
            if s.get("n", 0) < 10:
                dato = " (Aún hay pocos casos para saber si funciona.)"
            else:
                dato = f" En los últimos días acertó {s['acierto']:.0f}% de {s['n']} veces a {minutos} min."
                if s["ic"][1] < 50:
                    dato += " ⚠️ Estos días funcionó al revés: no le creas mucho."
                elif s["ic"][0] <= 50:
                    dato += " Es casi moneda al aire."
            (sube if direc > 0 else baja).append(f"**{nombre}**: {expl}.{dato}")
    return sube, baja, dibujos, rsi1


def niveles_5m(df5: pd.DataFrame):
    """Soportes y resistencias de las últimas horas (velas de 15 min), para dibujar."""
    try:
        return niveles(df5)
    except Exception:
        return [], []


# ---------- zonas de entrada: dónde y con qué vencimiento funcionó mejor ----------

VENC_ZONAS = (5, 10, 15, 30, 60)
Z_ZONAS = 2.6   # se prueban 6 entradas x 5 vencimientos: hay que exigir mucho más para no premiar la suerte
MARGEN_ATR = 0.25

ZONAS = {
    "toque_piso": ("CALL", "Toca el PISO y se sostiene", "la vela de 5 min baja hasta el piso (o muy cerca) pero cierra encima"),
    "confirma_piso": ("CALL", "Rebote CONFIRMADO en el piso", "después de tocar el piso, la siguiente vela de 5 min cierra por encima del máximo de la que tocó"),
    "rompe_piso": ("PUT", "RUPTURA del piso", "una vela de 5 min cierra claramente por debajo del piso"),
    "toque_techo": ("PUT", "Toca el TECHO y se sostiene", "la vela de 5 min sube hasta el techo (o muy cerca) pero cierra debajo"),
    "confirma_techo": ("PUT", "Rechazo CONFIRMADO en el techo", "después de tocar el techo, la siguiente vela de 5 min cierra por debajo del mínimo de la que tocó"),
    "rompe_techo": ("CALL", "RUPTURA del techo", "una vela de 5 min cierra claramente por encima del techo"),
}


def _mascaras_zonas(df):
    a = df.atr
    toque_p = (df.low <= df.piso + MARGEN_ATR * a) & (df.close > df.piso)
    toque_t = (df.high >= df.techo - MARGEN_ATR * a) & (df.close < df.techo)
    bajo_p = df.close < df.piso - MARGEN_ATR * a
    sobre_t = df.close > df.techo + MARGEN_ATR * a
    return {
        "toque_piso": toque_p,
        "confirma_piso": toque_p.shift(1, fill_value=False) & (df.close > df.high.shift(1)),
        "rompe_piso": bajo_p & ~bajo_p.shift(1, fill_value=False),
        "toque_techo": toque_t,
        "confirma_techo": toque_t.shift(1, fill_value=False) & (df.close < df.low.shift(1)),
        "rompe_techo": sobre_t & ~sobre_t.shift(1, fill_value=False),
    }


def zonas_entrada(m5: pd.DataFrame, equilibrio: float) -> dict:
    """Para cada tipo de entrada en piso/techo, el % de acierto real de los últimos ~20 días con cada vencimiento.
    Entrada al cierre de la vela de 5 min que da la señal; empate = pérdida; casos sin solaparse."""
    df = preparar(m5)
    ok = df[["piso", "techo", "atr"]].notna().all(axis=1).to_numpy()
    idx = pd.Series(df.index, index=df.index)
    c = df.close.to_numpy()
    mask = _mascaras_zonas(df)
    out = {}
    for clave, (dirc, titulo, regla) in ZONAS.items():
        m0 = mask[clave].to_numpy() & ok
        filas = []
        for mins in VENC_ZONAS:
            k = mins // 5
            llega = ((idx.shift(-k) - idx) == pd.Timedelta(minutes=mins)).to_numpy()
            pos = _episodios(m0 & llega, k)
            n = len(pos)
            if n:
                fut = df.close.shift(-k).to_numpy()[pos]
                gana = int(np.sum(fut > c[pos])) if dirc == "CALL" else int(np.sum(fut < c[pos]))
                pct = 100 * gana / n
                lb = wilson(gana, n, z=Z_ZONAS)[0]
            else:
                pct, lb = None, 0.0
            filas.append({"min": mins, "n": n, "acierto": pct, "lim": lb,
                          "ventaja": n >= 25 and lb > equilibrio})
        validas = [f for f in filas if f["n"] >= 25]
        mejor = max(validas, key=lambda f: f["lim"]) if validas else None
        out[clave] = {"dir": dirc, "titulo": titulo, "regla": regla, "filas": filas, "mejor": mejor}
    f = df.iloc[-1]
    out["_niveles"] = {"piso": float(f.piso), "techo": float(f.techo), "atr": float(f.atr), "margen": MARGEN_ATR * float(f.atr)}
    return out


def texto_zona(z, equilibrio):
    m = z["mejor"]
    if m is None:
        return "pocos casos en 20 días para medirla"
    if m["ventaja"]:
        return f"✅ {z['dir']} {m['min']} min: acertó {m['acierto']:.0f}% en {m['n']} casos (supera tu {equilibrio:.1f}%)"
    return f"❌ sin ventaja (lo mejor fue {m['min']} min: {m['acierto']:.0f}% en {m['n']} casos)"


# ---------- radar: qué está pasando en cada mercado ahora ----------

CERCA_ATR = 0.6   # "a punto de tocar" si el precio está a menos de esto del piso o techo


def radar_mercado(m5: pd.DataFrame, zs: dict, precio: float) -> list:
    """Avisos para un mercado: señales que acaban de darse en la última vela de 5 min cerrada,
    o zonas a las que el precio está a punto de llegar."""
    df = preparar(m5)
    if len(df) < 70 or df[["piso", "techo", "atr"]].iloc[-1].isna().any():
        return []
    f = df.iloc[-1]
    mask = _mascaras_zonas(df)
    avisos = []
    for clave in ("confirma_piso", "confirma_techo", "rompe_piso", "rompe_techo", "toque_piso", "toque_techo"):
        if bool(mask[clave].iloc[-1]):
            z = zs[clave]
            avisos.append({"tipo": "senal", "clave": clave, "dir": z["dir"], "titulo": z["titulo"], "regla": z["regla"],
                           "mejor": z["mejor"], "vela": df.index[-1]})
    if not avisos:
        a = float(f.atr)
        d_p = (precio - float(f.piso)) / a
        d_t = (float(f.techo) - precio) / a
        if 0 <= d_p <= CERCA_ATR:
            for clave in ("toque_piso", "rompe_piso"):
                z = zs[clave]
                avisos.append({"tipo": "pendiente", "clave": clave, "dir": z["dir"], "titulo": z["titulo"],
                               "regla": z["regla"], "mejor": z["mejor"], "nivel": float(f.piso), "dist": d_p, "vela": df.index[-1]})
        if 0 <= d_t <= CERCA_ATR:
            for clave in ("toque_techo", "rompe_techo"):
                z = zs[clave]
                avisos.append({"tipo": "pendiente", "clave": clave, "dir": z["dir"], "titulo": z["titulo"],
                               "regla": z["regla"], "mejor": z["mejor"], "nivel": float(f.techo), "dist": d_t, "vela": df.index[-1]})
    return avisos


# ---------- probabilidad de tocar el próximo piso / techo ----------

def prob_tocar(df5: pd.DataFrame, precio: float, nivel: float, minutos: int) -> float | None:
    """% de veces, en los últimos ~20 días, que el precio llegó al menos a esa distancia (medida en ATR)
    hacia arriba o hacia abajo dentro de `minutos`. Mide qué tan lejos suele llegar, no adivina la dirección."""
    k = max(1, minutos // 5)
    a = float(df5.atr.iloc[-1])
    if not a or np.isnan(a):
        return None
    d = abs(nivel - precio) / a
    atr = df5.atr.to_numpy()
    c = df5.close.to_numpy()
    if nivel > precio:
        fut = df5.high[::-1].rolling(k, min_periods=k).max()[::-1].shift(-1).to_numpy()
        lleg = (fut - c) / atr
    else:
        fut = df5.low[::-1].rolling(k, min_periods=k).min()[::-1].shift(-1).to_numpy()
        lleg = (c - fut) / atr
    ok = ~np.isnan(lleg)
    if ok.sum() < 200:
        return None
    return float(100 * np.mean(lleg[ok] >= d))


def proximos_niveles(df5: pd.DataFrame, precio: float, minutos: int, n: int = 2) -> dict:
    """Los próximos techos (arriba) y pisos (abajo) más cercanos, con su % de ser tocados en `minutos`."""
    f = df5.iloc[-1]
    debajo, encima = niveles_5m(df5)
    arriba = [(float(x), f"resistencia ({t} toques)") for x, t in encima] + [(float(f.techo), "TECHO 5h")]
    abajo = [(float(x), f"soporte ({t} toques)") for x, t in debajo] + [(float(f.piso), "PISO 5h")]
    a = float(f.atr) * 0.15
    arriba = sorted({round(x, 6): (x, t) for x, t in arriba if x > precio + a}.values())[:n]
    abajo = sorted({round(x, 6): (x, t) for x, t in abajo if x < precio - a}.values(), reverse=True)[:n]
    return {"arriba": [(x, t, prob_tocar(df5, precio, x, minutos)) for x, t in arriba],
            "abajo": [(x, t, prob_tocar(df5, precio, x, minutos)) for x, t in abajo]}
