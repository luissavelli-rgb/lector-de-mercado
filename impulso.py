"""🎲 "Tengo ganas de operar": la mejor lectura a 15 min de cada mercado abierto, SIN ventaja probada.

    python impulso.py est/impulso.json est/estado.json [carpeta_cache]

Escribe dos archivos: impulso.json (pequeño, lo lee la app cada minuto) e impulso_registro.json (todas las
lecturas de los últimos días y el contador acumulado desde el primer día, para cerrarlas y medir el % real).

Cada 5 min (en el ciclo del bot), para cada mercado cuya sesión está abierta:
  1. Mira la última vela de 5 min cerrada (vela i): tendencia, fuerza (RSI) y lugar en el rango de 5 h.
  2. Busca en los últimos 20 días los momentos en que el mercado estaba igual y cuenta cuántas veces
     subió o bajó 15 min después. La dirección con más casos es la "lectura".
  3. La entrada es el cierre de la SIGUIENTE vela de 5 min (vela i+1), para que dé tiempo de verla y entrar.
     Vence 15 min después. Empate = pérdida.
Cada lectura se anota y se cierra con las velas reales: así el % de acierto que se muestra es el real de
este modo, sea bueno o malo. Se muestra siempre, sin filtrar.

Una vez al día también calcula el "estudio": lo que habría pasado con esta misma regla en los últimos 7 días.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from analisis import preparar
from lectura import _estado, _episodios, TXT_TEND, TXT_RSI, TXT_LUGAR

VENC = 15
K = VENC // 5
VENTANA = pd.Timedelta(days=20)
MIN_CASOS = 30
GUARDAR_DIAS = 3          # lecturas sueltas; el conteo total vive en "acumulado"
PAGO = 85


def _iso(t):
    return pd.Timestamp(t).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def preparar_arrays(m5: pd.DataFrame) -> dict:
    """Todo lo que hace falta para leer cualquier vela sin recalcular indicadores."""
    df = preparar(m5)
    est = _estado(df)
    idx = df.index
    c = df.close.to_numpy()
    n = len(df)
    # resultado de cada vela j si se hubiera leído en ella: entrada al cierre de j+1, salida al cierre de j+1+K
    ent = np.full(n, np.nan)
    sal = np.full(n, np.nan)
    ent[:-1] = c[1:]
    sal[:n - 1 - K] = c[1 + K:]
    seguido = np.zeros(n, dtype=bool)
    if n > 1 + K:
        seguido[:n - 1 - K] = (idx[1 + K:] - idx[:n - 1 - K]) == pd.Timedelta(minutes=5 * (1 + K))
    ok_ind = df[["piso", "techo", "atr", "ema50"]].notna().all(axis=1).to_numpy()
    return {"idx": idx, "c": c, "ent": ent, "sal": sal, "seguido": seguido & ok_ind, "ok": ok_ind,
            "tend": est.tend.to_numpy(), "rsi": est.rsi.to_numpy(), "lugar": est.lugar.to_numpy()}


def leer(a: dict, i: int) -> dict | None:
    """Lectura en la vela i, usando solo casos cuyo resultado ya se conocía al cierre de la vela i."""
    if not a["ok"][i]:
        return None
    idx = a["idx"]
    # casos j con salida (j+1+K) <= i, dentro de los 20 días anteriores
    fin = i - 1 - K
    if fin <= 0:
        return None
    ini = int(np.searchsorted(idx, idx[i] - VENTANA))
    rango = slice(ini, fin + 1)
    base = a["seguido"][rango].copy()
    usados = None
    for intento in (("tend", "rsi", "lugar"), ("tend", "lugar"), ("tend",)):
        m = base.copy()
        for col in intento:
            m &= a[col][rango] == a[col][i]
        pos = _episodios(m, K) + ini
        usados = intento
        if len(pos) >= MIN_CASOS:
            break
    n = len(pos)
    if n < 10:
        return None
    sube = int(np.sum(a["sal"][pos] > a["ent"][pos]))
    baja = int(np.sum(a["sal"][pos] < a["ent"][pos]))
    dirc = "CALL" if sube >= baja else "PUT"
    pct = 100 * max(sube, baja) / n
    txt = {"tend": TXT_TEND, "rsi": TXT_RSI, "lugar": TXT_LUGAR}
    return {"dir": dirc, "pct": round(pct, 1), "n": n,
            "por_que": ", ".join(txt[col][int(a[col][i])] for col in usados)}


def resultado(a: dict, i: int, dirc: str):
    """None si todavía no se sabe; True/False si ya venció."""
    if not a["seguido"][i] and i + 1 + K < len(a["c"]):
        return "sin_datos"
    if i + 1 + K >= len(a["c"]) or np.isnan(a["sal"][i]):
        return None
    d = 1 if dirc == "CALL" else -1
    return bool((a["sal"][i] - a["ent"][i]) * d > 0)


def estudio(arrays: dict, ahora: pd.Timestamp, dias=7) -> dict:
    """Qué habría pasado con esta regla en los últimos `dias` días (6-20 h UTC, todos los mercados)."""
    gan = tot = 0
    gan60 = tot60 = 0
    for a in arrays.values():
        idx = a["idx"]
        horas = idx.hour
        for i in np.flatnonzero((idx >= ahora - pd.Timedelta(days=dias)) & (horas >= 6) & (horas < 20)):
            r = resultado(a, i, "CALL")
            if r is None or r == "sin_datos":
                continue
            lec = leer(a, i)
            if lec is None:
                continue
            g = resultado(a, i, lec["dir"])
            tot += 1
            gan += int(g)
            if lec["pct"] >= 60:
                tot60 += 1
                gan60 += int(g)
    return {"acierto": round(100 * gan / tot, 1) if tot else None, "casos": tot,
            "acierto_60": round(100 * gan60 / tot60, 1) if tot60 else None, "casos_60": tot60,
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
    acum = datos.get("acumulado") or {"casos": 0, "ganadas": 0, "casos_60": 0, "ganadas_60": 0, "desde": _iso(ahora)}
    lecturas = [x for x in datos.get("lecturas", [])
                if x["resultado"] == "pendiente" or pd.Timestamp(x["entrada"]) >= ahora - pd.Timedelta(days=GUARDAR_DIAS)]
    por_id = {x["id"]: x for x in lecturas}
    arrays, actuales = {}, []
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
            continue
        fila = {"id": f"{m}|{_iso(vela)}", "mercado": m, "vela": _iso(vela), "entrada": _iso(entrada),
                "vence": _iso(entrada + pd.Timedelta(minutes=VENC)), "dir": lec["dir"], "pct": lec["pct"], "n": lec["n"],
                "por_que": lec["por_que"], "precio_lectura": float(a["c"][i]), "resultado": "pendiente",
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
    actuales.sort(key=lambda x: -x["pct"])
    return {"generado": _iso(ahora), "vencimiento": VENC, "pago_supuesto": PAGO, "equilibrio": round(100 / (1 + PAGO / 100), 1),
            "ahora": actuales, "real": tally(acum, lecturas), "estudio": est, "acumulado": acum, "lecturas": lecturas}


def publico(d: dict) -> dict:
    """Lo que lee la app: lecturas de ahora, % real, estudio y las últimas 12 ya cerradas (buenas y malas)."""
    cerradas = [x for x in d["lecturas"] if x["resultado"] in ("gano", "perdio")][-12:][::-1]
    return {k: d[k] for k in ("generado", "vencimiento", "pago_supuesto", "equilibrio", "ahora", "real", "estudio")} | {
        "recientes": [{k: x[k] for k in ("mercado", "dir", "pct", "entrada", "vence", "resultado")} for x in cerradas]}


def main():
    ruta = Path(sys.argv[1] if len(sys.argv) > 1 else "impulso.json")
    ruta_estado = Path(sys.argv[2] if len(sys.argv) > 2 else "estado.json")
    cache = Path(sys.argv[3] if len(sys.argv) > 3 else "/tmp/lector_cache")
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    from datos import MERCADOS
    estado = json.loads(ruta_estado.read_text(encoding="utf-8"))
    abiertos = {m["nombre"] for m in estado.get("mercados", []) if m.get("se_mueve")} if estado.get("mercado_abierto") else set()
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
    print(f"impulso.json: {len(out['ahora'])} lecturas ahora · real {r['acierto']}% de {r['casos']} · "
          f"estudio {e.get('acierto')}% de {e.get('casos')}")


if __name__ == "__main__":
    main()
