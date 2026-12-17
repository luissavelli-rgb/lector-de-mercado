"""¿Hay un patrón de TENDENCIA a 15 min que se repita con un % alto? (investigación del 17 dic 2026)

- Datos: velas de 5 min de Dukascopy (BID), ~10 meses, 7 mercados reales.
- Cada regla entra al cierre de la vela de señal y vence 15 min después (3 velas). Empate = pérdida.
- Casos que no se pisan (uno cada 15 min como mínimo por mercado).
- Se ELIGE con los primeros 2/3 (entreno) y se COMPRUEBA una sola vez con el último 1/3 (prueba).
- Placebo: se repite TODO con los resultados desordenados (desplazados en el tiempo), para ver cuántas
  reglas "pasan" por pura suerte con tantas pruebas.
- Para que cuente: entreno ≥55% y límite bajo >50%, prueba > equilibrio (54.1% con pago 85%)
  y límite bajo de prueba >50%, con ≥100 casos en prueba.

Uso: python investigacion/tendencia15.py [dias]   (escribe investigacion/tendencia15_resultados.csv y .md)
"""
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from datos import MERCADOS, velas_5m   # noqa: E402

K = 3                      # 15 min
EQ = 100 / 1.85            # equilibrio con pago 85%
SALIDA = Path(__file__).resolve().parent


