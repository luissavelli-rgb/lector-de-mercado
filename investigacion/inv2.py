"""Investigación amplia: hora del día, aperturas, picos tipo noticia, tendencia, estiramientos, sesión previa.
Cada regla se prueba en las dos direcciones (seguir / ir en contra). Entreno = 2/3 primeros, prueba = 1/3 final.
Empate = pérdida. Casos que no se pisan."""
import sys, glob, os
import numpy as np
import pandas as pd

VENC = {5: 1, 10: 2, 15: 3, 30: 6, 60: 12}
EQ = 100 / 1.85


def wlb(g, n, z=1.645):
    if n == 0:
        return 0.0
    p = g / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    m = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return 100 * (c - m)


def cargar(ruta):
    df = pd.read_csv(ruta, index_col=0)
    df.index = pd.to_datetime(df.index, utc=True)
    return df[["open", "high", "low", "close"]].astype(float)


def evaluar(c, idx, d, k, corte, mes):
    """idx: índices de señal ordenados; d: dirección ±1. Devuelve dict de conteos."""
    n = len(c)
    out = {"ge": 0, "ne": 0, "gp": 0, "np": 0, "meses": {}}
    ultimo = -10 ** 9
    for i, di in zip(idx, d):
        if i - ultimo < k or i + k >= n:
            continue
        ultimo = i
        g = (c[i + k] - c[i]) * di > 0
        if i < corte:
            out["ge"] += g; out["ne"] += 1
        else:
            out["gp"] += g; out["np"] += 1
        m = mes[i]
        a = out["meses"].setdefault(m, [0, 0]); a[0] += g; a[1] += 1
    return out


