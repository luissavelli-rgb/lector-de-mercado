"""¿Qué regla de riesgo funciona mejor con las 4 estrategias probadas? 300 días, 7 mercados.
A) máximo N operaciones por cada 30 min (se toman las primeras; si coinciden, orden ⚡ 🧲 🔄 ⏰)
B) parar el día (Bogotá) después de K pérdidas YA cerradas (el resultado se conoce al vencer)
Se mide en las 2/3 primeras (prueba) y el 1/3 final (comprobación). Pago 85%, empate = pérdida, 1 unidad por operación.

    python investigacion/reglas_riesgo.py 300
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from datos import MERCADOS, velas_5m  # noqa: E402
from historial import senales  # noqa: E402
from paper_trader import GRUPOS  # noqa: E402

BOG = "America/Bogota"
PAGO = 0.85
ORDEN = {"⚡ Vela gigante": 0, "🧲 Rebote 30m": 1, "🔄 Rebote 15m": 2, "⏰ Horarios": 3}


def aplicar(s, max30=None, stop=None):
    tomadas, abiertas = [], []      # abiertas: (vence, gano) para saber pérdidas ya cerradas
    dia_act, perd_dia, ventana = None, 0, []
    for r in s.itertuples():
        dia = r.entrada.tz_convert(BOG).date()
        if dia != dia_act:
            dia_act, perd_dia, abiertas, ventana = dia, 0, [], []
        # cerrar las que ya vencieron antes de esta entrada
        quedan = []
        for v, g in abiertas:
            if v <= r.entrada:
                perd_dia += (not g)
            else:
                quedan.append((v, g))
        abiertas = quedan
        if stop is not None and perd_dia >= stop:
            continue
        ventana = [t for t in ventana if t > r.entrada - pd.Timedelta(minutes=30)]
        if max30 is not None and len(ventana) >= max30:
            continue
        ventana.append(r.entrada)
        abiertas.append((r.vence, r.gano))
        tomadas.append(r.Index)
    return s.loc[tomadas]


def medir(d):
    g = d["gano"].to_numpy(bool)
    if not len(g):
        return dict(n=0)
    pnl = np.where(g, PAGO, -1.0)
    eq = np.cumsum(pnl)
    dd = float(np.max(np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]))
    m = cur = 0
    for x in g:
        cur = 0 if x else cur + 1
        m = max(m, cur)
    dias = d.assign(p=pnl).groupby(d.entrada.dt.tz_convert(BOG).dt.date).p.sum()
    return dict(n=len(g), pct=100 * g.mean(), ganancia=eq[-1], por100=100 * eq[-1] / len(g), racha=m, caida=dd,
                peor_dia=dias.min(), dias_neg=100 * (dias < 0).mean())


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    todas = []
    for m, inst in MERCADOS.items():
        try:
            s = senales(velas_5m(inst, dias), m)
            if len(s):
                todas.append(s)
        except Exception as e:
            print(m, e)
    s = pd.concat(todas)
    s = s[s.grupo.isin(GRUPOS) & s.gano.notna()].copy()
    s["gano"] = s["gano"].astype(bool)
    s["o"] = s.grupo.map(ORDEN)
    s = s.sort_values(["entrada", "o", "mercado"]).reset_index(drop=True)
    corte = s.entrada.min() + (s.entrada.max() - s.entrada.min()) * 2 / 3
    reglas = [("Sin regla (todas)", {}),
              ("A: máx 1 cada 30 min", dict(max30=1)), ("A: máx 2 cada 30 min", dict(max30=2)), ("A: máx 3 cada 30 min", dict(max30=3)),
              ("B: parar tras 3 pérdidas/día", dict(stop=3)), ("B: parar tras 4 pérdidas/día", dict(stop=4)), ("B: parar tras 6 pérdidas/día", dict(stop=6)),
              ("A+B: máx 2/30 min y parar tras 4", dict(max30=2, stop=4))]
    out = ["# Reglas de riesgo · 4 estrategias probadas", "",
           f"{dias} días, 7 mercados. 1 unidad por operación, pago 85% (equilibrio 54.1%), empate = pérdida.",
           "Ganancia = unidades ganadas (1 unidad = el monto de una operación). Caída = la peor bajada desde un máximo. "
           "Prueba = primeros 2/3 del periodo; comprobación = último 1/3 (no se usó para nada).", ""]
    for nombre, d in [("Prueba (2/3)", s[s.entrada < corte]), ("Comprobación (1/3)", s[s.entrada >= corte])]:
        out += [f"## {nombre}", "", "| Regla | Ops | Acierto | Ganancia | Por cada 100 ops | Peor racha | Peor caída | Peor día | Días en rojo |",
                "|---|---|---|---|---|---|---|---|---|"]
        for nom, kw in reglas:
            r = medir(aplicar(d, **kw))
            out.append(f"| {nom} | {r['n']} | {r['pct']:.1f}% | {r['ganancia']:+.0f} | {r['por100']:+.1f} | {r['racha']} | {r['caida']:.0f} | {r['peor_dia']:+.1f} | {r['dias_neg']:.0f}% |")
        out.append("")
    Path("investigacion/reglas_riesgo_resultados.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
