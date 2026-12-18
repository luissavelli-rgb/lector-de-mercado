"""Rachas de pérdidas de las 4 estrategias probadas (⏰ ⚡ 🔄 🧲): en vivo (desde el inicio del registro) y en datos largos.
Usa las mismas señales que el registro en papel (historial.senales). Empate = pérdida. Corre en GitHub Actions.

    python investigacion/rachas.py 300
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from datos import MERCADOS, velas_5m  # noqa: E402
from historial import senales  # noqa: E402
from paper_trader import GRUPOS, INICIO_REGISTRO  # noqa: E402

BOG = "America/Bogota"


def racha(gano: pd.Series):
    """Racha más larga de pérdidas y cuándo empezó/terminó."""
    mejor, actual, ini, rango = 0, 0, None, (None, None)
    for t, g in gano.items():
        if g:
            actual = 0
        else:
            if actual == 0:
                ini = t
            actual += 1
            if actual > mejor:
                mejor, rango = actual, (ini, t)
    return mejor, rango


def esperada(p, n, sims=4000, seed=1):
    """Racha de pérdidas más larga esperada en n operaciones con acierto p: (mediana, 1 de cada 20 veces)."""
    if n == 0:
        return 0, 0
    r = np.random.default_rng(seed).random((sims, n)) >= p
    m = np.zeros(sims, int)
    cur = np.zeros(sims, int)
    for j in range(n):
        cur = np.where(r[:, j], cur + 1, 0)
        m = np.maximum(m, cur)
    return int(np.median(m)), int(np.percentile(m, 95))


def fila(nombre, d):
    d = d.sort_values("entrada")
    g = d.set_index("entrada")["gano"].astype(bool)
    n, p = len(g), g.mean() if len(g) else 0
    r, (a, b) = racha(g)
    med, p95 = esperada(p, n)
    cuando = f"{a.tz_convert(BOG):%d %b %I:%M %p} → {b.tz_convert(BOG):%d %b %I:%M %p}" if a is not None else "—"
    return f"| {nombre} | {n} | {100 * p:.1f}% | **{r}** | {cuando} | {med} (a veces {p95}) |"


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    todas = []
    for m, inst in MERCADOS.items():
        try:
            df = velas_5m(inst, dias)
        except Exception as e:
            print(m, "error", e)
            continue
        s = senales(df, m)
        if len(s):
            todas.append(s)
        print(m, len(df), "velas", len(s), "señales")
    s = pd.concat(todas)
    s = s[s.grupo.isin(GRUPOS)]
    s = s[s.gano.notna()].copy()
    s["gano"] = s["gano"].astype(bool)
    vivo = s[s.entrada >= INICIO_REGISTRO]
    out = ["# Rachas de pérdidas · 4 estrategias probadas", "",
           f"Calculado {pd.Timestamp.now(tz=BOG):%d %b %Y %I:%M %p} (Bogotá). Mismas señales que el registro en papel; empate = pérdida.",
           "Columnas: operaciones · % acierto · racha de pérdidas más larga · cuándo · racha que se espera por pura suerte con ese % y esa cantidad (mediana; entre paréntesis lo que pasa 1 de cada 20 veces).", ""]
    for titulo, d in [(f"## En vivo (desde {INICIO_REGISTRO.tz_convert(BOG):%d %b %I:%M %p})", vivo), (f"## Datos largos ({dias} días)", s)]:
        out += [titulo, "", "| Estrategia | Ops | Acierto | Racha | Cuándo | Esperable |", "|---|---|---|---|---|---|"]
        for gr in GRUPOS:
            out.append(fila(gr, d[d.grupo == gr]))
        out.append(fila("**Las 4 juntas (en orden de entrada)**", d))
        out.append("")
    # rachas por día en datos largos: peor día
    s["dia"] = s.entrada.dt.tz_convert(BOG).dt.date
    pd_ = s.groupby("dia").gano.agg(["sum", "count"])
    pd_["perd"] = pd_["count"] - pd_["sum"]
    peor = pd_.sort_values(["perd", "count"], ascending=[False, True]).head(3)
    out += ["## Peores días (datos largos, las 4 juntas)", "", "| Día | Ganadas | Perdidas |", "|---|---|---|"]
    out += [f"| {i} | {int(r['sum'])} | {int(r['perd'])} |" for i, r in peor.iterrows()]
    Path("investigacion/rachas_resultados.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
