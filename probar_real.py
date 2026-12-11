"""Prueba con precios reales sin abrir la app: py probar_real.py"""
from datos import MERCADOS, velas_5m, mercado_abierto
from analisis import leer_mercado, explicar
import pandas as pd
print("Mercado abierto:", mercado_abierto())
for nombre, inst in MERCADOS.items():
    df = velas_5m(inst, 20)
    r = leer_mercado(df, 15, 85)
    t, a = explicar(r, nombre, 15)
    print(f"\n== {nombre}: {len(df)} velas, última {df.index[-1]} · estado {r['estado']}")
    print(" stats:", r["stats"])
    print(" ", a)
