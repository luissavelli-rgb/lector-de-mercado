"""Informe diario: cómo va cada señal en vivo, qué patrones nuevos se están vigilando y qué noticias vienen hoy.

    python informe/informe_diario.py [--buscar]

Recalcula las mismas señales que el registro en papel (historial.senales) con precios públicos de Dukascopy; no lee
el registro cifrado. Imprime el informe en JSON en el log de GitHub Actions. Empate = pérdida.

Patrones nuevos (--buscar, una vez por semana): se anotan en informe/candidatos.json con la fecha en que se
encontraron y desde ahí solo cuentan los casos POSTERIORES. Así un patrón que salió alto por suerte se nota.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import horarios  # noqa: E402
from datos import MERCADOS, MONEDAS, velas_5m  # noqa: E402
from descubrimientos import _bog, buscar  # noqa: E402
from historial import senales  # noqa: E402
from horarios import HORARIOS, INICIO_VIVO, LONDRES  # noqa: E402
from paper_trader import GRUPOS, INICIO_REGISTRO  # noqa: E402

BOG = "America/Bogota"
EQUILIBRIO = 54.1      # % mínimo para no perder con pago de 85%
MIN_CASOS = 20         # antes de esto no se juzga ninguna señal
# Señales quitadas de la app: lo que ganaron o perdieron mientras se avisaban sigue contando en el total (si no, el %
# subiría solo por borrar las malas). Después de esta hora se miden aparte.
QUITADAS = getattr(horarios, "DESCARTADOS", [])
FIN_QUITADAS = pd.Timestamp("2026-12-24 05:00", tz="UTC")
Z = 1.645              # intervalo de Wilson del 90%
CANDIDATOS = RAIZ / "informe" / "candidatos.json"


def resumen(gano) -> dict:
    """Ganadas, casos, %, rango probable (90%) y veredicto. Solo es 'muy mala' si hasta el mejor caso probable pierde."""
    g = np.asarray(list(gano), dtype=bool)
    n, k = len(g), int(g.sum())
    if not n:
        return {"n": 0, "ganadas": 0, "pct": None, "rango": None, "veredicto": "sin casos"}
    p = k / n
    centro = (p + Z**2 / (2 * n)) / (1 + Z**2 / n)
    ancho = Z * np.sqrt(p * (1 - p) / n + Z**2 / (4 * n**2)) / (1 + Z**2 / n)
    lo, hi = 100 * (centro - ancho), 100 * (centro + ancho)
    if n < MIN_CASOS:
        v = "muy pronto"
    elif hi < EQUILIBRIO:
        v = "muy mala"
    elif lo > EQUILIBRIO:
        v = "confirmada"
    else:
        v = "por encima" if 100 * p > EQUILIBRIO else "por debajo"
    return {"n": n, "ganadas": k, "pct": round(100 * p, 1), "rango": [round(lo), round(hi)], "veredicto": v}


def resultados_slot(df, slot, mins, dirc, desde):
    """[(hora de entrada, ganó)] de una hora fija de Londres, con entradas desde 'desde'."""
    c = df.close
    out = []
    for t in df.index[df.index.tz_convert(LONDRES).strftime("%H:%M") == slot]:
        entrada, fin = t + pd.Timedelta(minutes=5), t + pd.Timedelta(minutes=mins)
        if entrada < desde or fin not in c.index:
            continue
        mov = c[fin] - c[t]
        out.append((entrada, bool(mov > 0 if dirc == "CALL" else mov < 0)))
    return out


def movimiento(df, dia):
    """Cambio del día (Bogotá) y su rango comparado con la mediana de los días hábiles anteriores."""
    x = df.set_index(df.index.tz_convert(BOG))
    d = x.resample("1D").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    d = d[d.index.dayofweek < 5]
    if dia not in d.index:
        return None
    r, antes = d.loc[dia], d[d.index < dia]
    rango = (antes.high - antes.low).tail(20).median()
    return {"abre": round(r.open, 5), "cierra": round(r.close, 5), "max": round(r.high, 5), "min": round(r.low, 5),
            "cambio_pct": round(100 * (r.close / r.open - 1), 2),
            "rango_vs_normal": round((r.high - r.low) / rango, 2) if rango else None}


def calendario(ahora):
    """Noticias de impacto medio y alto de hoy y mañana (Bogotá) para las monedas de la app."""
    monedas = {m for v in MONEDAS.values() for m in v}
    r = requests.get("https://nfs.faireconomy.media/ff_calendar_thisweek.json", timeout=20,
                     headers={"User-Agent": "lector-mercado/1.0"})
    r.raise_for_status()
    hoy = ahora.tz_convert(BOG).normalize()
    out = []
    for e in r.json():
        t = pd.Timestamp(e["date"]).tz_convert(BOG)
        if e["country"] in monedas and e["impact"] in ("High", "Medium", "Holiday") \
                and hoy - pd.Timedelta(days=1) <= t < hoy + pd.Timedelta(days=2):
            out.append({"hora_bogota": f"{t:%Y-%m-%d %H:%M}", "moneda": e["country"], "impacto": e["impact"],
                        "titulo": e["title"], "esperado": e.get("forecast"), "anterior": e.get("previous")})
    return out


def main():
    ahora = pd.Timestamp.now(tz="UTC")
    hoy = ahora.tz_convert(BOG).normalize()
    ayer = hoy - pd.Timedelta(days=1)
    cand = json.loads(CANDIDATOS.read_text(encoding="utf-8")) if CANDIDATOS.exists() else []
    inicio = min([INICIO_VIVO] + [pd.Timestamp(c["visto"]) for c in cand])
    dias = max(35, (ahora - inicio).days + 8)
    velas, fallas = {}, []
    for m, inst in MERCADOS.items():
        for intento in range(3):
            try:
                df = velas_5m(inst, dias)
                if len(df):
                    velas[m] = df[df.index + pd.Timedelta(minutes=5) <= ahora]
                    break
            except Exception as ex:
                print(m, "error", repr(ex))
        if m not in velas:
            fallas.append(m)
    if not velas:
        sys.exit("Sin precios de ningún mercado")

    s = pd.concat([senales(df, m) for m, df in velas.items()])
    viejas = [{"grupo": "⏰ Horarios", "mercado": m, "entrada": e, "gano": g} for m, slot, mins, dirc, *_ in QUITADAS if m in velas
              for e, g in resultados_slot(velas[m], slot, mins, dirc, INICIO_REGISTRO) if e < FIN_QUITADAS]
    if viejas:
        s = pd.concat([s, pd.DataFrame(viejas)], ignore_index=True)
    s = s[s.grupo.isin(GRUPOS) & s.gano.notna() & (s.entrada >= INICIO_REGISTRO)].copy()
    s["dia"] = s.entrada.dt.tz_convert(BOG).dt.normalize()
    grupos = {}
    for g in GRUPOS + ["TODAS"]:
        x = s if g == "TODAS" else s[s.grupo == g]
        grupos[g] = {"hoy": resumen(x[x.dia == hoy].gano), "ayer": resumen(x[x.dia == ayer].gano),
                     "por_dia": {f"{d:%d %b}": f"{int(y.gano.sum())}/{len(y)}" for d, y in x.groupby("dia")},
                     "ultimos_7_dias": resumen(x[x.dia >= hoy - pd.Timedelta(days=7)].gano),
                     "desde_el_inicio": resumen(x.gano),
                     "por_mercado": {m: resumen(y.gano) for m, y in x.groupby("mercado")}}

    slots = []
    for m, slot, mins, dirc, _, pct, _ in HORARIOS:
        if m in velas:
            r = resultados_slot(velas[m], slot, mins, dirc, INICIO_VIVO)
            slots.append({"senal": f"{m} {dirc} {mins} min {_bog(slot, ahora)}", "estudio": pct,
                          "ayer": [g for t, g in r if t.tz_convert(BOG).normalize() == ayer], "vivo": resumen(g for _, g in r)})

    quitadas = [{"senal": f"{m} {dirc} {mins} min {_bog(slot, ahora)}", "vivo": resumen(
                    g for _, g in resultados_slot(velas[m], slot, mins, dirc, INICIO_VIVO))}
                for m, slot, mins, dirc, *_ in QUITADAS if m in velas]

    debiles = []
    if "--buscar" in sys.argv:
        hall, debiles = buscar({m: d[d.index >= ahora - pd.Timedelta(days=21)] for m, d in velas.items()}, ahora)
        ya = {(c["mercado"], c["slot"], c["min"], c["dir"]) for c in cand}
        for h in hall:
            if (h["mercado"], h["slot"], h["min"], h["dir"]) not in ya:
                cand.append({"mercado": h["mercado"], "slot": h["slot"], "min": h["min"], "dir": h["dir"],
                             "visto": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"), "al_verlo_n": int(h["nr"] + h["na"]),
                             "al_verlo_pct": round(float(h["pr"] * h["nr"] + h["pa"] * h["na"]) / (h["nr"] + h["na"]), 1)})
        CANDIDATOS.write_text(json.dumps(cand, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    vigilados = [{"patron": f"{c['mercado']} {c['dir']} {c['min']} min {_bog(c['slot'], ahora)}", "visto": c["visto"][:10],
                  "al_verlo": f"{c['al_verlo_pct']}% de {c['al_verlo_n']}",
                  "despues": resumen(g for _, g in resultados_slot(velas[c["mercado"]], c["slot"], c["min"], c["dir"],
                                                                  pd.Timestamp(c["visto"])))}
                 for c in cand if c["mercado"] in velas]
    try:
        cal = calendario(ahora)
    except Exception as ex:
        cal = f"no se pudo leer: {ex!r}"
    informe = {"generado": f"{ahora.tz_convert(BOG):%Y-%m-%d %H:%M} Bogotá", "ayer": f"{ayer:%Y-%m-%d}", "equilibrio": EQUILIBRIO,
               "mercados_sin_datos": fallas, "ultima_vela": {m: f"{d.index[-1].tz_convert(BOG):%Y-%m-%d %H:%M}" for m, d in velas.items()},
               "mercados_hoy": {m: movimiento(d, hoy) for m, d in velas.items()},
               "mercados_ayer": {m: movimiento(d, ayer) for m, d in velas.items()}, "senales": grupos, "horarios": slots, "quitadas": quitadas,
               "horarios_debiles_14_dias": debiles, "patrones_vigilados": vigilados, "calendario": cal}
    print("INFORME_INICIO")
    print(json.dumps(informe, ensure_ascii=False, indent=1, default=str))
    print("INFORME_FIN")


if __name__ == "__main__":
    main()
