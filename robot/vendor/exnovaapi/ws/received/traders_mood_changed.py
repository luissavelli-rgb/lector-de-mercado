"""Module for Exnova websocket."""
import time


def traders_mood_changed(api, message):
    if message["name"] == "traders-mood-changed":
        # lector-de-mercado: se guarda también por instrumento y con la hora, y un mensaje raro no tumba la conexión
        msg = message.get("msg")
        if not isinstance(msg, dict) or "asset_id" not in msg or "value" not in msg:
            return
        api.traders_mood[msg["asset_id"]] = msg["value"]
        api.traders_mood_detalle[(msg["asset_id"], str(msg.get("instrument", "")))] = (msg["value"], time.time())
