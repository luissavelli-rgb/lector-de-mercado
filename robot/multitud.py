"""👥 ¿Ayuda el % de la multitud de Exnova? Lee robot/datos/operaciones.jsonl y compara las operaciones de la DEMO.

Regla fijada el 27 dic 2026, ANTES de ver datos (no cambiarla después de mirar):
- dato válido: el del mismo tipo de opción de la operación (turbo o binary), con 5 min de antigüedad como máximo;
- A FAVOR = 60% o más de la multitud va en la dirección de la señal; EN CONTRA = 40% o menos; el resto, REPARTIDA;
- no se concluye nada con menos de 150 operaciones cerradas en A FAVOR y 150 en EN CONTRA;
- "ayuda" solo si la diferencia entre los dos grupos supera el margen de error (95%) Y el mejor grupo gana dinero.
Los empates no cuentan. Se supone que el valor de Exnova es el % que va a SUBIR: comprobarlo con la pantalla.

Uso: py robot\\multitud.py
"""
import json
import math
import sys
from pathlib import Path

ANTIGUEDAD_MAX_S, MINIMO = 300, 150
SUBE = {"call", "sube", "compra", "higher", "up"}
BAJA = {"put", "baja", "venta", "lower", "down"}


def grupo(f):
    """A FAVOR / EN CONTRA / REPARTIDA, o None si no hay dato válido."""
    dato = (f.get("multitud") or {}).get(f"{f.get('opcion')}-option")
    d = str(f["dir"]).lower()
    if not dato or dato[1] > ANTIGUEDAD_MAX_S or d not in SUBE | BAJA:
        return None
    p = dato[0] if d in SUBE else 1 - dato[0]
    return "A FAVOR" if p >= 0.6 - 1e-9 else "EN CONTRA" if p <= 0.4 + 1e-9 else "REPARTIDA"


def resumen(filas):
    r = {g: {"n": 0, "gano": 0, "neto": 0.0} for g in ("A FAVOR", "EN CONTRA", "REPARTIDA", "sin dato")}
    for f in filas:
        if f.get("modo") == "PRACTICE" and f.get("estado") in ("gano", "perdio") and "multitud" in f:
            x = r[grupo(f) or "sin dato"]
            x["n"] += 1
            x["gano"] += f["estado"] == "gano"
            x["neto"] += (f.get("ganancia") or 0) / f["monto"]      # en "montos apostados", para sumar parejo
    return r


def veredicto(r):
    a, c = r["A FAVOR"], r["EN CONTRA"]
    if min(a["n"], c["n"]) < MINIMO:
        return f"Todavía no se puede concluir: faltan operaciones (mínimo {MINIMO} por grupo)."
    pa, pc = a["gano"] / a["n"], c["gano"] / c["n"]
    margen = 1.96 * math.sqrt(pa * (1 - pa) / a["n"] + pc * (1 - pc) / c["n"])
    mejor = "A FAVOR" if pa > pc else "EN CONTRA"
    if abs(pa - pc) > margen and r[mejor]["neto"] > 0:
        return f"Parece ayudar: ganan más las señales con la multitud {mejor} ({abs(pa - pc):.1%} ± {margen:.1%})."
    return f"No ayuda: la diferencia ({abs(pa - pc):.1%}) no supera el margen de error ({margen:.1%}) o no deja ganancia."


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ruta = Path(__file__).resolve().parent / "datos" / "operaciones.jsonl"
    filas = [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()] if ruta.exists() else []
    r = resumen(filas)
    for g, x in r.items():
        print(f"{g:10} {x['n']:5} operaciones" + (f" · ganadas {x['gano'] / x['n']:.1%} · neto {x['neto']:+.1f} montos" if x["n"] else ""))
    print(veredicto(r))


if __name__ == "__main__":
    main()
