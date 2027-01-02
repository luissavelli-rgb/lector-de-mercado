"""Notificaciones push (OneSignal) a partir de estado.json. Se corre en el bucle de 5 min, después de feed.py.

    python notify.py reg/estado.json reg/enviadas.json

- Horarios: se programan con hora exacta (send_after) 15 min y 1 min antes de la entrada.
- Señales y "se acerca a piso/techo": se envían en cuanto el bot las ve.
Cada aviso se manda una sola vez (enviadas.json). Sin la clave ONESIGNAL_KEY no hace nada.
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

import requests

APP_ID = "6ce3c065-308f-441a-93df-3530433f5234"
URL_APP = "https://luissavelli-rgb.github.io/lector-de-mercado/"
API = "https://api.onesignal.com/notifications?c=push"
# (minutos antes, título, interruptor en la app). Cada persona apaga en la app los que no quiera:
# la app pone la etiqueta "no_<interruptor>" y aquí se excluye a quien la tenga.
AVISOS_HOR = [(15, "⏰ En 15 min", "h15"), (5, "⏰ En 5 min", "h5"), (1, "🟢 Entra en 1 min", "senal")]


def flecha(d):
    return "⬆️ CALL" if d == "CALL" else "⬇️ PUT"


PROBADAS = {"hor", "gig", "reb", "r30"}
NOMBRES = {"gig": ("⚡", "Vela gigante"), "reb": ("🔄", "Rebote 15m"), "r30": ("🧲", "Rebote 30m")}   # las que superaron 54% en datos nuevos
# Los avisos de señales van solo a teléfonos con acceso vigente: la app guarda la fecha de fin en la etiqueta "acceso".
# Antes de esta fecha no se exige, para que quienes ya la usan abran la app nueva al menos una vez.
EXIGIR_ACCESO = datetime(2027, 1, 6, tzinfo=timezone.utc)
RESULTADOS = []   # se guardan en avisos_estado.json (privado) para ver si los avisos llegan


def quienes(tipo, solo_miembros=False):
    """Filtro de OneSignal: todos los inscritos menos los que apagaron este tipo de aviso."""
    f = [{"field": "tag", "key": "no_" + t, "relation": "not_exists"} for t in (tipo if isinstance(tipo, list) else [tipo])]
    if solo_miembros:   # ganadas/perdidas son del registro de miembros: solo a quien entró con el código
        f.append({"field": "tag", "key": "miembro", "relation": "=", "value": "1"})
    return f + con_acceso()


def con_acceso():
    ahora = datetime.now(timezone.utc)
    return [{"field": "tag", "key": "acceso", "relation": ">", "value": str(int(ahora.timestamp()))}] if ahora >= EXIGIR_ACCESO else []


def enviar(clave, titulo, cuerpo, ruta, cuando=None, ttl=900, tema=None, tipo="senal", solo_miembros=False, dato=None, filtros=None, url=None):
    body = {"app_id": APP_ID, "target_channel": "push", "filters": filtros or quienes(tipo, solo_miembros),
            "data": {"tipo": dato or (tipo if isinstance(tipo, str) else tipo[0])},
            "headings": {"en": titulo, "es": titulo}, "contents": {"en": cuerpo, "es": cuerpo},
            "web_url": url or URL_APP + "#" + ruta, "ttl": ttl,
            "chrome_web_icon": URL_APP + "equipo-192.png", "chrome_web_badge": URL_APP + "ninja-insignia-96.png",
            "priority": 10,                          # prioridad alta: despierta el teléfono (Android en reposo)
            "ios_interruption_level": "time_sensitive",
            "web_push_topic": (tema or ruta)[:60]}   # un aviso por señal, no se pisan entre sí
    if cuando is not None:
        body["send_after"] = cuando.strftime("%Y-%m-%d %H:%M:%S GMT+0000")
    try:
        r = requests.post(API, json=body, timeout=20, headers={"Authorization": f"Key {clave}"})
        js = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
        errores = js.get("errors")
        ok = r.status_code < 300 and not errores
        detalle = "" if ok else f"{r.status_code} {str(errores or r.text)[:200]}"
        recibieron = js.get("recipients")
    except Exception as x:   # sin red: se reintenta en la próxima vuelta
        ok, detalle, recibieron = False, f"sin conexión: {x}"[:200], None
    print(("  aviso enviado" if ok else "  ERROR en un aviso") +   # sin el título: los registros de Actions son públicos
          ("" if ok else f" · {detalle}"))
    RESULTADOS.append({"t": datetime.now(timezone.utc).isoformat(timespec="seconds"), "titulo": titulo, "ok": ok,
                       "programado": cuando.isoformat(timespec="seconds") if cuando else None, "error": detalle or None,
                       "recibieron": recibieron})
    return ok


def main():
    clave = os.environ.get("ONESIGNAL_KEY", "")
    if not clave:
        print("Sin ONESIGNAL_KEY: no se envían notificaciones.")
        return
    estado = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    ruta_env = Path(sys.argv[2])
    enviadas = json.loads(ruta_env.read_text()) if ruta_env.exists() else {}
    ahora = datetime.now(timezone.utc)
    try:
        avisar_resultados(clave, enviadas, ahora)
        revisar(clave, estado, enviadas, ahora)
    finally:
        guardar_estado(ruta_env.with_name("avisos_estado.json"), ahora)
        limite = (ahora - timedelta(days=3)).isoformat()
        enviadas = {k: v for k, v in enviadas.items() if v >= limite or k.startswith("prueba")}
        ruta_env.write_text(json.dumps(enviadas, ensure_ascii=False, indent=0))


def guardar_estado(ruta, ahora):
    previo = json.loads(ruta.read_text()) if ruta.exists() else {}
    hist = (previo.get("ultimos", []) + RESULTADOS)[-30:]
    buenos = [r for r in hist if r["ok"]]
    ruta.write_text(json.dumps({"revisado": ahora.isoformat(timespec="seconds"), "ultimos": hist,
                                "ultimo_ok": buenos[-1]["t"] if buenos else previo.get("ultimo_ok")},
                               ensure_ascii=False, indent=0))


def revisar(clave, estado, enviadas, ahora):
    # una notificación de prueba al estrenar esta versión: confirma que los avisos llegan
    if "prueba-v2" not in enviadas and enviar(clave, "✅ Avisos de Ninja Trading Community activos",
                                              "Así te llegará cada señal: con sonido y aunque la app esté cerrada.",
                                              "inicio", ttl=3600, tema="prueba", tipo="prueba"):
        enviadas["prueba-v2"] = ahora.isoformat()
    if not estado.get("mercado_abierto"):
        print("Mercado cerrado: sin avisos.")
        return
    gen = datetime.fromisoformat(estado["generado"].replace("Z", "+00:00"))
    if ahora - gen > timedelta(minutes=15):
        print("estado.json viejo: no se avisa nada.")
        return
    for p in estado["proximas"]:
        if p.get("exnova_cerrado") or p.get("bloqueo"):   # regla de riesgo: no se avisa
            continue
        entrada = datetime.fromisoformat(p["entrada"].replace("Z", "+00:00"))
        if not (ahora < entrada <= ahora + timedelta(minutes=60)):
            continue
        txt = f"{p['mercado']} {flecha(p['dir'])} {p['min']} min · {round(p['pct'])}% · entra {entrada.astimezone(timezone(timedelta(hours=-5))):%I:%M %p}".replace(" 0", " ")
        for mins, tit, tipo in AVISOS_HOR:
            k = f"{p['id']}|{mins}"
            cuando = entrada - timedelta(minutes=mins)
            # solo se programa lo que sale en los próximos 6 min (el bot vuelve cada 5): así, si la regla de
            # riesgo bloquea la señal más tarde (pausa), no queda un aviso programado
            if k in enviadas or cuando < ahora - timedelta(minutes=1) or cuando > ahora + timedelta(minutes=6):
                continue
            if enviar(clave, f"{tit}: {p['mercado']}", txt, "senal/" + quote(p["id"], safe=""),
                      cuando if cuando > ahora + timedelta(seconds=30) else None, ttl=mins * 60 + 60, tema=k, tipo=tipo):
                enviadas[k] = ahora.isoformat()
    vivas = {(a["estrategia"], a["mercado"]) for a in estado["alertas"] if a.get("estrategia") in PROBADAS and not a.get("bloqueo")}
    for a in estado["alertas"]:
        k = a["id"]
        par = f"prep|{a.get('estrategia')}|{a['mercado']}"
        if a["tipo"] == "cerca" and par in enviadas:   # ya avisado ("prepárate" sigue en pie): no repetir
            continue
        if k in enviadas or a.get("estrategia") not in PROBADAS or a.get("bloqueo"):   # 🎯 piso/techo no se avisa: no tiene ventaja probada
            continue
        tipo = "prepara" if a["tipo"] == "cerca" else "senal"
        if a["tipo"] == "cerca":   # 🚨 prepárate: que ya esté frente a la pantalla cuando salga el gatillo
            ico, nom = NOMBRES.get(a["estrategia"], ("", ""))
            tit = f"🚨 Prepárate: {a['mercado']} · {ico} {nom}"
            txt = (f"Por qué: {a.get('texto', '').strip()} Gatillo: {flecha(a['dir'])} {a['min']} min SOLO si "
                   f"{a.get('regla', 'se confirma')}. Si no pasa, se cancela y te aviso. Acertó {round(a['pct'])}% en casos parecidos. Abre Exnova ya.")
        else:
            tit = f"🔔 Ahora: {a['mercado']} {flecha(a['dir'])} {a['min']} min"
            txt = f"{a.get('texto', '')} Acertó {round(a['pct'])}% en casos parecidos. Vale solo unos minutos."
            if a.get("estrategia") in ("reb", "r30"):
                txt += " 🧪 En prueba."
        if enviar(clave, tit, txt.strip(), "senal/" + quote(a["id"], safe=""), ttl=900 if tipo == "prepara" else 600, tipo=tipo):
            enviadas[k] = ahora.isoformat()
            if tipo == "prepara":
                enviadas[par] = ahora.isoformat()
            else:
                enviadas.pop(par, None)   # el gatillo salió: el "prepárate" terminó bien
                seguidores(clave, f"{a['estrategia']}|{a['mercado']}", f"{a['mercado']} {flecha(a['dir'])} {a['min']} min",
                           f"{a.get('texto', '')} Entra ya, al precio que haya.", "senal/" + quote(a["id"], safe=""), ahora)
    cancelar(clave, enviadas, vivas, ahora)


def seguidores(clave, k, que, cuerpo, ruta, ahora, tema=None):
    """🚨 Aviso aparte para quien tocó "avísame con alarma fuerte" en este prepárate (etiquetas sigo / sigo_t, 1 h).
    Usa el mismo tema que la señal normal: en el teléfono la reemplaza, no llega doble."""
    desde = int(ahora.timestamp()) - 3600
    f = [{"field": "tag", "key": "sigo", "relation": "=", "value": k},
         {"field": "tag", "key": "sigo_t", "relation": ">", "value": str(desde)}] + con_acceso()
    if not enviar(clave, f"🚨 ¡SE ACTIVÓ! {que}", f"Me pediste que te avisara. {cuerpo}".strip(), ruta, ttl=300,
                  tema=tema or ruta, tipo="senal", filtros=f) and "not subscribed" in (RESULTADOS[-1]["error"] or ""):
        RESULTADOS.pop()   # nadie pidió alarma fuerte para esta: no es un error


def cancelar(clave, enviadas, vivas, ahora):
    """✋ Un "prepárate" cuyo gatillo no salió (la condición ya no se cumple): avisar que se ignore."""
    for par in [k for k in enviadas if k.startswith("prep|")]:
        _, estr, merc = par.split("|", 2)
        if (estr, merc) in vivas:
            continue
        ico, nom = NOMBRES.get(estr, ("", ""))
        if enviar(clave, f"✋ Cancelada: {merc} · {ico} {nom}",
                  "La vela cerró sin cumplir la condición. Ignora esta y sigue con lo tuyo: te aviso cuando salga otra.",
                  "inicio", ttl=600, tema=par, tipo="prepara", dato="cancela"):
            enviadas.pop(par)
            enviadas["cancel|" + par + "|" + ahora.strftime("%H%M")] = ahora.isoformat()


def avisar_resultados(clave, enviadas, ahora):
    """🏆 ganada / perdida, del registro en papel. El archivo lo deja paper_trader.py en el runner (privado)."""
    ruta = Path(os.environ.get("RESULTADOS_NUEVOS", "/nonexistent"))
    if not ruta.exists():
        return
    try:
        lista = json.loads(ruta.read_text() or "[]")
    except ValueError:
        lista = []
    ruta.unlink()
    for r in lista:
        k = "res|" + r["id"]
        if k in enviadas:
            continue
        gano = r["resultado"] == "gano"
        tit = (f"🏆 ¡Ganada! {r['mercado']} {flecha(r['dir'])} {r['min']} min" if gano
               else f"❌ Perdida: {r['mercado']} {flecha(r['dir'])} {r['min']} min")
        txt = f"{r['grupo']} · registro en papel del bot." + ("" if gano else " Las pérdidas son parte del juego: mira el % total en Eficiencia.") + " Toca para ver el gráfico."
        if enviar(clave, tit, txt, "trades/" + quote(r["id"], safe=""), ttl=1800, tema=k, tipo="ganada" if gano else "perdida", solo_miembros=True):
            enviadas[k] = ahora.isoformat()


if __name__ == "__main__":
    main()
