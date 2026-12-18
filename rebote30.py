"""🧲 Rebote 30 min (EN PRUEBA EN VIVO desde el 18 dic 2026).

Sale de la búsqueda amplia de patrones (investigacion/patrones_resultados.md, 1.350 reglas):
- Si una vela de 15 min (las que cierran a :00, :15, :30 y :45) se mueve más de 1,5 veces lo normal
  (1,5 ATR de las velas de 15 min anteriores), se apuesta a que REGRESA: PUT si subió, CALL si bajó.
  Vence en 30 min.
- Solo cuando Londres y Nueva York están abiertas a la vez: velas que cierran de 12:00 a 15:59 UTC
  (7 a 11 a.m. Bogotá).
- 270 días, 7 mercados: 58.0% al elegirla (846 casos), 57.8% al comprobarla (405 casos) y 55.8% entrando
  1 min tarde; todos los mercados 55-62%. Quedó a 0,3 del corte estricto (corrigiendo por 84 reglas): por eso
  va EN PRUEBA y solo pasa a "activa" si el registro en vivo lo confirma.
"""
import numpy as np
import pandas as pd

VENC = 30
UMBRAL = 1.5          # ATR de 15 min
CERCA = 1.1           # la vela de 15 min en curso ya se estiró esto: aviso antes de la señal
HORAS_UTC = (12, 16)  # hora del CIERRE de la vela de 15 min
GRUPO = "🧲 Rebote 30m"
PRUEBA = {"entreno": 58.0, "n_entreno": 846, "prueba": 57.8, "n_prueba": 405, "tarde1m": 55.8, "meses": "7/10"}


def velas15(m5: pd.DataFrame) -> pd.DataFrame:
    """Velas de 15 min completas (3 velas de 5 min) con su ATR de las 14 anteriores."""
    d = m5.resample("15min").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    cuenta = m5.close.resample("15min").count()
    d = d[cuenta.reindex(d.index) == 3]
    pc = d.close.shift(1)
    tr = pd.concat([d.high - d.low, (d.high - pc).abs(), (d.low - pc).abs()], axis=1).max(axis=1)
    d["atr_sig"] = tr.rolling(14).mean()          # ATR que usará la PRÓXIMA vela de 15 min
    d["atr"] = d.atr_sig.shift(1)
    d["cuerpo"] = (d.close - d.open) / d.atr
    return d.dropna(subset=["atr"])


def mascara(d15: pd.DataFrame) -> pd.Series:
    """+1 = CALL, -1 = PUT, 0 = nada, por vela de 15 min cerrada."""
    hora = (d15.index + pd.Timedelta(minutes=15)).hour
    en_hora = (hora >= HORAS_UTC[0]) & (hora < HORAS_UTC[1])
    c = d15.cuerpo
    return pd.Series(np.where(en_hora & (c > UMBRAL), -1, np.where(en_hora & (c < -UMBRAL), 1, 0)), index=d15.index)


def senales_5m(m5: pd.DataFrame):
    """[(i, dir)] con i = posición de la ÚLTIMA vela de 5 min de cada vela de 15 min con señal (entrada a su cierre).
    Sin solaparse: una por mercado cada 30 min como mínimo."""
    if m5 is None or len(m5) < 60:
        return []
    d15 = velas15(m5)
    m = mascara(d15)
    pos = {t: j for j, t in enumerate(m5.index)}
    out, ultimo = [], None
    for t, s in m[m != 0].items():
        if ultimo is not None and t - ultimo < pd.Timedelta(minutes=VENC):
            continue
        i = pos.get(t + pd.Timedelta(minutes=10))
        if i is None:
            continue
        out.append((i, "CALL" if s > 0 else "PUT"))
        ultimo = t
    return out


def en_ventana(ahora: pd.Timestamp) -> bool:
    return HORAS_UTC[0] <= ahora.tz_convert("UTC").hour < HORAS_UTC[1] and ahora.day_of_week < 5


def estado(m5: pd.DataFrame, ahora: pd.Timestamp) -> dict | None:
    """'senal' si la última vela de 15 min cerrada dio la señal; 'cerca' si la de 15 min en curso ya se estiró."""
    if m5 is None or len(m5) < 80:
        return None
    d15 = velas15(m5)
    if len(d15) < 20:
        return None
    ultima5 = m5.index[-1]
    inicio15 = ultima5.floor("15min")
    out = {"tipo": "nada", "dir": None, "mov": 0.0, "vela": None, "disparo": None,
           "atr": float(d15.atr.iloc[-1]), "precio": float(m5.close.iloc[-1])}
    if not en_ventana(ahora + pd.Timedelta(minutes=15)) and not en_ventana(ahora):
        out["tipo"] = "fuera_de_hora"
        return out
    if ultima5 == inicio15 + pd.Timedelta(minutes=10) and inicio15 in d15.index:
        # la vela de 15 min acaba de cerrar
        s = int(mascara(d15).loc[inicio15])
        out["mov"] = float(d15.cuerpo.loc[inicio15])
        out["vela"] = ultima5
        if s != 0:
            out["tipo"], out["dir"] = "senal", "CALL" if s > 0 else "PUT"
        return out
    # vela de 15 min en curso (1 o 2 velas de 5 min hechas)
    parte = m5[m5.index >= inicio15]
    if not len(parte):
        return out
    cierre15 = inicio15 + pd.Timedelta(minutes=15)
    if not (HORAS_UTC[0] <= cierre15.hour < HORAS_UTC[1]):
        return out
    atr = float(d15.atr_sig.iloc[-1])   # ATR de las 14 velas de 15 min anteriores a la que está en curso
    mov = float((parte.close.iloc[-1] - parte.open.iloc[0]) / atr)
    out["mov"], out["vela"] = mov, ultima5
    if abs(mov) >= CERCA:
        sube = mov > 0
        out["tipo"], out["dir"] = "cerca", "PUT" if sube else "CALL"
        out["disparo"] = float(parte.open.iloc[0]) + (UMBRAL if sube else -UMBRAL) * atr
        out["cierra"] = cierre15
    return out
