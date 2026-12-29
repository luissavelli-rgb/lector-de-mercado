"""Mide pronosticos.json: qué pasó 5, 10, 30, 60 min y 4 h después de cada situación del gráfico (ver pronostico.py).

4 años de velas de 5 min: 6 pares de divisas y oro (Dukascopy) y Bitcoin y Ethereum (Binance).
Divisas y oro con precio medio (compra+venta)/2: con solo el de compra, cuando el margen del bróker se abre al cambiar
el día el precio parece caer y volver, y eso inventa una ventaja hacia arriba.
Primeros 2/3 = entreno (¿hacia qué lado se inclina?), último 1/3 = prueba (lo único que ve la gente). Empate no cuenta
ni como subida ni como bajada.
Uso: python investigacion/pronostico_medir.py [dias]
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "investigacion"))
import cripto  # noqa: E402
import pronostico  # noqa: E402
import dukascopy_python as duka  # noqa: E402
from datos import MERCADOS  # noqa: E402

CACHE = RAIZ / "datos_cache"
EQ = 100 / 1.85


def lado(inst, cual, fin):
    df = duka.to_dataframe(duka.fetch_candles(instrument=inst, interval=5, time_unit=duka.TimeUnit.MINUTE, offer_side=cual,
                                              start=fin - timedelta(days=30), end=fin, validate_instrument_name=False))
    if df.empty:
        return pd.DataFrame(columns=["open", "high", "low", "close"], index=pd.DatetimeIndex([], tz="UTC"), dtype=float)
    df.index = pd.to_datetime(df.index, utc=True)
    df = df[["open", "high", "low", "close"]].astype(float)
    return df[~df.index.duplicated()]


def medio(inst, fin):
    b, a = lado(inst, duka.OfferSide.BID, fin), lado(inst, duka.OfferSide.ASK, fin)
    j = b.join(a, rsuffix="_a", how="inner").dropna()
    j = pd.DataFrame({c: (j[c] + j[c + "_a"]) / 2 for c in b.columns}, index=j.index)
    return j[j.high > j.low]


def bajar(inst, dias):
    CACHE.mkdir(exist_ok=True)
    f = CACHE / f"m5medio_{inst.replace('/', '')}_{dias}.pkl"
    if f.exists():
        return pd.read_pickle(f)
    fin = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    ini, partes = fin - timedelta(days=dias), []
    while fin > ini:
        for i in range(6):
            try:
                partes.append(medio(inst, fin))
                break
            except Exception as e:
                print("  reintento", inst, fin.date(), repr(e)[:120], flush=True)
                time.sleep(5 * (i + 1))
        else:
            raise SystemExit(f"{inst}: no se pudo bajar {fin.date()}")
        fin -= timedelta(days=30)
    df = pd.concat([p for p in partes if len(p)]).sort_index()
    df = df[~df.index.duplicated()]
    df.to_pickle(f)
    return df


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 1460
    with ThreadPoolExecutor(7) as ex:
        fx = dict(zip(MERCADOS, ex.map(lambda i: bajar(i, dias), MERCADOS.values())))
    grupos = {"divisas": {m: d for m, d in fx.items() if "XAU" not in m}, "oro": {m: d for m, d in fx.items() if "XAU" in m}}
    grupos["cripto"] = {n: cripto.bajar(s, dias).resample("5min", label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna() for n, s in cripto.MONEDAS.items()}
    sal, md = {}, ["# ¿Qué pasó después cuando el gráfico estaba así?", "",
                   "Tabla que usa 📷 Análisis en vivo (pronostico.py). Clave = tendencia | fuerza (RSI) | lugar en el rango de 5 h; "
                   "1 = arriba, 0 = medio, -1 = abajo. Los % son del tercio final, que no se usó para elegir.", ""]
    corte = None
    for g, ms in grupos.items():
        ini, fin = min(d.index[0] for d in ms.values()), max(d.index[-1] for d in ms.values())
        corte = ini + (fin - ini) * 2 / 3
        for m, d in ms.items():
            print(m, len(d), d.index[0], d.index[-1], flush=True)
        sal[g] = pronostico.medir(ms, corte)
        t = pd.DataFrame([{"situación": k, "min": int(m), **v} for k, x in sal[g].items() for m, v in x.items()])
        mejor = t[["sube", "baja"]].max(axis=1)
        lado = t.sube.ge(t.baja).map({True: "sube", False: "baja"})
        firme = (lado == t.lado_entreno) & (mejor - t.margen > 50)
        vent = firme & t.firme_entreno & (mejor - t.margen > EQ)
        t["mejor"] = mejor
        md += [f"## {g} ({ini:%Y-%m-%d} a {fin:%Y-%m-%d}; prueba desde {corte:%Y-%m-%d})", "",
               f"Filas: {len(t)} · se inclinan en las dos partes: {int(firme.sum())} · con ventaja sobre {EQ:.1f}%: {int(vent.sum())}", "",
               "Por tiempo (mejor lado, % de la prueba, promedio ponderado): " + " · ".join(
                   f"{m} min {(x.mejor * x.n).sum() / x.n.sum():.1f}%" for m, x in t.groupby("min")), "",
               t[firme].sort_values("mejor", ascending=False).head(25).to_markdown(index=False), ""]
    pronostico.ARCHIVO.write_text(json.dumps({"medido": f"{datetime.now(timezone.utc):%Y-%m-%d}", "dias": dias,
                                              "prueba_desde": f"{corte:%Y-%m-%d}", "grupos": sal}, separators=(",", ":")), encoding="utf-8")
    (RAIZ / "investigacion/pronostico_resultados.md").write_text("\n".join(md), encoding="utf-8")


if __name__ == "__main__":
    main()
