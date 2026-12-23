"""Estado del mercado para la app (estado.json), cada 5 min desde el bucle de GitHub Actions.

    python feed.py reg/estado.json [carpeta_cache]

Escribe: mercados abiertos, sesiones, estrategias con su % del estudio, próximas señales por horario
(con el porqué), alertas del momento (señales y "se acerca a piso/techo") y las últimas velas de 5 min
de cada mercado para el gráfico de la app. Solo análisis: no opera en ningún broker.
Las reglas en vivo NO cambian solas; lo que se descubra nuevo se muestra aparte como "en prueba".
"""
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from datos import MERCADOS, velas_5m, mercado_abierto, horario_sesiones, SESIONES_POR_MERCADO
from horarios import proximos, HORARIOS, por_que_horario, NOTAS
from lectura import zonas_entrada, radar_mercado
import apertura
import rebote15
import exnova
import rebote30
import riesgo

USAR_REGLA_RIESGO = False

PAGO = 85
EQUILIBRIO = 100 / (1 + PAGO / 100)          # 54.05%
DIAS_HIST = 21                                # para piso/techo y sus % de 20 días
VELAS_GRAFICO = 96                            # 8 h de velas de 5 min por mercado

ESTRATEGIAS = [
    {"id": "hor", "icono": "⏰", "nombre": "Horarios con ventaja", "estado": "activa",
     "que_es": "Horas exactas del día en que un mercado fue casi siempre hacia el mismo lado.",
     "como": "Entras justo al cierre de la vela de 5 min, en la dirección y el vencimiento indicados.",
     "estudio": {"acierto": 64.4, "casos": 2784, "periodo": "10 meses (feb–dic 2026)"}},
    {"id": "gig", "icono": "⚡", "nombre": "Vela gigante", "estado": "activa",
     "que_es": "Cuando una vela de 5 min se mueve más de 2,5 veces lo normal (sin noticia), el precio suele devolver parte.",
     "como": "Entras en contra de la vela gigante, vencimiento 30 min, antes de que cierre la siguiente vela de 5 min.",
     "estudio": {"acierto": 56.6, "casos": 1263, "periodo": "10 meses, 7 mercados"}},
    {"id": "reb", "icono": "🔄", "nombre": "Rebote 15 min", "estado": "en prueba",
     "que_es": "De 7 a 11 a.m. (Bogotá), después de un salto de más de 2 veces lo normal en 15 min, el precio suele regresar un poco.",
     "como": "Entras en contra del salto, vencimiento 15 min. Ventaja muy pequeña: solo si Exnova paga 87% o más.",
     "estudio": {"acierto": rebote15.PRUEBA["prueba"], "casos": rebote15.PRUEBA["n_prueba"], "periodo": "10 meses, 7 mercados"}},
    {"id": "r30", "icono": "🧲", "nombre": "Rebote 30 min", "estado": "en prueba",
     "que_es": "De 7 a 11 a.m. (Bogotá), cuando una vela de 15 min se mueve más de 1,5 veces lo normal, el precio suele regresar.",
     "como": "Entras en contra de la vela al cerrar (a las :00, :15, :30 o :45), vencimiento 30 min. Nueva: en prueba en vivo.",
     "estudio": {"acierto": rebote30.PRUEBA["prueba"], "casos": rebote30.PRUEBA["n_prueba"], "periodo": "9 meses, 7 mercados (comprobación)"}},
    {"id": "any", "icono": "🗽", "nombre": "Apertura NY", "estado": "en prueba",
     "que_es": "EUR/USD suele subir entre las 8:00 y las 8:05 de Nueva York, y bajar entre las 8:08 y las 8:10.",
     "como": "Entras justo a la hora: CALL 5 min a las 8:00 y PUT 2 min a las 8:08 (hora de Nueva York). Nueva: en prueba en vivo.",
     "estudio": {"acierto": apertura.PRUEBA["acierto"], "casos": apertura.PRUEBA["n"], "periodo": "4 años (2023–2026)"}},
    {"id": "zon", "icono": "🎯", "nombre": "Piso y techo", "estado": "en prueba",
     "que_es": "Toques y rupturas del piso o techo de las últimas 5 horas. Solo se avisa cuando en ese mercado funcionó "
               "en los últimos 20 días con margen (peor caso probable por encima de 54%).",
     "como": "Esperas a que pase exactamente lo que dice la regla; si no pasa, no entras.",
     "estudio": {"acierto": None, "casos": None, "periodo": "se mide cada día con los últimos 20 días"}},
]
# acierto ponderado de los 13 horarios
_n = sum(h[4] for h in HORARIOS)
ESTRATEGIAS[0]["estudio"] = {"acierto": round(sum(h[4] * h[5] for h in HORARIOS) / _n, 1), "casos": _n,
                             "periodo": "10 meses (feb–dic 2026)"}


