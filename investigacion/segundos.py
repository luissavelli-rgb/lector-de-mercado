"""¿Lo que pasa en los SEGUNDOS antes de una señal dice cuáles van a ganar?

Para cada señal de las 4 estrategias probadas (⏰ Horarios, ⚡ Vela gigante, 🔄 Rebote 15m, 🧲 Rebote 30m),
300 días, 7 mercados, se bajan los ticks reales de Dukascopy (archivos por hora) alrededor de la señal y se miden:
- velas de 5 s / 10 s / 30 s / 1 min en los 5 minutos antes de entrar (impulso, rachas, rango, actividad, spread, rebote ya hecho)
- contexto de 1 min, 5 min, 15 min y 1 hora (para comparar lo de segundos con lo de marcos mayores)
- combinaciones "segundos vs marco mayor" (p. ej., los últimos 10 s van en contra pero la última hora va a favor)

Cada filtro = quedarse solo con las señales de un grupo (tercio de una medida, o una casilla de una combinación),
o quitar ese grupo. Método honesto, igual que antes:
- prueba = 2/3 primeros del tiempo, comprobación = 1/3 final que no se miró
- corrección por número de filtros probados (Bonferroni)
- placebo: los mismos filtros con los resultados barajados (cuántos "pasan" por pura suerte)
- entrada tarde: +10 s y +60 s
- pago 83% → punto de equilibrio 54.6%; empate = pérdida
Además, un modelo (gradient boosting) que mira todas las medidas juntas, para ver si una máquina encuentra algo
que las reglas simples no.

    python investigacion/segundos.py medir EUR/USD 300   (uno por mercado)
    python investigacion/segundos.py analizar 300
"""
import lzma
import struct
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from datos import MERCADOS  # noqa: E402
from historial import senales  # noqa: E402
from paper_trader import GRUPOS  # noqa: E402
from entrada import bajar_1m  # noqa: E402

PAGO = 0.83
EQUILIBRIO = 1 / (1 + PAGO)
CACHE = Path("datos_cache/ticks")
URL = "https://datafeed.dukascopy.com/datafeed/{sym}/{y:04d}/{m:02d}/{d:02d}/{h:02d}h_ticks.bi5"
SALIDA = Path("investigacion/segundos_resultados.md")
SALIDA_CSV = Path("investigacion/segundos_filtros.csv")
TODAS = "Las 4 juntas"
MS = 1000


# ---------------------------------------------------------------- ticks
def _bi5(sym, hora):
    """Archivo de ticks de una hora en datafeed.dukascopy.com (un intento: ese servidor limita mucho)."""
    url = URL.format(sym=sym, y=hora.year, m=hora.month - 1, d=hora.day, h=hora.hour)
    r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
    if r.status_code == 404:
        return np.zeros(0, np.int64), np.zeros(0), np.zeros(0)
    r.raise_for_status()
    if not r.content:
        return np.zeros(0, np.int64), np.zeros(0), np.zeros(0)
    crudo = lzma.decompress(r.content)
    n = len(crudo) // 20
    arr = np.frombuffer(crudo[:n * 20], dtype=">i4,>i4,>i4,>f4,>f4")
    t = int(hora.timestamp() * MS) + arr["f0"].astype(np.int64)
    return t, arr["f1"].astype(np.float64), arr["f2"].astype(np.float64)   # puntos enteros; se reescala luego


def _api(inst, hora, version):
    import dukascopy_python as duka
    kw = {"validate_instrument_name": False}
    if version:
        kw["version"] = version
    v = list(duka.fetch_ticks(inst, hora, hora + pd.Timedelta(minutes=59, seconds=59), **kw))
    t = np.array([int(x.timestamp.timestamp() * MS) for x in v], dtype=np.int64)
    return t, np.array([x.ask for x in v], float), np.array([x.bid for x in v], float)


