"""¿Las 4 estrategias probadas ganan más operadas con MARGEN (forex) que como opciones binarias? (18 dic 2026)

Mismas entradas que la app (historial.senales: ⚡ Vela gigante, 🧲 Rebote 30m, 🔄 Rebote 15m, ⏰ Horarios),
pero en vez de vencimiento fijo se opera con margen:
- Entrada al cierre de la vela de la señal (mismo precio que la binaria).
- Stop y objetivo en múltiplos del ATR de 5 min (ATR de las 14 velas anteriores).
- Salida por tiempo opcional (el vencimiento de la binaria, 2x, 60, 120, 240 min o fin del día).
- Nunca de un día para otro: todo se cierra a las 4:55 p.m. de Nueva York (antes del cambio de día y del swap).
- Se sigue el precio minuto a minuto (velas de 1 min). Si en el mismo minuto se tocan stop y objetivo, cuenta el stop.
- Costo: el spread de Exnova (aprox.) se paga una vez por operación.
- Resultado en R: 1 R = lo que se pierde si salta el stop (la distancia del stop). Así se compara con la binaria,
  donde se arriesga 1 y se gana 0,83.
- Los parámetros (stop, objetivo, tiempo) se ELIGEN solo con los primeros 2/3 del periodo y se COMPRUEBAN una
  vez en el último 1/3.

Uso: python investigacion/margen.py [dias]   (escribe investigacion/margen_resultados.md)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "investigacion"))
from datos import MERCADOS  # noqa: E402
from historial import senales  # noqa: E402
from paper_trader import GRUPOS  # noqa: E402
from patrones import bajar_1m  # noqa: E402

PAGO = 0.83          # pago de Exnova visto en vivo (equilibrio 54.6%)
SPREAD = {"EUR/USD": 0.00015, "GBP/USD": 0.0002, "AUD/USD": 0.00015, "USD/CAD": 0.0002,
          "USD/JPY": 0.015, "EUR/JPY": 0.02, "Oro (XAU/USD)": 0.50}
H = 720              # máximo 12 h siguiendo cada operación (igual se corta a las 4:55 p.m. NY)
STOPS = (0.5, 0.75, 1, 1.5, 2, 3, 4)
OBJS = (0.5, 0.75, 1, 1.5, 2, 3, 4, 6, None)          # None = sin objetivo (sale por tiempo o stop)
TIEMPOS = ("venc", "2xvenc", 60, 120, 240, "dia")
MIN_OPS = int(sys.argv[2]) if len(sys.argv) > 2 else 100        # mínimo de operaciones en el entreno para poder elegir una combinación


def cierre_ny(t):
    """4:55 p.m. de Nueva York del mismo día de mercado (si ya pasó, la entrada no se toma)."""
    ny = t.tz_convert("America/New_York")
    return (ny.normalize() + pd.Timedelta(hours=16, minutes=55)).tz_convert("UTC")


def caminos(m1, s, mercado):
    """Para cada señal: excursión a favor / en contra (máximas acumuladas) y cierre, en ATR, minuto a minuto."""
    t1 = m1.index.as_unit("ns").asi8
    hi, lo, cl = (m1[x].to_numpy(np.float64) for x in ("high", "low", "close"))
    n = len(s)
    fav = np.full((n, H), np.nan, np.float32)
    adv = np.full((n, H), np.nan, np.float32)
    cie = np.full((n, H), np.nan, np.float32)
    for k, r in enumerate(s.itertuples()):
        fin = cierre_ny(r.entrada)
        p0 = np.searchsorted(t1, r.entrada.value)
        p1 = min(p0 + H, np.searchsorted(t1, fin.value))
        if p1 <= p0:
            continue
        d, e, a = r.d, r.precio_entrada, r.atr
        h, l, c = hi[p0:p1], lo[p0:p1], cl[p0:p1]
        if d > 0:
            f, ad = h - e, e - l
        else:
            f, ad = e - l, h - e
        m = p1 - p0
        fav[k, :m] = np.maximum.accumulate(f) / a
        adv[k, :m] = np.maximum.accumulate(ad) / a
        cie[k, :m] = (c - e) * d / a
    return fav, adv, cie


def primer(acum, nivel):
    """Índice del primer minuto en que la excursión llega al nivel (H si nunca)."""
    ok = acum >= nivel
    hay = ok.any(axis=1)
    return np.where(hay, ok.argmax(axis=1), H)


def simular(P, S, T, tiempo, sin_costo=False):
    """R de cada operación para stop S, objetivo T (o None) y salida por tiempo."""
    fav, adv, cie, venc, ult, spr = P["fav"], P["adv"], P["cie"], P["venc"], P["ult"], P["spr"]
    if tiempo == "venc":
        tx = venc - 1
    elif tiempo == "2xvenc":
        tx = 2 * venc - 1
    elif tiempo == "dia":
        tx = np.full_like(venc, H - 1)
    else:
        tx = np.full_like(venc, tiempo - 1)
    tx = np.minimum(tx, ult)
    hs = P["hs"][S]
    ht = P["ht"][T] if T is not None else np.full_like(hs, H)
    fila = np.arange(len(tx))
    pnl = cie[fila, tx].astype(np.float64)
    pnl = np.where((ht <= tx) & (ht < hs), T if T is not None else 0, pnl)
    pnl = np.where((hs <= tx) & (hs <= ht), -S, pnl)
    costo = 0 if sin_costo else spr
    return (pnl - costo) / S


def medir(r, tiempos=None):
    r = np.asarray(r, float)
    if not len(r):
        return dict(n=0, pct=np.nan, pf=np.nan, prom=np.nan, total=0, caida=0)
    g, p = r[r > 0].sum(), -r[r < 0].sum()
    eq = np.cumsum(r)
    caida = float(np.max(np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]))
    return dict(n=len(r), pct=100 * (r > 0).mean(), pf=g / p if p else np.inf, prom=r.mean(), total=eq[-1], caida=caida)


def binaria(gano):
    return np.where(np.asarray(gano, bool), PAGO, -1.0)


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    filas = []
    for mercado, inst in MERCADOS.items():
        print("bajando", mercado, flush=True)
        m1 = bajar_1m(inst, dias)
        m1 = m1[m1.high >= m1.low]
        m5 = m1.resample("5min").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        s = senales(m5, mercado)
        if not len(s):
            continue
        s = s[s.grupo.isin(GRUPOS) & s.gano.notna()].copy()
        pc = m5.close.shift(1)
        tr = pd.concat([m5.high - m5.low, (m5.high - pc).abs(), (m5.low - pc).abs()], axis=1).max(axis=1)
        atr = tr.rolling(14).mean().shift(1)
        s["atr"] = atr.reindex(s.vela).to_numpy()
        s = s[s.atr > 0].copy()
        s["d"] = np.where(s.dir == "CALL", 1, -1)
        fav, adv, cie = caminos(m1, s, mercado)
        valido = ~np.isnan(cie[:, 0])
        s, fav, adv, cie = s[valido].copy(), fav[valido], adv[valido], cie[valido]
        s["spr"] = SPREAD[mercado] / s.atr
        s["ult"] = (~np.isnan(cie)).sum(axis=1) - 1
        filas.append((s, fav, adv, cie))
        print(f"  {len(s)} señales; spread medio = {s.spr.mean():.2f} ATR", flush=True)

    s = pd.concat([f[0] for f in filas]).reset_index(drop=True)
    fav = np.concatenate([f[1] for f in filas])
    adv = np.concatenate([f[2] for f in filas])
    cie = np.concatenate([f[3] for f in filas])
    orden = np.argsort(s.entrada.to_numpy(), kind="stable")
    s, fav, adv, cie = s.iloc[orden].reset_index(drop=True), fav[orden], adv[orden], cie[orden]
    # los NaN (después del cierre) no cuentan como toque
    favz, advz = np.nan_to_num(fav, nan=-1), np.nan_to_num(adv, nan=-1)
    P = dict(fav=fav, adv=adv, cie=cie, venc=s["min"].to_numpy(int), ult=s.ult.to_numpy(int), spr=s.spr.to_numpy(),
             hs={S: primer(advz, S) for S in STOPS}, ht={T: primer(favz, T) for T in OBJS if T is not None})
    corte = s.entrada.min() + (s.entrada.max() - s.entrada.min()) * 2 / 3
    ent = (s.entrada < corte).to_numpy()
    combos = [(S, T, t) for S in STOPS for T in OBJS for t in TIEMPOS]

    out = ["# Las 4 estrategias con MARGEN (forex) vs. binarias", "",
           f"{dias} días de velas de 1 min (Dukascopy), 7 mercados. Mismas entradas que la app. "
           f"Entreno = primeros 2/3 (hasta {corte:%d %b %Y}), comprobación = último 1/3 (no se usó para elegir).", "",
           "- **Margen:** stop y objetivo en ATR de 5 min, salida por tiempo opcional, todo cerrado a las 4:55 p.m. NY "
           "(sin swap). Spread pagado una vez: EUR/USD y AUD/USD 1,5 pip, GBP/USD y USD/CAD 2 pips, USD/JPY 0,015, "
           "EUR/JPY 0,02, oro 0,50. Si el mismo minuto toca stop y objetivo, cuenta el stop.",
           f"- **Binaria:** se arriesga 1 y se gana {PAGO:.2f} (empate = pérdida). Equilibrio {100 / (1 + PAGO):.1f}%.",
           "- **R promedio** = ganancia por cada unidad arriesgada (1 R = lo que se pierde en el stop / el monto de la binaria). "
           "**PF** = ganado ÷ perdido. **Caída** = peor bajada desde un máximo, en R.", "",
           "Spread medio de cada mercado medido en ATR de 5 min (cuánto se come antes de empezar): " +
           ", ".join(f"{m} {g.spr.mean():.2f}" for m, g in s.groupby("mercado")) + ".", ""]

    resumen = []
    por_grupo = {}
    for grupo in GRUPOS:
        sel = (s.grupo == grupo).to_numpy()
        if sel.sum() < 30:
            continue
        mejor, tabla = None, []
        for S, T, t in combos:
            r = simular(P, S, T, t)[sel]
            m = medir(r[ent[sel]])
            if m["n"] >= MIN_OPS:
                tabla.append((m["prom"], S, T, t))
        tabla.sort(key=lambda x: x[0], reverse=True)
        _, S, T, t = tabla[0]
        r_all = simular(P, S, T, t)[sel]
        r0 = simular(P, S, T, t, sin_costo=True)[sel]
        nat = simular(P, 1, 1, "venc")[sel]                 # la versión "natural": stop 1, objetivo 1, al vencimiento
        b = binaria(s.gano[sel])
        e, p = ent[sel], ~ent[sel]
        por_grupo[grupo] = (S, T, t)
        top = ", ".join(f"S{x[1]}/T{x[2]}/{x[3]} {x[0]:+.3f}" for x in tabla[:5])
        filas_g = [("Binaria (como hoy)", b), (f"Margen elegido: stop {S}, objetivo {T}, salida {t}", r_all),
                   ("  …el mismo sin spread", r0), ("Margen simple: stop 1, objetivo 1, salida al vencimiento", nat)]
        out += [f"## {grupo}", "", f"Mejores 5 en el entreno (R promedio): {top}", "",
                "| Forma | Entreno ops | Entreno R prom | Prueba ops | Prueba acierto | Prueba PF | Prueba R prom | Prueba total R | Prueba peor caída |",
                "|---|---|---|---|---|---|---|---|---|"]
        for nom, r in filas_g:
            me, mp = medir(r[e]), medir(r[p])
            out.append(f"| {nom} | {me['n']} | {me['prom']:+.3f} | {mp['n']} | {mp['pct']:.1f}% | {mp['pf']:.2f} | "
                       f"{mp['prom']:+.3f} | {mp['total']:+.0f} | {mp['caida']:.0f} |")
        out.append("")
        resumen.append((grupo, medir(b[p]), medir(r_all[p])))

    # todas juntas, cada una con su combinación elegida
    r_tot = np.zeros(len(s))
    for grupo, (S, T, t) in por_grupo.items():
        sel = (s.grupo == grupo).to_numpy()
        r_tot[sel] = simular(P, S, T, t)[sel]
    usa = s.grupo.isin(por_grupo).to_numpy()
    b_tot = binaria(s.gano)
    out += ["## Resumen (comprobación, último 1/3)", "",
            "| Estrategia | Binaria R prom | Binaria PF | Binaria caída | Margen R prom | Margen PF | Margen caída |", "|---|---|---|---|---|---|---|"]
    for g, mb, mm in resumen:
        out.append(f"| {g} | {mb['prom']:+.3f} | {mb['pf']:.2f} | {mb['caida']:.0f} | {mm['prom']:+.3f} | {mm['pf']:.2f} | {mm['caida']:.0f} |")
    mb, mm = medir(b_tot[usa & ~ent]), medir(r_tot[usa & ~ent])
    out.append(f"| **Las 4 juntas** ({mb['n']} ops) | {mb['prom']:+.3f} | {mb['pf']:.2f} | {mb['caida']:.0f} | "
               f"{mm['prom']:+.3f} | {mm['pf']:.2f} | {mm['caida']:.0f} |")
    out += ["", "Por mercado (comprobación, margen elegido vs binaria, R promedio):", "",
            "| Mercado | Ops | Binaria | Margen |", "|---|---|---|---|"]
    for m in s.mercado.unique():
        k = usa & ~ent & (s.mercado == m).to_numpy()
        out.append(f"| {m} | {k.sum()} | {b_tot[k].mean():+.3f} | {r_tot[k].mean():+.3f} |")
    Path(RAIZ / "investigacion/margen_resultados.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
