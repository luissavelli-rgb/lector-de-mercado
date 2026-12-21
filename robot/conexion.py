"""Conexión con Exnova a través de la librería NO oficial exnovaapi (CassDs, versión fija en requirements-robot.txt).

Exnova no tiene API oficial: usar esto va contra sus términos y la cuenta puede quedar bloqueada. El dueño de la
cuenta aceptó ese riesgo. Todo pasa por aquí para que:
- cada llamada tenga un tiempo límite (la librería se queda esperando para siempre si se cae la conexión);
- ANTES de cada compra se compruebe en qué saldo se va a operar (PRACTICE o REAL). Si no coincide con el modo
  del archivo de configuración, no se compra.
"""
import logging
import threading
import time

import pandas as pd

log = logging.getLogger("robot")


class TiempoAgotado(Exception):
    """Exnova no respondió a tiempo. El robot se reinicia solo (iniciar_robot.bat) para no dejar hilos colgados."""


def con_limite(segundos, f, *a, **k):
    res = {}

    def correr():
        try:
            res["v"] = f(*a, **k)
        except Exception as e:  # noqa: BLE001 - se devuelve al que llamó
            res["e"] = e

    h = threading.Thread(target=correr, daemon=True)
    h.start()
    h.join(segundos)
    if h.is_alive():
        raise TiempoAgotado(getattr(f, "__name__", "llamada"))
    if "e" in res:
        raise res["e"]
    return res.get("v")


class Exnova:
    def __init__(self, correo, clave, modo):
        if modo not in ("PRACTICE", "REAL"):
            raise ValueError("modo debe ser PRACTICE o REAL")
        self.correo, self.clave, self.modo = correo, clave, modo
        self.api = None
        self._abiertos, self._pagos, self._t_info = {}, {}, 0.0

    # ---------- sesión ----------
    def conectar(self, pedir_codigo=input):
        from exnovaapi.stable_api import Exnova as _Exnova   # librería no oficial (ver requirements-robot.txt)
        logging.getLogger("websocket").setLevel(logging.CRITICAL)
        self.api = _Exnova(self.correo, self.clave)
        ok, motivo = con_limite(90, self.api.connect)
        if not ok and motivo == "2FA":
            codigo = pedir_codigo("Exnova te mandó un código por SMS. Escríbelo aquí y presiona Enter: ").strip()
            ok, motivo = con_limite(90, self.api.connect_2fa, codigo)
        if not ok:
            raise RuntimeError(f"No pude entrar a Exnova: {motivo}")
        self.poner_modo()
        log.info("Conectado a Exnova. Saldo %s: %s %s", self.modo, self.saldo(), self.moneda())

    def conectado(self):
        try:
            return bool(self.api) and bool(con_limite(10, self.api.check_connect))
        except Exception:
            return False

    def poner_modo(self):
        con_limite(30, self.api.change_balance, self.modo)
        real = self.modo_actual()
        if real != self.modo:
            raise RuntimeError(f"Pedí el saldo {self.modo} y Exnova quedó en {real}. No opero.")

    def modo_actual(self):
        return con_limite(30, self.api.get_balance_mode)

    def saldo(self):
        return con_limite(30, self.api.get_balance)

    def moneda(self):
        return con_limite(30, self.api.get_currency)

    def hora(self):
        """Hora del servidor de Exnova (segundos desde 1970)."""
        t = self.api.get_server_timestamp()
        return float(t) if t else time.time()

    # ---------- mercados ----------
    def info(self, forzar=False):
        """Qué está abierto y cuánto paga, por tipo (turbo = 1-5 min, binary = horas fijas cada 15 min). Cada 10 min."""
        if forzar or time.time() - self._t_info > 600 or not self._abiertos:
            abiertos = con_limite(60, self.api.get_all_open_time)
            pagos = con_limite(60, self.api.get_all_profit)
            self._abiertos = {op: {n: bool(v.get("open")) for n, v in abiertos.get(op, {}).items()} for op in ("turbo", "binary")}
            self._pagos = {n: dict(v) for n, v in pagos.items()}
            self._t_info = time.time()
        return self._abiertos, self._pagos

    def velas_5m(self, activo, cuantas, hasta=None):
        """Velas de 5 min de Exnova; índice = hora de apertura (UTC). Incluye la vela en curso (se filtra afuera)."""
        hasta = int(hasta or self.hora())
        filas = con_limite(45, self.api.get_candles, activo, 300, int(cuantas), hasta) or []
        if not filas:
            return pd.DataFrame(columns=["open", "high", "low", "close"])
        df = pd.DataFrame(filas)
        df.index = pd.to_datetime(df["from"].astype("int64"), unit="s", utc=True)
        df = df.rename(columns={"max": "high", "min": "low"})[["open", "high", "low", "close"]].astype(float)
        return df[~df.index.duplicated(keep="last")].sort_index()

    # ---------- operar ----------
    def comprar(self, monto, activo, direccion, opcion, vence_ts):
        """Una opción binaria con vencimiento EXACTO (hora fija). Devuelve (ok, id_o_mensaje, respuesta)."""
        if self.modo_actual() != self.modo:          # la librería puede reconectar y volver al saldo por defecto
            self.poner_modo()
        ok, ident = con_limite(20, self.api.buy_by_raw_expirations, float(monto), activo, direccion.lower(), opcion, int(vence_ts))
        resp = {}
        try:
            resp = dict(self.api.api.buy_multi_option.get("buyraw") or {})
        except Exception:
            pass
        return bool(ok and ident), ident, resp

    def cerradas(self, cuantas=30):
        """Últimas opciones binarias cerradas de este saldo."""
        r = con_limite(30, self.api.get_optioninfo_v2, cuantas)
        return (r or {}).get("msg", {}).get("closed_options", []) if isinstance(r, dict) else []