def _baja_hora(inst, hora):
    sym = inst.replace("/", "")
    f = CACHE / sym / f"{hora:%Y%m%d%H}.npz"
    if f.exists():
        return True
    f.parent.mkdir(parents=True, exist_ok=True)
    fuentes = [lambda: _api(inst, hora, None), lambda: _bi5(sym, hora), lambda: _api(inst, hora, 2)]
    for intento in range(3):
        for fuente in fuentes:
            try:
                t, ask, bid = fuente()
                np.savez(f, t=t, ask=ask, bid=bid)
                return True
            except Exception:
                pass
        time.sleep(5 * (intento + 1))
    print("  sin ticks:", sym, hora, flush=True)
    return False


def ticks_de(inst, horas):
    sym = inst.replace("/", "")
    horas = sorted(set(horas))
    hechas = [0]
    t0 = time.time()

    def una(h):
        _baja_hora(inst, h)
        hechas[0] += 1
        if hechas[0] % 200 == 0:
            print(f"  {sym}: {hechas[0]}/{len(horas)} horas ({time.time() - t0:.0f} s)", flush=True)
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(una, horas))
    ts, asks, bids = [], [], []
    for h in horas:
        f = CACHE / sym / f"{h:%Y%m%d%H}.npz"
        if f.exists():
            z = np.load(f)
            ts.append(z["t"]); asks.append(z["ask"]); bids.append(z["bid"])
    if not ts:
        return np.zeros(0, np.int64), np.zeros(0), np.zeros(0)
    t, a, b = np.concatenate(ts), np.concatenate(asks), np.concatenate(bids)
    o = np.argsort(t, kind="stable")
    return t[o], a[o], b[o]


# ---------------------------------------------------------------- medidas
def _z(p, p0, n):
    return (p - p0) / sqrt(max(p0 * (1 - p0), 1e-9) / n) if n else 0.0


def _p_una_cola(z):
    return 0.5 * (1 - erf(z / sqrt(2)))