def _iso(t):
    return None if t is None else pd.Timestamp(t).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def _dec(mercado):
    return 2 if "XAU" in mercado else 3 if "JPY" in mercado else 5


def _bajar(inst, dias, intentos=3):
    for k in range(intentos):
        try:
            return velas_5m(inst, dias)
        except Exception as e:
            print(f"  {inst}: error {e!r}, reintento {k + 1}")
            time.sleep(4 * (k + 1))
    return None


def cargar_velas(cache: Path, ahora: pd.Timestamp) -> dict:
    """21 días de velas de 5 min por mercado: la primera vez se bajan completas; después solo el último día."""
    cache.mkdir(parents=True, exist_ok=True)
    out = {}
    for mercado, inst in MERCADOS.items():
        f = cache / f"{inst.replace('/', '_')}.pkl"
        viejo = pd.read_pickle(f) if f.exists() else None
        nuevo = _bajar(inst, 1 if viejo is not None and len(viejo) else DIAS_HIST)
        if viejo is None and nuevo is None:
            continue
        df = pd.concat([x for x in (viejo, nuevo) if x is not None])
        df = df[~df.index.duplicated(keep="last")].sort_index()
        df = df[df.index >= ahora - pd.Timedelta(days=DIAS_HIST)]
        df.to_pickle(f)
        out[mercado] = df[df.index + pd.Timedelta(minutes=5) <= ahora]   # solo velas cerradas
    return out


def _atr(df, n=14):
    h, l, c = df.high.values, df.low.values, df.close.values
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    return float(tr[-n - 1:-1].mean())