def wlb(g, n, z=1.645):
    if n == 0:
        return 0.0
    p = g / n
    return 100 * (p + z * z / (2 * n) - z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def bajar(inst, dias):
    hasta = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    partes = []
    for k in range(0, dias, 30):
        fin = hasta - timedelta(days=k)
        for intento in range(3):
            try:
                partes.append(velas_5m(inst, min(30, dias - k), hasta=fin))
                break
            except Exception as e:
                print("  reintento", inst, e)
                time.sleep(5)
    df = pd.concat(partes).sort_index()
    return df[~df.index.duplicated()]


def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()


def preparar(df):
    d = df.copy()
    o, h, l, c = d.open, d.high, d.low, d.close
    pc = c.shift(1)
    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    d["atr"] = tr.rolling(14).mean()
    d["e20"], d["e50"] = ema(c, 20), ema(c, 50)
    d["pend"] = d.e20 - d.e20.shift(6)
    # tendencia de 1 hora, solo con horas ya cerradas
    h1 = c.resample("1h").last().dropna()
    t1 = np.sign(ema(h1, 20) - ema(h1, 50)).shift(1)
    t1.index = t1.index + pd.Timedelta(hours=1)
    d["t1h"] = t1.reindex(d.index, method="ffill").fillna(0)
    d["t5"] = np.where((d.e20 > d.e50) & (d.pend > 0.3 * d.atr), 1, np.where((d.e20 < d.e50) & (d.pend < -0.3 * d.atr), -1, 0))
    d["max12"] = h.shift(1).rolling(12).max()
    d["min12"] = l.shift(1).rolling(12).min()
    d["mov3"] = (c - c.shift(3)) / d.atr
    d["verde"] = np.sign(c - o)
    d["racha3"] = d.verde.rolling(3).sum()
    d["dist"] = (c - d.e20) / d.atr
    return d


def entradas(d):
    """Señal ±1 por vela para cada entrada (sin filtro de tendencia todavía)."""
    c, l, h = d.close, d.low, d.high
    up, dn = d.t5 == 1, d.t5 == -1
    E = {}
    E["E1 retroceso a EMA20 + vela a favor (la del app)"] = np.where(
        up & (l <= d.e20) & (c > d.e20) & (c > d.open), 1, np.where(dn & (h >= d.e20) & (c < d.e20) & (c < d.open), -1, 0))
    E["E2 toca EMA20 y cierra del lado de la tendencia"] = np.where(
        up & (l <= d.e20) & (c > d.e20), 1, np.where(dn & (h >= d.e20) & (c < d.e20), -1, 0))
    E["E3 rompe el máx/mín de la última hora"] = np.where(c > d.max12, 1, np.where(c < d.min12, -1, 0))
    E["E4 impulso: 15 min movió >1 ATR"] = np.where(d.mov3 > 1, 1, np.where(d.mov3 < -1, -1, 0))
    E["E5 impulso fuerte: 15 min movió >2 ATR"] = np.where(d.mov3 > 2, 1, np.where(d.mov3 < -2, -1, 0))
    E["E6 3 velas seguidas del mismo color"] = np.where(d.racha3 == 3, 1, np.where(d.racha3 == -3, -1, 0))
    E["E7 contra-tendencia: muy lejos de EMA20 (>2.5 ATR)"] = np.where(d.dist > 2.5, -1, np.where(d.dist < -2.5, 1, 0))
    E["E8 contra-tendencia: impulso >2 ATR se devuelve"] = np.where(d.mov3 > 2, -1, np.where(d.mov3 < -2, 1, 0))
    return E


FILTROS = {
    "sin filtro": lambda d, s: np.ones(len(d), bool),
    "a favor de tendencia 5m": lambda d, s: d.t5.to_numpy() == s,
    "a favor de tendencia 1h": lambda d, s: d.t1h.to_numpy() == s,
    "a favor de 5m y 1h": lambda d, s: (d.t5.to_numpy() == s) & (d.t1h.to_numpy() == s),
}
SESIONES = {  # horas UTC de la vela
    "todo el día (6-20 UTC)": (6, 20), "Tokio (0-6 UTC)": (0, 6), "Londres (7-12 UTC)": (7, 12),
    "Londres+NY (12-16 UTC)": (12, 16), "NY tarde (16-20 UTC)": (16, 20),
}


def casos(sig, ok, idx, n):
    """Índices sin solaparse y con vela de salida exactamente 15 min después."""
    out, ultimo = [], -10 ** 9
    for i in np.flatnonzero((sig != 0) & ok):
        if i - ultimo >= K and i + K < n and idx[i + K] - idx[i] == pd.Timedelta(minutes=15):
            out.append(i)
            ultimo = i
    return np.array(out, dtype=int)


def correr(datos, desplaza=0):
    """Devuelve DataFrame: una fila por regla (entrada × filtro × sesión), sumando los 7 mercados."""
    filas = {}
    for merc, d in datos.items():
        c = d.close.to_numpy()
        n = len(c)
        fut = np.r_[c[K:], [np.nan] * K] - c
        if desplaza:
            fut = np.roll(fut, desplaza)
        corte = d.index[int(n * 2 / 3)]
        hora = d.index.hour.to_numpy()
        mes = d.index.strftime("%Y-%m").to_numpy()
        for en, sig in entradas(d).items():
            for fn, f in FILTROS.items():
                if en.startswith(("E7", "E8")) and fn != "sin filtro":
                    continue
                okf = np.zeros(n, bool)
                for s in (1, -1):
                    okf |= f(d, s) & (sig == s) if not en.startswith(("E7", "E8")) else (sig == s)
                for sn, (h0, h1) in SESIONES.items():
                    ok = okf & (hora >= h0) & (hora < h1)
                    ii = casos(sig, ok, d.index, n)
                    if not len(ii):
                        continue
                    gano = (fut[ii] * sig[ii]) > 0
                    valido = ~np.isnan(fut[ii])
                    tr = (d.index[ii] < corte) & valido
                    te = (d.index[ii] >= corte) & valido
                    r = filas.setdefault((en, fn, sn), {"ge": 0, "ne": 0, "gp": 0, "np": 0, "meses": {}, "merc": {}})
                    r["ge"] += int(gano[tr].sum()); r["ne"] += int(tr.sum())
                    r["gp"] += int(gano[te].sum()); r["np"] += int(te.sum())
                    for m_, g_ in zip(mes[ii][valido], gano[valido]):
                        a = r["meses"].setdefault(m_, [0, 0]); a[0] += int(g_); a[1] += 1
                    a = r["merc"].setdefault(merc, [0, 0]); a[0] += int(gano[valido].sum()); a[1] += int(valido.sum())
    out = []
    for (en, fn, sn), r in filas.items():
        pe = 100 * r["ge"] / r["ne"] if r["ne"] else np.nan
        pp = 100 * r["gp"] / r["np"] if r["np"] else np.nan
        mb = sum(1 for g, t in r["meses"].values() if t >= 20 and g / t > .5)
        mt = sum(1 for g, t in r["meses"].values() if t >= 20)
        out.append({"entrada": en, "filtro": fn, "sesion": sn, "n_entreno": r["ne"], "pct_entreno": pe,
                    "lb_entreno": wlb(r["ge"], r["ne"]), "n_prueba": r["np"], "pct_prueba": pp,
                    "lb_prueba": wlb(r["gp"], r["np"]), "meses_buenos": f"{mb}/{mt}",
                    "por_mercado": " · ".join(f"{m.split(' ')[0]} {100 * g / t:.0f}%({t})" for m, (g, t) in r["merc"].items() if t)})
    return pd.DataFrame(out)


def pasa_entreno(t):
    return (t.pct_entreno >= 55) & (t.lb_entreno > 50) & (t.n_entreno >= 150)


def pasa_todo(t):
    return pasa_entreno(t) & (t.pct_prueba > EQ) & (t.lb_prueba > 50) & (t.n_prueba >= 100)


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    datos = {}
    for m, inst in MERCADOS.items():
        t0 = time.time()
        df = bajar(inst, dias)
        datos[m] = preparar(df).dropna(subset=["atr", "e50"])
        print(f"{m}: {len(df)} velas {df.index[0]:%Y-%m-%d} → {df.index[-1]:%Y-%m-%d} ({time.time() - t0:.0f}s)", flush=True)
    t = correr(datos)
    t.sort_values("lb_entreno", ascending=False).to_csv(SALIDA / "tendencia15_resultados.csv", index=False, float_format="%.2f")
    placebos = []
    for k, desp in enumerate((997, 2311, 4513, 7919, 12007)):
        p = correr(datos, desplaza=desp)
        placebos.append((int(pasa_entreno(p).sum()), int(pasa_todo(p).sum())))
    reglas_n = len(t)
    ent = t[pasa_entreno(t)].sort_values("lb_entreno", ascending=False)
    todo = t[pasa_todo(t)].sort_values("pct_prueba", ascending=False)
    mejor = t.sort_values("pct_entreno", ascending=False).head(15)
    col = ["entrada", "filtro", "sesion", "n_entreno", "pct_entreno", "n_prueba", "pct_prueba", "lb_prueba", "meses_buenos"]
    md = [f"# Tendencia a 15 min: ¿hay un patrón con ventaja?",
          f"Datos: {dias} días, 7 mercados, velas de 5 min. Reglas probadas: **{reglas_n}**. Equilibrio con pago 85%: {EQ:.1f}%.",
          f"\n**Pasan el entreno:** {len(ent)} · **Pasan entreno Y prueba:** {len(todo)}",
          f"\n**Placebo** (mismo proceso con resultados desordenados, 5 veces): pasan entreno {[p[0] for p in placebos]}, pasan todo {[p[1] for p in placebos]}",
          "\n## Las que pasan entreno y prueba\n", todo[col + ["por_mercado"]].to_markdown(index=False, floatfmt=".1f") if len(todo) else "Ninguna.",
          "\n## Las 15 con más % en entreno (para ver si se sostienen en prueba)\n", mejor[col].to_markdown(index=False, floatfmt=".1f"),
          "\n## Referencia: la regla 🌊 que está en el app (E1, a favor de 5m, todo el día)\n",
          t[(t.entrada.str.startswith("E1")) & (t.filtro == "sin filtro") & (t.sesion.str.startswith("todo"))][col].to_markdown(index=False, floatfmt=".1f")]
    (SALIDA / "tendencia15_resultados.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
