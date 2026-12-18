"""¿Importa el punto de entrada? Para cada señal de las 4 estrategias probadas, con velas de 1 min (300 días):
- a la señal (precio al cierre de la vela de 5 min) · 1 y 2 min tarde · (⏰ también 1 min antes)
- esperar mejor precio: dentro de los 5 min siguientes, entrar solo si el precio llega k velas normales a favor (si no, no se entra)
- regla de la guía: entrar 2 min tarde solo si el precio sigue a ±0.3 vela normal del de la señal
Prueba = 2/3 primeros, comprobación = 1/3 final. Pago 85%, empate = pérdida.

    python investigacion/entrada.py 300
"""
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import dukascopy_python as duka
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from datos import MERCADOS  # noqa: E402
from historial import senales  # noqa: E402
from paper_trader import GRUPOS  # noqa: E402

PAGO = 0.85
CACHE = Path("datos_cache")


def bajar_1m(inst, dias):
    CACHE.mkdir(exist_ok=True)
    f = CACHE / f"m1_{inst.replace('/', '')}_{dias}.pkl"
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
                                       offer_side=duka.OfferSide.BID, start=ini, end=fin, validate_instrument_name=False)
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


def variantes(s, m1, atr5):
    op = m1["open"]
    hi, lo = m1["high"], m1["low"]
    pos = {t: i for i, t in enumerate(m1.index)}
    idx = m1.index
    filas = []
    for r in s.itertuples():
        t0 = r.entrada
        if t0 not in pos:
            continue
        i0 = pos[t0]
        d = 1 if r.dir == "CALL" else -1
        a = atr5.get(r.vela, np.nan)
        p0 = op.iloc[i0]

        def resultado(t_ent, precio):
            t_sal = t_ent + pd.Timedelta(minutes=int(r.min))
            j = pos.get(t_sal)
            if j is None or precio is None:
                return None
            return bool((op.iloc[j] - precio) * d > 0)

        f = {"grupo": r.grupo, "entrada": t0, "señal": resultado(t0, p0)}
        for k in (1, 2):
            t = t0 + pd.Timedelta(minutes=k)
            f[f"tarde{k}"] = resultado(t, op.iloc[pos[t]]) if t in pos else None
        t = t0 - pd.Timedelta(minutes=1)
        f["antes1"] = resultado(t, op.iloc[pos[t]]) if (r.grupo == "⏰ Horarios" and t in pos) else None
        # regla de la guía: 2 min tarde solo si sigue en ±0.3 ATR
        t = t0 + pd.Timedelta(minutes=2)
        if t in pos and a == a:
            p2 = op.iloc[pos[t]]
            f["guia2"] = resultado(t, p2) if abs(p2 - p0) <= 0.3 * a else "salta"
        # esperar mejor precio
        for k in (0.1, 0.2, 0.3):
            f[f"mejor{k}"] = "salta"
            if a != a:
                continue
            nivel = p0 - d * k * a          # PUT: más arriba; CALL: más abajo
            for j in range(i0, min(i0 + 5, len(idx))):
                toca = hi.iloc[j] >= nivel if d == -1 else lo.iloc[j] <= nivel
                if toca:
                    f[f"mejor{k}"] = resultado(idx[j] + pd.Timedelta(minutes=1), nivel)
                    break
        filas.append(f)
    return filas


def resumen(df, col):
    v = df[col]
    tomadas = v[v.isin([True, False])].astype(bool)
    n_sen = v.notna().sum()
    if not len(tomadas):
        return "—"
    g = tomadas.mean()
    pnl = (tomadas * (PAGO + 1) - 1).sum()
    return f"{100 * g:.1f}% · {100 * len(tomadas) / n_sen:.0f}% · {100 * pnl / n_sen:+.1f}"


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    todas = []
    for m, inst in MERCADOS.items():
        m1 = bajar_1m(inst, dias)
        m5 = m1.resample("5min").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        pc = m5.close.shift(1)
        tr = np.maximum(m5.high - m5.low, np.maximum((m5.high - pc).abs(), (m5.low - pc).abs()))
        atr5 = tr.rolling(14, min_periods=14).mean()
        s = senales(m5, m)
        s = s[s.grupo.isin(GRUPOS)]
        todas += variantes(s, m1, atr5.to_dict())
        print(m, len(m1), "velas 1m,", len(s), "señales", flush=True)
    df = pd.DataFrame(todas).sort_values("entrada")
    corte = df.entrada.min() + (df.entrada.max() - df.entrada.min()) * 2 / 3
    cols = [("señal", "Justo a la señal (como ahora)"), ("antes1", "1 min antes (solo ⏰)"), ("tarde1", "1 min tarde"), ("tarde2", "2 min tarde"),
            ("guia2", "2 min tarde, solo si sigue en ±0.3 (guía)"),
            ("mejor0.1", "Esperar 0.1 vela a favor (5 min)"), ("mejor0.2", "Esperar 0.2 vela a favor"), ("mejor0.3", "Esperar 0.3 vela a favor")]
    out = ["# ¿Importa el punto de entrada? · 4 estrategias probadas", "",
           f"{dias} días, velas de 1 min, 7 mercados. Cada celda: **acierto · % de señales en que se entró · ganancia por cada 100 señales** "
           "(unidades, pago 85%, empate = pérdida; las que se saltan cuentan 0).", ""]
    for nombre, d in [("Prueba (2/3)", df[df.entrada < corte]), ("Comprobación (1/3)", df[df.entrada >= corte])]:
        grupos = GRUPOS + ["Las 4 juntas"]
        out += [f"## {nombre}", "", "| Forma de entrar | " + " | ".join(grupos) + " |", "|---" * (len(grupos) + 1) + "|"]
        for c, txt in cols:
            celdas = [resumen(d[d.grupo == g] if g != "Las 4 juntas" else d, c) for g in grupos]
            out.append(f"| {txt} | " + " | ".join(celdas) + " |")
        out.append("")
    Path("investigacion/entrada_resultados.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
