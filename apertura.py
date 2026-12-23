"""🗽 Apertura NY (EN PRUEBA EN VIVO desde el 23 dic 2026): EUR/USD alrededor de las 8:00 a.m. de Nueva York.

Sale del estudio de 4 años de velas de 1 min con precio medio (investigacion/apertura_ny_medio_resultados.md;
27 dic 2022 - 22 dic 2026, 1.036 días). Se probaron unas 21.000 reglas entre las 8 y las 11 de Nueva York:
estas dos se sostienen también en los últimos 16 meses, que no se usaron para elegirlas.
- 8:00 CALL 5 min: 61.1% (2023 60, 2024 62, 2025 64, 2026 58). Un minuto tarde: 57.0%.
- 8:08 PUT 2 min: 61.5% (2023 53, 2024 59, 2025 66, 2026 70). Un minuto tarde: 57.7%. Menos pareja.

Tienen su propio grupo en el registro y NO entran en el robot de Exnova. La hora manda en Nueva York: en Bogotá
son las 8:00 de noviembre a marzo y las 7:00 el resto del año.
"""
from datetime import datetime, timezone

import numpy as np
import pandas as pd

GRUPO = "🗽 Apertura NY"
NY = "America/New_York"
MERCADO = "EUR/USD"
INICIO = pd.Timestamp("2026-12-23", tz="UTC")   # el estudio llega hasta el 22 dic: el registro empieza después

REGLAS = [
    {"hora": "08:00", "min": 5, "dir": "CALL", "pct": 61.1, "n": 1036, "tarde": 57.0,
     "anios": "60% en 2023, 62% en 2024, 64% en 2025 y 58% en 2026"},
    {"hora": "08:08", "min": 2, "dir": "PUT", "pct": 61.5, "n": 1036, "tarde": 57.7,
     "anios": "53% en 2023, 59% en 2024, 66% en 2025 y 70% en 2026"},
]
PRUEBA = {"acierto": round(sum(r["pct"] * r["n"] for r in REGLAS) / sum(r["n"] for r in REGLAS), 1),
          "n": sum(r["n"] for r in REGLAS)}


def _entrada(dia, hora):
    hh, mm = map(int, hora.split(":"))
    return pd.Timestamp(year=dia.year, month=dia.month, day=dia.day, hour=hh, minute=mm, tz=NY).tz_convert("UTC")


def proximos(ahora=None, horas=36):
    """Próximas entradas (o de hace menos de 2 min), en orden."""
    ahora = pd.Timestamp(ahora or datetime.now(timezone.utc)).tz_convert("UTC")
    hoy = ahora.tz_convert(NY).date()
    out = []
    for dia in pd.date_range(hoy, periods=4):
        if dia.dayofweek >= 5:
            continue
        for r in REGLAS:
            ent = _entrada(dia, r["hora"])
            if -120 <= (ent - ahora).total_seconds() <= horas * 3600:
                out.append({**r, "mercado": MERCADO, "entrada": ent, "vence": ent + pd.Timedelta(minutes=r["min"])})
    return sorted(out, key=lambda x: x["entrada"])


def por_que(r):
    """Tres párrafos sencillos para la pantalla de la señal."""
    va = "subió" if r["dir"] == "CALL" else "bajó"
    return [
        f"Revisé {MERCADO} todos los días hábiles durante 4 años, siempre a esta misma hora. En **{r['pct']:.0f}% de "
        f"{r['n']} días** el precio {va} en los {r['min']} minutos siguientes: {r['anios']}.",
        "Es la primera hora de los bancos de Nueva York, con Londres todavía abierta. A las 8 en punto se ejecutan "
        "órdenes de rutina y eso puede dejar huella, aunque nadie sabe con certeza por qué se repite.",
        f"Ojo: está EN PRUEBA y pierde unas 4 de cada 10 veces. Un minuto tarde baja a {r['tarde']:.0f}%. "
        "Úsala en demo hasta que el registro en vivo la confirme.",
    ]


def senales(m1: pd.DataFrame, ahora: pd.Timestamp) -> pd.DataFrame:
    """Señales con su resultado a partir de velas de 1 min (mismas columnas que historial.senales). Empate = pérdida."""
    if m1 is None or m1.empty:
        return pd.DataFrame()
    m1 = m1[m1.index + pd.Timedelta(minutes=1) <= ahora]     # solo velas cerradas
    precio = m1.close.copy()
    precio.index = precio.index + pd.Timedelta(minutes=1)    # el cierre es el precio al minuto siguiente
    filas = []
    for dia in sorted(set(precio.index.tz_convert(NY).date)):
        if pd.Timestamp(dia).dayofweek >= 5:
            continue
        for r in REGLAS:
            ent = _entrada(dia, r["hora"])
            vence = ent + pd.Timedelta(minutes=r["min"])
            if ent < INICIO or ent not in precio.index:
                continue
            p0 = float(precio[ent])
            salida = float(precio[vence]) if vence in precio.index else np.nan
            gano = None if np.isnan(salida) else bool((salida - p0) * (1 if r["dir"] == "CALL" else -1) > 0)
            filas.append({"mercado": MERCADO, "vela": ent - pd.Timedelta(minutes=1), "entrada": ent, "vence": vence,
                          "patron": f"🗽 {r['hora']} Nueva York · {MERCADO} · {r['dir']} {r['min']} min", "grupo": GRUPO,
                          "dir": r["dir"], "min": r["min"], "precio_entrada": p0, "precio_salida": salida, "gano": gano})
    return pd.DataFrame(filas)
