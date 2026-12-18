"""Regla de riesgo (elegida por la usuaria el 18 dic 2026, probada en investigacion/reglas_riesgo.py):
máximo 2 operaciones cada 30 min y parar el día (Bogotá) después de 4 pérdidas ya cerradas.
Se aplica a las señales de las 4 estrategias probadas, en orden de entrada (si coinciden: ⚡ 🧲 🔄 ⏰),
solo en mercados abiertos en Exnova. Las que la regla deja fuera se marcan "bloqueo" y no se avisan.
El registro en papel sigue guardando todas.
"""
import pandas as pd

import exnova
from historial import senales

MAX30, STOP = 2, 4
BOG = "America/Bogota"
GRUPO = {"hor": "⏰ Horarios", "gig": "⚡ Vela gigante", "reb": "🔄 Rebote 15m", "r30": "🧲 Rebote 30m"}
ORDEN = {"⚡ Vela gigante": 0, "🧲 Rebote 30m": 1, "🔄 Rebote 15m": 2, "⏰ Horarios": 3}
TEXTO = {"pausa": f"⏸ Pausa: ya van {STOP} pérdidas hoy. La regla dice parar hasta mañana.",
         "limite": f"⏸ Ya hay {MAX30} operaciones en esta media hora: la regla la deja pasar."}


def aplicar(m5s: dict, ahora: pd.Timestamp, alertas: list, proximas: list) -> dict:
    hoy = ahora.tz_convert(BOG).date()
    ev = []
    for m, df in m5s.items():
        if df is None or len(df) < 300:
            continue
        try:
            s = senales(df[df.index + pd.Timedelta(minutes=5) <= ahora], m)
        except Exception as e:
            print("  riesgo", m, e)
            continue
        if s.empty:
            continue
        s = s[s.grupo.isin(GRUPO.values()) & (s.entrada.dt.tz_convert(BOG).dt.date == hoy)]
        for r in s.itertuples():
            if exnova.abierto(m, r.entrada):
                g = None if r.gano is None or (isinstance(r.gano, float) and r.gano != r.gano) else bool(r.gano)
                ev.append({"m": m, "g": r.grupo, "t": r.entrada, "v": r.vence, "gano": g})
    vistos = {(e["m"], e["g"], e["t"]) for e in ev}
    for p in proximas:
        t = pd.Timestamp(p["entrada"])
        if t > ahora and t.tz_convert(BOG).date() == hoy and not p.get("exnova_cerrado") \
                and (p["mercado"], GRUPO["hor"], t) not in vistos:
            ev.append({"m": p["mercado"], "g": GRUPO["hor"], "t": t, "v": pd.Timestamp(p["vence"]), "gano": None})
    ev.sort(key=lambda e: (e["t"], ORDEN[e["g"]], e["m"]))
    bloqueo, ventana, abiertas, perd = {}, [], [], 0
    for e in ev:
        quedan = []
        for v, g in abiertas:
            if v <= e["t"] and g is not None:
                perd += (not g)
            else:
                quedan.append((v, g))
        abiertas = quedan
        k = (e["m"], e["g"], e["t"])
        if perd >= STOP:
            bloqueo[k] = "pausa"
            continue
        ventana = [t for t in ventana if t > e["t"] - pd.Timedelta(minutes=30)]
        if len(ventana) >= MAX30:
            bloqueo[k] = "limite"
            continue
        ventana.append(e["t"])
        abiertas.append((e["v"], e["gano"]))
    # pérdidas/ganadas de hoy entre las tomadas y ya cerradas a esta hora
    tomadas = [e for e in ev if (e["m"], e["g"], e["t"]) not in bloqueo and e["v"] <= ahora and e["gano"] is not None]
    perd_hoy = sum(not e["gano"] for e in tomadas)
    pausa = perd_hoy >= STOP

    def marca(o, k):
        b = "pausa" if pausa else bloqueo.get(k)
        if b:
            o["bloqueo"], o["bloqueo_txt"] = b, TEXTO[b]

    for p in proximas:
        marca(p, (p["mercado"], GRUPO["hor"], pd.Timestamp(p["entrada"])))
    for a in alertas:
        g = GRUPO.get(a.get("estrategia"))
        if not g:
            continue
        if a["tipo"] != "senal":
            if pausa:
                marca(a, None)
            continue
        # la señal activa = la fila de hoy de ese mercado y estrategia con entrada más reciente
        cand = [e for e in ev if e["m"] == a["mercado"] and e["g"] == g and ahora - pd.Timedelta(minutes=15) <= e["t"] <= ahora + pd.Timedelta(minutes=5)]
        marca(a, (cand[-1]["m"], cand[-1]["g"], cand[-1]["t"]) if cand else None)
    return {"max30": MAX30, "stop": STOP, "ganadas_hoy": sum(e["gano"] for e in tomadas), "perdidas_hoy": perd_hoy,
            "pausa": pausa, "texto": f"Máximo {MAX30} operaciones cada 30 min y parar tras {STOP} pérdidas en el día."}
