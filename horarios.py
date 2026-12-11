"""Horarios con ventaja: momentos del día (hora de Londres) en que un mercado se movió casi siempre hacia el mismo lado.

Encontrados en 10 meses de velas de 5 min (15 feb - 11 dic 2026, ~214 días por horario). Se buscó en ~5.400 horarios,
así que algunos pueden ser suerte: por eso sólo están los que funcionaron en los primeros 2/3 Y en el último 1/3
(que no se usó para elegirlos) y en al menos 9 de 11 meses. Siguen EN PRUEBA EN VIVO desde el 12 dic 2026.

"slot" es la hora de Londres en que ABRE la vela de 5 min. Se entra al CIERRE de esa vela (slot + 5 min)
y se vence "min" minutos después.
"""
from datetime import datetime, timedelta, timezone
import pandas as pd

INICIO_VIVO = pd.Timestamp("2026-12-12", tz="UTC")
LONDRES = "Europe/London"
BOG = "America/Bogota"

# (mercado, vela de Londres, vencimiento en min, dirección, días medidos, % ganadas, meses buenos)
HORARIOS = [
    ("USD/JPY", "08:15", 60, "CALL", 215, 61.9, "9/11"),
    ("Oro (XAU/USD)", "09:30", 60, "PUT", 214, 66.8, "9/11"),
    ("USD/JPY", "09:45", 5, "CALL", 215, 64.7, "9/11"),
    ("Oro (XAU/USD)", "10:15", 10, "PUT", 214, 71.5, "9/11"),
    ("EUR/USD", "13:00", 5, "PUT", 215, 63.3, "10/11"),
    ("EUR/JPY", "13:00", 5, "PUT", 215, 62.3, "9/11"),
    ("USD/JPY", "15:05", 60, "CALL", 214, 65.4, "9/11"),
    ("GBP/USD", "15:20", 30, "PUT", 214, 63.6, "9/11"),
    ("USD/CAD", "16:45", 10, "PUT", 214, 63.6, "9/11"),
    ("Oro (XAU/USD)", "16:50", 60, "PUT", 213, 61.5, "9/11"),
    ("AUD/USD", "17:25", 15, "PUT", 214, 60.7, "9/11"),
    ("USD/JPY", "17:30", 60, "CALL", 214, 62.1, "9/11"),
    ("USD/JPY", "19:55", 60, "CALL", 214, 64.5, "9/11"),
]


def proximos(ahora=None, horas=24):
    """Lista de los próximos horarios (entrada en el futuro o hace < 2 min), ordenados por hora de entrada."""
    ahora = pd.Timestamp(ahora or datetime.now(timezone.utc))
    if ahora.tzinfo is None:
        ahora = ahora.tz_localize("UTC")
    hoy_l = ahora.tz_convert(LONDRES).normalize()
    out = []
    for dia in (hoy_l, hoy_l + pd.Timedelta(days=1)):
        if dia.dayofweek >= 5:
            continue
        for mercado, slot, mins, dirc, n, win, meses in HORARIOS:
            hh, mm = map(int, slot.split(":"))
            vela = pd.Timestamp(year=dia.year, month=dia.month, day=dia.day, hour=hh, minute=mm, tz=LONDRES)
            entrada = vela + pd.Timedelta(minutes=5)
            falta = (entrada - ahora).total_seconds()
            if -120 <= falta <= horas * 3600:
                out.append({"mercado": mercado, "slot": slot, "min": mins, "dir": dirc, "n": n, "win": win,
                            "meses": meses, "vela": vela.tz_convert("UTC"), "entrada": entrada.tz_convert("UTC"),
                            "vence": (entrada + pd.Timedelta(minutes=mins)).tz_convert("UTC"), "falta": falta})
    return sorted(out, key=lambda x: x["entrada"])


def en_vivo(m5, mercado):
    """Resultado de cada horario de este mercado desde INICIO_VIVO con las velas de 5 min dadas: lista de (fecha, ganó)."""
    res = {}
    if m5 is None or len(m5) == 0:
        return res
    c = m5.close
    loc = m5.index.tz_convert(LONDRES)
    hhmm = loc.strftime("%H:%M")
    for merc, slot, mins, dirc, *_ in HORARIOS:
        if merc != mercado:
            continue
        lista = []
        for t in m5.index[(hhmm == slot) & (m5.index >= INICIO_VIVO)]:
            fin = t + pd.Timedelta(minutes=mins)
            if fin not in c.index:
                continue
            mov = c[fin] - c[t]
            lista.append((t, bool(mov > 0 if dirc == "CALL" else mov < 0)))
        res[slot] = lista
    return res
