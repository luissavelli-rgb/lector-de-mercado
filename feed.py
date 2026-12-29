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

from datos import MERCADOS, velas_5m, mercado_abierto, festivo, horario_sesiones, SESIONES_POR_MERCADO
from horarios import proximos, HORARIOS, ANTES, por_que_horario, NOTAS
from lectura import zonas_entrada, radar_mercado
import rebote15
import exnova
import pronostico
import rebote30
import riesgo

USAR_REGLA_RIESGO = False

PAGO = 85
EQUILIBRIO = 100 / (1 + PAGO / 100)          # 54.05%
DIAS_HIST = 21                                # para piso/techo y sus % de 20 días
VELAS_GRAFICO = 96                            # 8 h de velas de 5 min por mercado

ESTRATEGIAS = [
    {"id": "hor", "icono": "⏰", "nombre": "Horarios con ventaja", "estado": "activa",
     "que_es": "Horas exactas del día en que un mercado fue casi siempre hacia el mismo lado. ✅ = siguió ganando en 4 años de "
               "datos que no se usaron para elegirla; 🧪 = en prueba, cerca del equilibrio.",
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
    {"id": "zon", "icono": "🎯", "nombre": "Piso y techo", "estado": "en prueba",
     "que_es": "Toques y rupturas del piso o techo de las últimas 5 horas. Solo se avisa cuando en ese mercado funcionó "
               "en los últimos 20 días con margen (peor caso probable por encima de 54%).",
     "como": "Esperas a que pase exactamente lo que dice la regla; si no pasa, no entras.",
     "estudio": {"acierto": None, "casos": None, "periodo": "se mide cada día con los últimos 20 días"}},
]
# acierto ponderado de los 13 horarios
# acierto de los 10 horarios en los 4 años que nunca se usaron para elegirlos (2023-2025)
_n = sum(n for _, n in ANTES.values())
ESTRATEGIAS[0]["estudio"] = {"acierto": round(sum(p * n for p, n in ANTES.values()) / _n, 1), "casos": _n,
                             "periodo": "2023–2025, años que no se usaron para elegirlos (3 ✅ probados, 7 🧪 en prueba)"}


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
            out.append({"id": f"gig|{m}|{_iso(t_ult)}", "estrategia": "gig", "tipo": "senal", "mercado": m, "dir": d, "min": 30, "vela": _iso(t_ult),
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
            a = {"id": f"reb|{m}|{e['tipo']}|{_iso(e['vela'])}", "estrategia": "reb", "tipo": e["tipo"], "mercado": m, "vela": _iso(e["vela"]),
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
            a = {"id": f"r30|{m}|{e['tipo']}|{_iso(e['vela'])}", "estrategia": "r30", "tipo": e["tipo"], "mercado": m, "vela": _iso(e["vela"]),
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


GRUPO_ID = {"⏰ Horarios": "hor", "⚡ Vela gigante": "gig", "🔄 Rebote 15m": "reb", "🧲 Rebote 30m": "r30"}
HORAS_TRADES = 8          # 💹 Trades: lo que entró en las últimas 8 h (en curso y terminados)


def trades(m5s: dict, ahora: pd.Timestamp, recientes: list) -> list:
    """Operaciones de las 4 estrategias que ya entraron (mismas señales y mismo id que el registro en papel)."""
    from historial import senales
    from paper_trader import _clave, CALENTAMIENTO, DIAS_DATOS
    desde = ahora - pd.Timedelta(hours=HORAS_TRADES)
    out = []
    for m, df in m5s.items():
        if df is None or len(df) < 300:
            continue
        d = df[df.index >= ahora - pd.Timedelta(days=DIAS_DATOS)]
        try:
            s = senales(d, m)
        except Exception as ex:
            print("  trades", m, repr(ex))
            continue
        if s.empty:
            continue
        s = s[s.grupo.isin(GRUPO_ID) & (s.entrada >= desde) & (s.entrada <= ahora) & (s.vela >= d.index[0] + CALENTAMIENTO)]
        for r in s.itertuples():
            if not exnova.abierto(m, r.entrada):      # a esa hora en Exnova solo había OTC: no se avisó
                continue
            listo = r.gano is not None and not (isinstance(r.gano, float) and np.isnan(r.gano))
            est = GRUPO_ID[r.grupo]
            sen = next((x["id"] for x in recientes if x.get("estrategia") == est and x.get("mercado") == m and x.get("vela")
                        and x.get("tipo", "senal") == "senal"
                        and abs((pd.Timestamp(x["vela"]) - r.vela).total_seconds()) <= 15 * 60), None)
            out.append({"id": _clave(m, r.vela, r.patron, r.dir, r.min), "estrategia": est, "grupo": r.grupo, "mercado": m,
                        "dir": r.dir, "min": int(r.min), "vela": _iso(r.vela), "entrada": _iso(r.entrada), "vence": _iso(r.vence),
                        "pe": round(float(r.precio_entrada), 6), "ps": round(float(r.precio_salida), 6) if listo else None,
                        "senal": sen})
    return sorted(out, key=lambda x: x["entrada"], reverse=True)


def recientes(previas: list, als: list, prox: list, ahora: pd.Timestamp) -> list:
    """Cada señal avisada en las últimas 8 h, con su porqué, para que tocar un aviso viejo siga abriendo la señal."""
    d = {x["id"]: x for x in previas if pd.Timestamp(x.get("visto", "2000-01-01T00:00Z")) > ahora - pd.Timedelta(hours=HORAS_TRADES)}
    nuevas = [a for a in als if a["estrategia"] in GRUPO_ID.values()]
    nuevas += [p for p in prox if pd.Timestamp(p["entrada"]) <= ahora + pd.Timedelta(minutes=70)]
    for x in nuevas:
        d[x["id"]] = {**x, "visto": d.get(x["id"], {}).get("visto", _iso(ahora))}
    return list(d.values())


SIN_PRECIO_MIN = 30   # si la última vela de un mercado tiene más de 30 min, ese mercado está quieto (festivo, cierre raro)


def sin_precio(df, ahora: pd.Timestamp) -> bool:
    return df is None or not len(df) or df.index[-1] < ahora - pd.Timedelta(minutes=SIN_PRECIO_MIN)


def estado(m5s: dict, ahora: pd.Timestamp, previas: list = ()) -> dict:
    abierto = bool(mercado_abierto(ahora))
    quietos = {m for m in MERCADOS if sin_precio(m5s.get(m), ahora)} if abierto else set()
    if quietos:
        print("  sin precio reciente:", ", ".join(sorted(quietos)))
    ses = horario_sesiones(ahora)
    abiertas = {n for n, a, c, ab in ses if ab}
    mercados = []
    for m in MERCADOS:
        df = m5s.get(m)
        fila = {"nombre": m, "dec": _dec(m), "sesiones": SESIONES_POR_MERCADO[m],
                "se_mueve": abierto and m not in quietos and bool(set(SESIONES_POR_MERCADO[m]) & abiertas),
                "sin_precio": m in quietos}
        ex = exnova.estado(m, ahora)
        fila["exnova"] = ex
        fila["operable"] = abierto and m not in quietos and ex["abierto"]          # se puede abrir en Exnova (real, no OTC)
        if df is not None and len(df) > 60:
            piso, techo = niveles(df)
            hoy = df[df.index >= ahora.normalize()]
            r6 = lambda v: round(float(v), 6)
            fila.update({"precio": r6(df.close.iloc[-1]), "ultima": _iso(df.index[-1]), "piso": r6(piso), "techo": r6(techo),
                         "atr": r6(_atr(df)), "cambio_hoy": (100 * (float(df.close.iloc[-1]) / float(hoy.open.iloc[0]) - 1)) if len(hoy) else None,
                         "velas": [[_iso(t), *(round(float(x), 6) for x in r)] for t, r in
                                   zip(df.index[-VELAS_GRAFICO:], df[["open", "high", "low", "close"]].values[-VELAS_GRAFICO:])]})
            try:                                      # 📷 Análisis en vivo: qué pasó después cuando el gráfico estaba así
                fila["pronostico"] = pronostico.ahora(df, m, EQUILIBRIO)
            except Exception as ex:
                print(f"  pronóstico {m}: {ex!r}")
        mercados.append(fila)
    prox = []
    for h in proximos(ahora, horas=36):
        t1, t2, t3 = por_que_horario(h["mercado"], h["slot"], h["min"], h["dir"], h["n"], h["win"], h["meses"])
        # festivo ese día, o el mercado lleva >30 min sin precio y la entrada es en la próxima hora: no se avisa
        cerrado_por = ("Festivo: el mercado real no opera hoy" if festivo(h["entrada"]) else
                       "El mercado lleva más de 30 min sin precio" if h["mercado"] in quietos
                       and h["entrada"] <= ahora + pd.Timedelta(minutes=60) else None)
        prox.append({"id": f"hor|{h['mercado']}|{h['slot']}|{h['entrada'].date()}", "estrategia": "hor", "mercado": h["mercado"],
                     "dir": h["dir"], "min": h["min"], "pct": h["antes"][0] if h["antes"] else h["win"],
                     "n": h["antes"][1] if h["antes"] else h["n"], "pct_estudio": h["win"], "meses": h["meses"], "slot": h["slot"],
                     "probado": h["probado"],
                     "vela": _iso(h["vela"]), "entrada": _iso(h["entrada"]), "vence": _iso(h["vence"]),
                     "exnova_cerrado": bool(cerrado_por) or not exnova.abierto(h["mercado"], h["entrada"]),
                     "cerrado_por": cerrado_por,
                     "por_que": [t1, t2, t3], "nota": NOTAS.get(h["mercado"], "")})
    als = [a for a in alertas(m5s, ahora) if exnova.abierto(a["mercado"], ahora) and a["mercado"] not in quietos] if abierto else []
    # Regla de riesgo (riesgo.py) apagada el 18 dic 2026 a pedido de la usuaria: se avisan todas las señales
    # de las 4 estrategias probadas. Para volver a encenderla: USAR_REGLA_RIESGO = True.
    reg = None
    if USAR_REGLA_RIESGO:
        try:
            reg = riesgo.aplicar(m5s, ahora, als, prox)
        except Exception as ex:   # si falla, se avisa todo como antes
            print("  riesgo:", repr(ex))
    rec = recientes(list(previas), als, prox, ahora)
    try:
        trs = trades(m5s, ahora, rec)
    except Exception as ex:
        print("  trades:", repr(ex))
        trs = []
    return {"generado": _iso(ahora), "mercado_abierto": abierto, "pago_supuesto": PAGO, "equilibrio": round(EQUILIBRIO, 1),
            "recientes": rec, "trades": trs,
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
    try:
        previas = json.loads(ruta.read_text(encoding="utf-8")).get("recientes", []) if ruta.exists() else []
    except ValueError:
        previas = []
    e = estado(m5s, ahora, previas)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(e, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"estado.json: {len(e['mercados'])} mercados · {len(e['proximas'])} próximas · {len(e['alertas'])} alertas · {len(e['trades'])} trades · "
          f"{ruta.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
