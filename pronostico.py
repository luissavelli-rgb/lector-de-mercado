"""📷 Análisis en vivo: ¿qué pasó después, en nuestros datos, cuando el gráfico estaba como ahora?

Para 5, 10, 30, 60 minutos y 4 horas da el % de veces que el precio terminó arriba o abajo y el recorrido normal.
Los % NO los opina una IA ni salen de los últimos días: salen de pronosticos.json, medido por
investigacion/pronostico_medir.py en 4 años de velas de 5 min. Se muestra SOLO el tercio final de los datos,
que no se usó para decidir si había ventaja. Si el margen incluye el 50%, se dice que es una moneda al aire.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from analisis import preparar
from lectura import _estado, TXT_TEND, TXT_RSI, TXT_LUGAR

HORIZONTES = (5, 10, 30, 60, 240)
ARCHIVO = Path(__file__).resolve().parent / "pronosticos.json"
_tabla = None


def grupo(mercado):
    return "cripto" if mercado in ("Bitcoin", "Ethereum") else "oro" if "XAU" in mercado else "divisas"


def claves(df):
    """Situación de cada vela: tendencia, fuerza y lugar en el rango de 5 h, p. ej. '1|0|-1' ('' si faltan datos)."""
    e = _estado(df)
    ok = df[["piso", "techo", "atr", "ema50", "rsi"]].notna().all(axis=1) & (df.techo > df.piso)
    k = e.tend.astype(int).astype(str) + "|" + e.rsi.astype(int).astype(str) + "|" + e.lugar.astype(int).astype(str)
    return k.where(ok, "")


def tabla():
    global _tabla
    if _tabla is None:
        _tabla = json.loads(ARCHIVO.read_text(encoding="utf-8"))
    return _tabla


def ahora(m5: pd.DataFrame, mercado: str, equilibrio: float):
    """Lo que la app muestra para un mercado, según su última vela de 5 min cerrada. None si no se puede medir."""
    if m5 is None or len(m5) < 120:
        return None
    df = preparar(m5.iloc[-400:])
    clave = claves(df).iloc[-1]
    casos = tabla()["grupos"][grupo(mercado)].get(clave) if clave else None
    if not casos:
        return None
    t, r, l = (int(x) for x in clave.split("|"))
    atr = float(df.atr.iloc[-1])
    filas = []
    for m in HORIZONTES:
        c = casos.get(str(m))
        if not c or c["n"] < 200:
            filas.append({"min": m, "que": "sin_datos"})
            continue
        lado = "sube" if c["sube"] >= c["baja"] else "baja"
        # Una inclinación cuenta solo si ya apuntaba al mismo lado en el entreno y el margen no toca el 50%
        firme = c["lado_entreno"] == lado and c[lado] - c["margen"] > 50
        que = "moneda" if not firme else "ventaja" if c["firme_entreno"] and c[lado] - c["margen"] > equilibrio else "leve"
        filas.append({"min": m, "que": que, "lado": lado, "sube": c["sube"], "baja": c["baja"], "margen": c["margen"],
                      "n": c["n"], "abajo": round(c["q10"] * atr, 6), "arriba": round(c["q90"] * atr, 6)})
    return {"vela": pd.Timestamp(m5.index[-1]).strftime("%Y-%m-%dT%H:%M:%SZ"), "situacion": [TXT_TEND[t], TXT_RSI[r], TXT_LUGAR[l]],
            "tend": t, "fuerza": r, "lugar": l, "filas": filas}


def medir(m5s: dict, corte: pd.Timestamp) -> dict:
    """{clave: {minutos: {...}}} juntando los mercados de un grupo. Casos de un mismo mercado sin solaparse;
    margen de 90% calculado por día, porque los mercados se mueven juntos."""
    partes = []
    for m5 in m5s.values():
        df = preparar(m5)
        k = claves(df).to_numpy()
        c, atr, idx = df.close.to_numpy(), df.atr.to_numpy(), pd.Series(df.index, index=df.index)
        for mins in HORIZONTES:
            n = mins // 5
            llega = ((idx.shift(-n) - idx) == pd.Timedelta(minutes=mins)).to_numpy()
            fut = df.close.shift(-n).to_numpy()
            for clave in set(k) - {""}:
                pos, ult = [], -10 ** 9
                for i in np.flatnonzero((k == clave) & llega):
                    if i - ult >= n:
                        pos.append(i)
                        ult = i
                pos = np.array(pos, dtype=int)
                partes.append(pd.DataFrame({"clave": clave, "min": mins, "t": df.index[pos],
                                            "mov": (fut[pos] - c[pos]) / atr[pos]}))
    x = pd.concat(partes)
    x["sube"], x["baja"], x["prueba"] = x.mov > 0, x.mov < 0, x.t >= corte

    def pct(g, col):
        d = g.groupby(g.t.dt.date)[col].agg(["sum", "count"])
        p = d["sum"].sum() / d["count"].sum()
        se = np.sqrt((((d["sum"] - p * d["count"]) ** 2).sum())) / d["count"].sum()
        return 100 * p, 100 * se

    out = {}
    for (clave, mins), g in x.groupby(["clave", "min"]):
        e, p = g[~g.prueba], g[g.prueba]
        if len(e) < 200 or len(p) < 200:
            continue
        es, ses = pct(e, "sube")
        eb, _ = pct(e, "baja")
        ps, sps = pct(p, "sube")
        pb, spb = pct(p, "baja")
        lado, pe = ("sube", es) if es >= eb else ("baja", eb)
        q10, q90 = np.percentile(p.mov, [10, 90])
        out.setdefault(clave, {})[str(mins)] = {
            "n": len(p), "sube": round(ps, 1), "baja": round(pb, 1), "margen": round(1.645 * max(sps, spb), 1),
            "q10": round(float(q10), 2), "q90": round(float(q90), 2), "lado_entreno": lado, "n_entreno": len(e),
            "pct_entreno": round(pe, 1), "firme_entreno": bool(pe - 3 * ses > 50)}     # 3 errores: se miran 27 situaciones x 5 tiempos
    return out
