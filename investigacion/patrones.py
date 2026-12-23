"""Búsqueda amplia de patrones que se repiten (investigación del 17 dic 2026).

Pregunta: con todos los datos, ¿qué movimiento a 1, 5 o 15 minutos se repite la mayoría de las veces,
como la ⚡ vela gigante? Se prueba de forma honesta:

- Datos: velas de 1 min de Dukascopy (BID), ~9 meses, 7 mercados reales. Las velas de 5 y 15 min se
  arman con las de 1 min.
- Familias de patrones (cada una en 1, 5 y 15 min, a favor Y en contra del movimiento):
  vela grande (>1.5/2/2.5/3 ATR), racha de 3-6 velas del mismo color, cierre fuera de Bollinger
  (2/2.5/3 desviaciones), mecha de rechazo, RSI extremo, rompe el máx/mín de 20 y 60 velas.
- Vencimientos: 1m → 1, 2, 3, 5 min · 5m → 5, 10, 15 min · 15m → 15, 30 min. Empate = pérdida.
- Sesiones: todo el día, Tokio, Londres, Londres+NY, NY tarde (sin 20-24 UTC: el spread del cambio de día
  crea % falsos).
- Se ELIGE con los primeros 2/3 de los días (entreno) y se COMPRUEBA una sola vez con el último 1/3 (prueba).
- Placebo: el mismo proceso con los resultados desplazados en el tiempo (5 veces) → cuántas reglas
  "pasan" por pura suerte con tantas pruebas.
- Realismo: se repite cada regla entrando 1 minuto TARDE (lo que tarda una persona en abrir Exnova).
- Para que cuente: entreno ≥55%, límite bajo >50%, ≥300 casos; prueba > equilibrio (54.1% con pago 85%),
  límite bajo de prueba >50% corregido por cuántas reglas pasaron el entreno; y con 1 min de retraso
  sigue > 52%.

Uso: python investigacion/patrones.py [dias]   (escribe investigacion/patrones_resultados.csv y .md)
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

try:
    import dukascopy_python as duka
except ImportError:  # sin red: solo para pruebas con datos de cache
    duka = None

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from datos import MERCADOS  # noqa: E402

SALIDA = Path(__file__).resolve().parent
CACHE = RAIZ / "datos_cache"
EQ = 100 / 1.85
TF_VENC = {1: (1, 2, 3, 5), 5: (5, 10, 15), 15: (15, 30)}
SESIONES = {"todo el día (0-20 UTC)": (0, 20), "Tokio (0-6)": (0, 6), "Londres (7-12)": (7, 12),
            "Londres+NY (12-16)": (12, 16), "NY tarde (16-20)": (16, 20)}
DESPLAZA = (997, 2311, 4513, 7919, 12007)


# ---------------------------------------------------------------- datos
def bajar_1m(inst, dias, lado="BID"):
    CACHE.mkdir(exist_ok=True)
    f = CACHE / f"m1_{inst.replace('/', '')}_{dias}{'' if lado == 'BID' else '_' + lado}.pkl"
    if f.exists():
        return pd.read_pickle(f)
    hasta = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    partes = []
    for k in range(0, dias, 10):
        fin = hasta - timedelta(days=k)
        ini = fin - timedelta(days=min(10, dias - k))
        for intento in range(4):
            try:
                v = duka.fetch_candles(instrument=inst, interval=1, time_unit=duka.TimeUnit.MINUTE,
                                       offer_side=getattr(duka.OfferSide, lado), start=ini, end=fin, validate_instrument_name=False)
                df = duka.to_dataframe(v)
                if not df.empty:
                    df.index = pd.to_datetime(df.index, utc=True)
                    partes.append(df[["open", "high", "low", "close"]].astype(float))
                break
            except Exception as e:
                print("  reintento", inst, k, e, flush=True)
                time.sleep(5 * (intento + 1))
    df = pd.concat(partes).sort_index()
    df = df[~df.index.duplicated()]
    df.to_pickle(f)
    return df


def armar(m1, tf):
    if tf == 1:
        d = m1.copy()
    else:
        d = m1.resample(f"{tf}min").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        cuenta = m1.close.resample(f"{tf}min").count()
        d = d[cuenta.reindex(d.index) >= tf * 0.6]
    d = d[d.high >= d.low]
    o, h, l, c = d.open, d.high, d.low, d.close
    pc = c.shift(1)
    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    d["atr"] = tr.rolling(14).mean().shift(1)          # ATR de las velas anteriores
    color = np.sign(c - o)
    d["color"] = color
    rango = (h - l).replace(0, np.nan)
    d["cuerpo"] = (c - o) / d.atr
    d["mov"] = (c - pc) / d.atr
    m20, s20 = c.rolling(20).mean(), c.rolling(20).std()
    d["z"] = (c - m20) / s20
    dif = c.diff()
    sube = dif.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    baja = (-dif.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    d["rsi"] = 100 - 100 / (1 + sube / baja.replace(0, np.nan))
    d["mecha_ab"] = (np.minimum(o, c) - l) / rango
    d["mecha_ar"] = (h - np.maximum(o, c)) / rango
    d["rango_atr"] = (h - l) / d.atr
    for n in (3, 4, 5, 6):
        d[f"racha{n}"] = color.rolling(n).sum()
    for n in (20, 60):
        d[f"max{n}"] = h.shift(1).rolling(n).max()
        d[f"min{n}"] = l.shift(1).rolling(n).min()
    return d.dropna(subset=["atr", "z"])


def senales(d):
    """Señal +1 (el movimiento fue hacia arriba) / -1 (hacia abajo). 'a favor' sigue la señal, 'en contra' la contradice."""
    c = d.close
    S = {}
    for k in (1.5, 2, 2.5, 3):
        S[f"vela grande >{k} ATR"] = np.where(d.cuerpo > k, 1, np.where(d.cuerpo < -k, -1, 0))
    for n in (3, 4, 5, 6):
        r = d[f"racha{n}"]
        S[f"racha de {n} velas"] = np.where(r == n, 1, np.where(r == -n, -1, 0))
    for k in (2, 2.5, 3):
        S[f"cierra fuera de Bollinger {k}σ"] = np.where(d.z > k, 1, np.where(d.z < -k, -1, 0))
    S["mecha de rechazo (≥60%, vela >1 ATR)"] = np.where((d.rango_atr > 1) & (d.mecha_ar >= .6), 1,
                                                       np.where((d.rango_atr > 1) & (d.mecha_ab >= .6), -1, 0))
    S["RSI extremo (>80 / <20)"] = np.where(d.rsi > 80, 1, np.where(d.rsi < 20, -1, 0))
    for n in (20, 60):
        S[f"rompe máx/mín de {n} velas"] = np.where(c > d[f"max{n}"], 1, np.where(c < d[f"min{n}"], -1, 0))
    return {k: np.asarray(v, dtype=np.int8) for k, v in S.items()}


def precio_en(p1, tiempos):
    """Precio (cierre de 1 min) en cada instante; NaN si no hay vela en ±2 min."""
    v = p1.reindex(tiempos, method="ffill", tolerance=pd.Timedelta(minutes=2))
    return v.to_numpy()


def no_solapa(mins, venc):
    out, ultimo = [], -10 ** 12
    for j, t in enumerate(mins):
        if t - ultimo >= venc:
            out.append(j)
            ultimo = t
    return np.array(out, dtype=np.int64)


# ---------------------------------------------------------------- prueba
def wlb(g, n, z=1.645):
    if n == 0:
        return 0.0
    p = g / n
    return 100 * (p + z * z / (2 * n) - z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def correr(m1s, corte):
    filas = {}
    mapa = {}  # comportamiento base: ¿la siguiente vela sigue el color?
    for merc, m1 in m1s.items():
        p1 = m1.close.copy()
        p1.index = p1.index + pd.Timedelta(minutes=1)        # precio al CIERRE de cada vela de 1 min
        for tf, vencs in TF_VENC.items():
            d = armar(m1, tf)
            cierre = d.index + pd.Timedelta(minutes=tf)
            hora = cierre.hour.to_numpy()
            mes = cierre.strftime("%Y-%m").to_numpy()
            mins = ((cierre - pd.Timestamp("2000-01-01", tz="UTC")) // pd.Timedelta(minutes=1)).to_numpy().astype(np.int64)
            entreno = (cierre < corte)
            p0 = precio_en(p1, cierre)
            p0d = precio_en(p1, cierre + pd.Timedelta(minutes=1))
            # mapa base: siguiente vela del mismo color
            col = d.color.to_numpy()
            sig_col = np.r_[col[1:], 0]
            for sn, (h0, h1) in SESIONES.items():
                ok = (hora >= h0) & (hora < h1) & (col != 0) & (sig_col != 0)
                a = mapa.setdefault((tf, sn), [0, 0])
                a[0] += int((col[ok] == sig_col[ok]).sum()); a[1] += int(ok.sum())
            S = senales(d)
            for venc in vencs:
                pv = precio_en(p1, cierre + pd.Timedelta(minutes=venc))
                pvd = precio_en(p1, cierre + pd.Timedelta(minutes=venc + 1))
                fut = pv - p0
                futd = pvd - p0d
                placebos = [np.roll(fut, s) for s in DESPLAZA]
                for nom, sig in S.items():
                    for sn, (h0, h1) in SESIONES.items():
                        cand = np.flatnonzero((sig != 0) & (hora >= h0) & (hora < h1) & ~np.isnan(fut))
                        if not len(cand):
                            continue
                        ii = cand[no_solapa(mins[cand], venc)]
                        s = sig[ii].astype(float)
                        tr = entreno[ii]
                        for dire, signo in (("a favor", 1), ("en contra", -1)):
                            r = filas.setdefault((nom, tf, venc, sn, dire), {
                                "ge": 0, "ne": 0, "gp": 0, "np": 0, "gd": 0, "nd": 0,
                                "pl": [[0, 0, 0, 0] for _ in DESPLAZA], "meses": {}, "merc": {}})
                            gano = (fut[ii] * s * signo) > 0
                            r["ge"] += int(gano[tr].sum()); r["ne"] += int(tr.sum())
                            r["gp"] += int(gano[~tr].sum()); r["np"] += int((~tr).sum())
                            fd = futd[ii][~tr]
                            vd = ~np.isnan(fd)
                            r["gd"] += int(((fd[vd] * s[~tr][vd] * signo) > 0).sum()); r["nd"] += int(vd.sum())
                            for k, pf in enumerate(placebos):
                                x = pf[ii]
                                v = ~np.isnan(x)
                                g = (x * s * signo) > 0
                                r["pl"][k][0] += int(g[tr & v].sum()); r["pl"][k][1] += int((tr & v).sum())
                                r["pl"][k][2] += int(g[~tr & v].sum()); r["pl"][k][3] += int((~tr & v).sum())
                            for m_, g_ in zip(mes[ii], gano):
                                a = r["meses"].setdefault(m_, [0, 0]); a[0] += int(g_); a[1] += 1
                            a = r["merc"].setdefault(merc, [0, 0]); a[0] += int(gano.sum()); a[1] += len(ii)
            print(f"  {merc} {tf}m listo", flush=True)
    return filas, mapa


def tabla(filas):
    out = []
    for (nom, tf, venc, sn, dire), r in filas.items():
        mb = sum(1 for g, t in r["meses"].values() if t >= 20 and g / t > EQ / 100)
        mt = sum(1 for g, t in r["meses"].values() if t >= 20)
        out.append({
            "patron": nom, "vela": f"{tf}m", "vence": f"{venc} min", "sesion": sn, "operar": dire,
            "n_entreno": r["ne"], "pct_entreno": 100 * r["ge"] / r["ne"] if r["ne"] else np.nan,
            "lb_entreno": wlb(r["ge"], r["ne"]),
            "n_prueba": r["np"], "pct_prueba": 100 * r["gp"] / r["np"] if r["np"] else np.nan,
            "gp": r["gp"],
            "pct_prueba_tarde1m": 100 * r["gd"] / r["nd"] if r["nd"] else np.nan,
            "por_dia": round((r["ne"] + r["np"]) / max(1, len(r["meses"])) / 21.5, 1),
            "meses_sobre_eq": f"{mb}/{mt}",
            "por_mercado": " · ".join(f"{m.split(' ')[0]} {100 * g / t:.0f}%({t})" for m, (g, t) in r["merc"].items() if t),
            "_pl": r["pl"],
        })
    return pd.DataFrame(out)


def pasa_entreno(ne, pe, lbe):
    return (ne >= 300) & (pe >= 55) & (lbe > 50)


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 270
    t0 = time.time()
    with ThreadPoolExecutor(7) as ex:
        res = dict(zip(MERCADOS, ex.map(lambda i: bajar_1m(i, dias), MERCADOS.values())))
    for m, df in res.items():
        print(f"{m}: {len(df)} velas 1m {df.index[0]:%Y-%m-%d} → {df.index[-1]:%Y-%m-%d}", flush=True)
    print(f"descarga {time.time() - t0:.0f}s", flush=True)
    ini = max(df.index[0] for df in res.values())
    fin = min(df.index[-1] for df in res.values())
    corte = ini + (fin - ini) * 2 / 3
    filas, mapa = correr(res, corte)
    t = tabla(filas)

    # entreno
    t["pasa_entreno"] = pasa_entreno(t.n_entreno, t.pct_entreno, t.lb_entreno)
    k = max(1, int(t.pasa_entreno.sum()))
    z = NormalDist().inv_cdf(1 - 0.05 / k)            # corrección por haber elegido k reglas
    t["lb_prueba_corr"] = [wlb(g, n, z) for g, n in zip(t.gp, t.n_prueba)]
    t["pasa_todo"] = (t.pasa_entreno & (t.n_prueba >= 100) & (t.pct_prueba > EQ) & (t.lb_prueba_corr > 50)
                      & (t.pct_prueba_tarde1m > 52))
    # placebo
    pl_ent, pl_todo = [], []
    for j in range(len(DESPLAZA)):
        ge = np.array([p[j][0] for p in t._pl]); ne = np.array([p[j][1] for p in t._pl])
        gp = np.array([p[j][2] for p in t._pl]); np_ = np.array([p[j][3] for p in t._pl])
        pe = np.where(ne > 0, 100 * ge / np.maximum(ne, 1), 0)
        lbe = np.array([wlb(a, b) for a, b in zip(ge, ne)])
        pe_ok = pasa_entreno(ne, pe, lbe)
        kk = max(1, int(pe_ok.sum()))
        zz = NormalDist().inv_cdf(1 - 0.05 / kk)
        pp = np.where(np_ > 0, 100 * gp / np.maximum(np_, 1), 0)
        lbp = np.array([wlb(a, b, zz) for a, b in zip(gp, np_)])
        pl_ent.append(int(pe_ok.sum()))
        pl_todo.append(int((pe_ok & (np_ >= 100) & (pp > EQ) & (lbp > 50)).sum()))
    t = t.drop(columns=["_pl", "gp"])
    t.sort_values("pct_entreno", ascending=False).to_csv(SALIDA / "patrones_resultados.csv", index=False, float_format="%.2f")

    col = ["patron", "vela", "vence", "sesion", "operar", "n_entreno", "pct_entreno", "n_prueba", "pct_prueba",
           "pct_prueba_tarde1m", "por_dia", "meses_sobre_eq"]
    todo = t[t.pasa_todo].sort_values("pct_prueba", ascending=False)
    ent = t[t.pasa_entreno].sort_values("pct_entreno", ascending=False)
    mejor_p = t[(t.n_prueba >= 150)].sort_values("pct_prueba", ascending=False).head(20)
    mp = pd.DataFrame([{"vela": f"{tf}m", "sesion": sn, "siguiente vela del mismo color %": 100 * g / n, "casos": n}
                       for (tf, sn), (g, n) in mapa.items() if n])
    md = ["# Búsqueda amplia de patrones (1, 5 y 15 min)",
          f"Datos: {dias} días de velas de 1 min, 7 mercados ({ini:%Y-%m-%d} → {fin:%Y-%m-%d}); entreno hasta {corte:%Y-%m-%d}. "
          f"Reglas probadas: **{len(t)}**. Equilibrio con pago 85%: {EQ:.1f}%.",
          f"\n**Pasan el entreno:** {int(t.pasa_entreno.sum())} · **Pasan entreno, prueba y 1 min tarde:** {len(todo)}",
          f"\n**Placebo** (resultados desordenados, 5 veces): pasan entreno {pl_ent}, pasan todo {pl_todo}",
          "\n## Las que pasan todo\n", todo[col + ["por_mercado"]].to_markdown(index=False, floatfmt=".1f") if len(todo) else "Ninguna.",
          "\n## Las que pasan el entreno (¿se sostienen en prueba?)\n", ent[col].head(40).to_markdown(index=False, floatfmt=".1f") if len(ent) else "Ninguna.",
          "\n## Las 20 con más % en la prueba (≥150 casos) — ojo: elegir por la prueba es hacer trampa, solo para mirar\n",
          mejor_p[col + ["pasa_entreno"]].to_markdown(index=False, floatfmt=".1f"),
          "\n## Comportamiento base: ¿la siguiente vela repite el color?\n", mp.to_markdown(index=False, floatfmt=".1f"),
          f"\nTiempo total: {(time.time() - t0) / 60:.0f} min"]
    (SALIDA / "patrones_resultados.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
