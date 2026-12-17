"""🌊 Tendencia 15 min (EN PRUEBA desde el 17 dic 2026).

Regla fija, la misma para la app, el historial y el registro de papel:
- Tendencia al alza en velas de 5 min: EMA20 por encima de EMA50 y la EMA20 subió más de 0.3 ATR en 30 min.
  (A la baja, lo contrario.)
- Entrada: el precio retrocede hasta la EMA20 y la vela de 5 min cierra otra vez a favor de la tendencia
  (por encima de la EMA20 y verde para CALL; por debajo y roja para PUT), con RSI sin extremos.
- Se entra al cierre de esa vela y se vence a los 15 minutos. Solo de 6:00 a 20:00 UTC (hay volumen).
- "Acercándose": hay tendencia y el precio está a menos de 0.6 ATR de la EMA20 (de cualquier lado).

Ojo: en la investigación del 11 dic, seguir la tendencia en 5-60 min dio ~50%. Por eso está EN PRUEBA:
el registro de papel dirá si a 15 min funciona. No se cambia la regla para que salga bien.
"""
import numpy as np
import pandas as pd

from analisis import preparar, señales, limite_bajo

VENC = 15
CERCA_ATR = 0.6
GRUPO = "🌊 Tendencia 15m"


def mascara(df: pd.DataFrame) -> pd.Series:
    """+1 = CALL, -1 = PUT, 0 = nada, en cada vela cerrada (df ya preparado)."""
    s = señales(df)["continuacion"]
    hora = df.index.hour
    return s.where((hora >= 6) & (hora < 20), 0)


def _casos(df: pd.DataFrame, m: pd.Series):
    """Índices de señal sin solaparse (una cada 15 min como mínimo)."""
    out, ultimo = [], -10 ** 9
    for i in np.flatnonzero(m.to_numpy() != 0):
        if i - ultimo >= VENC // 5:
            out.append(i)
            ultimo = i
    return out


def estado(m5: pd.DataFrame, precio: float | None = None) -> dict | None:
    """Cómo está la tendencia ahora en un mercado, y cómo le fue a esta señal en los días que hay en m5."""
    df = preparar(m5)
    if len(df) < 120 or df[["ema20", "ema50", "atr"]].iloc[-1].isna().any():
        return None
    f = df.iloc[-1]
    a = float(f.atr)
    precio = float(f.close) if precio is None else float(precio)
    sube = f.ema20 > f.ema50 and f.pendiente20 > 0.3 * a
    baja = f.ema20 < f.ema50 and f.pendiente20 < -0.3 * a
    m = mascara(df)
    c = df.close.to_numpy()
    idx = df.index
    k = VENC // 5
    # acierto de esta misma regla en los días cargados (empate = pérdida)
    g = n = 0
    for i in _casos(df, m):
        if i + k < len(c) and idx[i + k] - idx[i] == pd.Timedelta(minutes=VENC):
            n += 1
            g += (c[i + k] - c[i]) * m.iloc[i] > 0
    acierto = 100 * g / n if n else None
    # rango normal de 15 min cuando hay tendencia en ese sentido (8 de cada 10 veces)
    lado = (df.ema20 > df.ema50) & (df.pendiente20 > 0.3 * df.atr) if sube else \
        (df.ema20 < df.ema50) & (df.pendiente20 < -0.3 * df.atr)
    cambio = (df.close.shift(-k) - df.close) / df.atr
    x = cambio[lado & cambio.notna()]
    rango = (precio + float(x.quantile(.1)) * a, precio + float(x.quantile(.9)) * a) if len(x) >= 50 else None
    sube_pct = 100 * float((x > 0).mean()) if len(x) >= 50 else None
    out = {"dir": "CALL" if sube else "PUT" if baja else None, "ema20": float(f.ema20), "atr": a, "precio": precio,
           "acierto": acierto, "n": n, "lim": limite_bajo(acierto, n) if n else None, "rango": rango,
           "a_favor_pct": (sube_pct if sube else (100 - sube_pct) if sube_pct is not None else None),
           "vela": idx[-1], "dist": None}
    if not (sube or baja):
        out["tipo"] = "sin_tendencia"
    elif int(m.iloc[-1]) != 0:
        out["tipo"] = "senal"
    else:
        dist = (precio - f.ema20) / a if sube else (f.ema20 - precio) / a
        out["dist"] = float(dist)
        # dist < 0: el precio ya cruzó la línea media (retroceso en curso); muy por debajo = la tendencia se debilita
        out["tipo"] = "cerca" if -CERCA_ATR <= dist <= CERCA_ATR else ("tendencia" if dist > 0 else "debil")
    return out