def medidas_mercado(mercado, inst, dias):
    m1 = bajar_1m(inst, dias)
    m5 = m1.resample("5min").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    pc = m5.close.shift(1)
    tr = np.maximum(m5.high - m5.low, np.maximum((m5.high - pc).abs(), (m5.low - pc).abs()))
    atr5 = tr.rolling(14, min_periods=14).mean()
    s = senales(m5, mercado)
    if not len(s):
        return []
    s = s[s.grupo.isin(GRUPOS)].copy()
    sym = inst.replace("/", "")
    horas = set()
    for r in s.itertuples():
        for t in (r.entrada - pd.Timedelta(minutes=6), r.entrada, r.entrada + pd.Timedelta(seconds=15)):
            horas.add(t.floor("h").to_pydatetime())
    t0 = time.time()
    m1o, m1c = m1.open, m1.close
    tt, ask, bid = ticks_de(inst, horas)
    print(f"{mercado}: {len(s)} señales, {len(horas)} horas de ticks, {len(tt):,} ticks ({time.time() - t0:.0f} s)", flush=True)
    if not len(tt):
        return []
    # escala de precio: los ticks vienen en puntos enteros
    ref = float(m1.close.median())
    # bi5 viene en puntos enteros y la API ya en precio: cada hora puede venir de una fuente distinta: se reescala tick a tick según su magnitud
    esc_tick = 10.0 ** np.round(np.log10(np.maximum(bid, 1e-12) / ref))
    bid, ask = bid / esc_tick, ask / esc_tick

    def ultimo(tms, max_viejo=60 * MS):
        """Índice del último tick ANTES de tms (o -1 si no hay uno reciente)."""
        i = np.searchsorted(tt, tms, side="left") - 1
        return i if i >= 0 and tms - tt[i] <= max_viejo else -1

    def precio(tms):
        i = ultimo(tms)
        return bid[i] if i >= 0 else np.nan

    filas = []
    for r in s.itertuples():
        a = atr5.get(r.vela, np.nan)
        if not a == a or a <= 0:
            continue
        d = 1 if r.dir == "CALL" else -1
        te = int(r.entrada.timestamp() * MS)
        p0 = precio(te)
        if p0 != p0:
            continue
        f = {"mercado": mercado, "grupo": r.grupo, "entrada": r.entrada, "gano_1m": r.gano}
        # salida: apertura de la vela de 1 min al vencer (= precio en ese instante, como en las otras pruebas)
        for k, nom, sal in ((0, "gano", r.vence), (10, "gano_10s", r.vence), (60, "gano_60s", r.vence + pd.Timedelta(minutes=1))):
            pe, ps = precio(te + k * MS), m1o.get(sal, np.nan)
            f[nom] = np.nan if (pe != pe or ps != ps) else float((ps - pe) * d > 0)
        # velas de 5 s: cierres cada 5 s durante los 5 min anteriores (61 puntos, del más reciente al más viejo)
        cierres = np.array([precio(te - k * 5 * MS) for k in range(61)])
        if np.isnan(cierres[:13]).any():
            continue
        cierres = pd.Series(cierres).ffill().to_numpy()
        for seg in (5, 10, 15, 30, 60, 120):
            f[f"s_mov{seg}s"] = (p0 - cierres[seg // 5]) * d / a
        dif = (cierres[:-1] - cierres[1:]) * d          # cambio de cada vela de 5 s, + = a favor
        # racha de velas de 5 s al final: + a favor, - en contra
        signo = np.sign(dif[0])
        racha = 0
        for x in dif:
            if signo != 0 and np.sign(x) == signo:
                racha += 1
            else:
                break
        f["s_racha5s"] = signo * racha
        f["s_favor_12x5s"] = float((dif[:12] > 0).mean())          # % de las 12 velas de 5 s del último min a favor
        dif10 = (cierres[:-2:2] - cierres[2::2]) * d                # velas de 10 s
        f["s_favor_6x10s"] = float((dif10[:6] > 0).mean())
        dif30 = (cierres[:-6:6] - cierres[6::6]) * d                # velas de 30 s
        f["s_favor_4x30s"] = float((dif30[:4] > 0).mean())
        f["s_acelera"] = ((p0 - cierres[6]) - (cierres[6] - cierres[12])) * d / a   # último 30 s vs 30 s anteriores
        i0 = np.searchsorted(tt, te, side="left")
        i60 = np.searchsorted(tt, te - 60 * MS, side="left")
        i300 = np.searchsorted(tt, te - 300 * MS, side="left")
        if i0 - i60 < 2:
            continue
        b60, b300 = bid[i60:i0], bid[i300:i0]
        f["s_rango60s"] = (b60.max() - b60.min()) / a
        f["s_actividad60s"] = (i0 - i60) / max((i60 - i300) / 4, 1)     # ticks último min vs promedio de los 4 anteriores
        rango = b300.max() - b300.min()
        f["s_lugar5min"] = ((p0 - b300.min()) / rango if d == 1 else (b300.max() - p0) / rango) if rango > 0 else 0.5
        f["s_rebote_hecho"] = ((p0 - b300.min()) if d == 1 else (b300.max() - p0)) / a   # cuánto ya regresó desde el extremo
        f["s_spread"] = (ask[i0 - 1] - bid[i0 - 1]) / a
        # contexto de marcos mayores (velas de 1 min BID)
        def m1_mov(mins):
            ini = r.entrada - pd.Timedelta(minutes=mins)
            fin = r.entrada - pd.Timedelta(minutes=1)
            if ini not in m1o.index or fin not in m1c.index:
                return np.nan
            return (m1c[fin] - m1o[ini]) * d / a
        f["c_mov1m"] = m1_mov(1)
        f["c_mov5m"] = m1_mov(5)
        f["c_mov15m"] = m1_mov(15)
        f["c_mov1h"] = m1_mov(60)
        f["c_mov4h"] = m1_mov(240)
        filas.append(f)
    return filas


# ---------------------------------------------------------------- filtros
def construir_filtros(df, entreno):
    """Devuelve lista de (nombre, tipo, máscara booleana sobre df)."""
    s_cols = [c for c in df.columns if c.startswith("s_")]
    c_cols = [c for c in df.columns if c.startswith("c_")]
    filtros = []
    for col in s_cols + c_cols:
        x = df[col]
        q = x[entreno].quantile([1 / 3, 2 / 3]).to_numpy()
        if not (q[0] < q[1]):
            # medida muy discreta: corta por el valor del medio
            q = np.array([x[entreno].median() - 1e-12, x[entreno].median() + 1e-12])
        tipo = "segundos" if col.startswith("s_") else "marco mayor"
        for nom, m in (("tercio bajo", x <= q[0]), ("tercio medio", (x > q[0]) & (x <= q[1])), ("tercio alto", x > q[1])):
            m = m & x.notna()
            filtros.append((f"{col} · solo {nom}", tipo, m))
            filtros.append((f"{col} · sin {nom}", tipo, ~m & x.notna()))
    pares_s = ["s_mov5s", "s_mov10s", "s_mov30s", "s_mov60s", "s_racha5s", "s_acelera"]
    for cs in pares_s:
        for cc in c_cols:
            a, b = df[cs] > 0, df[cc] > 0
            ok = df[cs].notna() & df[cc].notna()
            for ta, ma in (("a favor", a), ("en contra", ~a)):
                for tb, mb in (("a favor", b), ("en contra", ~b)):
                    m = ma & mb & ok
                    filtros.append((f"{cs} {ta} × {cc} {tb} · solo", "segundos × marco mayor", m))
                    filtros.append((f"{cs} {ta} × {cc} {tb} · sin", "segundos × marco mayor", ~m & ok))
    return filtros


def evaluar(df, filtros, entreno, prueba, gano_col="gano", grupos=None):
    grupos = grupos or (GRUPOS + [TODAS])
    filas = []
    for g in grupos:
        eng = df.grupo == g if g != TODAS else pd.Series(True, index=df.index)
        bt = df.loc[entreno & eng, gano_col].dropna()
        bp = df.loc[prueba & eng, gano_col].dropna()
        if len(bt) < 60:
            continue
        p0t, p0p = bt.mean(), bp.mean() if len(bp) else np.nan
        for nom, tipo, m in filtros:
            xt = df.loc[entreno & eng & m, gano_col].dropna()
            if len(xt) < 30 or len(xt) > 0.9 * len(bt):
                continue
            xp = df.loc[prueba & eng & m, gano_col].dropna()
            fila = {"grupo": g, "filtro": nom, "tipo": tipo, "n_entreno": len(xt), "base_entreno": 100 * p0t,
                    "acierto_entreno": 100 * xt.mean(), "z": _z(xt.mean(), p0t, len(xt)),
                    "n_prueba": len(xp), "base_prueba": 100 * p0p, "acierto_prueba": 100 * xp.mean() if len(xp) else np.nan,
                    "_mask": m, "_eng": eng}
            filas.append(fila)
    return pd.DataFrame(filas)


def ganancia100(serie):
    """Ganancia por cada 100 señales tomadas (unidades), pago 83%."""
    s = serie.dropna()
    return 100 * (s * (PAGO + 1) - 1).mean() if len(s) else np.nan


# ---------------------------------------------------------------- modelo
def modelo(df, entreno, prueba, cols, barajar=None):
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import roc_auc_score
    X = df[cols].copy()
    for g in GRUPOS:
        X[f"g_{g}"] = (df.grupo == g).astype(float)
    y = df["gano"]
    ok = y.notna()
    tr, te = entreno & ok, prueba & ok
    ytr = y[tr].to_numpy()
    if barajar is not None:
        ytr = barajar.permutation(ytr)
    clf = HistGradientBoostingClassifier(max_depth=3, learning_rate=0.03, max_iter=200, min_samples_leaf=80,
                                         l2_regularization=1.0, random_state=0)
    clf.fit(X[tr], ytr)
    p = clf.predict_proba(X[te])[:, 1]
    yte = y[te].to_numpy()
    auc = roc_auc_score(yte, p)
    # dentro de cada estrategia (así no cuenta que la máquina solo "aprenda" que ⏰ gana más)
    por = {}
    gte = df.loc[te, "grupo"].to_numpy()
    gtr = df.loc[tr, "grupo"].to_numpy()
    ptr = clf.predict_proba(X[tr])[:, 1]
    for g in GRUPOS:
        mg = gte == g
        if mg.sum() < 50 or len(set(yte[mg])) < 2:
            continue
        cg = np.quantile(ptr[gtr == g], 2 / 3)
        sg = mg & (p > cg)
        por[g] = (roc_auc_score(yte[mg], p[mg]), yte[mg].mean(), yte[sg].mean() if sg.any() else np.nan, int(sg.sum()))
    modelo.por_grupo = por
    # el tercio de señales con más probabilidad, dentro de cada estrategia (umbral fijado en entreno)
    pt = clf.predict_proba(X[tr])[:, 1]
    corte = np.quantile(pt, 2 / 3)
    sel = p > corte
    return auc, yte.mean(), yte[sel].mean() if sel.any() else np.nan, int(sel.sum()), len(yte)


# ---------------------------------------------------------------- principal
def medir(mercado, dias):
    """Paso 1 (un mercado por máquina, en paralelo): guarda las medidas de cada señal."""
    filas = medidas_mercado(mercado, MERCADOS[mercado], dias)
    Path("medidas").mkdir(exist_ok=True)
    pd.DataFrame(filas).to_pickle(f"medidas/{MERCADOS[mercado].replace('/', '')}.pkl")
    print(mercado, len(filas), "señales medidas")


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "medir":
        return medir(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 300)
    dias = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    filas = []
    for f in sorted(Path("medidas").glob("*.pkl")):
        x = pd.read_pickle(f)
        print(f.name, len(x), "señales")
        filas += x.to_dict("records")
    if not filas:
        raise SystemExit("No llegaron ticks de ningún mercado (¿Dukascopy bloqueado?)")
    df = pd.DataFrame(filas).sort_values("entrada").reset_index(drop=True)
    corte = df.entrada.min() + (df.entrada.max() - df.entrada.min()) * 2 / 3
    entreno, prueba = df.entrada < corte, df.entrada >= corte
    filtros = construir_filtros(df, entreno)
    res = evaluar(df, filtros, entreno, prueba)
    N = len(res)
    zcorr = -np.inf
    # z necesaria con Bonferroni (una cola, 5%)
    from statistics import NormalDist
    zcorr = NormalDist().inv_cdf(1 - 0.05 / max(N, 1))
    z_suelta = 2.33   # 1% una cola, sin corregir
    # comprobación, tarde, y ganancia
    extra = []
    for i in range(len(res)):
        m, eng = res["_mask"].iloc[i], res["_eng"].iloc[i]
        sel = prueba & eng & m
        extra.append({"prueba_10s": 100 * df.loc[sel, "gano_10s"].mean(), "prueba_60s": 100 * df.loc[sel, "gano_60s"].mean(),
                      "base_prueba_10s": 100 * df.loc[prueba & eng, "gano_10s"].mean(),
                      "gan100_prueba": ganancia100(df.loc[sel, "gano"]), "gan100_base_prueba": ganancia100(df.loc[prueba & eng, "gano"])})
    res = pd.concat([res.reset_index(drop=True), pd.DataFrame(extra)], axis=1)
    res["pasa_entreno"] = res.z >= zcorr
    res["pasa_todo"] = (res.pasa_entreno & (res.acierto_prueba > res.base_prueba) & (res.acierto_prueba > 100 * EQUILIBRIO)
                        & (res.prueba_10s > res.base_prueba_10s) & (res.n_prueba >= 30))
    # placebo: barajar resultados dentro de cada estrategia (solo en entreno)
    rng = np.random.default_rng(7)
    placebo = []
    for k in range(5):
        dfp = df.copy()
        for g in GRUPOS:
            sel = (dfp.grupo == g) & entreno
            dfp.loc[sel, "gano"] = rng.permutation(dfp.loc[sel, "gano"].to_numpy())
        rp = evaluar(dfp, filtros, entreno, prueba)
        placebo.append(((rp.z >= zcorr).sum(), (rp.z >= z_suelta).sum()))
    # réplica: de los que lucen bien en entreno (z ≥ 2.33 sin corregir), ¿cuántos mejoran en comprobación?
    sueltos = res[res.z >= z_suelta]
    replica = (sueltos.acierto_prueba > sueltos.base_prueba).mean() if len(sueltos) else np.nan
    # modelo
    cols = [c for c in df.columns if c.startswith(("s_", "c_"))]
    try:
        auc_s, _, top_s, n_top_s, _ = modelo(df, entreno, prueba, [c for c in cols if c.startswith("s_")])
        por_s = modelo.por_grupo
        auc_c, _, top_c, n_top_c, _ = modelo(df, entreno, prueba, [c for c in cols if c.startswith("c_")])
        por_c = modelo.por_grupo
        auc, base_m, top_m, n_top, n_te = modelo(df, entreno, prueba, cols)
        por_t = modelo.por_grupo
        auc_p = np.mean([modelo(df, entreno, prueba, cols, barajar=np.random.default_rng(i))[0] for i in range(5)])
        ml = (auc, base_m, top_m, n_top, n_te, auc_c, top_c, n_top_c, auc_p, auc_s, top_s, n_top_s, por_s, por_c, por_t)
    except Exception as e:
        print("modelo falló:", e)
        ml = None

    # ------------------------------------------------ informe
    out = ["# ¿Los segundos antes de la señal dicen cuáles ganan? · 4 estrategias probadas", "",
           f"{dias} días, {df.mercado.nunique()} mercados, ticks reales de Dukascopy (BID). {len(df):,} señales con ticks completos "
           f"(prueba: {int(entreno.sum()):,} hasta {corte:%d %b %Y}, comprobación: {int(prueba.sum()):,} después). "
           f"Salida = apertura de la vela de 1 min al vencer (en +10 s se usa la misma salida). Pago {int(PAGO * 100)}% → equilibrio {100 * EQUILIBRIO:.1f}%. Empate = pérdida.", "",
           "## Sin filtro (punto de partida)", "",
           "| Estrategia | Prueba | Comprobación | Comprob. +10 s | Comprob. +60 s | Comprob. (velas 1 min, como el registro) |",
           "|---|---|---|---|---|---|"]
    for g in GRUPOS + [TODAS]:
        eng = df.grupo == g if g != TODAS else pd.Series(True, index=df.index)
        def pc(col, sel):
            x = df.loc[sel & eng, col].dropna().astype(float)
            return f"{100 * x.mean():.1f}% ({len(x)})" if len(x) else "—"
        out.append(f"| {g} | {pc('gano', entreno)} | {pc('gano', prueba)} | {pc('gano_10s', prueba)} | {pc('gano_60s', prueba)} | {pc('gano_1m', prueba)} |")
    out += ["", "## Filtros probados", "",
            f"- {N:,} filtros (medida × tercio × estrategia, y combinaciones segundos × marco mayor; cada uno como 'solo' y como 'sin').",
            f"- Para pasar en la prueba hace falta z ≥ {zcorr:.2f} (corregido por {N:,} filtros).",
            f"- **Pasan en la prueba: {int(res.pasa_entreno.sum())}** · placebo (resultados barajados, 5 veces): "
            + ", ".join(str(int(a)) for a, _ in placebo) + ".",
            f"- **Pasan todo** (prueba corregida + mejor que sin filtro en comprobación + sobre {100 * EQUILIBRIO:.1f}% + sigue mejor entrando 10 s tarde): "
            f"**{int(res.pasa_todo.sum())}**.",
            f"- Sin corregir (z ≥ 2.33): {len(sueltos)} filtros lucen bien en la prueba · placebo: "
            + ", ".join(str(int(b)) for _, b in placebo) + f". De esos {len(sueltos)}, {100 * replica:.0f}% mejoran también en comprobación "
            "(si no hubiera nada real, sería ~50%).", ""]
    for tipo in ["segundos", "marco mayor", "segundos × marco mayor"]:
        r = res[res.tipo == tipo]
        rs = r[r.z >= z_suelta]
        rep = (rs.acierto_prueba > rs.base_prueba).mean() if len(rs) else np.nan
        mejora = (r.acierto_prueba - r.base_prueba)
        out.append(f"- {tipo}: {len(r):,} filtros, {len(rs)} lucen bien sin corregir, de esos {100 * rep:.0f}% repiten" if len(rs) else
                   f"- {tipo}: {len(r):,} filtros, ninguno luce bien sin corregir")
    out += ["", "### Los 25 mejores en la prueba (y qué pasó después)", "",
            "| Estrategia | Filtro | Prueba | Comprob. (base) | +10 s (base) | +60 s | Ganancia /100 comprob. (base) | ¿Pasa todo? |",
            "|---|---|---|---|---|---|---|---|"]
    for r in res.sort_values("z", ascending=False).head(25).itertuples():
        out.append(f"| {r.grupo} | {r.filtro} | {r.acierto_entreno:.1f}% ({r.n_entreno}) z={r.z:.1f} | "
                   f"{r.acierto_prueba:.1f}% ({r.n_prueba}) ({r.base_prueba:.1f}) | {r.prueba_10s:.1f}% ({r.base_prueba_10s:.1f}) | "
                   f"{r.prueba_60s:.1f}% | {r.gan100_prueba:+.1f} ({r.gan100_base_prueba:+.1f}) | {'✅' if r.pasa_todo else '—'} |")
    if ml:
        auc, base_m, top_m, n_top, n_te, auc_c, top_c, n_top_c, auc_p, auc_s, top_s, n_top_s, por_s, por_c, por_t = ml
        out += ["", "## Una máquina mirando todo junto (gradient boosting)", "",
                "Aprende con la prueba (todas las medidas de segundos + marcos mayores + estrategia) y se juzga en comprobación. "
                "AUC 0.50 = no distingue ganadoras de perdedoras; 0.55 ya sería algo; 0.60+ sería fuerte.", "",
                f"- Con segundos + marcos mayores: AUC **{auc:.3f}**; el tercio que más le gusta gana **{100 * top_m:.1f}%** ({n_top}) vs {100 * base_m:.1f}% todas ({n_te}).",
                f"- Solo marcos mayores (sin segundos): AUC {auc_c:.3f}; su tercio favorito gana {100 * top_c:.1f}% ({n_top_c}).",
                f"- Solo segundos: AUC {auc_s:.3f}; su tercio favorito gana {100 * top_s:.1f}% ({n_top_s}).",
                f"- Placebo (aprende con resultados barajados): AUC {auc_p:.3f}.", "",
                "Dentro de cada estrategia (lo que importa: ¿ayuda a elegir CUÁLES señales de una misma estrategia tomar?). "
                "Cada celda: AUC · acierto del tercio favorito (n) vs todas.", "",
                "| Estrategia | Solo segundos | Solo marcos mayores | Todo junto |", "|---|---|---|---|"]
        for g in GRUPOS:
            def celda(por):
                if g not in por:
                    return "—"
                a_, b_, t_, n_ = por[g]
                return f"{a_:.3f} · {100 * t_:.1f}% ({n_}) vs {100 * b_:.1f}%"
            out.append(f"| {g} | {celda(por_s)} | {celda(por_c)} | {celda(por_t)} |")
    out.append("")
    SALIDA.write_text("\n".join(out) + "\n", encoding="utf-8")
    res.drop(columns=["_mask", "_eng"]).sort_values("z", ascending=False).round(3).to_csv(SALIDA_CSV, index=False)
    print("\n".join(out))


if __name__ == "__main__":
    main()
