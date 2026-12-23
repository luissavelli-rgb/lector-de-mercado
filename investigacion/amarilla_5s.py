"""El patrón de la línea amarilla tal como se opera a mano: velas de 5 segundos y operaciones de 5 segundos.

El precio se estira hacia la EMA 50 (amarilla), la toca o la cruza, y se apuesta a que devuelve al menos una vela.

- Ticks reales (precio medio) de 7 a 11 a. m. de Bogotá; se opera desde las 8, la primera hora calienta las medias.
- La línea se dibuja EN VIVO, como en la plataforma: tocar la EMA 50 en vivo equivale a cruzar el valor que tenía al
  cerrar la vela anterior, y eso se sabe en el momento.
- Entradas: justo al tocar, 1 segundo después (lo que tarda una persona) y al cerrar la vela del toque.
- Cada resultado se compara con líneas FALSAS (la misma amarilla corrida 1, 2 y 3 ATR), que no significan nada.
- "Al menos una vela en contra en las próximas 2 o 3" se mide aparte: casi siempre pasa por azar.

Uso: python investigacion/amarilla_5s.py ticks "EUR/USD" [dias]   baja ticks -> ticks/<mercado>.npz
     python investigacion/amarilla_5s.py                          mide -> amarilla_5s_resultados.md/.csv
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from linea_amarilla import MERCADOS, hora_de_ticks

RAIZ = Path(__file__).resolve().parent.parent
TICKS = RAIZ / "ticks"
SALIDA = Path(__file__).resolve().parent
V = 5000                                   # una vela: 5 s, en milisegundos
VENCE = (5, 10, 15, 30, 60)                # segundos
CORRIDAS = (0, -3, -2, -1, 1, 2, 3)        # 0 = amarilla real; el resto, líneas falsas (en ATR)
EMPATA = 54.3                              # % de aciertos necesario con pago de 84% (los empates se devuelven)


def clave(merc):
    return "".join(x for x in merc if x.isupper())


def bajar(merc, dias):
    hoy = pd.Timestamp.now(tz="UTC").normalize()
    horas = [d + pd.Timedelta(hours=h) for d in pd.bdate_range(end=hoy - pd.Timedelta(days=1), periods=dias) for h in range(12, 16)]
    with ThreadPoolExecutor(4) as ex:
        filas = [x for v in ex.map(lambda h: hora_de_ticks(MERCADOS[merc], h), horas) for x in v]
    t = pd.DatetimeIndex(pd.to_datetime([x[0] for x in filas], utc=True)).as_unit("ms").asi8
    p = np.array([x[1] for x in filas])
    o = np.argsort(t, kind="stable")
    TICKS.mkdir(exist_ok=True)
    np.savez_compressed(TICKS / f"{clave(merc)}.npz", t=t[o], p=p[o])
    print(f"{merc}: {len(t)} ticks", flush=True)


def velas(t, p):
    """Velas de 5 s; un hueco sin ticks de hasta 1 minuto repite el último precio."""
    v = t // V
    ini = np.flatnonzero(np.r_[True, v[1:] != v[:-1]])
    fin = np.r_[ini[1:], len(v)] - 1
    d = pd.DataFrame({"o": p[ini], "h": np.maximum.reduceat(p, ini), "l": np.minimum.reduceat(p, ini), "c": p[fin]}, index=v[ini])
    d = d.reindex(np.arange(d.index[0], d.index[-1] + 1))
    cierre = d.c.ffill(limit=12)
    return d.apply(lambda s: s.fillna(cierre)).dropna()


def racha(c, o):
    """Velas seguidas del mismo color hasta cada vela, con signo (+ verdes, - rojas)."""
    s = np.sign(c - o)
    corte = np.r_[True, s[1:] != s[:-1]]
    pos = np.arange(len(s))
    return s * (pos - np.maximum.accumulate(np.where(corte, pos, 0)) + 1)


def prev(x, k=1):
    y = np.full(len(x), np.nan)
    y[k:] = x[:-k]
    return y


def precio_en(t, p, cuando):
    """Último precio conocido en ese momento; nan si no hubo ticks en el último minuto."""
    i = np.searchsorted(t, cuando, side="right") - 1
    return np.where((i >= 0) & (cuando - t[i] <= 60000), p[i], np.nan)


def medir(merc, t, p):
    """Una fila por mercado, línea, estirón, entrada y vencimiento, con ganadas y perdidas de cada día."""
    d = velas(t, p)
    v = d.index.to_numpy()
    o, h, l, c = (d[k].to_numpy() for k in "ohlc")
    e50 = d.c.ewm(span=50, adjust=False).mean().to_numpy()
    cp = np.r_[np.nan, c[:-1]]
    atr = pd.Series(np.fmax(h, cp) - np.fmin(l, cp)).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
    linea0, atrp, rp = prev(e50), prev(atr), prev(racha(c, o))
    seguidas = np.r_[False, np.diff(v) == 1]
    contin = pd.Series(seguidas).rolling(24).sum().to_numpy() == 24
    hora, dia = (v * V // 3600000) % 24, v * V // 86400000
    dias = np.unique(dia)
    base = contin & (hora >= 13) & (hora < 16) & (atrp > 0)
    recorrido = {k: (cp - prev(c, k + 1)) / atrp for k in (6, 12)}     # cuánto se movió en 30 s y 60 s
    tv = np.searchsorted(v, t // V)                                     # vela de cada tick
    en_vela = (tv < len(v)) & (v[np.minimum(tv, len(v) - 1)] == t // V)
    filas = []

    def anota(linea, estiron, entrada, vence, ev, gana, pierde):
        ok = ~np.isnan(gana)
        i = np.searchsorted(dias, dia[ev][ok])
        g, q = (np.bincount(i, x[ok], len(dias)) for x in (gana, pierde))
        n = np.bincount(i, minlength=len(dias))
        filas.append(dict(mercado=merc, linea=linea, estiron=estiron, entrada=entrada, vence=vence, dias=dias, g=g, q=q, n=n))

    def opera(linea, estiron, entrada, ev, lado, cuando, desde=None):
        ent = precio_en(t, p, cuando) if desde is None else desde
        for s in VENCE:
            r = -lado * (precio_en(t, p, cuando + s * 1000) - ent)
            anota(linea, estiron, entrada, s, ev, np.where(np.isnan(r), np.nan, r > 0), r < 0)

    fin = (v + 1) * V - 1
    color = np.sign(c - o)
    for k in CORRIDAS:
        for lado in (1, -1):                                            # 1 = llega subiendo; -1 = llega bajando
            L = linea0 + k * atrp
            antes = lado * (cp - L) < 0                                 # venía del otro lado
            for a in (2, 3, 4, 5, 6):                                   # y llevaba al menos 6 velas de ese lado
                antes &= lado * (prev(c, a) - L) < 0
            toca = base & antes & (np.where(lado > 0, h, -l) >= lado * L)
            es = np.flatnonzero(en_vela)
            es = es[toca[tv[es]]]
            es = es[lado * (p[es] - L[tv[es]]) >= 0]
            ev, j = np.unique(tv[es], return_index=True)                # primer tick que toca la línea en cada vela
            if not len(ev):
                continue
            tt = t[es[j]]
            nom = "amarilla" if k == 0 else "falsa"
            r_, m6, m12 = lado * rp[ev], lado * recorrido[6][ev], lado * recorrido[12][ev]
            grupos = {"cualquier toque": np.ones(len(ev), bool), "venía con 3+ velas seguidas": r_ >= 3,
                      "venía con 5+ velas seguidas": r_ >= 5, "venía con 8+ velas seguidas": r_ >= 8,
                      "estirón fuerte (3+ ATR en 30 s)": m6 >= 3, "estirón muy fuerte (5+ ATR en 60 s)": m12 >= 5}
            for g, q in grupos.items():
                e, u = ev[q], tt[q]
                if not len(e):
                    continue
                opera(nom, g, "al tocar", e, lado, u)
                opera(nom, g, "1 s después", e, lado, u + 1000)
                opera(nom, g, "al cerrar la vela", e, lado, fin[e], c[e])
                # ¿sale al menos una vela en contra entre las próximas 1, 2, 3?
                for m in (1, 2, 3):
                    z = np.zeros(len(e), bool)
                    vale = e + m < len(v)
                    for a in range(1, m + 1):
                        z |= color[np.minimum(e + a, len(v) - 1)] == -lado
                    anota(nom, g, "vela en contra", m, e, np.where(vale, z, np.nan).astype(float), ~z)
    # rachas en cualquier parte, sin mirar la línea
    r = racha(c, o)
    for m in range(3, 11):
        e = np.flatnonzero(base & (np.abs(r) == m) & (v + 0 > 0))
        if len(e):
            opera("ninguna", f"racha de {m} velas", "al cerrar la vela", e, np.sign(r[e]), fin[e], c[e])
    print(f"  {merc}: {len(t)} ticks, {len(v)} velas, {len(dias)} días", flush=True)
    return filas


def resumen(filas):
    """% de acierto sin contar empates, z por día y las dos mitades del tiempo."""
    F = {}
    for f in filas:
        for m in (f["mercado"], "TODOS"):
            x = F.setdefault((m, f["linea"], f["estiron"], f["entrada"], f["vence"]), {})
            for dd, g, q, n in zip(f["dias"], f["g"], f["q"], f["n"]):
                a = x.setdefault(dd, [0, 0, 0])
                a[0] += g; a[1] += q; a[2] += n
    todos = sorted({dd for f in filas for dd in f["dias"]})
    medio = todos[len(todos) * 2 // 3]
    out = []
    for k, x in F.items():
        dd = np.array(list(x))
        a = np.array(list(x.values()), float)
        s, f = a.sum(0), a[dd >= medio].sum(0)
        b = a[dd < medio].sum(0)
        pct = lambda w: 100 * w[0] / (w[0] + w[1]) if w[0] + w[1] else np.nan
        dif = a[:, 0] - (a[:, 0] + a[:, 1]) * EMPATA / 100
        out.append((*k, int(s[2]), pct(s), 100 * (s[2] - s[0] - s[1]) / max(1, s[2]), pct(b), pct(f),
                    dif.sum() / max(1e-9, np.sqrt((dif ** 2).sum()))))
    return pd.DataFrame(out, columns=["mercado", "linea", "estiron", "entrada", "vence", "casos", "acierto", "empates",
                                      "primeros_2_3", "ultimo_1_3", "z_sobre_54.3"]), medio


def informe(D, medio, mercados, todos):
    tab = lambda x: x.to_markdown(index=False, floatfmt=".1f")
    T = D[D.mercado == "TODOS"]
    op = T[(T.linea != "ninguna") & T.entrada.isin(["al tocar", "1 s después", "al cerrar la vela"])]

    def compara(x, col):
        w = x.pivot_table(index=["estiron", *col], columns="linea", values=["acierto", "casos"], sort=False)
        r = pd.DataFrame({"amarilla %": w["acierto"]["amarilla"], "falsas %": w["acierto"]["falsa"],
                          "casos amarilla": w["casos"]["amarilla"].map("{:.0f}".format)})
        return tab(r.reset_index())

    fecha = lambda q: pd.Timestamp(q * 86400, unit="s").date()
    r = [f"# Línea amarilla a 5 segundos: se estira, la toca y devuelve\nTicks reales {fecha(todos[0])} → {fecha(todos[-1])}, "
         f"{', '.join(mercados)}. De 8 a 11 a. m. de Bogotá. Los empates no cuentan. Para ganar con pago 84%: más de {EMPATA}%.",
         "\n## Operación de 5 segundos en contra, todos los mercados\n", compara(op[op.vence == 5], ["entrada"]),
         "\n## Otros vencimientos (segundos), entrando 1 s después del toque\n", compara(op[op.entrada == "1 s después"], ["vence"]),
         "\n## ¿Sale al menos UNA vela en contra en las próximas 1, 2 o 3? (no es lo mismo que ganar)\n\n"
         "Aquí una vela sin movimiento cuenta como que no salió.\n",
         compara(T[T.entrada == "vela en contra"], ["vence"]),
         "\n## Rachas de velas del mismo color, sin mirar la línea: apostar en contra\n",
         tab(T[(T.linea == "ninguna") & (T.vence == 5)][["estiron", "casos", "acierto", "empates", "primeros_2_3", "ultimo_1_3"]])]
    m = D[(D.mercado != "TODOS") & (D.linea == "amarilla") & (D.vence == 5) & (D.entrada == "1 s después")]
    r += ["\n## Por mercado: 5 segundos, 1 s después del toque\n",
          tab(m.pivot_table(index="estiron", columns="mercado", values="acierto", sort=False).reset_index())]
    b = D[D.entrada != "vela en contra"]
    b = b[(b.casos >= 200) & (b[["primeros_2_3", "ultimo_1_3"]].min(axis=1) > EMPATA)].sort_values("z_sobre_54.3", ascending=False)
    n = int((D.entrada != "vela en contra").sum())
    r += [f"\n## Por encima de {EMPATA}% en los primeros 2/3 y en el último 1/3 (desde {fecha(medio)})\n\n"
          f"{len(b)} de {n} combinaciones medidas: {(b.linea == 'amarilla').sum()} de la amarilla, {(b.linea == 'falsa').sum()} de líneas "
          f"falsas, {(b.linea == 'ninguna').sum()} de rachas. Con tantas pruebas, por azar solo cuenta una z mayor que 4.\n", tab(b.head(40)) if len(b) else "Ninguna."]
    return "\n".join(r) + "\n"


def analizar(datos):
    with ThreadPoolExecutor(3) as ex:
        filas = [x for v in ex.map(lambda k: medir(k, *datos[k]), datos) for x in v]
    D, medio = resumen(filas)
    txt = informe(D, medio, list(datos), sorted({q for f in filas for q in f["dias"]}))
    (SALIDA / "amarilla_5s_resultados.md").write_text(txt)
    D.round(2).to_csv(SALIDA / "amarilla_5s_resultados.csv", index=False)
    print(txt)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "ticks":
        return bajar(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 120)
    datos = {}
    for m in MERCADOS:
        f = TICKS / f"{clave(m)}.npz"
        if f.exists():
            z = np.load(f)
            datos[m] = (z["t"], z["p"])
    analizar(datos)


if __name__ == "__main__":
    main()
