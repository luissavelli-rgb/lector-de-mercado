# exnovaapi (copia fijada)

- Origen: https://github.com/CassDs/exnovaapi, commit c51251f7b901b5c19c5f247dfcb5c651df938ce8 (25 oct 2026). Licencia MIT (según su setup.py).
- Revisada: solo se conecta a auth.trade.exnova.com, ws.trade.exnova.com y event.trade.exnova.com.
- Cambios nuestros (marcados "lector-de-mercado"):
  1. api.py: se ENCIENDE la verificación de certificados (el original la apagaba en el login y en el websocket),
     para que nadie en la red pueda hacerse pasar por Exnova y ver la contraseña.
  2. Se agregan los __init__.py que faltaban (sin ellos pip no instalaba la carpeta http).
  3. ws/received/traders_mood_changed.py y api.py: el % de la multitud se guarda también por instrumento y con la hora
     (traders_mood_detalle). No se usa start_mood_stream: si Exnova no contesta, inventa un 50%.
- No cambies estos archivos sin revisarlos: manejan la contraseña.
