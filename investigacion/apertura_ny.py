"""¿Hay un movimiento fijo en la apertura de Nueva York? (investigación del 22 dic 2026)

Pregunta: entre las 8:00 y las 11:00 de Nueva York (cubre las 8-10 a. m. de Bogotá todo el año), ¿hay un
minuto en que el precio se mueva casi siempre hacia el mismo lado, como para operarlo todos los días?

- Datos: velas de 1 min de Dukascopy (BID), 4 años, 7 mercados reales de la app + S&P 500, Nasdaq y Dow.
- Familia A, "hora fija": entrar CALL (o PUT) siempre al mismo minuto. 181 minutos x 8 vencimientos.
- Familia B, "seguir o contradecir": cada 5 min, mirar lo que hizo el precio (últimos 5/15/30/60 min, desde
  las 8:00, desde las 9:30) y operar a favor o en contra; todos los días o solo si el movimiento fue grande.
- Se ELIGE con los primeros 2/3 de los días (búsqueda) y se COMPRUEBA con el último 1/3. Empate = pérdida.
- Placebo: el mismo proceso 20 veces con la dirección de cada día al azar (A) o con la señal de otro día (B).
- Los 13 ⏰ horarios de la app se eligieron con feb-dic 2026: aquí se miden en los años ANTERIORES, que nunca vieron.

Uso: python investigacion/apertura_ny.py [dias]   (escribe apertura_ny_resultados.md y .csv)
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "investigacion"))
from datos import MERCADOS  # noqa: E402
from horarios import HORARIOS  # noqa: E402
from patrones import bajar_1m, wlb  # noqa: E402

SALIDA = Path(__file__).resolve().parent
INDICES = {"S&P 500": "E_SandP-500", "Nasdaq 100": "E_NQ-100", "Dow Jones": "E_D&J-Ind"}
EQ = 100 / 1.83                      # equilibrio con pago 83% (lo visto en Exnova)
M0, M1 = 7 * 60, 12 * 60 + 5         # minutos de Nueva York que se guardan
ENTRADAS = np.arange(8 * 60, 11 * 60 + 1)
VENC_A = (1, 2, 3, 5, 10, 15, 30, 60)
ENTRADAS_B = np.arange(8 * 60, 11 * 60 + 1, 5)
VENC_B = (5, 15, 30, 60)
MIRAR = {"últimos 5 min": 5, "últimos 15 min": 15, "últimos 30 min": 30, "últimos 60 min": 60,
         "desde las 8:00": -480, "desde las 9:30": -570}
P_BUSQUEDA = 0.001
N_PLACEBO = 20
norm = NormalDist()


def hhmm(m):
    return f"{m // 60}:{m % 60:02d}"


def matriz(m1, dias):
    """Precio en cada minuto de Nueva York: fila = día hábil, columna = minuto (M0..M1)."""
    p = m1.close.copy()
    p.index = p.index + pd.Timedelta(minutes=1)      # el cierre de la vela es el precio al minuto siguiente
    base = np.repeat(dias.values, M1 - M0 + 1) + np.tile(np.arange(M0, M1 + 1), len(dias)).astype("timedelta64[m]")
    t = pd.DatetimeIndex(base).tz_localize("America/New_York").tz_convert("UTC")
    return p.reindex(t, method="ffill", tolerance=pd.Timedelta(minutes=2)).to_numpy().reshape(len(dias), -1)


def pval(g, n):
    """P de acertar g o más de n lanzando una moneda (aprox. normal)."""
    if n == 0:
        return 1.0
    return 1 - norm.cdf((g - .5 - n / 2) / (np.sqrt(n) / 2))


def reglas_a(P, corte, giro=None):
    """Filas (mercado, entrada, venc, dir, gb, nb, gc, nc). La dirección se elige con la búsqueda."""
    out = []
    e = ENTRADAS - M0
    for merc, p in P.items():
        for v in VENC_A:
            r = p[:, e + v] - p[:, e]
            ok = ~np.isnan(r)
            s = np.sign(np.nan_to_num(r))
            if giro is not None:
                s = s * giro[:, None]
            up, dn = s > 0, s < 0
            ue, de, ne = up[:corte].sum(0), dn[:corte].sum(0), ok[:corte].sum(0)
            upp, dpp, np_ = up[corte:].sum(0), dn[corte:].sum(0), ok[corte:].sum(0)
            sube = ue >= de
            for j, t in enumerate(ENTRADAS):
                a = (ue[j], upp[j]) if sube[j] else (de[j], dpp[j])
                out.append((merc, int(t), v, "CALL" if sube[j] else "PUT", int(a[0]), int(ne[j]), int(a[1]), int(np_[j])))
    return pd.DataFrame(out, columns=["mercado", "entrada", "venc", "regla", "gb", "nb", "gc", "nc"])


def senal_b(p, t, mirar):
    """Movimiento previo conocido al entrar en t (o None si no aplica)."""
    ini = t - mirar if mirar > 0 else -mirar
    if ini >= t or ini < M0:
        return None
    return p[:, t - M0] - p[:, ini - M0]


def reglas_b(P, corte, perm=None):
    out = []
    for merc, p in P.items():
        for nom, mirar in MIRAR.items():
            for t in ENTRADAS_B:
                m = senal_b(p, t, mirar)
                if m is None:
                    continue
                normal = pd.Series(np.abs(m)).rolling(20, min_periods=10).median().shift(1).to_numpy()
                grande = np.abs(m) > 2 * normal          # más del doble de lo normal a esa hora (20 días previos)
                sig = np.sign(np.nan_to_num(m))
                if perm is not None:
                    sig, grande = sig[perm], grande[perm]
                for v in VENC_B:
                    r = p[:, t - M0 + v] - p[:, t - M0]
                    x = np.sign(np.nan_to_num(r)) * sig
                    for fil, base in (("siempre", True), ("si fue grande", grande)):
                        ok = ~np.isnan(r) & (sig != 0) & base
                        fe, ce, ne = (x[:corte] > 0)[ok[:corte]].sum(), (x[:corte] < 0)[ok[:corte]].sum(), ok[:corte].sum()
                        fp, cp, np_ = (x[corte:] > 0)[ok[corte:]].sum(), (x[corte:] < 0)[ok[corte:]].sum(), ok[corte:].sum()
                        fav = fe >= ce
                        out.append((merc, int(t), v, f"{'a favor' if fav else 'en contra'} · {nom} · {fil}",
                                    int(fe if fav else ce), int(ne), int(fp if fav else cp), int(np_)))
    return pd.DataFrame(out, columns=["mercado", "entrada", "venc", "regla", "gb", "nb", "gc", "nc"])


def juzgar(d):
    d = d.copy()
    d["pct_busqueda"] = 100 * d.gb / d.nb.clip(lower=1)
    d["pct_comprueba"] = 100 * d.gc / d.nc.clip(lower=1)
    d["p_busqueda"] = [pval(g, n) for g, n in zip(d.gb, d.nb)]
    d["elegida"] = (d.nb >= 60) & (d.nc >= 30) & (d.p_busqueda < P_BUSQUEDA) & (d.pct_busqueda >= 55)
    k = max(1, int(d.elegida.sum()))
    d["p_comprueba"] = [pval(g, n) for g, n in zip(d.gc, d.nc)]
    d["confirmada"] = d.elegida & (d.pct_comprueba > EQ) & (d.p_comprueba < 0.05 / k)
    return d


def resumen(d):
    s = d[d.elegida]
    return (len(s), 100 * s.gc.sum() / max(1, s.nc.sum()), int((s.pct_comprueba > EQ).sum()), int(d.confirmada.sum()))


def volatilidad(P):
    """Tamaño típico (mediana) del movimiento en los 5 min que siguen a cada minuto, contra el promedio de la ventana."""
    filas = []
    for merc, p in P.items():
        r = np.abs(p[:, ENTRADAS - M0 + 5] - p[:, ENTRADAS - M0])
        med = np.nanmedian(r, 0)
        rel = med / med.mean()
        fila = {"mercado": merc}
        for t in (480, 510, 540, 570, 600, 630):
            j = t - 480
            sube = 100 * np.nanmean((p[:, t - M0 + 5] - p[:, t - M0]) > 0)
            fila[f"{hhmm(t)}"] = f"{rel[j]:.1f}x · sube {sube:.0f}%"
        fila["minuto más movido"] = hhmm(int(ENTRADAS[rel.argmax()])) + f" ({rel.max():.1f}x)"
        filas.append(fila)
    return pd.DataFrame(filas)


def horarios_antes(m1s):
    """Los 13 ⏰ de la app en los años anteriores a la búsqueda que los eligió (15 feb 2026)."""
    filas = []
    for merc, slot, mins, dirc, n, win, _ in HORARIOS:
        if merc not in m1s:
            continue
        p = m1s[merc].close.copy()
        p.index = p.index + pd.Timedelta(minutes=1)
        hh, mm = map(int, slot.split(":"))
        d0 = p.index[0].tz_convert("Europe/London").tz_localize(None).normalize() + pd.Timedelta(days=1)
        dias = pd.bdate_range(d0, p.index[-1].tz_localize(None).normalize())
        t = (dias + pd.Timedelta(hours=hh, minutes=mm + 5)).tz_localize("Europe/London").tz_convert("UTC")
        tol = pd.Timedelta(minutes=2)
        a = p.reindex(t, method="ffill", tolerance=tol).to_numpy()
        b = p.reindex(t + pd.Timedelta(minutes=mins), method="ffill", tolerance=tol).to_numpy()
        r = b - a
        ok = ~np.isnan(r)
        gano = (r > 0) if dirc == "CALL" else (r < 0)
        f = {"mercado": merc, "entrada Londres": f"{(hh * 60 + mm + 5) // 60}:{(mm + 5) % 60:02d}",
             "min": mins, "dir": dirc, "% en la app": win}
        antes = np.asarray(t < pd.Timestamp("2026-02-15", tz="UTC")) & ok
        for y in (2023, 2024, 2025):
            s = antes & np.asarray(t.year == y)
            f[str(y)] = 100 * gano[s].mean() if s.sum() else np.nan
        f["% antes (nunca visto)"] = 100 * gano[antes].mean() if antes.any() else np.nan
        f["días antes"] = int(antes.sum())
        f["ganadas antes"] = int(gano[antes].sum())
        f["mínimo probable"] = wlb(gano[antes].sum(), int(antes.sum()))
        dentro = ok & ~antes & np.asarray(t < pd.Timestamp("2026-12-12", tz="UTC"))
        f["% feb-dic 2026"] = 100 * gano[dentro].mean() if dentro.any() else np.nan
        filas.append(f)
    return pd.DataFrame(filas)


def analizar(m1s, t0=None, salida="apertura_ny_resultados"):
    t0 = t0 or time.time()
    ini = max(d.index[0] for d in m1s.values())
    fin = min(d.index[-1] for d in m1s.values())
    dias = pd.bdate_range(ini.tz_localize(None).normalize() + pd.Timedelta(days=1),
                          fin.tz_localize(None).normalize() - pd.Timedelta(days=1))
    dias = dias[~(((dias.month == 12) & (dias.day == 25)) | ((dias.month == 1) & (dias.day == 1)))]
    P = {m: matriz(d, dias) for m, d in m1s.items()}
    corte = len(dias) * 2 // 3
    A, B = juzgar(reglas_a(P, corte)), juzgar(reglas_b(P, corte))
    rng = np.random.default_rng(7)
    pa, pb, maxa, maxb = [], [], [], []
    for _ in range(N_PLACEBO):
        x = juzgar(reglas_a(P, corte, rng.choice([-1, 1], len(dias))))
        pa.append(resumen(x)); maxa.append(x.pct_busqueda[x.nb >= 300].max())
        perm = np.r_[rng.permutation(corte), corte + rng.permutation(len(dias) - corte)]
        x = juzgar(reglas_b(P, corte, perm))
        pb.append(resumen(x)); maxb.append(x.pct_busqueda[x.nb >= 300].max())
    print(f"placebo listo {time.time() - t0:.0f}s", flush=True)

    def fila(nom, d, pl, mx):
        r = resumen(d)
        q = np.array(pl, float)
        return {"familia": nom, "reglas": len(d), "elegidas": r[0], "elegidas por azar (mediana, máx)": f"{np.median(q[:, 0]):.0f}, {q[:, 0].max():.0f}",
                "% medio al comprobar": r[1], "confirmadas": r[3], "confirmadas por azar (total de todas las veces)": int(q[:, 3].sum()),
                "mejor % en búsqueda (≥300 días)": d.pct_busqueda[d.nb >= 300].max(),
                "mejor % por azar (mediana, máx)": f"{np.median(mx):.1f}, {max(mx):.1f}"}
    res = pd.DataFrame([fila("A hora fija", A, pa, maxa), fila("B seguir/contradecir", B, pb, maxb)])
    T = pd.concat([A.assign(familia="A"), B.assign(familia="B")], ignore_index=True)
    T["hora_NY"] = T.entrada.map(hhmm)
    T["n_total"] = T.nb + T.nc
    T["pct_total"] = 100 * (T.gb + T.gc) / T.n_total.clip(lower=1)
    col = ["familia", "mercado", "hora_NY", "venc", "regla", "nb", "pct_busqueda", "nc", "pct_comprueba", "p_comprueba", "confirmada"]
    eleg = T[T.elegida].sort_values("p_busqueda")
    conf = T[T.confirmada].sort_values("pct_comprueba", ascending=False)
    # ¿cuántas reglas con muchos días aguantan niveles altos en LAS DOS partes?
    niv = pd.DataFrame([{"nivel": f"≥{x}% en búsqueda Y en comprobación",
                         "A": int(((A.nb >= 300) & (A.pct_busqueda >= x) & (A.pct_comprueba >= x)).sum()),
                         "B": int(((B.nb >= 100) & (B.pct_busqueda >= x) & (B.pct_comprueba >= x)).sum())} for x in (55, 57, 60, 65, 70)])
    nueve = A[(A.entrada.isin([540, 545, 550, 555, 560, 565, 570])) & A.venc.isin([5, 15, 30])].copy()
    nueve["hora_NY"] = nueve.entrada.map(hhmm)
    n9 = nueve.groupby("hora_NY", sort=False)[["pct_busqueda", "pct_comprueba"]].mean().reset_index()
    H = horarios_antes(m1s)
    tab = lambda d, f=".1f": d.to_markdown(index=False, floatfmt=f) if len(d) else "Ninguna."
    pctH = 100 * H["ganadas antes"].sum() / max(1, H["días antes"].sum()) if len(H) else float("nan")
    md = ["# Movimiento fijo en la apertura de Nueva York (8:00 a 11:00, hora de Nueva York)",
          f"Datos: {len(dias)} días hábiles, {dias[0]:%Y-%m-%d} → {dias[-1]:%Y-%m-%d}. Búsqueda hasta {dias[corte - 1]:%Y-%m-%d}; "
          f"comprobación después. Mercados: {', '.join(P)}. Equilibrio con pago 83%: {EQ:.1f}%.",
          "\n## Resumen\n", tab(res), "\n## Reglas que aguantan un % alto en las dos partes\n", tab(niv),
          "\n## Confirmadas\n", tab(conf[col].head(40), ".3f"),
          "\n## Elegidas en la búsqueda, ordenadas por fuerza (primeras 40)\n", tab(eleg[col].head(40), ".3f"),
          "\n## Hora fija entre 9:00 y 9:30: promedio de todos los mercados\n", tab(n9),
          "\n## Cuánto se mueve en los 5 min siguientes (contra el promedio de 8 a 11) y % de días que sube\n", tab(volatilidad(P)),
          "\n## Los 13 ⏰ de la app en los años anteriores a su búsqueda\n", tab(H),
          f"\nLos 13 juntos, antes de feb 2026: **{pctH:.1f}%** de {int(H['días antes'].sum()) if len(H) else 0} casos.",
          f"\nTiempo: {(time.time() - t0) / 60:.0f} min"]
    (SALIDA / f"{salida}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    eleg[col].to_csv(SALIDA / f"{salida}.csv", index=False, float_format="%.4f")
    print("\n".join(md), flush=True)
    return T


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 1460
    t0 = time.time()

    def baja(kv):
        try:
            return kv[0], bajar_1m(kv[1], dias)
        except Exception as e:
            print(f"SIN DATOS {kv[0]}: {e}", flush=True)
            return kv[0], None
    with ThreadPoolExecutor(10) as ex:
        m1s = {k: v for k, v in ex.map(baja, {**MERCADOS, **INDICES}.items()) if v is not None and len(v)}
    for m, d in m1s.items():
        print(f"{m}: {len(d)} velas {d.index[0]:%Y-%m-%d} → {d.index[-1]:%Y-%m-%d}", flush=True)
    print(f"descarga {time.time() - t0:.0f}s", flush=True)
    analizar(m1s, t0)


if __name__ == "__main__":
    main()
