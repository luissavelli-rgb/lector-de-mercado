"""¿Cuál es la mejor estrategia posible a 5 segundos? Búsqueda amplia, juzgada solo con datos que no se usaron para elegir.

- Decide al CERRAR una vela de 5 s y apuesta a la siguiente (5 s). También con 1 segundo de retraso.
- Reglas simples: cada medida (rachas, tamaño de la vela, mechas, distancia a las 4 medias, pisos y techos, RSI, segundo del
  minuto...) partida en tramos, sola y en parejas, a favor y en contra.
- Un modelo que aprende de todas las medidas a la vez y opera solo cuando está más seguro.
- El ritmo: cómo se movió el precio en los últimos 2 o 3 minutos, y si ese ritmo sigue en la vela siguiente.
- La segunda apuesta: cuando la primera pierde, cuántas veces gana la segunda, y qué deja apostar fijo o doblar una vez.
- Se busca en los primeros 2/3 del tiempo y se comprueba en el último 1/3. Pago 82%: hace falta más de 54.9%.
- La misma búsqueda sobre los mismos precios con el color de la vela siguiente barajado dice cuánto se gana por pura suerte.

Uso: python investigacion/mejor_5s.py            ticks/ -> mejor_5s_real.md
     python investigacion/mejor_5s.py otc <dir>  velas OTC -> mejor_5s_otc.md
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from amarilla_5s import BITCOIN, EMPATA, MEDIAS, PAGO, TICKS, TODO_EL_DIA, V, clave, leer_otc, precio_en, prev, racha, velas
from linea_amarilla import MERCADOS, bandas_fractal, psar

SALIDA = Path(__file__).resolve().parent


def medidas(merc, t, p):
    """Una fila por vela con lo que se sabe al cerrarla, y el resultado de la siguiente."""
    d = velas(t, p)
    v = d.index.to_numpy()
    o, h, l, c = (d[k].to_numpy() for k in "ohlc")
    atr = pd.Series(np.fmax(h, prev(c)) - np.fmin(l, prev(c))).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
    with np.errstate(all="ignore"):
        x = {"racha": racha(c, o), "cuerpo": (c - o) / atr, "mecha de arriba": (h - np.fmax(o, c)) / atr,
             "mecha de abajo": (np.fmin(o, c) - l) / atr}
        for k in (3, 6, 12, 60):
            x[f"movimiento {k * 5} s"] = (c - prev(c, k)) / atr
        for n, k in MEDIAS.items():
            x[f"distancia a la {n}"] = (c - d.c.ewm(span=k, adjust=False).mean().to_numpy()) / atr
        for k in (12, 60):
            alto, bajo = d.h.rolling(k).max().to_numpy(), d.l.rolling(k).min().to_numpy()
            x[f"lugar entre piso y techo de {k * 5} s"] = (c - bajo) / (alto - bajo)
        dif = d.c.diff()
        sube, baja = (q.ewm(alpha=1 / 14, adjust=False).mean() for q in (dif.clip(lower=0), -dif.clip(upper=0)))
        x["RSI"] = (100 * sube / (sube + baja)).to_numpy()
        x["volatilidad"] = atr / pd.Series(atr).rolling(360).mean().to_numpy()
    techo, piso = bandas_fractal(h, l)
    lado = psar(h, l).astype(float)                                     # +1 = puntos abajo (sube), -1 = arriba (baja)
    cambio = np.r_[True, lado[1:] != lado[:-1]]
    pos = np.arange(len(c))
    with np.errstate(all="ignore"):
        x["distancia al techo fractal"], x["distancia al piso fractal"] = (c - techo) / atr, (c - piso) / atr
        x["velas desde que cambiaron los puntos"] = lado * (pos - np.maximum.accumulate(np.where(cambio, pos, 0)) + 1)
    x["segundo del minuto"] = (v * V // 1000 % 60).astype(float)
    X = pd.DataFrame(x)
    hora = (v * V // 3600000) % 24
    seguidas = np.r_[False, np.diff(v) == 1]
    ok = (pd.Series(seguidas).rolling(60).sum().to_numpy() == 60) & (((hora >= 13) & (hora < 16)) | (merc in TODO_EL_DIA)) & (atr > 0)
    sig = np.r_[seguidas[1:], False]
    r = np.where(sig, np.r_[c[1:], np.nan] - c, np.nan)
    fin = (v + 1) * V - 1
    tarde = precio_en(t, p, fin + 1000 + 5000) - precio_en(t, p, fin + 1000)
    # lo que se ve en la pantalla: cada indicador como piso o techo, con el valor que tenía ANTES de esta vela
    toques = {}
    lineas = {n: d.c.ewm(span=k, adjust=False).mean().to_numpy() for n, k in MEDIAS.items()}
    lineas |= {"banda verde o roja (techo fractal)": techo, "banda verde o roja (piso fractal)": piso}
    for n, L in lineas.items():
        for s, nom in ((1, "llega subiendo (techo)"), (-1, "llega bajando (piso)")):
            q = prev(L)
            vino = (s * (prev(c) - q) < 0) & (s * (np.where(s > 0, h, l) - q) >= 0)
            toques[f"{n}: {nom} y rebota"] = (vino & (s * (c - q) < 0), -s)
            toques[f"{n}: {nom} y la cruza"] = (vino & (s * (c - q) >= 0), -s)
    toques["puntos celestes (SAR): pasan de abajo a arriba"] = (cambio & (lado < 0), 1)
    toques["puntos celestes (SAR): pasan de arriba a abajo"] = (cambio & (lado > 0), -1)
    # el ritmo: (velas donde se cumple, hacia dónde apostar), solo con lo visto hasta esa vela
    ritmos, co = {}, np.sign(c - o)
    sigue = pd.Series(np.where(co * prev(co) != 0, (co == prev(co)).astype(float), np.nan))
    for k, nk in ((24, "2 min"), (36, "3 min")):
        neto = c - prev(c, k)
        with np.errstate(all="ignore"):
            recto = np.abs(neto) / pd.Series(np.abs(c - prev(c))).rolling(k).sum().to_numpy()
        verdes = pd.Series((co > 0).astype(float)).rolling(k).mean().to_numpy()
        rojas = pd.Series((co < 0).astype(float)).rolling(k).mean().to_numpy()
        igual = sigue.rolling(k, min_periods=k // 2).mean().to_numpy()
        va = np.sign(neto)
        ritmos[f"{nk} con tendencia clara: seguirla"] = (recto >= 0.35, va)
        ritmos[f"{nk} con tendencia muy clara: seguirla"] = (recto >= 0.5, va)
        ritmos[f"{nk} con tendencia clara y vela en contra: seguirla"] = ((recto >= 0.35) & (co == -va), va)
        ritmos[f"{nk} con 65% o más velas de un color: seguirlo"] = (np.fmax(verdes, rojas) >= 0.65, np.where(verdes > rojas, 1, -1))
        ritmos[f"{nk} repitiendo color (60%+): repetir el último"] = ((igual >= 0.6) & (co != 0), co)
        ritmos[f"{nk} alternando color (60%+): apostar al contrario"] = ((igual <= 0.4) & (co != 0), -co)
    sig2 = np.r_[seguidas[2:], False, False] & sig
    y2 = np.where(sig2, np.sign(np.r_[c[2:], np.nan, np.nan] - np.r_[c[1:], np.nan]), 0)
    apuestas = {f"RITMO {n}": q for n, q in ritmos.items()} | toques
    ok &= ~np.isnan(r) & ~np.isnan(tarde) & X.notna().all(axis=1).to_numpy()
    return X[ok].astype(np.float32).reset_index(drop=True), np.sign(r[ok]).astype(np.int8), np.sign(tarde[ok]).astype(np.int8), v[ok], {n: (q[ok], np.broadcast_to(s, len(ok))[ok]) for n, (q, s) in apuestas.items()}, y2[ok]


def pct(g, q):
    return 100 * g / np.maximum(g + q, 1)


def reglas(X, y, tarde, tren):
    """Todas las reglas de una medida y de parejas de medidas, con su apuesta elegida solo con los primeros 2/3."""
    T = {}
    for m in X:
        cortes = np.unique(np.quantile(X[m][tren], [0.02, 0.1, 0.3, 0.7, 0.9, 0.98]))
        T[m] = (np.searchsorted(cortes, X[m].to_numpy()), cortes)
    filas = []

    def tramo(m, i):
        c = T[m][1]
        return f"{m} " + (f"< {c[0]:.3g}" if i == 0 else f"≥ {c[-1]:.3g}" if i == len(c) else f"entre {c[i - 1]:.3g} y {c[i]:.3g}")

    grupos = [(m,) for m in X] + list(combinations(X, 2))
    for g in grupos:
        a = T[g[0]][0] if len(g) == 1 else T[g[0]][0] * 10 + T[g[1]][0]
        n = int(a.max()) + 1
        cuenta = lambda ok, z: np.bincount(a[ok], z[ok], n)
        b1, b2, c1, c2, t1, t2 = (cuenta(ok, s) for ok, z in ((tren, y), (~tren, y), (~tren, tarde)) for s in ((z > 0).astype(float), (z < 0).astype(float)))
        for i in np.flatnonzero(b1 + b2 >= 300):
            arriba = b1[i] >= b2[i]
            w = lambda u, d: (u, d) if arriba else (d, u)
            (bg, bq), (cg, cq), (tg, tq) = w(b1[i], b2[i]), w(c1[i], c2[i]), w(t1[i], t2[i])
            nom = tramo(g[0], i) if len(g) == 1 else f"{tramo(g[0], i // 10)} y {tramo(g[1], i % 10)}"
            filas.append((nom, "SUBE" if arriba else "BAJA", int(bg + bq), pct(bg, bq), int(cg + cq), pct(cg, cq), pct(tg, tq)))
    return pd.DataFrame(filas, columns=["cuando", "apuesta", "n_busca", "busca %", "n_prueba", "prueba %", "prueba 1 s tarde %"])


def tabla_apuestas(apuestas, y, y2, tren):
    """Cada patrón: primera apuesta, segunda apuesta cuando la primera perdió, y qué deja cada 100 apostados al empezar."""
    r = []
    for n, (q, s) in apuestas.items():
        a, b = y[q] * s[q], y2[q] * s[q]
        z = tren[q]
        g = [((a[k] > 0).sum(), (a[k] < 0).sum()) for k in (z, ~z)]
        per = a < 0
        fijo = PAGO * (a > 0).sum() - per.sum()
        doble = fijo + 2 * (PAGO * (b[per] > 0).sum() - (b[per] < 0).sum())
        m = max(1, len(a))
        r.append((n, len(a), *(pct(*k) for k in g), pct((b[per] > 0).sum(), (b[per] < 0).sum()), 100 * fijo / m, 100 * doble / m))
    return pd.DataFrame(r, columns=["patrón", "veces", "gana la 1a % (primeros 2/3)", "gana la 1a % (último 1/3)", "gana la 2a si perdió la 1a %",
                                    "neto fijo", "neto doblando una vez"])


def aviso_de_ritmo(merc, t, p):
    """Un aviso en vivo de «cambió el ritmo»: en la primera vela donde se detecta la tendencia de 2 min, cuánto dura y si el
    precio sigue. Al lado, los mismos movimientos en orden barajado: ahí el ritmo es pura casualidad."""
    d = velas(t, p)
    v, c = d.index.to_numpy(), d.c.to_numpy()
    hora = (v * V // 3600000) % 24
    mov = np.r_[0, np.diff(c)]
    corte = np.r_[True, np.diff(v) != 1]
    mov[corte] = 0
    ok = (((hora >= 13) & (hora < 16)) | (merc in TODO_EL_DIA)) & (pd.Series(~corte).rolling(60).sum().to_numpy() == 60)
    r = []
    rng = np.random.default_rng(0)
    # se baraja dentro de cada media hora, para que los ratos tranquilos y los movidos queden igual
    bloque = pd.Series(np.arange(len(v))).groupby(v // 360).transform(lambda q: rng.permutation(q.to_numpy())).to_numpy()
    for nom, m in (("real", mov), ("barajado", mov[bloque])):
        P = np.cumsum(m)
        neto = P - prev(P, 24)
        with np.errstate(all="ignore"):
            recto = np.abs(neto) / pd.Series(np.abs(m)).rolling(24).sum().to_numpy()
        est = np.where(recto >= 0.35, np.sign(neto), 0)
        nace = np.flatnonzero(ok & (est != 0) & (np.r_[0, est[:-1]] != est))
        fin = np.r_[np.flatnonzero(np.diff(est) != 0) + 1, len(est)]
        dura = (fin[np.searchsorted(fin, nace, side="right")] - nace) * 5 if len(nace) else np.array([0])
        fila = [nom, len(nace), float(np.median(dura)), 100 * (dura >= 60).mean()]
        for k in (1, 6, 12, 24):
            e = nace[nace + k < len(P)]
            z = (P[e + k] - P[e]) * est[e]
            fila.append(pct((z > 0).sum(), (z < 0).sum()))
        r.append(fila)
    return pd.DataFrame(r, columns=["precios", "avisos", "dura (s, mediana)", "dura 1 min o más %", "sigue a los 5 s %", "a los 30 s %",
                                    "a los 60 s %", "a los 2 min %"])


def modelo(X, y, tarde, tren):
    """Aprende de los primeros 2/3 y opera en el último 1/3 solo cuando está más seguro."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    e = np.flatnonzero(tren & (y != 0))
    f = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=500, random_state=0)
    f.fit(X.iloc[e], y[e] > 0)
    P = f.predict_proba(X[~tren])[:, 1] - 0.5
    seg, lado, yy, tt = np.abs(P), np.sign(P), y[~tren], tarde[~tren]
    r = []
    for q in (1, 0.2, 0.05, 0.01):
        s = seg >= np.quantile(seg, 1 - q)
        g, d, g1, d1 = ((z[s] * lado[s] * k > 0).sum() for z in (yy, tt) for k in (1, -1))
        r.append((f"{q:.0%} más seguro" if q < 1 else "todas las velas", int(g + d), pct(g, d), pct(g1, d1)))
    return pd.DataFrame(r, columns=["opera en", "operaciones", "acierto %", "1 s tarde %"])


