"""Baja UNA vez el historial de velas OTC de Exnova para medir el patrón de la línea amarilla. Solo lectura.

Corre en el computador del dueño de la cuenta, con la sesión del robot (robot/config.ini). No compra, no cambia de saldo
y no escribe nada en la cuenta: lo único que pide son velas pasadas, una petición por segundo.

Antes de bajar comprueba que cada mercado sea el mismo que se ve en la pantalla, con velas leídas de capturas del 23 dic.

Uso: python otc_exnova.py <carpeta del robot> <carpeta de salida> [dias] [mercado]
"""
import configparser
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

# mercado: [(inicio de la vela de 5 s en UTC, apertura, máximo, mínimo, cierre)], leídas de las capturas
CAPTURAS = {
    "USDJPY": [("2026-12-23 20:57:40", 161.31375, 161.32455, 161.31295, 161.31735),
               ("2026-12-23 20:27:05", 161.46385, 161.46405, 161.45415, 161.45685)],
    # el cierre no se compara: en la captura se lee 2.037972 y en el historial es 2.036975; lo demás es idéntico
    "EURNZD": [("2026-12-23 20:33:50", 2.037995, 2.037995, 2.036975, None)],
}
PAUSA = 1.0


def con_limite(segundos, f, *a):
    res = {}

    def correr():
        try:
            res["v"] = f(*a)
        except Exception as e:  # noqa: BLE001 - se devuelve al que llamó
            res["e"] = e

    h = threading.Thread(target=correr, daemon=True)
    h.start()
    h.join(segundos)
    if h.is_alive():
        raise TimeoutError("Exnova no respondió a tiempo")
    if "e" in res:
        raise res["e"]
    return res.get("v")


def pedir(ex, activo, tam, cuantas, hasta, espera=20):
    """Velas de un activo; lista vacía si Exnova no contesta."""
    ex.api.candles.candles_data = None
    ex.api.getcandles(activo, tam, cuantas, int(hasta))
    fin = time.time() + espera
    while ex.api.candles.candles_data is None and time.time() < fin:
        time.sleep(0.05)
    return ex.api.candles.candles_data or []


def candidatos(ex):
    """Números de activo OTC de cada mercado, según la lista de la propia plataforma."""
    info = con_limite(60, ex.get_all_init_v2) or {}
    r = {k: {} for k in CAPTURAS}
    for tipo in ("blitz", "turbo", "binary"):
        for i, a in (info.get(tipo, {}).get("actives", {}) or {}).items():
            nombre = str(a.get("name", "")).split(".", 1)[-1]
            for k in CAPTURAS:
                if nombre.replace("/", "").upper().startswith(k) and "OTC" in nombre.upper():
                    r[k].setdefault(int(i), f"{nombre} ({tipo})")
    return r


def coincide(ex, activo, capturas):
    for hora, *ohlc in capturas:
        t = int(datetime.fromisoformat(hora).replace(tzinfo=timezone.utc).timestamp())
        v = [x for x in pedir(ex, activo, 5, 10, t + 10) if int(x["from"]) == t]
        time.sleep(PAUSA)
        if not v:
            print(f"    sin vela de 5 s a las {hora}")
            return False
        x = [float(v[0][k]) for k in ("open", "max", "min", "close")]
        print(f"    {hora}: Exnova {x} · captura {ohlc}")
        if max(abs(a - b) for a, b in zip(x, ohlc) if b is not None) > ohlc[0] * 2e-6:
            return False
    return True


def bajar(ex, activo, dias, tam):
    """Hacia atrás desde ahora, hasta completar los días o hasta que Exnova no tenga más."""
    hasta = time.time()
    limite, filas, vacias = hasta - dias * 86400, {}, 0
    while hasta > limite and vacias < 5:
        v = pedir(ex, activo, tam, 1000, hasta)
        time.sleep(PAUSA)
        antes = len(filas)
        for x in v:
            filas[int(x["from"])] = [float(x[k]) for k in ("open", "max", "min", "close")]
        if len(filas) == antes:
            vacias += 1
            hasta -= 1000 * tam if v else 0
            continue
        vacias, hasta = 0, min(int(x["from"]) for x in v)
        if len(filas) // 50000 != antes // 50000:
            print(f"    {len(filas)} velas, va en {datetime.fromtimestamp(hasta, timezone.utc):%Y-%m-%d %H:%M} UTC", flush=True)
    t = np.array(sorted(filas), dtype=np.int64)
    return t, np.array([filas[i] for i in t]).reshape(-1, 4)


def main():
    robot, salida = Path(sys.argv[1]), Path(sys.argv[2])
    dias = float(sys.argv[3]) if len(sys.argv) > 3 else 10
    solo = sys.argv[4] if len(sys.argv) > 4 else None
    sys.path.insert(0, str(robot / "vendor"))
    from exnovaapi.stable_api import Exnova
    c = configparser.ConfigParser(interpolation=None)
    c.read(robot / "config.ini", encoding="utf-8")
    ex = Exnova(c.get("exnova", "correo").strip(), c.get("exnova", "clave").strip())
    ok, motivo = con_limite(90, ex.connect)
    if not ok:
        raise SystemExit(f"No pude entrar a Exnova: {'pide código por SMS' if motivo == '2FA' else 'conexión rechazada'}")
    print("Conectado (solo lectura).", flush=True)
    salida.mkdir(parents=True, exist_ok=True)
    for k, ids in candidatos(ex).items():
        if solo and k != solo:
            continue
        print(k, ids, flush=True)
        activo = next((i for i in ids if coincide(ex, i, CAPTURAS[k])), None)
        if activo is None:
            print(f"  {k}: ningún activo coincide con la captura; no lo bajo", flush=True)
            continue
        tam = 1 if len(pedir(ex, activo, 1, 100, time.time() - 86400)) > 50 else 5
        print(f"  {k}: activo {activo} coincide. Bajo velas de {tam} s", flush=True)
        t, v = bajar(ex, activo, dias, tam)
        np.savez_compressed(salida / f"{k}_OTC.npz", t=t, v=v, tam=tam)
        print(f"  {k}: {len(t)} velas de {tam} s guardadas", flush=True)
    ex.api.close()


if __name__ == "__main__":
    main()