def reglas(df):
    """Devuelve lista de (familia, nombre, idx, dir) con dir = 'seguir' por defecto (+1/-1)."""
    o, h, l, c = (df[x].values for x in ("open", "high", "low", "close"))
    n = len(df)
    t = df.index
    R = []
    tr = np.maximum(h - l, np.maximum(abs(h - np.r_[c[0], c[:-1]]), abs(l - np.r_[c[0], c[:-1]])))
    atr = pd.Series(tr).rolling(14, min_periods=14).mean().shift(1).values   # solo pasado
    hora = t.hour.values; minuto = t.minute.values; dow = t.dayofweek.values
    activo = (hora >= 6) & (hora < 21)

    # 1) hora del día (slots de 5 min) — dirección se elige en entreno más abajo (dir=+1 aquí)
    slot = hora * 12 + minuto // 5
    for s in np.unique(slot[activo]):
        idx = np.where(slot == s)[0]
        R.append(("hora", f"{s // 12:02d}:{(s % 12) * 5:02d}UTC", idx, np.ones(len(idx))))
    # 1b) día de semana × hora en punto
    for dd in range(5):
        for hh in range(6, 21):
            idx = np.where((dow == dd) & (hora == hh) & (minuto == 0))[0]
            R.append(("dia_hora", f"d{dd}_{hh:02d}UTC", idx, np.ones(len(idx))))

    # 2) aperturas (hora local real con horario de verano)
    lon = t.tz_convert("Europe/London"); ny = t.tz_convert("America/New_York")
    aper = {"Londres08": (lon.hour.values == 8) & (lon.minute.values == 0),
            "NY0800": (ny.hour.values == 8) & (ny.minute.values == 0),
            "NY0930": (ny.hour.values == 9) & (ny.minute.values == 30)}
    for nom, m0 in aper.items():
        inicios = np.where(m0)[0]
        for w in (3, 6):      # primeros 15 / 30 min
            idx, d = [], []
            for i0 in inicios:
                i = i0 + w - 1
                if i >= n:
                    continue
                mov = c[i] - o[i0]
                if mov == 0 or np.isnan(atr[i]):
                    continue
                idx.append(i); d.append(np.sign(mov))
            R.append(("apertura", f"{nom}_primeros{w * 5}m", np.array(idx), np.array(d)))
            # sólo si el primer movimiento fue grande (>1 ATR)
            idx2 = [i for i, dd_ in zip(idx, d) if abs(c[i] - o[i - w + 1]) > atr[i]]
            d2 = [dd_ for i, dd_ in zip(idx, d) if abs(c[i] - o[i - w + 1]) > atr[i]]
            R.append(("apertura", f"{nom}_primeros{w * 5}m_grande", np.array(idx2), np.array(d2)))
        # ruptura del rango de los primeros 30 min, en las 2 h siguientes (primera ruptura)
        idx, d = [], []
        for i0 in inicios:
            if i0 + 30 >= n:
                continue
            hi, lo = h[i0:i0 + 6].max(), l[i0:i0 + 6].min()
            for i in range(i0 + 6, i0 + 30):
                if c[i] > hi:
                    idx.append(i); d.append(1); break
                if c[i] < lo:
                    idx.append(i); d.append(-1); break
        R.append(("apertura", f"{nom}_ruptura_rango30m", np.array(idx), np.array(d)))

    # 3) picos tipo noticia: vela de 5 min enorme
    cuerpo = c - o
    for mult in (2.5, 3.5, 5):
        idx = np.where(activo & (abs(cuerpo) > mult * atr))[0]
        R.append(("pico", f"vela>{mult}ATR", idx, np.sign(cuerpo[idx])))
    # pico a las :30 o :00 de NY 8:30 (datos de EE. UU.)
    m830 = (ny.hour.values == 8) & (ny.minute.values == 30)
    idx = np.where(m830 & (abs(cuerpo) > 1.5 * atr))[0]
    R.append(("pico", "NY0830_vela>1.5ATR", idx, np.sign(cuerpo[idx])))

    # 4) tendencia
    cs = pd.Series(c)
    e48 = cs.ewm(span=48).mean().values; e240 = cs.ewm(span=240).mean().values
    r12 = c - np.r_[np.full(12, np.nan), c[:-12]]
    r48 = c - np.r_[np.full(48, np.nan), c[:-48]]
    cada = (minuto % 15 == 0) & activo
    up = (c > e48) & (e48 > e240) & (r12 > 0)
    dn = (c < e48) & (e48 < e240) & (r12 < 0)
    idx = np.where(cada & (up | dn))[0]
    R.append(("tendencia", "ema48>ema240+mom1h", idx, np.where(up[idx], 1, -1)))
    for nom_r, rr in (("mom1h", r12), ("mom4h", r48)):
        for umbral in (1, 3):
            ok = cada & (abs(rr) > umbral * atr)
            idx = np.where(ok)[0]
            R.append(("tendencia", f"{nom_r}>{umbral}ATR", idx, np.sign(rr[idx])))
    # tendencia diaria: precio vs cierre de ayer a cada hora
    dia = t.normalize()
    cierre_dia = pd.Series(c, index=t).groupby(dia).last()
    ayer = cierre_dia.shift(1).reindex(dia).values
    hoy_ab = pd.Series(o, index=t).groupby(dia).first().reindex(dia).values
    ok = activo & (minuto == 0) & ~np.isnan(ayer)
    idx = np.where(ok)[0]
    R.append(("tendencia", "vs_cierre_ayer", idx, np.sign(c[idx] - ayer[idx])))
    idx = np.where(activo & (minuto == 0))[0]
    R.append(("tendencia", "vs_apertura_dia", idx, np.sign(c[idx] - hoy_ab[idx])))

    # 5) estiramientos
    delta = np.diff(c, prepend=c[0])
    up_ = pd.Series(np.maximum(delta, 0)).ewm(alpha=1 / 14).mean()
    dn_ = pd.Series(np.maximum(-delta, 0)).ewm(alpha=1 / 14).mean()
    rsi = (100 - 100 / (1 + up_ / dn_.replace(0, np.nan))).values
    for a, b in ((25, 75), (15, 85)):
        idx = np.where(activo & ((rsi < a) | (rsi > b)))[0]
        R.append(("estirado", f"rsi<{a}|>{b}", idx, np.where(rsi[idx] > 50, 1, -1)))
    sgn = np.sign(cuerpo)
    racha = np.zeros(n)
    for i in range(1, n):
        racha[i] = racha[i - 1] + sgn[i] if sgn[i] == np.sign(racha[i - 1]) or racha[i - 1] == 0 else sgn[i]
    for r in (5, 7):
        idx = np.where(activo & (abs(racha) == r))[0]
        R.append(("estirado", f"racha{r}velas", idx, np.sign(racha[idx])))
    dist = (c - e48) / atr
    for z in (3, 5):
        idx = np.where(activo & (abs(dist) > z))[0]
        R.append(("estirado", f"lejos_ema48>{z}ATR", idx, np.sign(dist[idx])))
    # rango del día ya muy grande (> 1.5x promedio de 10 días) -> ¿sigue o se agota?
    rango_d = pd.Series(h, index=t).groupby(dia).max() - pd.Series(l, index=t).groupby(dia).min()
    prom = rango_d.rolling(10).mean().shift(1).reindex(dia).values
    hi_hoy = pd.Series(h, index=t).groupby(dia).cummax().values
    lo_hoy = pd.Series(l, index=t).groupby(dia).cummin().values
    ok = activo & (minuto == 0) & ((hi_hoy - lo_hoy) > 1.5 * prom)
    idx = np.where(ok)[0]
    R.append(("estirado", "dia_ya_1.5x_rango", idx, np.sign(c[idx] - hoy_ab[idx])))

    # 6) sesión previa
    asia_ret = {}
    s_c = pd.Series(c, index=t)
    for dd_, g in s_c.groupby(dia):
        a = g[g.index.hour < 7]
        if len(a) > 10:
            asia_ret[dd_] = a.iloc[-1] - a.iloc[0]
    ar = pd.Series(asia_ret).reindex(dia).values
    for hh, mm in ((7, 0), (8, 0), (12, 0), (13, 0)):
        idx = np.where((hora == hh) & (minuto == mm) & ~np.isnan(ar) & (ar != 0))[0]
        R.append(("previa", f"asia_dir@{hh:02d}UTC", idx, np.sign(ar[idx])))
    ayer_dir = (cierre_dia - pd.Series(o, index=t).groupby(dia).first()).shift(1).reindex(dia).values
    for hh in (7, 13):
        idx = np.where((hora == hh) & (minuto == 0) & ~np.isnan(ayer_dir) & (ayer_dir != 0))[0]
        R.append(("previa", f"ayer_dir@{hh:02d}UTC", idx, np.sign(ayer_dir[idx])))
    # mañana de Londres (07-12 UTC) -> tarde NY
    lon_ret = {}
    for dd_, g in s_c.groupby(dia):
        a = g[(g.index.hour >= 7) & (g.index.hour < 12)]
        if len(a) > 10:
            lon_ret[dd_] = a.iloc[-1] - a.iloc[0]
    lr = pd.Series(lon_ret).reindex(dia).values
    idx = np.where((hora == 12) & (minuto == 0) & ~np.isnan(lr) & (lr != 0))[0]
    R.append(("previa", "londres_dir@12UTC", idx, np.sign(lr[idx])))
    return R


