"""🎲 "Tengo ganas de operar": avisos a 15 min por GATILLO, SIN ventaja probada.

    python impulso.py est/impulso.json est/estado.json [carpeta_cache]

Escribe dos archivos: impulso.json (pequeño, lo lee la app cada minuto) e impulso_registro.json (todas las
lecturas de los últimos días y el contador acumulado desde el primer día, para cerrarlas y medir el % real).

No da una lectura fija cada 5 min: solo avisa cuando pasa algo en la última vela de 5 min cerrada:
  • el precio toca el piso o el techo de las últimas 5 h y se sostiene, lo confirma, o lo rompe;
  • un salto de más de 2 veces lo normal en 15 min (se entra en contra).
Antes de que pase, avisa "⏳ se acerca, unos X min" (estimado con la velocidad normal del mercado).
Se puede entrar hasta el cierre de la SIGUIENTE vela de 5 min, y solo si el precio sigue cerca del precio del
aviso (±0,3 velas normales: el "rango"). Para medir el % se usa la entrada al final de esa ventana. Vence 15 min después.
Empate = pérdida. Cada aviso se anota y se cierra con las velas reales: el % real se muestra siempre, sea
bueno o malo. Una vez al día calcula el "estudio": lo mismo en los últimos 7 días.
Estos gatillos dieron ~50% en 10 meses (investigación de 15 min): es un modo de práctica, no una estrategia probada.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from analisis import preparar
from lectura import _mascaras_zonas, ZONAS

VENC = 15
K = VENC // 5
VENTANA = pd.Timedelta(days=20)
GUARDAR_DIAS = 3          # lecturas sueltas; el conteo total vive en "acumulado"
PAGO = 85
SALTO, SALTO_CERCA = 2.0, 1.4   # ATR en 15 min
CERCA_ATR = 0.6
RANGO_ATR = 0.3           # la entrada sigue valiendo mientras el precio esté a menos de esto del precio del aviso
ETA_MAX = 60
MIN_CASOS = 20
MODO = "gatillos-v1"              # min: más lejos que esto no se avisa "se acerca"

# orden = prioridad cuando coinciden en la misma vela
GATILLOS = ["confirma_piso", "confirma_techo", "rompe_piso", "rompe_techo", "toque_piso", "toque_techo", "salto_sube", "salto_baja"]
TEXTO = {k: (d, t, r) for k, (d, t, r) in ZONAS.items()} | {
    "salto_sube": ("PUT", "SALTO fuerte hacia arriba en 15 min", "en 15 min subió más de 2 veces lo normal: se entra a que regrese un poco"),
    "salto_baja": ("CALL", "CAÍDA fuerte en 15 min", "en 15 min bajó más de 2 veces lo normal: se entra a que regrese un poco"),
}


def _iso(t):
    return pd.Timestamp(t).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def preparar_arrays(m5: pd.DataFrame) -> dict:
    df = preparar(m5)
    idx = df.index
    c = df.close.to_numpy()
    n = len(df)
    ent = np.full(n, np.nan)
    sal = np.full(n, np.nan)
    ent[:-1] = c[1:]
    sal[:n - 1 - K] = c[1 + K:]
    seguido = np.zeros(n, dtype=bool)
    if n > 1 + K:
        seguido[:n - 1 - K] = (idx[1 + K:] - idx[:n - 1 - K]) == pd.Timedelta(minutes=5 * (1 + K))
    ok = df[["piso", "techo", "atr"]].notna().all(axis=1).to_numpy()
    masc = {k: v.to_numpy() & ok for k, v in _mascaras_zonas(df).items()}
    mov = ((df.close - df.close.shift(K)) / df.atr).to_numpy()
    masc["salto_sube"] = ok & (mov > SALTO)
    masc["salto_baja"] = ok & (mov < -SALTO)
    gat = np.full(n, -1)
    for j, k in reversed(list(enumerate(GATILLOS))):
        gat[masc[k]] = j
    # resultado de cada gatillo (en su dirección), con entrada al cierre de la vela siguiente
    d = np.array([1 if TEXTO[k][0] == "CALL" else -1 for k in GATILLOS])
    gano = np.full(n, np.nan)
    con = (gat >= 0) & seguido
    gano[con] = ((sal[con] - ent[con]) * d[gat[con]] > 0).astype(float)
    # acumulados por gatillo para sacar el % de los últimos 20 días en O(1)
    cum_n = np.zeros((len(GATILLOS), n + 1))
    cum_g = np.zeros((len(GATILLOS), n + 1))
    for j in range(len(GATILLOS)):
        sel = con & (gat == j)
        cum_n[j, 1:] = np.cumsum(sel)
        cum_g[j, 1:] = np.cumsum(np.where(sel, gano, 0))
    return {"df": df, "idx": idx, "c": c, "ent": ent, "sal": sal, "seguido": seguido, "ok": ok, "gat": gat, "mov": mov,
            "cum_n": cum_n, "cum_g": cum_g}


def pct_gatillo(a: dict, i: int, j: int):
    """% de acierto de ese gatillo en ese mercado, en los 20 días anteriores, con casos ya vencidos al cierre de i."""
    fin = i - 1 - K                      # último caso cuya salida ya se conocía
    if fin <= 0:
        return None, 0
    ini = int(np.searchsorted(a["idx"], a["idx"][i] - VENTANA))
    n = int(a["cum_n"][j, fin + 1] - a["cum_n"][j, ini])
    g = a["cum_g"][j, fin + 1] - a["cum_g"][j, ini]
    return (round(100 * g / n, 1) if n else None), n


def leer(a: dict, i: int) -> dict | None:
    """Aviso en la vela i si hubo gatillo."""
    j = int(a["gat"][i])
    if j < 0:
        return None
    k = GATILLOS[j]
    dirc, titulo, regla = TEXTO[k]
    pct, n = pct_gatillo(a, i, j)
    if n >= MIN_CASOS and pct < 50:      # en este mercado, este gatillo viene perdiendo: no se avisa
        return None
    return {"gatillo": k, "dir": dirc, "pct": pct if pct is not None else 50.0, "n": n, "titulo": titulo, "por_que": regla}


def cerca(a: dict, mercado: str) -> list:
    """Lo que está a punto de pasar en la última vela: precio cerca del piso/techo o un salto que se estira."""
    df, i = a["df"], len(a["idx"]) - 1
    if not a["ok"][i] or a["gat"][i] >= 0:
        return []
    f = df.iloc[-1]
    atr, precio = float(f.atr), float(f.close)
    paso = float(np.std(np.diff(a["c"][-51:]))) or atr / 2      # movimiento típico de una vela de 5 min
    out = []
    for lado, nivel, dist in (("piso", float(f.piso), precio - float(f.piso)), ("techo", float(f.techo), float(f.techo) - precio)):
        if 0 <= dist <= CERCA_ATR * atr:
            eta = max(5, round(5 * (dist / paso) ** 2 / 5) * 5)   # en un mercado al azar, el tiempo crece con la distancia al cuadrado
            if eta <= ETA_MAX:
                toca, rompe = f"toque_{lado}", f"rompe_{lado}"
                out.append({"mercado": mercado, "tipo": "cerca", "lado": lado, "nivel": round(nivel, 6), "eta_min": eta,
                            "si_sostiene": TEXTO[toca][0], "si_rompe": TEXTO[rompe][0],
                            "texto": f"El precio está a {dist / atr:.1f} velas normales del {lado}."})
    m = a["mov"][i]
    if SALTO_CERCA <= abs(m) < SALTO:
        out.append({"mercado": mercado, "tipo": "cerca", "lado": "salto", "eta_min": 5,
                    "si_sostiene": "PUT" if m > 0 else "CALL", "si_rompe": None,
                    "texto": f"En 15 min ya {'subió' if m > 0 else 'bajó'} {abs(m):.1f} veces lo normal; si llega a 2, hay aviso."})
    return out


def resultado(a: dict, i: int, dirc: str):
    """None si todavía no se sabe; True/False si ya venció."""
    if not a["seguido"][i] and i + 1 + K < len(a["c"]):
        return "sin_datos"
    if i + 1 + K >= len(a["c"]) or np.isnan(a["sal"][i]):
        return None
    d = 1 if dirc == "CALL" else -1
    return bool((a["sal"][i] - a["ent"][i]) * d > 0)


def estudio(arrays: dict, ahora: pd.Timestamp, dias=7) -> dict:
    """Qué habría pasado con estos gatillos en los últimos `dias` días (6-20 h UTC, todos los mercados)."""
    gan = tot = 0
    por = {}
    for a in arrays.values():
        idx = a["idx"]
        for i in np.flatnonzero((idx >= ahora - pd.Timedelta(days=dias)) & (idx.hour >= 6) & (idx.hour < 20) & (a["gat"] >= 0)):
            r = resultado(a, i, "CALL")
            if r is None or r == "sin_datos":
                continue
            lec = leer(a, i)
            if lec is None:
                continue
            g = bool(resultado(a, i, lec["dir"]))
            tot += 1
            gan += g
            x = por.setdefault(lec["gatillo"], [0, 0])
            x[0] += 1
            x[1] += g
    return {"acierto": round(100 * gan / tot, 1) if tot else None, "casos": tot,
            "por_gatillo": {k: {"titulo": TEXTO[k][1], "casos": v[0], "acierto": round(100 * v[1] / v[0], 1)} for k, v in por.items()},
            "periodo": f"últimos {dias} días, 6 a.m.–8 p.m. Londres aprox., todos los mercados", "generado": _iso(ahora)}


def tally(acum: dict, lecturas: list) -> dict:
    n, g = acum["casos"], acum["ganadas"]
    # lo que habría pasado apostando 1 USD a cada lectura con pago del 85%
    usd = g * PAGO / 100 - (n - g)
    return {"casos": n, "ganadas": g, "acierto": round(100 * g / n, 1) if n else None, "usd_por_1": round(usd, 2),
            "acierto_60": round(100 * acum["ganadas_60"] / acum["casos_60"], 1) if acum["casos_60"] else None,
            "casos_60": acum["casos_60"], "desde": acum["desde"],
            "pendientes": sum(x["resultado"] == "pendiente" for x in lecturas)}


def actualizar(datos: dict, m5s: dict, abiertos: set, ahora: pd.Timestamp, con_estudio: bool) -> dict:
    if datos.get("modo") != MODO:          # cambió la regla: el % real empieza de cero (no se mezclan reglas)
        datos = {}
    acum = datos.get("acumulado") or {"casos": 0, "ganadas": 0, "casos_60": 0, "ganadas_60": 0, "desde": _iso(ahora)}
    lecturas = [x for x in datos.get("lecturas", [])
                if x["resultado"] == "pendiente" or pd.Timestamp(x["entrada"]) >= ahora - pd.Timedelta(days=GUARDAR_DIAS)]
    por_id = {x["id"]: x for x in lecturas}
    arrays, actuales, cercas = {}, [], []
    for m, df in m5s.items():
        if df is None or len(df) < 200:
            continue
        a = preparar_arrays(df)
        arrays[m] = a
        pos = {t: j for j, t in enumerate(a["idx"])}
        # cerrar las pendientes de este mercado
        for x in lecturas:
            if x["mercado"] != m or x["resultado"] != "pendiente":
                continue
            j = pos.get(pd.Timestamp(x["vela"]))
            if j is None:
                if pd.Timestamp(x["vence"]) < ahora - pd.Timedelta(hours=6):
                    x["resultado"] = "sin_datos"
                continue
            r = resultado(a, j, x["dir"])
            if r == "sin_datos":
                x["resultado"] = "sin_datos"
            elif r is not None:
                x["resultado"] = "gano" if r else "perdio"
                acum["casos"] += 1
                acum["ganadas"] += int(r)
                if x["pct"] >= 60:
                    acum["casos_60"] += 1
                    acum["ganadas_60"] += int(r)
                x["precio_entrada"] = float(a["ent"][j])
                x["precio_salida"] = float(a["sal"][j])
        if m not in abiertos:
            continue
        i = len(a["idx"]) - 1
        vela = a["idx"][i]
        entrada = vela + pd.Timedelta(minutes=10)          # cierre de la siguiente vela
        if entrada <= ahora + pd.Timedelta(seconds=20):    # llegó tarde: ya no da tiempo, no se anota
            continue
        lec = leer(a, i)
        if lec is None:
            cercas += cerca(a, m)
            continue
        fila = {"gatillo": lec["gatillo"], "titulo": lec["titulo"], "id": f"{m}|{_iso(vela)}", "mercado": m, "vela": _iso(vela), "entrada": _iso(entrada),
                "vence": _iso(entrada + pd.Timedelta(minutes=VENC)), "dir": lec["dir"], "pct": lec["pct"], "n": lec["n"],
                "por_que": lec["por_que"], "precio_lectura": float(a["c"][i]), "resultado": "pendiente",
                "rango": [round(float(a["c"][i]) - RANGO_ATR * float(a["df"].atr.iloc[i]), 6),
                          round(float(a["c"][i]) + RANGO_ATR * float(a["df"].atr.iloc[i]), 6)],
                "anotada": _iso(ahora)}
        if fila["id"] not in por_id:
            lecturas.append(fila)
            por_id[fila["id"]] = fila
        actuales.append(por_id[fila["id"]])
    lecturas.sort(key=lambda x: (x["entrada"], x["mercado"]))
    est = datos.get("estudio")
    if con_estudio or not est:
        try:
            est = estudio(arrays, ahora)
        except Exception as e:
            print(f"estudio con error: {e!r}")
    actuales.sort(key=lambda x: x["entrada"])
    return {"modo": MODO, "generado": _iso(ahora), "vencimiento": VENC, "pago_supuesto": PAGO, "equilibrio": round(100 / (1 + PAGO / 100), 1),
            "ahora": actuales, "cerca": sorted(cercas, key=lambda x: x["eta_min"]), "real": tally(acum, lecturas), "estudio": est, "acumulado": acum, "lecturas": lecturas}


def publico(d: dict) -> dict:
    """Lo que lee la app: lecturas de ahora, % real, estudio y las últimas 12 ya cerradas (buenas y malas)."""
    cerradas = [x for x in d["lecturas"] if x["resultado"] in ("gano", "perdio")][-12:][::-1]
    return {k: d[k] for k in ("generado", "vencimiento", "pago_supuesto", "equilibrio", "ahora", "cerca", "real", "estudio")} | {
        "recientes": [{k: x.get(k) for k in ("mercado", "dir", "pct", "entrada", "vence", "resultado", "titulo")} for x in cerradas]}


def main():
    ruta = Path(sys.argv[1] if len(sys.argv) > 1 else "impulso.json")
    ruta_estado = Path(sys.argv[2] if len(sys.argv) > 2 else "estado.json")
    cache = Path(sys.argv[3] if len(sys.argv) > 3 else "/tmp/lector_cache")
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    from datos import MERCADOS
    estado = json.loads(ruta_estado.read_text(encoding="utf-8"))
    abiertos = {m["nombre"] for m in estado.get("mercados", []) if m.get("operable", m.get("se_mueve"))} if estado.get("mercado_abierto") else set()
    m5s = {}
    for m, inst in MERCADOS.items():
        f = cache / f"{inst.replace('/', '_')}.pkl"
        if f.exists():
            df = pd.read_pickle(f)
            m5s[m] = df[df.index + pd.Timedelta(minutes=5) <= ahora]
    ruta_reg = ruta.with_name(ruta.stem + "_registro.json")
    datos = json.loads(ruta_reg.read_text(encoding="utf-8")) if ruta_reg.exists() else {}
    viejo = (datos.get("estudio") or {}).get("generado")
    con_estudio = not viejo or ahora - pd.Timestamp(viejo) > pd.Timedelta(hours=20)
    out = actualizar(datos, m5s, abiertos, ahora, con_estudio)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta_reg.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    ruta.write_text(json.dumps(publico(out), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    r, e = out["real"], out["estudio"] or {}
    print(f"impulso.json: {len(out['ahora'])} avisos · {len(out['cerca'])} se acercan · real {r['acierto']}% de {r['casos']} · "
          f"estudio {e.get('acierto')}% de {e.get('casos')}")


if __name__ == "__main__":
    main()
