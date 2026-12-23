"""La "línea amarilla" de Exnova (EMA 50) y los otros indicadores del gráfico de la usuaria (23 dic 2026).

Idea a probar: "a cualquier temporalidad, cuando el precio llega a la línea amarilla, la siguiente vela va en
contra de donde venía". Indicadores leídos en su gráfico de Exnova: EMA 5 (blanca), 15 (azul), 50 (amarilla),
200 (roja), Fractal Chaos Bands (piso y techo) y Parabolic SAR 0.02/0.2. El ZigZag no se prueba: cambia su último
punto cuando ya pasó, así que en el gráfico viejo siempre parece acertar.

- Precio medio (compra+venta)/2 de Dukascopy, velas armadas desde 1 min, 4 años, 7 mercados reales.
- "Llegar" = el precio venía de un lado y la vela toca la línea. La apuesta es EN CONTRA de como venía.
  Se separa: cualquier toque · toca y cierra del mismo lado (rechazo) · la cruza y cierra del otro lado ·
  toque limpio (10 velas sin tocarla) · toque a favor de la tendencia (EMA 50 contra EMA 200) ·
  entrar en el minuto del toque, sin esperar el cierre.
- Líneas FALSAS de control: la misma EMA 50 corrida 1 y 2 ATR. Si la amarilla sirve, debe ganarle a las falsas.
- Búsqueda en los primeros 2/3, comprobación en el último 1/3. Empate = pérdida. El error se calcula por día,
  porque los mercados se mueven juntos.

- Otros patrones del mismo gráfico: cruces de medias, medias alineadas y precio muy lejos de la amarilla.
- 5, 10, 15 y 30 segundos: ticks reales de los últimos 120 días hábiles, de 7 a 11 a. m. de Bogotá (se opera desde
  las 8, la primera hora solo sirve para calentar las medias).

Uso: python investigacion/linea_amarilla.py [dias]                      1 a 60 min -> linea_amarilla_resultados.md/.csv
     python investigacion/linea_amarilla.py ticks "EUR/USD" [dias]      baja ticks -> medidas/<mercado>.pkl
     python investigacion/linea_amarilla.py segundos                    5 a 30 s   -> linea_amarilla_segundos.md/.csv
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "investigacion"))
from datos import MERCADOS  # noqa: E402
from patrones import bajar_1m  # noqa: E402

SALIDA = Path(__file__).resolve().parent
EQ = 100 / 1.84                      # pago 84%, el que mostraba Exnova el 23 dic
TFS = (1, 2, 5, 15, 30, 60)
VELAS = (1, 2, 3)                    # vencimiento en velas
SESIONES = {"todo el día": (0, 20), "7-11 a. m. Bogotá": (12, 16)}   # UTC; sin 20-24 (cambio de día)
norm = NormalDist()
U = 60                               # segundos que dura una vela base: 60 (velas de 1 min) o 5 (velas de 5 s)
MEDIDAS = RAIZ / "medidas"


def usar_segundos():
    """Pasa todo el análisis a velas base de 5 segundos."""
    global U, TFS, VELAS, SESIONES
    U, TFS, VELAS = 5, (1, 2, 3, 6), (1, 2, 3, 6, 12)
    SESIONES = {"8-11 a. m. Bogotá": (13, 16)}


def nombre_tf(tf):
    return f"{tf * U // 60} min" if tf * U % 60 == 0 else f"{tf * U} s"


def medio(bid, ask):
    j = bid.join(ask, rsuffix="_a", how="inner").dropna()
    return pd.DataFrame({c: (j[c] + j[c + "_a"]) / 2 for c in ("open", "high", "low", "close")})


def velas(m1, tf):
    if tf == 1:
        return m1.copy()
    g = m1.resample(f"{tf * U}s")
    d = g.agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    return d[g.close.count().reindex(d.index) >= tf * 0.6]


def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False, min_periods=n).mean().to_numpy()


def previo(x, n=1):
    return np.r_[np.full(n, np.nan), x[:-n]]


def bandas_fractal(h, lo):
    """Último máximo/mínimo fractal (2 velas a cada lado), usado solo cuando ya está confirmado (2 velas después)."""
    H, L = pd.Series(h), pd.Series(lo)
    fh = H.shift(2).where(H.shift(2) == H.rolling(5).max())
    fl = L.shift(2).where(L.shift(2) == L.rolling(5).min())
    return fh.ffill().to_numpy(), fl.ffill().to_numpy()


def psar(h, lo, paso=0.02, tope=0.2):
    """Dirección del Parabolic SAR en cada vela: +1 punto abajo (sube), -1 punto arriba (baja)."""
    n = len(h)
    d = np.zeros(n, dtype=np.int8)
    H, L = h.tolist(), lo.tolist()
    sube, af, ep, s = True, paso, H[0], L[0]
    for i in range(1, n):
        s = s + af * (ep - s)
        if sube:
            s = min(s, L[i - 1], L[i - 2] if i > 1 else L[i - 1])
            if L[i] < s:
                sube, s, ep, af = False, ep, L[i], paso
            elif H[i] > ep:
                ep, af = H[i], min(af + paso, tope)
        else:
            s = max(s, H[i - 1], H[i - 2] if i > 1 else H[i - 1])
            if H[i] > s:
                sube, s, ep, af = True, ep, H[i], paso
            elif L[i] < ep:
                ep, af = L[i], min(af + paso, tope)
        d[i] = 1 if sube else -1
    return d


def eventos(d, m1, tf):
    """{(línea, evento): (minuto_entrada, dirección)}; dirección +1 = CALL, siempre EN CONTRA de como venía el precio."""
    o, h, lo, c = (d[x].to_numpy() for x in ("open", "high", "low", "close"))
    ini = d.index.as_unit("s").asi8 // U
    fin = ini + tf
    pc = previo(c)
    tr = np.fmax(h - lo, np.fmax(np.abs(h - pc), np.abs(lo - pc)))
    atr = previo(pd.Series(tr).rolling(14).mean().to_numpy())
    e50, e200 = ema(c, 50), ema(c, 200)
    lineas = {"EMA 50 (amarilla)": e50, "EMA 200 (roja)": e200, "EMA 15 (azul)": ema(c, 15), "EMA 5 (blanca)": ema(c, 5)}
    for k in (-2, -1, 1, 2):
        lineas[f"FALSA: EMA 50 {k:+d} ATR"] = e50 + k * atr
    tend = previo(np.sign(e50 - e200))
    E = {}
    m_ini = m1.index.as_unit("s").asi8 // U
    m_h, m_l, m_c = m1.high.to_numpy(), m1.low.to_numpy(), m1.close.to_numpy()
    barra = np.searchsorted(ini, m_ini, side="right") - 1
    en_barra = (barra >= 0) & (m_ini < fin[np.maximum(barra, 0)])

    def guarda(nom, ev, mask, s):
        i = np.flatnonzero(mask)
        E[(nom, ev)] = (fin[i], s[i].astype(float))

    for nom, L in lineas.items():
        Lp = previo(L)                                   # la línea como estaba al abrir la vela
        lado = np.sign(pc - Lp)                          # de qué lado venía: +1 arriba (venía bajando a la línea)
        toca = np.where(lado > 0, lo <= Lp, np.where(lado < 0, h >= Lp, False))
        mismo = np.sign(c - Lp) == lado
        guarda(nom, "cualquier toque", toca, lado)
        guarda(nom, "toca y cierra del mismo lado", toca & mismo, lado)
        guarda(nom, "la cruza y cierra del otro lado", toca & (np.sign(c - Lp) == -lado), lado)
        cruza_barra = (lo <= Lp) & (h >= Lp)
        reciente = pd.Series(cruza_barra.astype(float)).shift(1).rolling(10).max().to_numpy() == 0
        guarda(nom, "toque limpio (10 velas lejos)", toca & reciente, lado)
        if nom.startswith("EMA 50"):
            guarda(nom, "toque a favor de la tendencia", toca & (lado == tend), lado)
            guarda(nom, "toque limpio y a favor de la tendencia", toca & reciente & (lado == tend), lado)
        if tf >= (5 if U == 60 else 2) and (nom.startswith("EMA 50") or nom.startswith("FALSA") or nom.startswith("EMA 200")):
            b = np.where(en_barra, barra, 0)
            t = en_barra & np.where(lado[b] > 0, m_l <= Lp[b], np.where(lado[b] < 0, m_h >= Lp[b], False))
            j = np.flatnonzero(t)
            _, prim = np.unique(b[j], return_index=True)  # primer minuto de la vela que toca
            j = j[prim]
            E[(nom, "en el minuto del toque")] = (m_ini[j] + 1, lado[b[j]].astype(float))
    # pisos y techos: Fractal Chaos Bands
    fh, fl = bandas_fractal(h, lo)
    T, P = previo(fh), previo(fl)
    baja, sube = np.full(len(c), -1.0), np.full(len(c), 1.0)
    guarda("Fractal: techo", "toca y cierra debajo", (pc < T) & (h >= T) & (c < T), baja)
    guarda("Fractal: techo", "cierra por encima", (pc < T) & (c > T), baja)
    guarda("Fractal: piso", "toca y cierra encima", (pc > P) & (lo <= P) & (c > P), sube)
    guarda("Fractal: piso", "cierra por debajo", (pc > P) & (c < P), sube)
    # Parabolic SAR: cuando el punto cambia de lado (en contra del cambio)
    ps = psar(h, lo)
    cambia = np.r_[False, (ps[1:] != ps[:-1])]
    guarda("Parabolic SAR", "el punto cambia de lado", cambia, -ps)
    # cruces y orden de las medias (en contra del cruce / de la tendencia que marcan)
    e5, e15 = lineas["EMA 5 (blanca)"], lineas["EMA 15 (azul)"]
    for nom, x, y in (("Cruce EMA 5 / EMA 15", e5, e15), ("Cruce EMA 15 / EMA 50", e15, e50), ("Cruce EMA 50 / EMA 200", e50, e200)):
        g = np.sign(x - y)
        guarda(nom, "acaba de cruzar", (g != previo(g)) & ~np.isnan(previo(g)) & (g != 0), -g)
    orden = np.where((e5 > e15) & (e15 > e50) & (e50 > e200), 1, np.where((e5 < e15) & (e15 < e50) & (e50 < e200), -1, 0))
    guarda("4 medias en orden", "se acaban de ordenar", (orden != 0) & (previo(orden.astype(float)) != orden), -orden)
    lejos = (c - e50) / atr
    for k in (2, 3, 4, 6):
        guarda("Precio lejos de la EMA 50", f"pasa de {k} ATR", (np.abs(lejos) > k) & (np.abs(previo(lejos)) <= k), -np.sign(lejos))
    # combinaciones: el toque de la amarilla con otra cosa que apunte igual
    Lp = previo(e50)
    lado = np.sign(pc - Lp)
    toca = np.where(lado > 0, lo <= Lp, np.where(lado < 0, h >= Lp, False))
    guarda("EMA 50 (amarilla)", "toque + SAR apunta igual", toca & (ps == lado), lado)
    banda = np.where(lado > 0, np.abs(P - Lp), np.abs(T - Lp)) < 0.3 * atr
    guarda("EMA 50 (amarilla)", "toque + piso/techo fractal en el mismo precio", toca & banda, lado)
    return E


def medir(P, mins0, t, s, dur, corte):
    """Por día: ganadas en contra (g), ganadas a favor (c) y casos (n); lo que falta son empates. P = precio al minuto (NaN si no hay)."""
    def pr(x):
        i = x - mins0
        ok = (i >= 0) & (i < len(P))
        r = np.full(len(x), np.nan)
        r[ok] = P[i[ok]]
        return r
    r, r1 = (pr(t + dur) - pr(t)) * s, (pr(t + dur + 1) - pr(t + 1)) * s
    hora, dia = (t * U // 3600) % 24, t * U // 86400
    out = {}
    for sn, (a, b) in SESIONES.items():
        ok = ~np.isnan(r) & (s != 0) & (hora >= a) & (hora < b)
        ok1 = ok & ~np.isnan(r1) & (dia >= corte)
        u, inv = np.unique(dia[ok], return_inverse=True)
        out[sn] = (pd.DataFrame({"g": np.bincount(inv, r[ok] > 0, len(u)), "c": np.bincount(inv, r[ok] < 0, len(u)), "n": np.bincount(inv, minlength=len(u))}, index=u),
                   (int((r1[ok1] > 0).sum()), int((r1[ok1] < 0).sum()), int(ok1.sum())))
    return out


def grupo(x):
    """% en contra, % a favor, casos y z (en contra menos a favor, con el error calculado por día)."""
    n = x.n.sum()
    if not n:
        return np.nan, np.nan, 0, 0.0
    dif = x.g - x.c
    return 100 * x.g.sum() / n, 100 * x.c.sum() / n, int(n), float(dif.sum() / max(1e-9, np.sqrt((dif ** 2).sum())))


def analizar(ms, t0=None, salida="linea_amarilla_resultados"):
    t0 = t0 or time.time()
    d0 = max(m.index[0] for m in ms.values()).timestamp() // 86400
    d1 = min(m.index[-1] for m in ms.values()).timestamp() // 86400
    corte = int(d0 + (d1 - d0) * 2 / 3)
    R = {}
    for merc, m1 in ms.items():
        cierre = m1.index.as_unit("s").asi8 // U + 1
        P = np.full(cierre[-1] - cierre[0] + 1, np.nan)
        P[cierre - cierre[0]] = m1.close.to_numpy()
        for tf in TFS:
            for (lin, ev), (t, s) in eventos(velas(m1, tf), m1, tf).items():
                for v in VELAS:
                    for sn, x in medir(P, cierre[0], t, s, v * tf, corte).items():
                        R[(merc, lin, ev, tf, v, sn)] = x
        print(f"  {merc} listo {time.time() - t0:.0f}s", flush=True)
    filas = []
    claves = sorted({k[1:] for k in R})
    for k in claves:
        partes = {m: R[(m, *k)] for m in ms if (m, *k) in R}
        junto = pd.concat([x[0] for x in partes.values()]).groupby(level=0).sum()
        tarde = tuple(np.sum([x[1] for x in partes.values()], axis=0))
        for merc, (x, td) in {"TODOS": (junto, tarde), **partes}.items():
            pb, fb, nb, zb = grupo(x[x.index < corte])
            pc, fc, nc, zc = grupo(x[x.index >= corte])
            filas.append((merc, *k, pb, fb, nb, zb, pc, fc, nc, zc, *(100 * x / td[2] if td[2] else np.nan for x in td[:2])))
    D = pd.DataFrame(filas, columns=["mercado", "linea", "evento", "tf", "velas", "sesion", "pct_busqueda", "favor_busqueda", "n_busqueda", "z_busqueda",
                                     "pct_comprueba", "favor_comprueba", "n_comprueba", "z_comprueba", "tarde", "favor_tarde"])
    D["vela"], D["vence"] = D.tf.map(nombre_tf), (D.tf * D.velas).map(nombre_tf)
    D["falsa"] = D.linea.str.startswith("FALSA")
    # se elige en la búsqueda, a favor O en contra (z negativo = lo que gana es seguir el movimiento)
    D["elegida"] = (D.z_busqueda.abs() > 3.29) & (D.n_busqueda >= 200)
    k = max(1, int(D.elegida.sum()))
    zc = norm.inv_cdf(1 - 0.05 / k)
    D["confirmada"] = D.elegida & (D.z_comprueba * np.sign(D.z_busqueda) > zc)
    # % de la apuesta elegida; los empates cuentan como pérdida
    for a in ("busqueda", "comprueba"):
        D[f"mejor_{a}"] = np.where(D.z_busqueda >= 0, D[f"pct_{a}"], D[f"favor_{a}"])
    D["mejor_tarde"] = np.where(D.z_busqueda >= 0, D.tarde, D.favor_tarde)
    D["apuesta"] = np.where(D.z_busqueda >= 0, "en contra", "a favor")
    rent = D[D.confirmada & (D.mejor_busqueda > EQ) & (D.mejor_comprueba > EQ)]

    tab = lambda x, f=".1f": x.to_markdown(index=False, floatfmt=f) if len(x) else "Ninguna."
    base = D[(D.mercado == "TODOS") & (D.velas == 1) & (D.sesion == next(iter(SESIONES)))]

    def piv(lin):
        x = base[base.linea == lin] if isinstance(lin, str) else base[lin(base)]
        return x.assign(n=x.n_busqueda + x.n_comprueba, g=(x.pct_busqueda * x.n_busqueda).fillna(0) + (x.pct_comprueba * x.n_comprueba).fillna(0),
                        c=(x.favor_busqueda * x.n_busqueda).fillna(0) + (x.favor_comprueba * x.n_comprueba).fillna(0))

    def tabla(x, filas_):
        """Cada celda: % en contra / % a favor (el resto son empates)."""
        y = x.groupby([*filas_, "tf"])[["g", "c", "n"]].sum()
        y = y[y.n > 0]
        y["v"] = [f"{g / n:.1f} / {c / n:.1f}" for g, c, n in y.itertuples(index=False)]
        return y.v.unstack("tf").fillna("").reset_index().rename(columns={t: nombre_tf(t) for t in TFS})
    am = piv("EMA 50 (amarilla)")
    t1 = tabla(am, ["evento"])
    t2 = am.pivot(index="evento", columns="tf", values="n").reset_index().rename(columns={t: nombre_tf(t) for t in TFS})
    t3 = tabla(piv(lambda b: b.falsa), ["evento"])
    t4 = tabla(piv(lambda b: ~b.falsa & (b.linea != "EMA 50 (amarilla)")), ["linea", "evento"])
    col = ["mercado", "linea", "evento", "vela", "vence", "sesion", "apuesta", "mejor_busqueda", "n_busqueda", "mejor_comprueba", "n_comprueba", "mejor_tarde"]
    el, fl = D[D.elegida & ~D.falsa], D[D.elegida & D.falsa]
    md = ["# La línea amarilla (EMA 50) y los indicadores del gráfico de Exnova",
          f"Datos: {pd.Timestamp(d0 * 86400, unit='s'):%Y-%m-%d} → {pd.Timestamp(d1 * 86400, unit='s'):%Y-%m-%d}, precio medio, {', '.join(ms)}. "
          f"Comprobación desde {pd.Timestamp(corte * 86400, unit='s'):%Y-%m-%d}. Con pago 84% se necesita {EQ:.1f}%. "
          f"Reglas medidas: {len(D)}.",
          "\n## La idea: al llegar a la amarilla, la vela siguiente va EN CONTRA\n\nCada celda: % en contra / % a favor, vence en 1 vela, mercados juntos.\n", tab(t1),
          "\nCasos:\n", tab(t2, ".0f"),
          "\n## Lo mismo con líneas FALSAS (EMA 50 corrida 1 y 2 ATR)\n", tab(t3),
          "\n## Los otros indicadores (% en contra / % a favor)\n", tab(t4),
          f"\n## Búsqueda amplia\nElegidas: {len(el)} (de líneas falsas: {len(fl)}). Confirmadas: {int((D.confirmada & ~D.falsa).sum())} "
          f"(falsas: {int((D.confirmada & D.falsa).sum())}). Confirmadas Y por encima de {EQ:.1f}% en las dos partes: "
          f"{int((~rent.falsa).sum())} (falsas: {int(rent.falsa.sum())}).",
          "\n### Confirmadas y rentables\n", tab(rent.sort_values("mejor_comprueba", ascending=False)[col].head(40)),
          "\n### Las 25 mejores de la búsqueda (≥200 casos) y qué hicieron después\n",
          tab(el.sort_values("mejor_busqueda", ascending=False)[col + ["confirmada"]].head(25)),
          f"\nTiempo: {(time.time() - t0) / 60:.0f} min"]
    (SALIDA / f"{salida}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    D[D.elegida].sort_values("mejor_comprueba", ascending=False)[col + ["confirmada"]].to_csv(SALIDA / f"{salida}.csv", index=False, float_format="%.2f")
    print("\n".join(md), flush=True)
    return D


def hora_de_ticks(inst, hora):
    import dukascopy_python as duka
    for k in range(5):
        try:
            return [(x.timestamp, (x.bid + x.ask) / 2) for x in
                    duka.fetch_ticks(inst, hora, hora + pd.Timedelta(minutes=59, seconds=59), validate_instrument_name=False)]
        except Exception as e:
            print("  reintento", inst, hora, repr(e)[:120], flush=True)
            time.sleep(5 * (k + 1))
    return []


def bajar_segundos(merc, dias):
    """Velas de 5 s de 7 a 11 a. m. de Bogotá (12-16 UTC). Un hueco sin ticks de hasta 1 min repite el último precio."""
    hoy = pd.Timestamp.now(tz="UTC").normalize()
    horas = [d + pd.Timedelta(hours=h) for d in pd.bdate_range(end=hoy - pd.Timedelta(days=1), periods=dias) for h in range(12, 16)]
    with ThreadPoolExecutor(4) as ex:
        filas = [x for v in ex.map(lambda h: hora_de_ticks(MERCADOS[merc], h), horas) for x in v]
    p = pd.Series([x[1] for x in filas], index=pd.to_datetime([x[0] for x in filas], utc=True)).sort_index()
    d = p.resample("5s").ohlc()
    cierre = d.close.ffill(limit=12)
    d = d.apply(lambda col: col.fillna(cierre)).dropna()
    MEDIDAS.mkdir(exist_ok=True)
    d.to_pickle(MEDIDAS / f"{''.join(x for x in merc if x.isupper())}.pkl")
    print(f"{merc}: {len(p)} ticks, {len(d)} velas de 5 s, {d.index[0]} → {d.index[-1]}", flush=True)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "ticks":
        return bajar_segundos(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 120)
    if len(sys.argv) > 1 and sys.argv[1] == "segundos":
        usar_segundos()
        clave = {"".join(x for x in m if x.isupper()): m for m in MERCADOS}
        return analizar({clave[f.stem]: pd.read_pickle(f) for f in sorted(MEDIDAS.glob("*.pkl"))}, salida="linea_amarilla_segundos")
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 1460
    t0 = time.time()
    with ThreadPoolExecutor(14) as ex:
        fb = {k: ex.submit(bajar_1m, i, dias) for k, i in MERCADOS.items()}
        fa = {k: ex.submit(bajar_1m, i, dias, "ASK") for k, i in MERCADOS.items()}
        ms = {k: medio(fb[k].result(), fa[k].result()) for k in MERCADOS}
    print(f"descarga {time.time() - t0:.0f}s", flush=True)
    analizar(ms, t0)


if __name__ == "__main__":
    main()
