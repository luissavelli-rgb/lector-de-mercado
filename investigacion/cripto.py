"""Cripto real 24/7 (Bitcoin y Ethereum): ¿hay algún patrón que gane de noche y los fines de semana?

Mismo método honesto que patrones.py (la búsqueda del 17 dic), aplicado a cripto:
- Datos: velas de 1 min de Binance (BTCUSDT, ETHUSDT; data.binance.vision), ~300 días.
  Exnova ofrece Bitcoin y Ethereum REALES (no OTC) con pago 86% → equilibrio 53.8%.
- Cada moneda se separa en lun-vie y sáb-dom para ver si el fin de semana se comporta distinto.
- Mismas familias (vela grande, rachas, Bollinger, mecha, RSI, rompe máx/mín; a favor y en contra),
  en 1, 5 y 15 min; franjas en hora de Bogotá.
- Se ELIGE con los primeros 2/3 de los días y se COMPRUEBA una sola vez con el último 1/3;
  placebo 5 veces; se repite entrando 1 min tarde.

Uso: python investigacion/cripto.py [dias]   (escribe investigacion/cripto_resultados.csv y .md)
"""
import io
import sys
import time
import urllib.request
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import patrones as P  # noqa: E402

PAGO = 0.86
P.EQ = 100 / (1 + PAGO)
# franjas en hora UTC (Bogotá = UTC-5)
P.SESIONES = {
    "todo el día": (0, 24),
    "noche 7pm-12am Bogotá (0-5 UTC)": (0, 5),
    "madrugada 12-6am Bogotá (5-11 UTC)": (5, 11),
    "mañana 6-11am Bogotá (11-16 UTC)": (11, 16),
    "tarde 11am-6pm Bogotá (16-23 UTC)": (16, 23),
}
MONEDAS = {"BTC": "BTCUSDT", "ETH": "ETHUSDT"}
BASE = "https://data.binance.vision/data/spot"


def _zip_csv(url):
    for intento in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                z = zipfile.ZipFile(io.BytesIO(r.read()))
            with z.open(z.namelist()[0]) as f:
                return pd.read_csv(f, header=None, usecols=[0, 1, 2, 3, 4])
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(3 * (intento + 1))
        except Exception as e:
            print("  reintento", url, e, flush=True)
            time.sleep(3 * (intento + 1))
    return None