def analizar(datos, salida):
    tab = lambda x: x.to_markdown(index=False, floatfmt=".1f")
    out = [f"# La mejor estrategia posible a 5 segundos\nBúsqueda en los primeros 2/3, prueba en el último 1/3. Pago 82%: hace falta más de {EMPATA}%. Los empates no cuentan."]
    for merc, (t, p) in datos.items():
        X, y, tarde, v, apuestas, y2 = medidas(merc, t, p)
        tren = v < v[0] + (v[-1] - v[0]) * 2 // 3
        R = reglas(X, y, tarde, tren)
        azar = np.random.default_rng(0).permutation(len(y))
        Z = reglas(X, y[azar], tarde[azar], tren)
        ganan = lambda q: q[(q["busca %"] > EMPATA) & (q["prueba %"] > EMPATA) & (q.n_prueba >= 100)]
        mejor = R.sort_values("busca %", ascending=False).head(20)
        f = lambda q: pd.Timestamp(int(q) * V, unit="ms").date()
        g20 = (mejor["prueba %"] * mejor.n_prueba).sum() / max(1, mejor.n_prueba.sum())
        out += [f"\n## {merc}: {len(y)} velas, {f(v[0])} → {f(v[-1])} (prueba desde {f(v[~tren][0])})\n",
                f"Sube {100 * (y > 0).mean():.1f}%, baja {100 * (y < 0).mean():.1f}%, empata {100 * (y == 0).mean():.1f}%. "
                f"De {len(R)} reglas, superan {EMPATA}% en las dos partes: **{len(ganan(R))}** (con resultados barajados: {len(ganan(Z))}). "
                f"Las 20 mejores de la búsqueda acertaron {g20:.1f}% en la prueba.\n",
                tab(ganan(R).assign(peor=lambda q: q[["busca %", "prueba %"]].min(axis=1)).sort_values("peor", ascending=False).drop(columns="peor").head(12))
                if len(ganan(R)) else "Ninguna regla las supera en las dos partes.",
                "\nRitmo de los últimos minutos, e indicadores como piso o techo (apostando a que devuelve):\n", tab(tabla_apuestas(apuestas, y, y2, tren)),
                "\nAviso en vivo de cambio de ritmo (nace una tendencia de 2 minutos):\n", tab(aviso_de_ritmo(merc, t, p)),
                "\nModelo que aprende, en el último 1/3:\n", tab(modelo(X, y, tarde, tren))]
        print("\n".join(out[-7:]), flush=True)
    (SALIDA / f"{salida}.md").write_text("\n".join(out) + "\n", encoding="utf-8")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "otc":
        return analizar(leer_otc(sys.argv[2]), "mejor_5s_otc")
    datos = {}
    for m, f in [(m, f"{clave(m)}.npz") for m in MERCADOS] + [(BITCOIN, "BITCOIN.npz")]:
        if (TICKS / f).exists():
            z = np.load(TICKS / f)
            datos[m] = (z["t"], z["p"])
    analizar(datos, "mejor_5s_real")


if __name__ == "__main__":
    main()
