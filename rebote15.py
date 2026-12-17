"""🔄 Rebote 15 min (EN PRUEBA EN VIVO desde el 17 dic 2026).

La única regla de 15 min que pasó la investigación (investigacion/tendencia15_resultados.md):
- Si en 15 min (3 velas de 5 min) el precio se movió más de 2 veces su movimiento normal (2 ATR),
  se apuesta a que REGRESA un poco: PUT si subió, CALL si bajó. Vence en 15 min.
- Solo cuando Londres y Nueva York están abiertas a la vez: velas de 12:00 a 15:55 UTC (7 a 11 a.m. Bogotá).
- 300 días, 7 mercados: 55.3% al elegirla (2.300 casos) y 54.2% al comprobarla (1.309 casos), 10 de 11 meses
  por encima de 50%. Con pago de 85% el equilibrio es 54.1%: la ventaja es MUY pequeña (paga desde ~87%).
Seguir la tendencia a 15 min, en cambio, ganó 48%: por eso esta regla reemplaza a la de 🌊 tendencia.
"""
import numpy as np
import pandas as pd

from analisis import preparar, limite_bajo

VENC = 15
K = VENC // 5
UMBRAL = 2.0          # ATR en 15 min
CERCA = 1.4           # "se está estirando": aviso antes de la señal
HORAS_UTC = (12, 16)  # 7-11 a.m. Bogotá
GRUPO = "🔄 Rebote 15m"
PRUEBA = {"entreno": 55.3, "n_entreno": 2300, "prueba": 54.2, "n_prueba": 1309, "meses": "10/11"}


def _mov3(df):
    return (df.close - df.close.shift(K)) / df.atr


def mascara(df: pd.DataFrame) -> pd.Series:
    """+1 = CALL, -1 = PUT, 0 = nada, en cada vela cerrada (df ya preparado)."""
    m = _mov3(df)
    hora = df.index.hour
    en_hora = (hora >= HORAS_UTC[0]) & (hora < HORAS_UTC[1])
    return pd.Series(np.where(en_hora & (m > UMBRAL), -1, np.where(en_hora & (m < -UMBRAL), 1, 0)), index=df.index)


def casos(df: pd.DataFrame, m: pd.Series):
    out, ultimo = [], -10 ** 9
    for i in np.flatnonzero(m.to_numpy() != 0):
        if i - ultimo >= K:
            out.append(i)
            ultimo = i
    return out


def en_ventana(ahora: pd.Timestamp) -> bool:
    return HORAS_UTC[0] <= ahora.tz_convert("UTC").hour < HORAS_UTC[1] and ahora.day_of_week < 5


def estado(m5: pd.DataFrame, ahora: pd.Timestamp) -> dict | None:
    """Cómo está este mercado ahora para la regla del rebote."""
    df = preparar(m5)
    if len(df) < 60 or pd.isna(df.atr.iloc[-1]):
        return None
    a = float(df.atr.iloc[-1])
    mov = float(_mov3(df).iloc[-1])
    sen = mascara(df)
    c = df.close.to_numpy()
    idx = df.index
    g = n = 0
    movs = []
    for i in casos(df, sen):
        if i + K < len(c) and idx[i + K] - idx[i] == pd.Timedelta(minutes=VENC):
            n += 1
            g += (c[i + K] - c[i]) * sen.iloc[i] > 0
            movs.append((c[i + K] - c[i]) / df.atr.iloc[i] * -np.sign(sen.iloc[i]))   # + = siguió, - = regresó
    out = {"mov": mov, "atr": a, "precio": float(c[-1]), "vela": idx[-1], "acierto": 100 * g / n if n else None, "n": n,
           "lim": limite_bajo(100 * g / n, n) if n else None, "dir": None, "tipo": "nada", "disparo": None,
           "regreso_tipico": -float(np.median(movs)) * a if len(movs) >= 5 else None}   # + = regresó
    if not en_ventana(ahora):
        out["tipo"] = "fuera_de_hora"
        return out
    if int(sen.iloc[-1]) != 0:
        out["tipo"], out["dir"] = "senal", "CALL" if sen.iloc[-1] > 0 else "PUT"
    elif abs(mov) >= CERCA:
        # precio al que la PRÓXIMA vela de 5 min tendría que cerrar para dar la señal
        base = float(c[-K])     # la próxima vela se compara con el cierre de hace 3 velas
        sube = mov > 0
        out["tipo"], out["dir"] = "cerca", "PUT" if sube else "CALL"
        out["disparo"] = base + (UMBRAL if sube else -UMBRAL) * a
    return out