def alertas(m5s: dict, ahora: pd.Timestamp) -> list:
    out = []
    prox5 = ahora.ceil("5min") if ahora != ahora.floor("5min") else ahora + pd.Timedelta(minutes=5)
    for m, df in m5s.items():
        if len(df) < 300:
            continue
        precio = float(df.close.iloc[-1])
        t_ult = df.index[-1]
        fresca = (ahora - (t_ult + pd.Timedelta(minutes=5))).total_seconds() < 5 * 60
        atr = _atr(df)
        # ⚡ vela gigante
        cuerpo = float(df.close.iloc[-1] - df.open.iloc[-1])
        t_ny = t_ult.tz_convert("America/New_York")
        noticia = (t_ny.hour * 100 + t_ny.minute) in (830, 1000, 1400)
        if fresca and 6 <= t_ult.hour < 20 and abs(cuerpo) > 2.5 * atr and not noticia:
            d = "PUT" if cuerpo > 0 else "CALL"
            out.append({"id": f"gig|{m}|{_iso(t_ult)}", "estrategia": "gig", "tipo": "senal", "mercado": m, "dir": d, "min": 30,
                        "pct": 56.6, "n": 1263, "precio": precio, "hasta": _iso(t_ult + pd.Timedelta(minutes=10)),
                        "texto": f"La vela de 5 min {'subió' if cuerpo > 0 else 'bajó'} {abs(cuerpo) / atr:.1f} veces lo normal.",
                        "por_que": "Después de velas así, sin noticia, el precio devolvió parte del salto en el 57% de 1.263 casos."})
        # 🔄 rebote 15 min
        try:
            e = rebote15.estado(df, ahora)
        except Exception:
            e = None
        if e and e["tipo"] in ("senal", "cerca") and (e["tipo"] == "senal" or abs(e["mov"]) >= 1.7):
            subio = e["mov"] > 0
            a = {"id": f"reb|{m}|{e['tipo']}|{_iso(e['vela'])}", "estrategia": "reb", "tipo": e["tipo"], "mercado": m,
                 "dir": e["dir"], "min": 15, "pct": rebote15.PRUEBA["prueba"], "n": rebote15.PRUEBA["n_prueba"], "precio": precio,
                 "hasta": _iso(prox5 if e["tipo"] == "cerca" else e["vela"] + pd.Timedelta(minutes=10)),
                 "texto": f"En 15 min {'subió' if subio else 'bajó'} {abs(e['mov']):.1f} veces lo normal.",
                 "por_que": f"Entre 7 y 11 a.m., después de saltos así el precio suele {'bajar' if subio else 'subir'} un poco."}
            if e["tipo"] == "cerca":
                a["nivel"] = float(e["disparo"])
                a["regla"] = f"la vela de 5 min cierre {'por encima' if subio else 'por debajo'} de {e['disparo']:.{_dec(m)}f}"
                a["dist_atr"] = abs(float(e["disparo"]) - precio) / atr if atr else None
            out.append(a)
        # 🧲 rebote 30 min
        try:
            e = rebote30.estado(df, ahora)
        except Exception:
            e = None
        if e and e["tipo"] in ("senal", "cerca") and fresca:
            subio = e["mov"] > 0
            a = {"id": f"r30|{m}|{e['tipo']}|{_iso(e['vela'])}", "estrategia": "r30", "tipo": e["tipo"], "mercado": m,
                 "dir": e["dir"], "min": 30, "pct": rebote30.PRUEBA["prueba"], "n": rebote30.PRUEBA["n_prueba"], "precio": precio,
                 "hasta": _iso(prox5 if e["tipo"] == "cerca" else e["vela"] + pd.Timedelta(minutes=10)),
                 "texto": f"La vela de 15 min {'subió' if subio else 'bajó'} {abs(e['mov']):.1f} veces lo normal.",
                 "por_que": f"Entre 7 y 11 a.m., después de velas de 15 min así el precio {'bajó' if subio else 'subió'} "
                            f"a los 30 min en el 58% de 405 casos de comprobación. En prueba en vivo."}
            if e["tipo"] == "cerca":
                a["nivel"] = float(e["disparo"])
                a["regla"] = (f"la vela de 15 min que cierra a las {e['cierra'].tz_convert('America/Bogota'):%I:%M %p} "
                              f"termine {'por encima' if subio else 'por debajo'} de {e['disparo']:.{_dec(m)}f}")
                a["dist_atr"] = abs(float(e["disparo"]) - precio) / atr if atr else None
            out.append(a)
        # 🎯 piso y techo (solo si funcionó en los últimos 20 días en ese mercado)
        try:
            zs = zonas_entrada(df, EQUILIBRIO)
            for r in radar_mercado(df, zs, precio):
                mj = r.get("mejor")
                if not mj or not mj["ventaja"]:
                    continue
                a = {"id": f"zon|{m}|{r['clave']}|{r['tipo']}|{_iso(r['vela'])}", "estrategia": "zon",
                     "tipo": "senal" if r["tipo"] == "senal" else "cerca", "mercado": m, "dir": r["dir"], "min": mj["min"],
                     "pct": round(mj["acierto"], 1), "n": mj["n"], "precio": precio, "regla": r["regla"],
                     "hasta": _iso(prox5 if r["tipo"] != "senal" else r["vela"] + pd.Timedelta(minutes=10)),
                     "texto": r["titulo"],
                     "por_que": f"En los últimos 20 días, en {m}, esta entrada acertó {mj['acierto']:.0f}% en {mj['n']} casos "
                                f"a {mj['min']} min (y aun el peor caso probable supera 54%)."}
                if r["tipo"] != "senal":
                    a["nivel"] = float(r["nivel"])
                    a["dist_atr"] = float(r["dist"])
                out.append(a)
        except Exception as ex:
            print(f"  zonas {m}: {ex!r}")
    orden = {"senal": 0, "cerca": 1}
    return sorted(out, key=lambda a: (orden[a["tipo"]], a["estrategia"] != "gig"))


def niveles(df):
    """Piso y techo de las últimas 5 h (60 velas) para dibujar en la app."""
    u = df.iloc[-60:]
    return float(u.low.min()), float(u.high.max())


