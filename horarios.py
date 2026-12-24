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
    ("USD/JPY", "19:55", 60, "CALL", 214, 64.5, "9/11"),
]

# Limpieza del 23 dic 2026. Se revisó cada horario en 4 años que nunca se usaron para elegirlos (2023-2025, precio medio,
# investigacion/apertura_ny_medio_resultados.md en la rama de esa investigación) y en vivo desde el 12 dic
# (investigacion/vivo_resultados.md). Regla: se quita SOLO si las dos cosas salen mal: en 2023-25 queda claramente bajo el
# equilibrio (ni en el mejor caso probable, 90%, llega a 54,6%) Y en vivo también va por debajo. Si va bien en vivo, sigue en prueba.
# (mercado, vela de Londres): (% 2023-25, días 2023-25)
ANTES = {
    ("USD/JPY", "08:15"): (54.4, 814), ("Oro (XAU/USD)", "09:30"): (48.3, 809), ("USD/JPY", "09:45"): (53.3, 814),
    ("Oro (XAU/USD)", "10:15"): (57.7, 809), ("EUR/USD", "13:00"): (54.8, 814), ("EUR/JPY", "13:00"): (55.0, 814),
    ("USD/JPY", "15:05"): (55.4, 813), ("GBP/USD", "15:20"): (53.6, 813), ("USD/CAD", "16:45"): (60.0, 813),
    ("USD/JPY", "19:55"): (56.5, 814),
}
# Probados: por encima del equilibrio en los 4 años, aun en el peor caso probable. Los demás: 🧪 en prueba.
PROBADOS = {("Oro (XAU/USD)", "10:15"), ("USD/CAD", "16:45"), ("USD/JPY", "19:55")}
# Quitados el 23 dic 2026 (en 2023-25 bajo el equilibrio y en vivo 12-23 dic también)
DESCARTADOS = [
    ("Oro (XAU/USD)", "16:50", 60, "PUT", "46,5% en 2023-25 · en vivo 3 de 8"),
    ("AUD/USD", "17:25", 15, "PUT", "50,9% en 2023-25 · en vivo 0 de 8"),
    ("USD/JPY", "17:30", 60, "CALL", "51,6% en 2023-25 · en vivo 3 de 8"),
]


