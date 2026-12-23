"""Entrar EN EL MOMENTO en que el precio toca una línea, sin esperar a que cierre la vela, con varios vencimientos.

- Líneas: las 4 medias y las bandas fractales, como piso y como techo. La línea se toma como estaba al cerrar la vela
  anterior, que es lo que se sabe al tocarla; las 3 velas anteriores cerraron todas del mismo lado.
- Entrada en el primer precio que la toca y 1 segundo después. Vence a los 5, 10, 15, 30 y 60 segundos.
- Se mide si DEVUELVE. Menos de 50% = sigue de largo. Al lado, las mismas líneas corridas 1 y 2 ATR, que no significan nada.
- En OTC solo hay un precio por segundo: el toque se conoce con hasta 1 segundo de error.

Uso: python investigacion/al_tocar.py            ticks/ -> al_tocar_real.md
     python investigacion/al_tocar.py otc <dir>  velas OTC -> al_tocar_otc.md
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from amarilla_5s import BITCOIN, EMPATA, MEDIAS, PAGO, TICKS, TODO_EL_DIA, V, clave, leer_otc, precio_en, prev, velas
from linea_amarilla import MERCADOS, bandas_fractal

SALIDA = Path(__file__).resolve().parent
VENCE = (5, 10, 15, 30, 60)


def medir(merc, t, p):
    d = velas(t, p)
    v = d.index.to_numpy()
    h, l, c = (d[k].to_numpy() for k in "hlc")
    pc = prev(c)
    atr = prev(pd.Series(np.fmax(h, pc) - np.fmin(l, pc)).ewm(alpha=1 / 14, adjust=False).mean().to_numpy())
    hora = (v * V // 3600000) % 24
    seguidas = np.r_[False, np.diff(v) == 1]
    base = (pd.Series(seguidas).rolling(60).sum().to_numpy() == 60) & (((hora >= 13) & (hora < 16)) | (merc in TODO_EL_DIA)) & (atr > 0)
    techo, piso = bandas_fractal(h, l)
    lineas = {n: d.c.ewm(span=k, adjust=False).mean().to_numpy() for n, k in MEDIAS.items()}
    lineas |= {"banda verde (techo)": techo, "banda roja (piso)": piso}
    tv = np.searchsorted(v, t // V)
    vale = (tv < len(v)) & (v[np.minimum(tv, len(v) - 1)] == t // V)
    corte = v[0] + (v[-1] - v[0]) * 2 // 3
    filas = []
    for n, L0 in lineas.items():
        for k in (0, -2, -1, 1, 2):
            L = prev(L0) + k * atr
            for s in (1, -1):                                   # 1 = llega subiendo (techo); -1 = llega bajando (piso)
                if n.startswith("banda") and (s > 0) != ("techo" in n):
                    continue
                cand = base & (s * np.where(s > 0, h, l) >= s * L)
                for a in (1, 2, 3):
                    cand &= s * (prev(c, a) - L) < 0
                i = np.flatnonzero(vale)
                i = i[cand[tv[i]]]
                i = i[s * (p[i] - L[tv[i]]) >= 0]
                ev, j = np.unique(tv[i], return_index=True)
                i = i[j]
                for nom, espera in (("al tocar", 0), ("1 s después", 1000)):
                    ent = p[i] if espera == 0 else precio_en(t, p, t[i] + espera)
                    for q in VENCE:
                        z = -s * (precio_en(t, p, t[i] + espera + q * 1000) - ent)
                        for parte, w in ((0, v[ev] < corte), (1, v[ev] >= corte)):
                            filas.append((merc, n, "real" if k == 0 else "falsa", "techo" if s > 0 else "piso", nom, q, parte,
                                          int((z[w] > 0).sum()), int((z[w] < 0).sum()), int((z[w] == 0).sum())))
    print(f"  {merc} listo", flush=True)
    return pd.DataFrame(filas, columns=["mercado", "línea", "tipo", "hace de", "entrada", "vence", "parte", "g", "q", "e"])


def informe(D, titulo):
    por = lambda x, k: (lambda s: 100 * s.g / (s.g + s.q))(x.groupby(k, sort=False)[["g", "q"]].sum())
    tab = lambda x: x.reset_index().to_markdown(index=False, floatfmt=".1f")
    out = [f"# Entrar en el momento del toque\n{titulo}\n\n% de veces que el precio DEVUELVE (sin empates). Por debajo de 50% sigue de largo: ahí "
           f"convendría apostar a favor. Hace falta más de {EMPATA}% (o menos de {100 - EMPATA:.1f}% para apostar a favor)."]
    for m, X in [("Todos juntos", D), *D.groupby("mercado", sort=False)] if D.mercado.nunique() > 1 else D.groupby("mercado"):
        R = X[X.tipo == "real"]
        a = por(R, ["línea", "hace de", "entrada", "vence"]).unstack("vence")
        a.columns = [f"{q} s" for q in a]
        f = por(X[X.tipo == "falsa"], ["línea", "hace de", "entrada", "vence"]).unstack("vence")
        a["línea falsa 5 s"], a["línea falsa 30 s"] = f[5], f[30]
        w = R[R.vence == 5].groupby(["línea", "hace de", "entrada"], sort=False)[["g", "q", "e"]].sum()
        a["toques"], a["empates 5 s %"] = w.sum(axis=1), 100 * w.e / w.sum(axis=1)
        out += [f"\n## {m}\n", tab(a)]
    S = D[D.tipo == "real"].groupby(["mercado", "línea", "hace de", "entrada", "vence", "parte"], sort=False)[["g", "q"]].sum()
    P = (100 * S.g / (S.g + S.q)).unstack("parte")
    P.columns = ["devuelve % (primeros 2/3)", "devuelve % (último 1/3)"]
    P["casos"] = S.sum(axis=1).unstack("parte").sum(axis=1)
    b = P[((P.iloc[:, :2] > EMPATA).all(axis=1) | (P.iloc[:, :2] < 100 - EMPATA).all(axis=1)) & (P.casos >= 200)]
    out += [f"\n## Combinaciones que pasan en las dos partes: {len(b)} de {len(P)}\n", tab(b.head(60)) if len(b) else "Ninguna.",
            f"\nNeto por cada 100 apostados con un acierto de x%: {100 * PAGO:.0f}·x − 100·(1 − x)."]
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "otc":
        # solo el cierre de cada segundo: es el único precio cuyo momento se conoce
        datos = {m: (t[3::4], p[3::4]) for m, (t, p) in leer_otc(sys.argv[2]).items()}
        salida, titulo = "al_tocar_otc", "Velas de 1 segundo de Exnova OTC."
    else:
        datos = {}
        for m, f in [(m, f"{clave(m)}.npz") for m in MERCADOS] + [(BITCOIN, "BITCOIN.npz")]:
            if (TICKS / f).exists():
                z = np.load(TICKS / f)
                datos[m] = (z["t"], z["p"])
        salida, titulo = "al_tocar_real", "Ticks reales, 8 a 11 a. m. de Bogotá, 120 días hábiles; Bitcoin 60 días, 24 horas."
    D = pd.concat([medir(m, *x) for m, x in datos.items()])
    txt = informe(D[D.mercado != BITCOIN], titulo)
    if (D.mercado == BITCOIN).any():
        txt += "\n" + informe(D[D.mercado == BITCOIN], "Bitcoin (Binance), aparte.")
    (SALIDA / f"{salida}.md").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
