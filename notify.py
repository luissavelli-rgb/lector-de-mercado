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
AVISOS_HOR = [(15, "⏰ En 15 min"), (1, "🟢 Entra en 1 min")]


def flecha(d):
    return "⬆️ CALL" if d == "CALL" else "⬇️ PUT"


def enviar(clave, titulo, cuerpo, ruta, cuando=None, ttl=900):
    body = {"app_id": APP_ID, "target_channel": "push", "included_segments": ["Total Subscriptions"],
            "headings": {"en": titulo, "es": titulo}, "contents": {"en": cuerpo, "es": cuerpo},
            "web_url": URL_APP + "#" + ruta, "ttl": ttl, "chrome_web_icon": URL_APP + "icono-192.png"}
    if cuando is not None:
        body["send_after"] = cuando.strftime("%Y-%m-%d %H:%M:%S GMT+0000")
    r = requests.post(API, json=body, timeout=20, headers={"Authorization": f"Key {clave}"})
    ok = r.status_code < 300 and not r.json().get("errors")
    print(("  enviado " if ok else "  ERROR ") + titulo + ("" if ok else f" · {r.status_code} {r.text[:200]}"))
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
    if not estado.get("mercado_abierto"):
        print("Mercado cerrado: sin avisos.")
        return
    gen = datetime.fromisoformat(estado["generado"].replace("Z", "+00:00"))
    if ahora - gen > timedelta(minutes=15):
        print("estado.json viejo: no se avisa nada.")
        return
    for p in estado["proximas"]:
        if p.get("exnova_cerrado"):
            continue
        entrada = datetime.fromisoformat(p["entrada"].replace("Z", "+00:00"))
        if not (ahora < entrada <= ahora + timedelta(minutes=60)):
            continue
        txt = f"{p['mercado']} {flecha(p['dir'])} {p['min']} min · {round(p['pct'])}% · entra {entrada.astimezone(timezone(timedelta(hours=-5))):%I:%M %p}".replace(" 0", " ")
        for mins, tit in AVISOS_HOR:
            k = f"{p['id']}|{mins}"
            cuando = entrada - timedelta(minutes=mins)
            if k in enviadas or cuando < ahora - timedelta(minutes=1):
                continue
            if enviar(clave, f"{tit}: {p['mercado']}", txt, "senal/" + quote(p["id"], safe=""),
                      cuando if cuando > ahora + timedelta(seconds=30) else None, ttl=mins * 60 + 60):
                enviadas[k] = ahora.isoformat()
    for a in estado["alertas"]:
        k = a["id"]
        if k in enviadas:
            continue
        if a["tipo"] == "cerca":
            tit = f"⏳ Atenta: {a['mercado']} se acerca"
            txt = f"Posible {flecha(a['dir'])} {a['min']} min ({round(a['pct'])}%). Solo si {a.get('regla', 'se confirma')}."
        else:
            tit = f"🔔 Ahora: {a['mercado']} {flecha(a['dir'])} {a['min']} min"
            txt = f"{a.get('texto', '')} Acertó {round(a['pct'])}% en casos parecidos. Vale solo unos minutos."
            if a.get("estrategia") in ("reb", "r30"):
                txt += " 🧪 En prueba."
        if enviar(clave, tit, txt.strip(), "senal/" + quote(a["id"], safe=""), ttl=600):
            enviadas[k] = ahora.isoformat()
    limite = (ahora - timedelta(days=3)).isoformat()
    enviadas = {k: v for k, v in enviadas.items() if v >= limite}
    ruta_env.write_text(json.dumps(enviadas, ensure_ascii=False, indent=0))


if __name__ == "__main__":
    main()
