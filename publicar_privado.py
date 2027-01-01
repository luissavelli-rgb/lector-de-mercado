"""Sube los datos en vivo a Supabase, donde solo los leen las personas con cuenta, y avisa si alguien pidió entrar.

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
        texto = r.read()
    return json.loads(texto) if texto else None


def avisar_solicitudes(url, llave):
    """Avisa al teléfono de quien administra que alguien pidió su cuenta: nombre y quién le invitó, nunca el correo ni el teléfono."""
    piden = pedir(url, llave, "rpc/solicitudes_por_avisar", {})
    clave = os.environ.get("ONESIGNAL_KEY")
    if not piden or not clave:
        return
    import notify
    def linea(p):
        return p["nombre"] + (f". Le invitó: {p['invito']}" if p["invito"] else "")
    TEXTOS = {"pide": ("👤 Una persona pide entrar", "Toca para aprobar o rechazar."),
              "prueba": ("🎁 Una persona empezó su prueba gratis", "Ya está adentro. Toca para ver sus datos."),
              "sigue": ("⭐ Una persona quiere seguir", "Terminó su prueba y tocó \"Quiero seguir\".")}
    if len(piden) == 1:
        titulo, que = TEXTOS[piden[0].get("tipo", "pide")]
        cuerpo = f"{linea(piden[0])}. {que}"
    else:
        titulo = f"👤 {len(piden)} novedades de personas"
        cuerpo = ", ".join(p["nombre"] for p in piden[:3]) + (" y más" if len(piden) > 3 else "") + ". Toca para verlas."
    if notify.enviar(clave, titulo, cuerpo, "solicitudes", ttl=86400, dato="solicitud",
                     filtros=[{"field": "tag", "key": "admin", "relation": "=", "value": "1"}], url=notify.URL_APP + "uso.html"):
        pedir(url, llave, "rpc/solicitudes_por_avisar", {"marcar": [p["correo"] for p in piden]})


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
    avisar_solicitudes(url, llave)
    print(f"privado: {len(filas)} archivos")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