def estado(m5s: dict, ahora: pd.Timestamp) -> dict:
    abierto = bool(mercado_abierto(ahora))
    ses = horario_sesiones(ahora)
    abiertas = {n for n, a, c, ab in ses if ab}
    mercados = []
    for m in MERCADOS:
        df = m5s.get(m)
        fila = {"nombre": m, "dec": _dec(m), "sesiones": SESIONES_POR_MERCADO[m],
                "se_mueve": abierto and bool(set(SESIONES_POR_MERCADO[m]) & abiertas)}
        ex = exnova.estado(m, ahora)
        fila["exnova"] = ex
        fila["operable"] = abierto and ex["abierto"]          # se puede abrir en Exnova (real, no OTC)
        if df is not None and len(df) > 60:
            piso, techo = niveles(df)
            hoy = df[df.index >= ahora.normalize()]
            r6 = lambda v: round(float(v), 6)
            fila.update({"precio": r6(df.close.iloc[-1]), "ultima": _iso(df.index[-1]), "piso": r6(piso), "techo": r6(techo),
                         "atr": r6(_atr(df)), "cambio_hoy": (100 * (float(df.close.iloc[-1]) / float(hoy.open.iloc[0]) - 1)) if len(hoy) else None,
                         "velas": [[_iso(t), *(round(float(x), 6) for x in r)] for t, r in
                                   zip(df.index[-VELAS_GRAFICO:], df[["open", "high", "low", "close"]].values[-VELAS_GRAFICO:])]})
        mercados.append(fila)
    prox = []
    for h in proximos(ahora, horas=36):
        t1, t2, t3 = por_que_horario(h["mercado"], h["slot"], h["min"], h["dir"], h["n"], h["win"], h["meses"])
        prox.append({"id": f"hor|{h['mercado']}|{h['slot']}|{h['entrada'].date()}", "estrategia": "hor", "mercado": h["mercado"],
                     "dir": h["dir"], "min": h["min"], "pct": h["win"], "n": h["n"], "meses": h["meses"], "slot": h["slot"],
                     "vela": _iso(h["vela"]), "entrada": _iso(h["entrada"]), "vence": _iso(h["vence"]),
                     "exnova_cerrado": not exnova.abierto(h["mercado"], h["entrada"]),
                     "por_que": [t1, t2, t3], "nota": NOTAS.get(h["mercado"], "")})
    for r in apertura.proximos(ahora, horas=36):
        prox.append({"id": f"any|{r['mercado']}|{r['hora']}|{r['entrada'].date()}", "estrategia": "any", "mercado": r["mercado"],
                     "dir": r["dir"], "min": r["min"], "pct": r["pct"], "n": r["n"], "tarde": r["tarde"],
                     "entrada": _iso(r["entrada"]), "vence": _iso(r["vence"]),
                     "exnova_cerrado": not exnova.abierto(r["mercado"], r["entrada"]),
                     "por_que": apertura.por_que(r), "nota": ""})
    prox.sort(key=lambda p: p["entrada"])
    als = [a for a in alertas(m5s, ahora) if exnova.abierto(a["mercado"], ahora)] if abierto else []
    # Regla de riesgo (riesgo.py) apagada el 18 dic 2026 a pedido de la usuaria: se avisan todas las señales
    # de las 4 estrategias probadas. Para volver a encenderla: USAR_REGLA_RIESGO = True.
    reg = None
    if USAR_REGLA_RIESGO:
        try:
            reg = riesgo.aplicar(m5s, ahora, als, [p for p in prox if p["estrategia"] == "hor"])
        except Exception as ex:   # si falla, se avisa todo como antes
            print("  riesgo:", repr(ex))
    return {"generado": _iso(ahora), "mercado_abierto": abierto, "pago_supuesto": PAGO, "equilibrio": round(EQUILIBRIO, 1),
            "riesgo": reg,
            "sesiones": [{"nombre": n, "abre": _iso(a), "cierra": _iso(c), "abierta": bool(ab)} for n, a, c, ab in ses],
            "mercados": mercados, "estrategias": ESTRATEGIAS, "proximas": prox,
            "alertas": als,
            "exnova_nota": "Horario de Exnova armado a mano (Exnova no lo publica). Si un mercado no aparece, usa 🚫 en la app."}


def main():
    ruta = Path(sys.argv[1] if len(sys.argv) > 1 else "estado.json")
    cache = Path(sys.argv[2] if len(sys.argv) > 2 else "/tmp/lector_cache")
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    m5s = cargar_velas(cache, ahora)
    e = estado(m5s, ahora)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(e, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"estado.json: {len(e['mercados'])} mercados · {len(e['proximas'])} próximas · {len(e['alertas'])} alertas · "
          f"{ruta.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
