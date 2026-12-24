"""Repite, vuelta por vuelta, lo que hizo el registro el 23 dic 2026 y compara la regla vieja con la corregida."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import paper_trader as pt  # noqa: E402
from datos import MERCADOS, velas_5m  # noqa: E402

largas = {m: velas_5m(i, 20) for m, i in MERCADOS.items()}
horas = pd.date_range("2026-12-22 22:05", "2026-12-23 22:05", freq="10min", tz="UTC") + pd.Timedelta(seconds=40)


def correr(calentamiento, limite):
    pt.CALENTAMIENTO, pt.ATRASO_FANTASMA_MIN = calentamiento, limite
    reg = pd.DataFrame(columns=pt.COLUMNAS)
    for ahora in horas:
        v = {m: d[(d.index >= ahora - pd.Timedelta(days=pt.DIAS_DATOS)) & (d.index <= ahora)] for m, d in largas.items()}
        reg, _, _ = pt.actualizar(reg, ahora, v)
    return reg


def cuenta(r):
    h = r[r.resultado.isin(["gano", "perdio"])]
    return f"{(h.resultado == 'gano').sum()}/{len(h)}"


vieja = correr(pd.Timedelta(0), 10**9)
# para la nueva se arranca del registro viejo de antes del problema (22 dic), como pasará de verdad
print("REGLA VIEJA:", cuenta(vieja))
print("REGLA NUEVA sobre el registro viejo:", end=" ")
pt.CALENTAMIENTO, pt.ATRASO_FANTASMA_MIN = pd.Timedelta(hours=24), 5 * 24 * 60
base = vieja.copy()
ini = pd.to_datetime(base.entrada, utc=True)
completas = pd.concat([pt.senales(d, m) for m, d in largas.items()])
completas = completas[completas.grupo.isin(pt.GRUPOS)]
ids = {pt._clave(r.mercado, r.vela, r.patron, r.dir, r.min) for r in completas.itertuples()}
extra = base[~base.id.isin(ids)]
print(cuenta(base[base.id.isin(ids)]))
print("SOBRANTES (no salen con todas las velas):", cuenta(extra), extra.grupo.value_counts().to_dict())
print(extra.entrada.str[:13].value_counts().sort_index().to_dict())
r2 = correr(pd.Timedelta(hours=24), 5 * 24 * 60)
print("Con la corrección, sobrantes:", int((~r2.id.isin(ids)).sum()), "de", len(r2))
