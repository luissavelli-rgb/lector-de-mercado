"""Historial de señales: recalcula con las velas reales lo que habría pasado con cada señal de reglas FIJAS
(⏰ horarios, ⚡ vela gigante, 🔄 rebote 15 min, 🧲 rebote 30 min, entradas de piso/techo a 15 min) y si acertó o no. Empate = pérdida."""
import numpy as np
import pandas as pd

from horarios import HORARIOS, INICIO_VIVO, LONDRES
from lectura import _mascaras_zonas, ZONAS
from analisis import preparar
import rebote15
import rebote30

VENC_ZONA = 15
GIGANTE_ATR = 2.5
NOTICIAS_NY = [830, 1000, 1400]   # velas de datos de EE. UU.: ahí el pico suele seguir, no rebotar


def _resultado(c, idx, i, k, d):
    if i + k >= len(c) or (idx[i + k] - idx[i]) != pd.Timedelta(minutes=5 * k):
        return np.nan, None
    salida = c[i + k]
    return salida, bool((salida - c[i]) * d > 0)


def senales(m5: pd.DataFrame, mercado: str) -> pd.DataFrame:
    if m5 is None or len(m5) < 50:
        return pd.DataFrame()
    idx = m5.index
    o, h, l, c = (m5[x].to_numpy() for x in ("open", "high", "low", "close"))
    filas = []

    def agrega(i, patron, grupo, dirc, mins):
        k = mins // 5
        d = 1 if dirc == "CALL" else -1
        salida, gano = _resultado(c, idx, i, k, d)
        filas.append({"mercado": mercado, "vela": idx[i], "entrada": idx[i] + pd.Timedelta(minutes=5),
                      "vence": idx[i] + pd.Timedelta(minutes=5 + mins), "patron": patron, "grupo": grupo,
                      "dir": dirc, "min": mins, "precio_entrada": c[i], "precio_salida": salida, "gano": gano})

    # ⏰ horarios
    hhmm = idx.tz_convert(LONDRES).strftime("%H:%M")
    for merc, slot, mins, dirc, *_ in HORARIOS:
        if merc != mercado:
            continue
        for i in np.where(hhmm == slot)[0]:
            ent = (idx[i] + pd.Timedelta(minutes=5)).tz_convert("America/Bogota")
            agrega(i, f"⏰ {ent:%I:%M %p} · {mercado} · {dirc} {mins} min", "⏰ Horarios", dirc, mins)
    # ⚡ vela gigante: ir en contra, 30 min
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    atr = pd.Series(tr).rolling(14, min_periods=14).mean().shift(1).to_numpy()
    hora = idx.hour
    ny = idx.tz_convert("America/New_York")
    noticia = np.isin(ny.hour * 100 + ny.minute, NOTICIAS_NY)
    ultimo = -10 ** 9
    for i in np.where((hora >= 6) & (hora < 20) & (abs(c - o) > GIGANTE_ATR * atr) & ~noticia)[0]:
        if i - ultimo < 6:
            continue
        ultimo = i
        agrega(i, f"⚡ {mercado} · vela gigante → rebote 30 min", "⚡ Vela gigante", "PUT" if c[i] > o[i] else "CALL", 30)
    # 🔄 rebote 15 min (7-11 a.m. Bogotá), en prueba en vivo desde el 17 dic
    try:
        dfr = preparar(m5)
        mr = rebote15.mascara(dfr)
        for i in rebote15.casos(dfr, mr):
            dirc = "CALL" if mr.iloc[i] > 0 else "PUT"
            agrega(i, f"🔄 {mercado} · salto de 15 min → regreso · {dirc} 15 min", rebote15.GRUPO, dirc, rebote15.VENC)
    except Exception:
        pass
    # 🧲 rebote 30 min (vela de 15 min > 1,5 ATR, 7-11 a.m. Bogotá), en prueba en vivo desde el 18 dic
    try:
        for i, dirc in rebote30.senales_5m(m5):
            agrega(i, f"🧲 {mercado} · vela de 15 min grande → regreso · {dirc} 30 min", rebote30.GRUPO, dirc, rebote30.VENC)
    except Exception:
        pass
    # piso / techo (las 6 entradas), 15 min
    try:
        df = preparar(m5)
        ok = df[["piso", "techo", "atr"]].notna().all(axis=1).to_numpy()
        pos = {t: j for j, t in enumerate(idx)}
        for clave, mask in _mascaras_zonas(df).items():
            dirc, titulo, _ = ZONAS[clave]
            ultimo = -10 ** 9
            for t in df.index[mask.to_numpy() & ok]:
                i = pos.get(t)
                if i is None or i - ultimo < VENC_ZONA // 5:
                    continue
                ultimo = i
                agrega(i, f"🎯 {titulo}", "🎯 Piso/techo", dirc, VENC_ZONA)
    except Exception:
        pass
    out = pd.DataFrame(filas)
    if len(out):
        out["en_vivo"] = out.vela >= INICIO_VIVO
        out = out.sort_values("vela")
    return out


def marcador(todas: pd.DataFrame, ahora: pd.Timestamp, por="patron") -> pd.DataFrame:
    """% de acierto por patrón en las últimas 24 h, 7 días y 30 días (solo señales ya vencidas)."""
    hechas = todas[todas.gano.notna()]
    filas = []
    for nombre, g in hechas.groupby(por):
        fila = {"Patrón": nombre}
        for etiqueta, dias in (("24 h", 1), ("7 días", 7), ("30 días", 30)):
            x = g[g.vela >= ahora - pd.Timedelta(days=dias)]
            n = len(x)
            fila[etiqueta] = f"{100 * x.gano.mean():.0f}% ({int(x.gano.sum())}/{n})" if n else "—"
            fila[f"_{etiqueta}"] = 100 * x.gano.mean() if n else np.nan
        filas.append(fila)
    t = pd.DataFrame(filas)
    if len(t):
        t = t.sort_values("_7 días", ascending=False, na_position="last")
    return t