def proximos(ahora=None, horas=24):
    """Lista de los próximos horarios (entrada en el futuro o hace < 2 min), ordenados por hora de entrada."""
    ahora = pd.Timestamp(ahora or datetime.now(timezone.utc))
    if ahora.tzinfo is None:
        ahora = ahora.tz_localize("UTC")
    hoy_l = ahora.tz_convert(LONDRES).normalize()
    out = []
    for dia in [hoy_l + pd.Timedelta(days=j) for j in range(4)]:
        if dia.dayofweek >= 5:
            continue
        for mercado, slot, mins, dirc, n, win, meses in HORARIOS:
            hh, mm = map(int, slot.split(":"))
            vela = pd.Timestamp(year=dia.year, month=dia.month, day=dia.day, hour=hh, minute=mm, tz=LONDRES)
            entrada = vela + pd.Timedelta(minutes=5)
            falta = (entrada - ahora).total_seconds()
            if -120 <= falta <= horas * 3600:
                out.append({"mercado": mercado, "slot": slot, "min": mins, "dir": dirc, "n": n, "win": win,
                            "meses": meses, "probado": (mercado, slot) in PROBADOS, "antes": ANTES.get((mercado, slot)), "vela": vela.tz_convert("UTC"), "entrada": entrada.tz_convert("UTC"),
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


NOTAS = {
    "Oro (XAU/USD)": "El oro suele bajar en la mañana de Londres, antes del precio de referencia (LBMA) de las 10:30 de Londres. "
                     "Es un efecto que también han descrito estudios académicos, no solo nuestros datos.",
}


def del_dia(fecha_londres):
    """Los 13 horarios de un día (fecha en Londres), ordenados por hora de entrada."""
    dia = pd.Timestamp(fecha_londres)
    out = []
    for mercado, slot, mins, dirc, n, win, meses in HORARIOS:
        hh, mm = map(int, slot.split(":"))
        vela = pd.Timestamp(year=dia.year, month=dia.month, day=dia.day, hour=hh, minute=mm, tz=LONDRES)
        entrada = vela + pd.Timedelta(minutes=5)
        out.append({"mercado": mercado, "slot": slot, "min": mins, "dir": dirc, "n": n, "win": win, "meses": meses,
                    "vela": vela.tz_convert("UTC"), "entrada": entrada.tz_convert("UTC"),
                    "vence": (entrada + pd.Timedelta(minutes=mins)).tz_convert("UTC")})
    return sorted(out, key=lambda x: x["entrada"])


def dia_habil(ahora, siguiente=False):
    """Fecha de Londres de hoy (o del próximo día hábil)."""
    d = pd.Timestamp(ahora).tz_convert(LONDRES).normalize()
    if siguiente:
        d += pd.Timedelta(days=1)
    while d.dayofweek >= 5:
        d += pd.Timedelta(days=1)
    return d.date()

# Resultado por mes en los 10 meses de estudio: (ganadas, casos)
MENSUAL = {
    ('USD/JPY', '08:15'): {'2026-02': (6, 10), '2026-03': (12, 22), '2026-04': (15, 22), '2026-05': (12, 21), '2026-06': (11, 22), '2026-07': (15, 23), '2026-08': (13, 21), '2026-09': (17, 22), '2026-10': (14, 22), '2026-11': (14, 21), '2026-12': (4, 9)},
    ('USD/JPY', '09:45'): {'2026-02': (5, 10), '2026-03': (16, 22), '2026-04': (13, 22), '2026-05': (14, 21), '2026-06': (15, 22), '2026-07': (16, 23), '2026-08': (15, 21), '2026-09': (14, 22), '2026-10': (16, 22), '2026-11': (12, 21), '2026-12': (3, 9)},
    ('USD/JPY', '15:05'): {'2026-02': (5, 10), '2026-03': (16, 22), '2026-04': (13, 22), '2026-05': (9, 21), '2026-06': (17, 22), '2026-07': (14, 23), '2026-08': (15, 21), '2026-09': (17, 22), '2026-10': (16, 22), '2026-11': (12, 21), '2026-12': (6, 8)},
    ('USD/JPY', '17:30'): {'2026-02': (4, 10), '2026-03': (14, 22), '2026-04': (15, 22), '2026-05': (14, 21), '2026-06': (13, 22), '2026-07': (12, 23), '2026-08': (17, 21), '2026-09': (15, 22), '2026-10': (12, 22), '2026-11': (12, 21), '2026-12': (5, 8)},
    ('USD/JPY', '19:55'): {'2026-02': (8, 10), '2026-03': (11, 22), '2026-04': (14, 22), '2026-05': (15, 21), '2026-06': (13, 22), '2026-07': (20, 23), '2026-08': (9, 21), '2026-09': (17, 22), '2026-10': (13, 22), '2026-11': (13, 21), '2026-12': (5, 8)},
    ('Oro (XAU/USD)', '09:30'): {'2026-02': (7, 10), '2026-03': (18, 22), '2026-04': (14, 21), '2026-05': (12, 21), '2026-06': (13, 22), '2026-07': (18, 23), '2026-08': (11, 21), '2026-09': (18, 22), '2026-10': (14, 22), '2026-11': (14, 21), '2026-12': (4, 9)},
    ('Oro (XAU/USD)', '10:15'): {'2026-02': (7, 10), '2026-03': (15, 22), '2026-04': (15, 21), '2026-05': (11, 21), '2026-06': (18, 22), '2026-07': (19, 23), '2026-08': (15, 21), '2026-09': (19, 22), '2026-10': (15, 22), '2026-11': (16, 21), '2026-12': (3, 9)},
    ('Oro (XAU/USD)', '16:50'): {'2026-02': (6, 10), '2026-03': (15, 22), '2026-04': (9, 21), '2026-05': (12, 21), '2026-06': (15, 22), '2026-07': (15, 23), '2026-08': (12, 21), '2026-09': (10, 22), '2026-10': (18, 22), '2026-11': (14, 21), '2026-12': (5, 8)},
    ('EUR/USD', '13:00'): {'2026-02': (6, 10), '2026-03': (13, 22), '2026-04': (12, 22), '2026-05': (15, 21), '2026-06': (11, 22), '2026-07': (15, 23), '2026-08': (13, 21), '2026-09': (14, 22), '2026-10': (13, 22), '2026-11': (16, 21), '2026-12': (8, 9)},
    ('EUR/JPY', '13:00'): {'2026-02': (5, 10), '2026-03': (15, 22), '2026-04': (15, 22), '2026-05': (16, 21), '2026-06': (13, 22), '2026-07': (14, 23), '2026-08': (12, 21), '2026-09': (9, 22), '2026-10': (14, 22), '2026-11': (14, 21), '2026-12': (7, 9)},
    ('GBP/USD', '15:20'): {'2026-02': (6, 10), '2026-03': (18, 22), '2026-04': (14, 22), '2026-05': (12, 21), '2026-06': (9, 22), '2026-07': (16, 23), '2026-08': (16, 21), '2026-09': (11, 22), '2026-10': (14, 22), '2026-11': (15, 21), '2026-12': (5, 8)},
    ('USD/CAD', '16:45'): {'2026-02': (5, 10), '2026-03': (12, 22), '2026-04': (16, 22), '2026-05': (11, 21), '2026-06': (12, 22), '2026-07': (15, 23), '2026-08': (14, 21), '2026-09': (15, 22), '2026-10': (14, 22), '2026-11': (17, 21), '2026-12': (5, 8)},
    ('AUD/USD', '17:25'): {'2026-02': (7, 10), '2026-03': (15, 22), '2026-04': (10, 22), '2026-05': (13, 21), '2026-06': (14, 22), '2026-07': (15, 23), '2026-08': (12, 21), '2026-09': (10, 22), '2026-10': (12, 22), '2026-11': (17, 21), '2026-12': (5, 8)},
}


def por_que_horario(m, slot, mins, dirc, n, win, meses):
    """Por qué esta señal y por qué a esta hora, en palabras sencillas."""
    hh, mm = map(int, slot.split(":"))
    t = hh * 60 + mm
    va = "subió" if dirc == "CALL" else "bajó"
    txt = (f"Revisé {m} todos los días hábiles durante 10 meses (feb–dic 2026), siempre a esta misma hora. "
           f"En **{win:.0f}% de {n} días** el precio {va} en los {mins} minutos siguientes, y eso se mantuvo en {meses} meses. "
           "Con el pago normal de Exnova necesitas ~54%: por eso se marca como señal.")
    if (m, slot) in ANTES:
        pa, na = ANTES[(m, slot)]
        txt += (f" Después lo revisé en 4 años que nunca se usaron para elegirlo (2023–2025): **{pa:.1f}% de {na} días**. "
                + ("Siguió por encima del equilibrio: por eso está marcado ✅ probado." if (m, slot) in PROBADOS else
                   "Ahí quedó cerca del equilibrio: por eso está 🧪 en prueba y se sigue midiendo en vivo." if pa >= 52 else
                   "Ahí quedó por debajo del equilibrio. Sigue solo porque en vivo va bien: 🧪 en prueba, se quita si empieza a fallar."))
    if t < 9 * 60:
        ctx = ("Es la primera hora de Londres: entra el volumen europeo y se reacomodan las posiciones que quedaron de la noche "
               "asiática. Los bancos hacen sus operaciones de rutina a horas fijas, y eso deja huella.")
    elif t < 12 * 60:
        ctx = "Es la mañana de Londres, la sesión con más volumen del día; muchos fondos ejecutan órdenes grandes a estas horas."
    elif t < 14 * 60:
        ctx = "Es la previa de Nueva York: abren los bancos americanos y se acercan los datos de EE. UU. (8:30 a.m. de Nueva York)."
    elif t < 17 * 60:
        ctx = ("Es el cruce Londres–Nueva York. A las 4 p.m. de Londres se fija el precio de referencia de las divisas "
               "(WM/Reuters) y del oro de la tarde, y muchos fondos ajustan posiciones justo antes o después.")
    else:
        ctx = "Es la tarde de Nueva York, ya cerró Londres: el mercado se calma y a veces corrige parte del movimiento del día."
    nota = NOTAS.get(m, "")
    honesto = ("Ojo: esto viene de los datos, no de una regla segura. Nadie sabe con certeza por qué se repite; por eso se "
               "vigila en vivo y se quita si va mal en vivo y también en los 4 años anteriores. Evítala si hay noticia fuerte a esa hora.")
    return txt, ctx + (" " + nota if nota else ""), honesto
