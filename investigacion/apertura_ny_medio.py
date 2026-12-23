"""Segunda revisión de apertura_ny.py con el precio MEDIO (promedio de compra y venta).

El primer estudio usa solo el precio BID. Justo antes de una noticia (8:30, 10:00) y a ciertas horas el spread
cambia, y eso mueve el BID aunque el mercado no se haya movido: puede parecer un patrón y no serlo. Aquí se
repite todo con el precio medio, y las candidatas se miran año por año y entrando 1 minuto tarde.

Uso: python investigacion/apertura_ny_medio.py [dias]
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

import apertura_ny as a

# (mercado, hora de Nueva York, vencimiento, dirección): las que el estudio con BID confirmó o dejó cerca
CANDIDATAS = [
    ("EUR/USD", "8:00", 5, "CALL"), ("EUR/JPY", "8:00", 5, "CALL"), ("EUR/USD", "8:05", 5, "PUT"),
    ("EUR/JPY", "8:05", 5, "PUT"), ("EUR/USD", "8:08", 2, "PUT"), ("EUR/USD", "8:09", 1, "PUT"),
    ("EUR/JPY", "8:25", 5, "PUT"), ("EUR/JPY", "8:27", 3, "PUT"), ("EUR/JPY", "8:29", 1, "PUT"),
    ("USD/CAD", "8:29", 1, "PUT"), ("Oro (XAU/USD)", "9:59", 1, "PUT"), ("AUD/USD", "10:54", 5, "CALL"),
    ("AUD/USD", "10:55", 3, "CALL"), ("AUD/USD", "10:56", 3, "CALL"), ("EUR/JPY", "10:54", 5, "CALL"),
]


def medio(bid, ask):
    j = bid[["close"]].join(ask[["close"]], rsuffix="_ask", how="inner").dropna()
    m = (j.close + j.close_ask) / 2
    return pd.DataFrame({"open": m, "high": m, "low": m, "close": m}), (j.close_ask - j.close)


def pct(r, signo):
    r = r[~np.isnan(r)]
    return (100 * np.mean(np.sign(r) == signo), len(r)) if len(r) else (np.nan, 0)


def candidatas(bids, meds, spr):
    filas = []
    for merc, hora, v, dirc in CANDIDATAS:
        if merc not in meds:
            continue
        h, m = map(int, hora.split(":"))
        c, s = h * 60 + m - a.M0, 1 if dirc == "CALL" else -1
        d = meds[merc].index
        dias = pd.bdate_range(d[0].tz_localize(None).normalize() + pd.Timedelta(days=1), d[-1].tz_localize(None).normalize() - pd.Timedelta(days=1))
        B, M = a.matriz(bids[merc], dias), a.matriz(meds[merc], dias)
        S = a.matriz(pd.DataFrame({"close": spr[merc]}), dias)
        r = M[:, c + v] - M[:, c]
        f = {"mercado": merc, "hora_NY": hora, "min": v, "dir": dirc,
             "% BID": pct(B[:, c + v] - B[:, c], s)[0], "% medio": pct(r, s)[0], "días": pct(r, s)[1]}
        for y in (2023, 2024, 2025, 2026):
            f[str(y)] = pct(r[dias.year == y], s)[0]
        f["1 min tarde"] = pct(M[:, c + v + 1] - M[:, c + 1], s)[0]
        f["empates %"] = 100 * np.nanmean(r[~np.isnan(r)] == 0)
        f["spread al vencer / al entrar"] = np.nanmean(S[:, c + v]) / np.nanmean(S[:, c])
        filas.append(f)
    return pd.DataFrame(filas)


def correr(bids, asks, t0):
    meds, spr = {}, {}
    for k in asks:
        meds[k], spr[k] = medio(bids[k], asks[k])
    a.analizar(meds, t0, "apertura_ny_medio_resultados")
    t = "\n## Candidatas del estudio con BID, revisadas con el precio medio\n\n" + candidatas(bids, meds, spr).to_markdown(index=False, floatfmt=".1f") + "\n"
    with open(a.SALIDA / "apertura_ny_medio_resultados.md", "a", encoding="utf-8") as f:
        f.write(t)
    print(t)


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 1460
    t0 = time.time()
    with ThreadPoolExecutor(14) as ex:
        fb = {k: ex.submit(a.bajar_1m, i, dias) for k, i in a.MERCADOS.items()}
        fa = {k: ex.submit(a.bajar_1m, i, dias, "ASK") for k, i in a.MERCADOS.items()}
        bids, asks = {k: f.result() for k, f in fb.items()}, {k: f.result() for k, f in fa.items()}
    print(f"descarga {time.time() - t0:.0f}s", flush=True)
    correr(bids, asks, t0)


if __name__ == "__main__":
    main()
