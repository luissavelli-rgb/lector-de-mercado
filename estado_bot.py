"""Memoria del bot entre vueltas (avisos ya enviados, registro de cripto), guardada en Supabase. Nadie más la lee: ni las cuentas.

Uso: python estado_bot.py traer est     al arrancar; falla si no puede, porque sin memoria repetiría avisos y perdería el registro
     python estado_bot.py guardar est   en cada vuelta; sube solo lo que cambió"""
import hashlib
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from publicar_privado import pedir

PROPIOS = ("enviadas.json", "enviadas_cripto.json", "cripto_registro.json", "avisos_estado.json")
VIVOS = ("estado.json", "cripto.json", "descubrimientos.json")      # estos los sube publicar_privado.py
HUELLAS = ".subidos"
ESPERAS = (0, 10, 30, 60, 120, 300, 300, 300)                       # segundos: aguanta ~18 min sin Supabase


def leer(url, llave, tabla):
    cab = {"apikey": llave}
    if not llave.startswith("sb_"):
        cab["Authorization"] = f"Bearer {llave}"
    req = urllib.request.Request(f"{url.rstrip('/')}/rest/v1/{tabla}?select=archivo,contenido", headers=cab)
    with urllib.request.urlopen(req, timeout=30) as r:
        return {f["archivo"]: f["contenido"] for f in json.loads(r.read())}


def huella(texto):
    return hashlib.sha256(texto.encode()).hexdigest()


def traer(url, llave, carpeta):
    for i, espera in enumerate(ESPERAS):
        time.sleep(espera)
        try:
            propios, vivos = leer(url, llave, "estado_bot"), leer(url, llave, "datos_vivos")
            break
        except (OSError, ValueError) as e:
            print(f"intento {i + 1}: {e}")
    else:
        return 1
    if not propios:                      # solo pasa si la tabla se vació: no seguir con la memoria en blanco sin que alguien lo sepa
        print("La tabla estado_bot está vacía. Para empezar de cero, insertar una fila: enviadas.json con contenido '{}'.")
        return 3
    carpeta.mkdir(parents=True, exist_ok=True)
    for n in PROPIOS:
        if n in propios:
            json.loads(propios[n])       # si llegó dañado, mejor fallar aquí
            (carpeta / n).write_text(propios[n], encoding="utf-8")
    for n in VIVOS:
        if n in vivos:
            (carpeta / n).write_text(json.dumps(vivos[n], ensure_ascii=False), encoding="utf-8")
    (carpeta / HUELLAS).write_text(json.dumps({n: huella(t) for n, t in propios.items()}))
    print(f"memoria: {len(propios)} archivos")
    return 0


def guardar(url, llave, carpeta):
    ruta = carpeta / HUELLAS
    subidos = json.loads(ruta.read_text()) if ruta.exists() else {}
    filas = []
    for n in PROPIOS:
        if not (carpeta / n).exists():
            continue
        texto = (carpeta / n).read_text(encoding="utf-8")
        try:
            json.loads(texto)            # nunca pisar la copia buena con un archivo a medio escribir
        except ValueError as e:
            print(f"{n}: {e}")
            continue
        if subidos.get(n) != huella(texto):
            filas.append({"archivo": n, "contenido": texto, "actualizado": datetime.now(timezone.utc).isoformat()})
    if filas:
        pedir(url, llave, "estado_bot?on_conflict=archivo", filas, {"Prefer": "resolution=merge-duplicates,return=minimal"})
        ruta.write_text(json.dumps({**subidos, **{f["archivo"]: huella(f["contenido"]) for f in filas}}))
    print(f"memoria: {len(filas)} archivos cambiaron")
    return 0


if __name__ == "__main__":
    u, k = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_SECRET_KEY")
    if not u or not k:
        sys.exit("Faltan SUPABASE_URL o SUPABASE_SECRET_KEY")
    sys.exit({"traer": traer, "guardar": guardar}[sys.argv[1]](u, k, Path(sys.argv[2])))
