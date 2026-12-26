"""🌙 Rebote cripto con los vencimientos que Exnova SÍ ofrece.

La regla (cripto_vivo.senales: vela de 5 min cierra por encima del techo / debajo del piso de las 60 velas
anteriores → operar en contra) se eligió a 10 min. Exnova solo tiene:
  - turbo: 1-5 min (cuenta desde el minuto siguiente)
  - binary: marcas :00/:15/:30/:45 a más de 5 min
Un vencimiento EXACTO de 10 min solo existe si la señal cierra en :05/:20/:35/:50 (1 de cada 3).

Se compara, sobre las MISMAS señales (300 días, Binance 1 min, BTC y ETH):
  A) 10 min fijo (la regla original; en Exnova solo se puede 1/3 de las veces)
  B) la marca binary más cercana a 10 min o más (10, 15 o 20 min según la hora): se puede SIEMPRE que binary esté abierto
  C) solo 15 min (cuando la señal cierra en :00/:15/:30/:45)
  D) turbo 5 min (siempre disponible si turbo está abierto)
Primeros 2/3 de días = entreno, último 1/3 = prueba (la regla de 10 min se eligió en ese entreno). Empate = pérdida.
También entrando 1 min tarde. Equilibrio con pago 86% = 53.8%.
Uso: python investigacion/cripto_venc.py [dias]
"""
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parent))
import cripto as C  # noqa: E402
import cripto_vivo  # noqa: E402

PAGO = 0.86
EQ = 100 / (1 + PAGO)


def wlb(g, n, z=1.645):
    if n == 0:
        return 0.0
    p = g / n
    d = 1 + z * z / n
    return 100 * (p + z * z / (2 * n) - z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d


def marca_binary(c):
    """Primera marca :00/:15/:30/:45 a 10 min o más de la entrada c (siempre >5 min, como exige Exnova)."""
    return (c + pd.Timedelta(minutes=10)).ceil("15min")


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    filas = []
    for nom, sim in C.MONEDAS.items():
        m1 = C.bajar(sim, dias)
        m5 = m1.resample("5min", label="left", closed="left").agg(
            {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        cierre1 = m1.close  # cierre de cada vela de 1 min (índice = inicio de la vela)
        precio_en = lambda ts: cierre1.get(ts - pd.Timedelta(minutes=1))   # precio al instante ts
        for c, d, p0 in cripto_vivo.senales(m5):
            mb = marca_binary(c)
            p_tarde = precio_en(c + pd.Timedelta(minutes=1))
            for var, venc in (("A 10 min fijo", c + pd.Timedelta(minutes=10)), ("B marca binary más cercana ≥10", mb),
                              ("C 15 min (solo :00/:15/:30/:45)", c + pd.Timedelta(minutes=15) if c.minute % 15 == 0 else None),
                              ("D turbo 5 min", c + pd.Timedelta(minutes=5))):
                if venc is None:
                    continue
                p1 = precio_en(venc)
                if p1 is None or p_tarde is None:
                    continue
                gana = (p1 > p0) if d == "CALL" else (p1 < p0)
                gana_t = (p1 > p_tarde) if d == "CALL" else (p1 < p_tarde)
                filas.append({"moneda": nom, "t": c, "var": var, "min": int((venc - c).total_seconds() // 60),
                              "exacto10": (venc - c) == pd.Timedelta(minutes=10), "gana": gana, "gana_tarde": gana_t,
                              "finde": c.dayofweek >= 5})
    df = pd.DataFrame(filas)
    ini, fin = df.t.min(), df.t.max()
    corte = ini + (fin - ini) * 2 / 3
    df["parte"] = np.where(df.t < corte, "entreno", "prueba")
    k = df["var"].nunique()
    z = NormalDist().inv_cdf(1 - 0.05 / k)

    def resumen(g):
        n, w = len(g), int(g.gana.sum())
        return pd.Series({"n": n, "pct": 100 * w / n if n else 0, "lb90": wlb(w, n), "lb_corr": wlb(w, n, z),
                          "pct_1min_tarde": 100 * g.gana_tarde.mean() if n else 0,
                          "por_dia": n / max(1, (g.t.max() - g.t.min()).days)})
    t = df.groupby(["var", "parte"]).apply(resumen).reset_index()
    t2 = df[df["var"].str.startswith("B")].groupby(["parte", "min"]).apply(resumen).reset_index()
    t3 = df.groupby(["var", "parte", "moneda"]).apply(resumen).reset_index()
    t4 = df[df.parte == "prueba"].assign(mes=lambda x: x.t.dt.strftime("%Y-%m")).groupby(["var", "mes"]).gana.mean().unstack(0) * 100
    md = ["# 🌙 Rebote cripto con los vencimientos de Exnova",
          f"Binance 1 min, {dias} días ({ini:%Y-%m-%d} → {fin:%Y-%m-%d}); entreno hasta {corte:%Y-%m-%d}, prueba después. "
          f"Equilibrio con pago 86%: **{EQ:.1f}%**. Empate = pérdida. `lb90` = peor caso razonable (Wilson 90%); "
          f"`lb_corr` corrige por probar {k} variantes.",
          "\n## Por variante\n", t.to_markdown(index=False, floatfmt=".1f"),
          "\n## B por vencimiento que le tocó\n", t2.to_markdown(index=False, floatfmt=".1f"),
          "\n## Por moneda\n", t3.to_markdown(index=False, floatfmt=".1f"),
          "\n## Prueba, % por mes\n", t4.to_markdown(floatfmt=".1f")]
    (AQUI / "cripto_venc_resultados.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
