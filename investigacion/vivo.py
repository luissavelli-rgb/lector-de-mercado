"""Resultados EN VIVO de cada señal desde que está en la app (para decidir qué se queda, qué sigue en prueba y qué se va).
⏰ cada horario desde el 12 dic; ⚡ 🔄 🧲 por estrategia y mercado desde el 17 dic (mismas señales del registro en papel).
Empate = pérdida. Corre en GitHub Actions:  python investigacion/vivo.py
"""
import sys
from math import sqrt
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from datos import MERCADOS, velas_5m  # noqa: E402
from historial import senales  # noqa: E402
from horarios import HORARIOS, INICIO_VIVO, en_vivo  # noqa: E402
from paper_trader import GRUPOS, INICIO_REGISTRO  # noqa: E402

BOG = "America/Bogota"


def wilson(g, n, z=1.645):
    if n == 0:
        return 0, 100
    p = g / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    m = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - m), 100 * (c + m)


def main():
    dias = (pd.Timestamp.now(tz="UTC") - INICIO_VIVO).days + 3
    hor, todas = [], []
    for m, inst in MERCADOS.items():
        df = None
        for intento in range(3):
            try:
                df = velas_5m(inst, dias)
                break
            except Exception as e:
                print(m, "error", repr(e))
        if df is None or df.empty:
            continue
        print(m, len(df))
        for slot, lista in en_vivo(df, m).items():
            g = sum(x for _, x in lista)
            hor.append((m, slot, g, len(lista), " ".join("✅" if x else "❌" for _, x in lista)))
        s = senales(df, m)
        if len(s):
            todas.append(s)
    out = ["# Resultados en vivo", "", f"Calculado {pd.Timestamp.now(tz=BOG):%d %b %Y %I:%M %p} (Bogotá). Empate = pérdida.", "",
           f"## ⏰ Horarios (desde {INICIO_VIVO:%d %b})", "", "| Mercado | Vela Londres | Dir | Min | Ganadas | Ops | % | Rango 90% | Día a día |", "|---|---|---|---|---|---|---|---|---|"]
    info = {(a, b): (d, c) for a, b, c, d, *_ in HORARIOS}
    for m, slot, g, n, txt in hor:
        d, mi = info[(m, slot)]
        lo, hi = wilson(g, n)
        out.append(f"| {m} | {slot} | {d} | {mi} | {g} | {n} | {100 * g / max(n, 1):.0f}% | {lo:.0f}-{hi:.0f} | {txt} |")
    G = sum(x[2] for x in hor); N = sum(x[3] for x in hor)
    out += ["", f"⏰ juntos: {G}/{N} = {100 * G / max(N, 1):.1f}%", ""]
    s = pd.concat(todas)
    s = s[s.grupo.isin(GRUPOS) & s.gano.notna() & (s.entrada >= INICIO_REGISTRO)].copy()
    s["gano"] = s.gano.astype(bool)
    out += [f"## Estrategias (desde {INICIO_REGISTRO.tz_convert(BOG):%d %b})", "", "| Estrategia | Mercado | Ganadas | Ops | % | Rango 90% |", "|---|---|---|---|---|---|"]
    for gr in GRUPOS:
        d = s[s.grupo == gr]
        for m, dm in list(d.groupby("mercado")) + [("**Todos**", d)]:
            g, n = int(dm.gano.sum()), len(dm)
            lo, hi = wilson(g, n)
            out.append(f"| {gr} | {m} | {g} | {n} | {100 * g / max(n, 1):.0f}% | {lo:.0f}-{hi:.0f} |")
    Path("investigacion/vivo_resultados.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
