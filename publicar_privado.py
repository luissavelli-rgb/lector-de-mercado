"""Sube los datos en vivo a Supabase, donde solo los leen las personas con cuenta, avisa si alguien pidió entrar y cuida la comunidad.

Uso: python publicar_privado.py est/estado.json est/cripto.json ...
Sin los secretos SUPABASE_URL y SUPABASE_SECRET_KEY no hace nada."""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone


def pedir(url, llave, ruta, cuerpo, extra=None, servicio="/rest/v1/", metodo="POST"):
    cab = {"apikey": llave, "Content-Type": "application/json", **(extra or {})}
    if not llave.startswith("sb_"):          # las llaves viejas (JWT) también van como Bearer
        cab["Authorization"] = f"Bearer {llave}"
    req = urllib.request.Request(url.rstrip("/") + servicio + ruta, json.dumps(cuerpo).encode(), cab, method=metodo)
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


def cuidar_comunidad(url, llave):
    """Avisa a quien administra si hay publicaciones por revisar (solo cuántas) y borra las fotos que ya no usa ninguna."""
    n, clave = pedir(url, llave, "rpc/muro_por_avisar", {}), os.environ.get("ONESIGNAL_KEY")
    if n and clave:
        import notify
        if notify.enviar(clave, "👥 Comunidad: " + ("1 publicación por revisar" if n == 1 else f"{n} publicaciones por revisar"), "Toca para publicarla u ocultarla." if n == 1 else "Toca para verlas.",
                         "comunidad/revisar", ttl=86400, dato="comunidad", filtros=[{"field": "tag", "key": "admin", "relation": "=", "value": "1"}]):
            pedir(url, llave, "rpc/muro_por_avisar", {"marcar": True})
    sobran = pedir(url, llave, "rpc/muro_limpiar", {})
    if sobran:
        pedir(url, llave, "object/muro", {"prefixes": sobran}, servicio="/storage/v1/", metodo="DELETE")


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
    try:
        cuidar_comunidad(url, llave)
    except Exception as e:                   # la comunidad nunca detiene los datos en vivo
        print(f"comunidad: {e}")
    print(f"privado: {len(filas)} archivos")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
