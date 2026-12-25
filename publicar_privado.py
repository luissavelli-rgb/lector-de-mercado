"""Sube los datos en vivo a Supabase, donde solo los leen las personas invitadas.

Uso: python publicar_privado.py est/estado.json est/cripto.json ...
Sin los secretos SUPABASE_URL y SUPABASE_SECRET_KEY no hace nada."""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone


def pedir(url, llave, ruta, cuerpo, extra=None):
    cab = {"apikey": llave, "Content-Type": "application/json", **(extra or {})}
    if not llave.startswith("sb_"):          # las llaves viejas (JWT) también van como Bearer
        cab["Authorization"] = f"Bearer {llave}"
    req = urllib.request.Request(url.rstrip("/") + "/rest/v1/" + ruta, json.dumps(cuerpo).encode(), cab, method="POST")
    with urllib.request.urlopen(req, timeout=20) as r:
        r.read()


def main(rutas):
    url, llave = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_SECRET_KEY")
    if not url or not llave:
        return 0
    ahora = datetime.now(timezone.utc).isoformat()
    filas = []
    for ruta in rutas:
        try:
            with open(ruta, encoding="utf-8") as f:
                filas.append({"archivo": os.path.basename(ruta), "contenido": json.load(f), "actualizado": ahora})
        except (OSError, ValueError) as e:
            print(f"{ruta}: {e}")
    if filas:
        pedir(url, llave, "datos_vivos?on_conflict=archivo", filas, {"Prefer": "resolution=merge-duplicates,return=minimal"})
    pedir(url, llave, "rpc/borrar_viejo", {})
    print(f"privado: {len(filas)} archivos")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