def investigar_mercado(nombre, df):
    c = df.close.values
    corte = int(len(df) * 2 / 3)
    mes = df.index.strftime("%Y-%m").values
    filas = []
    for fam, nom, idx, d in reglas(df):
        idx = np.asarray(idx, dtype=int); d = np.asarray(d, dtype=float)
        if len(idx) < 20:
            continue
        orden = np.argsort(idx); idx, d = idx[orden], d[orden]
        for mins, k in VENC.items():
            r = evaluar(c, idx, d, k, corte, mes)
            if r["ne"] < 20:
                continue
            # la dirección (seguir o en contra) se elige SOLO con entreno
            we = r["ge"] / r["ne"]
            sentido = 1 if we >= 0.5 else -1
            if sentido == 1:
                ge, gp = r["ge"], r["gp"]
                meses = {m: v[0] / v[1] for m, v in r["meses"].items()}
            else:   # ir en contra: ganar = que el precio vaya al revés (empates siguen siendo pérdida)
                rr = evaluar(c, idx, -d, k, corte, mes)
                ge, gp = rr["ge"], rr["gp"]
                meses = {m: v[0] / v[1] for m, v in rr["meses"].items()}
            filas.append({"mercado": nombre, "familia": fam, "regla": nom, "min": mins,
                          "sentido": "seguir" if sentido == 1 else "contra",
                          "n_ent": r["ne"], "win_ent": 100 * ge / r["ne"],
                          "n_pru": r["np"], "win_pru": 100 * gp / r["np"] if r["np"] else np.nan,
                          "lb_pru": wlb(gp, r["np"]),
                          "meses_buenos": sum(v > EQ / 100 for v in meses.values()), "meses": len(meses)})
    return pd.DataFrame(filas)


if __name__ == "__main__":
    carpeta = sys.argv[1]
    sal = []
    for f in sorted(glob.glob(os.path.join(carpeta, "velas5m_*.csv"))):
        nom = os.path.basename(f)[8:-4]
        df = cargar(f)
        t = investigar_mercado(nom, df)
        sal.append(t)
        print(nom, len(t), flush=True)
    todo = pd.concat(sal, ignore_index=True)
    todo.to_csv(os.path.join(sys.argv[2], "inv2_resultados.csv"), index=False)