def bajar(sim, dias):
    P.CACHE.mkdir(exist_ok=True)
    f = P.CACHE / f"cripto_{sim}_{dias}.pkl"
    if f.exists():
        return pd.read_pickle(f)
    hoy = datetime.now(timezone.utc).date()
    ini = hoy - timedelta(days=dias)
    partes = []
    mes = ini.replace(day=1)
    while mes <= hoy:
        df = _zip_csv(f"{BASE}/monthly/klines/{sim}/1m/{sim}-1m-{mes:%Y-%m}.zip")
        if df is not None:
            partes.append(df)
        else:   # mes en curso: archivos diarios
            d = mes
            while d < hoy and d.month == mes.month:
                x = _zip_csv(f"{BASE}/daily/klines/{sim}/1m/{sim}-1m-{d:%Y-%m-%d}.zip")
                if x is not None:
                    partes.append(x)
                d += timedelta(days=1)
        mes = (mes + timedelta(days=32)).replace(day=1)
    df = pd.concat(partes)
    df.columns = ["t", "open", "high", "low", "close"]
    t = df.t.astype("int64")
    t = np.where(t > 1e14, t // 1000, t)
    df.index = pd.to_datetime(t, unit="ms", utc=True)
    df = df[["open", "high", "low", "close"]].astype(float).sort_index()
    df = df[~df.index.duplicated()]
    df = df[df.index >= pd.Timestamp(ini, tz="UTC")]
    df.to_pickle(f)
    return df


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    t0 = time.time()
    m1s = {}
    for nom, sim in MONEDAS.items():
        df = bajar(sim, dias)
        print(f"{nom}: {len(df)} velas 1m {df.index[0]:%Y-%m-%d} → {df.index[-1]:%Y-%m-%d}", flush=True)
        finde = df.index.dayofweek >= 5
        m1s[f"{nom}-semana"] = df[~finde]
        m1s[f"{nom}-finde"] = df[finde]
    ini = min(d.index[0] for d in m1s.values())
    fin = max(d.index[-1] for d in m1s.values())
    corte = ini + (fin - ini) * 2 / 3
    filas, mapa = P.correr(m1s, corte)
    t = P.tabla(filas)
    t["pasa_entreno"] = P.pasa_entreno(t.n_entreno, t.pct_entreno, t.lb_entreno)
    k = max(1, int(t.pasa_entreno.sum()))
    z = NormalDist().inv_cdf(1 - 0.05 / k)
    t["lb_prueba_corr"] = [P.wlb(g, n, z) for g, n in zip(t.gp, t.n_prueba)]
    t["pasa_todo"] = (t.pasa_entreno & (t.n_prueba >= 100) & (t.pct_prueba > P.EQ) & (t.lb_prueba_corr > 50)
                      & (t.pct_prueba_tarde1m > 52))
    pl_ent, pl_todo = [], []
    for j in range(len(P.DESPLAZA)):
        ge = np.array([p[j][0] for p in t._pl]); ne = np.array([p[j][1] for p in t._pl])
        gp = np.array([p[j][2] for p in t._pl]); np_ = np.array([p[j][3] for p in t._pl])
        pe = np.where(ne > 0, 100 * ge / np.maximum(ne, 1), 0)
        lbe = np.array([P.wlb(a, b) for a, b in zip(ge, ne)])
        ok = P.pasa_entreno(ne, pe, lbe)
        zz = NormalDist().inv_cdf(1 - 0.05 / max(1, int(ok.sum())))
        pp = np.where(np_ > 0, 100 * gp / np.maximum(np_, 1), 0)
        lbp = np.array([P.wlb(a, b, zz) for a, b in zip(gp, np_)])
        pl_ent.append(int(ok.sum()))
        pl_todo.append(int((ok & (np_ >= 100) & (pp > P.EQ) & (lbp > 50)).sum()))
    t = t.drop(columns=["_pl", "gp"])
    t.sort_values("pct_entreno", ascending=False).to_csv(AQUI / "cripto_resultados.csv", index=False, float_format="%.2f")
    col = ["patron", "vela", "vence", "sesion", "operar", "n_entreno", "pct_entreno", "n_prueba", "pct_prueba",
           "pct_prueba_tarde1m", "por_dia", "meses_sobre_eq"]
    todo = t[t.pasa_todo].sort_values("pct_prueba", ascending=False)
    ent = t[t.pasa_entreno].sort_values("pct_entreno", ascending=False)
    mejor_p = t[(t.n_prueba >= 150)].sort_values("pct_prueba", ascending=False).head(20)
    mp = pd.DataFrame([{"vela": f"{tf}m", "franja": sn, "siguiente vela del mismo color %": 100 * g / n, "casos": n}
                       for (tf, sn), (g, n) in mapa.items() if n])
    md = ["# Cripto real 24/7 (BTC, ETH): búsqueda de patrones",
          f"Datos: {dias} días de velas de 1 min de Binance ({ini:%Y-%m-%d} → {fin:%Y-%m-%d}); entreno hasta {corte:%Y-%m-%d}. "
          f"Reglas probadas: **{len(t)}**. Equilibrio con pago 86%: {P.EQ:.1f}%. "
          "`por_mercado`: -semana = lun-vie, -finde = sáb-dom.",
          f"\n**Pasan el entreno:** {int(t.pasa_entreno.sum())} · **Pasan entreno, prueba y 1 min tarde:** {len(todo)}",
          f"\n**Placebo** (resultados desplazados, 5 veces): pasan entreno {pl_ent}, pasan todo {pl_todo}",
          "\n## Las que pasan todo\n", todo[col + ["por_mercado"]].to_markdown(index=False, floatfmt=".1f") if len(todo) else "Ninguna.",
          "\n## Las que pasan el entreno (¿se sostienen en prueba?)\n",
          ent[col + ["por_mercado"]].head(40).to_markdown(index=False, floatfmt=".1f") if len(ent) else "Ninguna.",
          "\n## Las 20 con más % en la prueba (≥150 casos) — solo para mirar, elegir por la prueba es trampa\n",
          mejor_p[col + ["pasa_entreno", "por_mercado"]].to_markdown(index=False, floatfmt=".1f"),
          "\n## Comportamiento base: ¿la siguiente vela repite el color?\n", mp.to_markdown(index=False, floatfmt=".1f"),
          f"\nTiempo total: {(time.time() - t0) / 60:.0f} min"]
    (AQUI / "cripto_resultados.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
