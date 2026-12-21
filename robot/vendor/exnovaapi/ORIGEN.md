# exnovaapi (copia fijada)

- Origen: https://github.com/CassDs/exnovaapi, commit c51251f7b901b5c19c5f247dfcb5c651df938ce8 (25 oct 2026). Licencia MIT (según su setup.py).
- Revisada: solo se conecta a auth.trade.exnova.com, ws.trade.exnova.com y event.trade.exnova.com.
- Cambios nuestros (marcados "lector-de-mercado"):
  1. api.py: se ENCIENDE la verificación de certificados (el original la apagaba en el login y en el websocket),
     para que nadie en la red pueda hacerse pasar por Exnova y ver la contraseña.
  2. Se agregan los __init__.py que faltaban (sin ellos pip no instalaba la carpeta http).
- No cambies estos archivos sin revisarlos: manejan la contraseña.
