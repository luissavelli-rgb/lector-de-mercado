"""Nuevos descubrimientos (descubrimientos.json): una vez al día, con las velas de 5 min de los últimos 21 días.

    python descubrimientos.py reg/descubrimientos.json [carpeta_cache]

Busca horas del día en que un mercado fue casi siempre al mismo lado en los últimos 7 días Y que ya venía
funcionando en los 14 días anteriores. Todo sale como "en prueba": nunca cambia las señales reales.
Con miles de combinaciones, algunas salen altas por pura suerte; por eso se pide que se sostenga en los dos tramos.
También avisa si un horario activo se está debilitando.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from datos import MERCADOS
from horarios import HORARIOS, LONDRES

VENCS = [5, 15, 30]
MIN_RECIENTE, MIN_ANTES = 5, 8


def _cargar(cache: Path):
    out = {}
    for m, inst in MERCADOS.items():
        f = cache / f"{inst.replace('/', '_')}.pkl"
        if f.exists():
            out[m] = pd.read_pickle(f)
    return out


def buscar(velas: dict, ahora: pd.Timestamp):
    corte = ahora - pd.Timedelta(days=7)
    activos = {(m, s) for m, s, *_ in HORARIOS}
    hallazgos, debiles = [], []
    for m, df in velas.items():
        if len(df) < 1000:
            continue
        c = df.close
        loc = df.index.tz_convert(LONDRES)
        slot = pd.Series(loc.strftime("%H:%M"), index=df.index)
        for v in VENCS:
            fut = c.shift(-(v // 5))
            ok = (df.index.to_series().shift(-(v // 5)) - df.index.to_series()) == pd.Timedelta(minutes=v)
            # entrada al cierre de la vela del slot (= apertura de la siguiente): se usa el cierre de esa vela
            sube = (fut > c) & ok
            baja = (fut < c) & ok
            d = pd.DataFrame({"slot": slot, "sube": sube, "baja": baja, "ok": ok, "rec": df.index >= corte})
            d = d[(loc.hour >= 6) & (loc.hour < 20) & d.ok]
            g = d.groupby(["slot", "rec"]).agg(n=("ok", "size"), s=("sube", "sum"), b=("baja", "sum")).reset_index()
            for s_, grp in g.groupby("slot"):
                r = grp[grp.rec]
                a = grp[~grp.rec]
                if r.empty or a.empty:
                    continue
                nr, na = int(r.n.iloc[0]), int(a.n.iloc[0])
                if nr < MIN_RECIENTE or na < MIN_ANTES:
                    continue
                for dirc, col in (("CALL", "s"), ("PUT", "b")):
                    pr, pa = 100 * r[col].iloc[0] / nr, 100 * a[col].iloc[0] / na
                    if pr >= 80 and pa >= 62:
                        hallazgos.append({"mercado": m, "slot": s_, "min": v, "dir": dirc, "pr": pr, "nr": nr, "pa": pa, "na": na})
        # horarios activos que se debilitan (últimos 14 días)
        for hm, hs, hmin, hdir, *_ in HORARIOS:
            if hm != m:
                continue
            k = hmin // 5
            sel = (slot == hs) & (df.index >= ahora - pd.Timedelta(days=14))
            idx = np.where(sel.to_numpy())[0]
            idx = idx[idx + k < len(df)]
            if len(idx) < 6:
                continue
            gan = (c.iloc[idx + k].to_numpy() > c.iloc[idx].to_numpy()) if hdir == "CALL" else (c.iloc[idx + k].to_numpy() < c.iloc[idx].to_numpy())
            pct = 100 * gan.mean()
            if pct < 45:
                debiles.append({"mercado": m, "slot": hs, "min": hmin, "dir": hdir, "pct": pct, "n": len(idx)})
    hallazgos = [h for h in hallazgos if (h["mercado"], h["slot"]) not in activos]
    hallazgos.sort(key=lambda h: (h["pr"] * h["nr"] + h["pa"] * h["na"]) / (h["nr"] + h["na"]), reverse=True)
    return hallazgos[:4], debiles


def _bog(slot_londres, ahora):
    hh, mm = map(int, slot_londres.split(":"))
    t = pd.Timestamp(ahora.tz_convert(LONDRES).date(), tz=LONDRES) + pd.Timedelta(hours=hh, minutes=mm + 5)
    return t.tz_convert("America/Bogota").strftime("%I:%M %p").lstrip("0").replace("AM", "a.m.").replace("PM", "p.m.")


def main():
    ruta = Path(sys.argv[1] if len(sys.argv) > 1 else "descubrimientos.json")
    cache = Path(sys.argv[2] if len(sys.argv) > 2 else "/tmp/lector_cache")
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    if ruta.exists():
        viejo = json.loads(ruta.read_text(encoding="utf-8"))
        if ahora - pd.Timestamp(viejo.get("generado")) < pd.Timedelta(hours=20):
            print("descubrimientos: ya se hizo hoy")
            return
    velas = _cargar(cache)
    if not velas:
        print("descubrimientos: sin velas en caché todavía")
        return
    hall, deb = buscar(velas, ahora)
    pat = []
    for h in hall:
        pat.append({"titulo": f"{h['mercado']} {'⬆️ CALL' if h['dir'] == 'CALL' else '⬇️ PUT'} {h['min']} min a las {_bog(h['slot'], ahora)}",
                    "texto": f"Últimos 7 días: **{h['pr']:.0f}% de {h['nr']}**. Los 14 días anteriores: {h['pa']:.0f}% de {h['na']}. "
                             "Se va a seguir midiendo; solo pasa a señal real si se sostiene semanas y lo aprobamos.",
                    "acierto": round((h["pr"] * h["nr"] + h["pa"] * h["na"]) / (h["nr"] + h["na"]), 1), "n": h["nr"] + h["na"],
                    "periodo": "últimos 21 días"})
    for d in deb:
        pat.append({"titulo": f"⚠️ Se debilita: {d['mercado']} {'⬆️ CALL' if d['dir'] == 'CALL' else '⬇️ PUT'} {d['min']} min ({_bog(d['slot'], ahora)})",
                    "texto": f"Este horario activo ganó solo **{d['pct']:.0f}% de {d['n']}** en los últimos 14 días. Puede ser una mala racha; "
                             "si en vivo baja de 54% después de 20 casos, se quita.",
                    "acierto": round(d["pct"], 1), "n": d["n"], "periodo": "últimos 14 días"})
    resumen = ("Revisé cada hora del día en los 7 mercados (5, 15 y 30 min) y comparé la última semana con las dos anteriores. "
               "Con tantas combinaciones algunas salen altas por suerte: por eso aquí solo aparecen las que también venían bien antes, "
               "y aun así están **en prueba**.")
    out = {"generado": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"), "resumen": resumen, "patrones": pat}
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(f"descubrimientos: {len(hall)} patrones, {len(deb)} horarios débiles")


if __name__ == "__main__":
    main()
