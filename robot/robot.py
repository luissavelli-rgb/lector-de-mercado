"""🤖 Robot de Prueba real: opera en Exnova cada señal PROBADA del Lector, una sola vez, con monto fijo.

- Señales: ⏰ Horarios, ⚡ Vela gigante, 🔄 Rebote 15m, 🧲 Rebote 30m (y 🌙 Rebote cripto si se activa).
  Las mismas reglas del registro de papel (historial.py / cripto_vivo.py), calculadas con las velas de 5 min de la
  propia Exnova al cierre de cada vela, para entrar en los primeros segundos (entrar a tiempo es lo que más importa).
- Una operación por señal. Monto fijo. NUNCA dobla (sin martingala) ni "recupera" pérdidas.
- Solo opera si Exnova tiene el vencimiento EXACTO de la señal; si no, la anota como omitida y por qué.
- Límites del día (hora de Bogotá): máximo de operaciones y pérdida máxima. Al llegar, no abre más hasta mañana.
- Apagado: archivo PARAR.txt en esta carpeta (detener_robot.bat) o robot/interruptor.txt en GitHub = APAGADO.
  Las que ya están abiertas terminan solas en Exnova.
- Todo queda anotado: robot/datos/operaciones.jsonl (en tu PC) y, cifrado con el código, en la rama "real" de
  GitHub para que la app lo muestre en "💵 Prueba real".

Uso (Windows): iniciar_robot.bat   ·   o: py robot\\robot.py
Librería NO oficial: va contra los términos de Exnova; la cuenta puede quedar bloqueada. Riesgo aceptado por el dueño.
"""
import base64
import configparser
import hashlib
import hmac
import json
import logging
import os
import sys
import time
from pathlib import Path

import pandas as pd
import requests

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))   # para usar las reglas del Lector (historial.py, cripto_vivo.py…)
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI / "vendor"))   # exnovaapi fijada y revisada (ver vendor/exnovaapi/ORIGEN.md)

from conexion import Exnova, TiempoAgotado          # noqa: E402
from vencimientos import disponibles, elegir                       # noqa: E402
import historial                                      # noqa: E402
import cripto_vivo                                    # noqa: E402

VERSION = "robot-v1.4"
REPO = "luissavelli-rgb/lector-de-mercado"
RAMA_DATOS = "real"
ARCHIVO_REMOTO = "operaciones_reales.enc"
BOG = "America/Bogota"

ESTRATEGIAS = {"hor": "⏰ Horarios", "gig": "⚡ Vela gigante", "reb": "🔄 Rebote 15m", "r30": "🧲 Rebote 30m"}
GRUPO_CRIPTO = "🌙 Rebote cripto"
# mercado del Lector -> nombres posibles en Exnova (real, nunca OTC)
ACTIVOS = {
    "EUR/USD": ["EURUSD"], "GBP/USD": ["GBPUSD"], "USD/JPY": ["USDJPY"], "AUD/USD": ["AUDUSD"],
    "USD/CAD": ["USDCAD"], "EUR/JPY": ["EURJPY"], "Oro (XAU/USD)": ["XAUUSD", "GOLD"],
}
CRIPTO = {"Bitcoin": ["BTCUSD"], "Ethereum": ["ETHUSD"]}
VELAS_HISTORIA = 1800      # ~6 días de velas de 5 min (lo que usa el registro de papel)
ESPERA_CIERRE_S = 2        # segundos tras el cierre de la vela antes de leerla
ITERACIONES = 210_000      # igual que el registro de papel (la app usa el mismo descifrado)
ABIERTOS = ("abierta", "sin_confirmar")
CONTADAS = ("abierta", "sin_confirmar", "gano", "perdio", "empate", "sin_resultado")

log = logging.getLogger("robot")


# ---------------------------------------------------------------- configuración
class ErrorConfig(SystemExit):
    def __init__(self, texto):
        print(texto)
        super().__init__(9)      # 9 = no reiniciar (iniciar_robot.bat se detiene)


def leer_config(ruta: Path) -> dict:
    if not ruta.exists():
        raise ErrorConfig(f"Falta {ruta.name}. Copia config.ejemplo.ini como config.ini y llénalo (ver LEEME.md).")
    c = configparser.ConfigParser(interpolation=None)   # que una contraseña con % se lea tal cual
    c.read(ruta, encoding="utf-8")
    g = lambda s, k, d=None: c.get(s, k, fallback=d).strip()   # noqa: E731
    cfg = {
        "correo": g("exnova", "correo", ""), "clave": g("exnova", "clave", ""),
        "modo": g("robot", "modo", "PRACTICE").upper(),
        "monto": float(g("robot", "monto", "2000")),
        "max_dia": int(g("robot", "max_operaciones_dia", "20")),
        "perdida_max": float(g("robot", "perdida_max_dia", "50000")),
        "perdida_total": float(g("robot", "perdida_max_total", "0") or 0),   # opcional, apagado por defecto
        "moneda": g("robot", "moneda", "").upper(),
        # no = el límite del día cuenta SOLO las operaciones del robot (las que hagas a mano no lo frenan).
        # si = además mira el saldo de la cuenta (ahí sí cuentan tus operaciones a mano).
        "limite_saldo": g("robot", "limite_por_saldo", "no").lower() in ("si", "sí", "yes", "1", "true"),
        "pago_min": float(g("robot", "pago_minimo", "80")) / 100,
        "atraso_max": int(g("robot", "atraso_max_segundos", "30")),
        "estrategias": [x.strip() for x in g("robot", "estrategias", "hor,gig,reb,r30").split(",") if x.strip()],
        "cripto": g("robot", "cripto", "no").lower() in ("si", "sí", "yes", "1", "true"),
        # monto que crece con la cuenta (solo en REAL): "saldo:monto, saldo:monto"; vacío = monto fijo
        "escalones": sorted((float(a), float(b)) for a, b in (x.split(":") for x in g("robot", "escalones", "").replace(" ", "").split(",") if ":" in x)),
        "escalon_min_ops": int(g("robot", "escalon_min_operaciones", "200")),
        "escalon_min_acierto": float(g("robot", "escalon_min_acierto", "58")),
        "perdida_dia_ops": float(g("robot", "perdida_dia_en_operaciones", "0") or 0),   # 0 = usar perdida_max_dia
        "piso_pico": float(g("robot", "piso_del_pico", "0") or 0),                      # % del saldo más alto; 0 = apagado
        "clave_registro": g("registro", "codigo", ""),
        "token": g("registro", "github_token", ""),
    }
    if cfg["modo"] == "PRACTICE" and c.has_section("practica"):
        # el saldo de práctica puede estar en otra moneda (p. ej. USD) que el real (COP)
        cfg["moneda"] = g("practica", "moneda", cfg["moneda"]).upper()
        cfg["monto"] = float(g("practica", "monto", str(cfg["monto"])))
        cfg["perdida_max"] = float(g("practica", "perdida_max_dia", str(cfg["perdida_max"])))
        cfg["max_dia"] = int(g("practica", "max_operaciones_dia", str(cfg["max_dia"])))
        cfg["cripto"] = g("practica", "cripto", "si" if cfg["cripto"] else "no").lower() in ("si", "sí", "yes", "1", "true")
        cfg["pago_min"] = float(g("practica", "pago_minimo", str(cfg["pago_min"] * 100))) / 100
    malos = [x for x in cfg["estrategias"] if x not in ESTRATEGIAS]
    if malos:
        raise ErrorConfig(f"Estrategias desconocidas en config.ini: {malos}. Usa: {', '.join(ESTRATEGIAS)}")
    if not cfg["correo"] or not cfg["clave"]:
        raise ErrorConfig("Falta correo o clave de Exnova en config.ini.")
    if cfg["modo"] not in ("PRACTICE", "REAL"):
        raise ErrorConfig("modo debe ser PRACTICE (práctica) o REAL.")
    if cfg["monto"] <= 0:
        raise ErrorConfig("El monto tiene que ser mayor que 0.")
    if not cfg["moneda"]:
        raise ErrorConfig("Falta 'moneda' en config.ini (COP o USD): el robot no opera si la cuenta está en otra moneda.")
    return cfg


# ---------------------------------------------------------------- cifrado (mismo formato que el registro de papel)
def _llave(codigo: str, sal: bytes) -> bytes:
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=sal, iterations=ITERACIONES).derive(codigo.encode())


def _cifrar(llave: bytes, texto: str) -> str:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    b = texto.encode("utf-8")
    iv = hmac.new(llave, b, hashlib.sha256).digest()[:12]
    return base64.b64encode(iv).decode() + "." + base64.b64encode(AESGCM(llave).encrypt(iv, b, None)).decode()


def iso(t) -> str:
    return pd.Timestamp(t, unit="s", tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ") if isinstance(t, (int, float)) \
        else pd.Timestamp(t).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def dia_bogota(t_iso: str) -> str:
    return pd.Timestamp(t_iso).tz_convert(BOG).strftime("%Y-%m-%d")


# ---------------------------------------------------------------- robot
class Robot:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        for k, v in (("escalones", []), ("escalon_min_ops", 200), ("escalon_min_acierto", 58.0), ("perdida_dia_ops", 0.0),
                     ("piso_pico", 0.0)):
            cfg.setdefault(k, v)
        self.datos = AQUI / "datos"
        self.datos.mkdir(exist_ok=True)
        self.ruta = self.datos / "operaciones.jsonl"
        self.filas = [json.loads(x) for x in self.ruta.read_text(encoding="utf-8").splitlines() if x.strip()] \
            if self.ruta.exists() else []
        self.ids = {f["id"] for f in self.filas}
        if self.filas and (n := reparar_juntadas(self.filas)):
            log.info("Corregí %d resultados que Exnova había juntado (mismo mercado y vencimiento)", n)
            self.guardar()
        self.ex = Exnova(cfg["correo"], cfg["clave"], cfg["modo"])
        self.velas = {}
        self.ultima_ronda = None
        self.estado_mercados, self.rondas, self.senales_vistas, self.t_latido = {}, 0, 0, time.time()
        self.t_resultados = 0.0
        self.cambio = True
        self.t_subida = 0.0
        self.interruptor = ("ENCENDIDO", 0.0)
        self.saldo = None
        self.moneda = None
        self.pausa = ""

    # ---------- registro local ----------
    def guardar(self):
        tmp = self.ruta.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(f, ensure_ascii=False, sort_keys=True) + "\n" for f in self.filas), encoding="utf-8")
        os.replace(tmp, self.ruta)
        self.cambio = True

    def anotar(self, fila: dict):
        self.filas.append(fila)
        self.ids.add(fila["id"])
        self.guardar()
        icono = {"abierta": "✅ ABIERTA", "omitida": "⏭️ omitida", "rechazada": "⛔ rechazada", "sin_confirmar": "❓ sin confirmar"}
        log.info("%s · %s %s %s %s min · %s", icono.get(fila["estado"], fila["estado"]), fila["grupo"], fila["mercado"],
                 fila["dir"], fila["min"], fila.get("motivo") or f"id {fila.get('id_exnova')}")

    def perdido_hoy(self):
        """Lo que el ROBOT lleva perdido hoy (solo sus operaciones cerradas; negativo = va ganando)."""
        try:
            return round(-sum(x.get("ganancia") or 0 for x in self.hoy(time.time()) if x["estado"] in ("gano", "perdio", "empate")), 2)
        except Exception:
            return None

    def hoy(self, ahora_ts):
        d = dia_bogota(iso(ahora_ts))
        return [f for f in self.filas if f["modo"] == self.cfg["modo"] and f["estado"] in CONTADAS and dia_bogota(f["solicitada"]) == d]

    # ---------- saldo del día (el límite se mide contra el saldo con que empezó el día, hora de Bogotá) ----------
    def saldo_fresco(self):
        self.saldo = self.ex.saldo()
        return float(self.saldo)

    def piso_del_dia(self, ahora_ts):
        """Saldo mínimo de hoy = saldo con que empezó el día − perdida_max_dia. Se guarda en la PC (si el robot se
        reinicia a mitad del día, sigue usando el de la mañana, no el de ese momento)."""
        dia = f"{self.cfg['modo']}|{dia_bogota(iso(ahora_ts))}"
        if getattr(self, "saldo_dia", (None,))[0] != dia:
            ruta = self.datos / "saldo_del_dia.json"
            guardado = json.loads(ruta.read_text()) if ruta.exists() else {}
            if dia not in guardado:
                guardado[dia] = self.saldo_fresco()
                ruta.write_text(json.dumps(guardado, indent=1))
                log.info("Saldo al empezar el día: %s %s · límite: no bajar de %s", guardado[dia], self.moneda,
                         guardado[dia] - self.cfg["perdida_max"])
            self.saldo_dia = (dia, float(guardado[dia]))
        return self.saldo_dia[1] - self.cfg["perdida_max"]

    # ---------- apagado ----------
    def apagado(self) -> str:
        if (AQUI / "PARAR.txt").exists():
            return "apagado en la PC (PARAR.txt)"
        estado, t = self.interruptor
        if time.time() - t > 120:
            try:
                h = {"Accept": "application/vnd.github.raw+json", "User-Agent": "lector-robot"}
                if self.cfg["token"]:
                    h["Authorization"] = f"Bearer {self.cfg['token']}"
                r = requests.get(f"https://api.github.com/repos/{REPO}/contents/robot/interruptor.txt?ref=main", headers=h, timeout=15)
                if r.status_code == 200:
                    estado = "APAGADO" if "APAGADO" in r.text.upper() else "ENCENDIDO"
                self.interruptor = (estado, time.time())
            except Exception as e:   # sin internet: se queda con lo último que leyó
                log.warning("No pude leer el interruptor de GitHub: %r", e)
        return "apagado desde GitHub (interruptor.txt)" if estado == "APAGADO" else ""

    # ---------- velas ----------
    def velas_de(self, mercado, activo, ahora_ts):
        df = self.velas.get(mercado)
        if df is None or len(df) < 200 or ahora_ts - df.index[-1].timestamp() > 3 * 3600:
            a = self.ex.velas_5m(activo, 1000, ahora_ts)
            b = self.ex.velas_5m(activo, VELAS_HISTORIA - 1000, a.index[0].timestamp() - 1) if len(a) else a
            df = pd.concat([b, a])
        else:
            df = pd.concat([df, self.ex.velas_5m(activo, 40, ahora_ts)])
        df = df[~df.index.duplicated(keep="last")].sort_index().iloc[-VELAS_HISTORIA:]
        self.velas[mercado] = df
        return df

    # ---------- una ronda por cierre de vela de 5 min ----------
    def ronda(self, T: int):
        abiertos, pagos = self.ex.info()
        mercados = []
        if self.cfg["estrategias"]:
            mercados += [(m, n, False) for m, n in ACTIVOS.items()]
        if self.cfg["cripto"]:
            mercados += [(m, n, True) for m, n in CRIPTO.items()]
        grupos = {ESTRATEGIAS[x] for x in self.cfg["estrategias"]}
        entrada = pd.Timestamp(T, unit="s", tz="UTC")
        self.rondas += 1
        for mercado, nombres, es_cripto in mercados:
            activo = next((n for n in nombres if abiertos.get("turbo", {}).get(n) or abiertos.get("binary", {}).get(n)), None)
            estado = "abierto" if activo else "cerrado"
            if self.estado_mercados.get(mercado) != estado:
                n0 = activo or nombres[0]
                log.info("%s %s en Exnova (1-5 min: %s · cada 15 min: %s)", mercado, estado.upper(),
                         "sí" if abiertos.get("turbo", {}).get(n0) else "no", "sí" if abiertos.get("binary", {}).get(n0) else "no")
                self.estado_mercados[mercado] = estado
            if not activo:
                if not es_cripto:
                    continue  # forex/oro cerrado en Exnova (noches, fines de semana): no hay nada que operar
                # cripto es 24/7: si Exnova lo muestra cerrado, igual calculo la señal y la anoto como omitida
                activo = nombres[0]
            try:
                m5 = self.velas_de(mercado, activo, self.ex.hora())
            except TiempoAgotado:
                raise
            except Exception as e:
                log.warning("%s: no pude leer velas (%r)", mercado, e)
                continue
            m5 = m5[m5.index + pd.Timedelta(minutes=5) <= entrada]          # solo velas cerradas
            if len(m5) < 100 or m5.index[-1] + pd.Timedelta(minutes=5) != entrada:
                continue      # falta la vela que acaba de cerrar
            if es_cripto:
                for cierre, dirc, precio in cripto_vivo.senales(m5):
                    if cierre == entrada:
                        self.senales_vistas += 1
                        self.intentar(T, mercado, activo, GRUPO_CRIPTO, f"🌙 {mercado} · rompe 5 h → regreso", dirc,
                                      self.venc_cripto(T), precio, m5.index[-1], abiertos, pagos)
            else:
                s = historial.senales(m5, mercado)
                if s.empty:
                    continue
                for r in s[(s.entrada == entrada) & s.grupo.isin(grupos)].itertuples():
                    self.senales_vistas += 1
                    self.intentar(T, mercado, activo, r.grupo, r.patron, r.dir, int(r.min), float(r.precio_entrada), r.vela,
                                  abiertos, pagos)

    # ---------- monto que crece con la cuenta (solo REAL, si hay 'escalones' en config.ini) ----------
    def crece(self) -> bool:
        return self.cfg["modo"] == "REAL" and bool(self.cfg["escalones"] or self.cfg["piso_pico"] or self.cfg["perdida_dia_ops"])

    def tamano(self, en_juego_total):
        """(monto de esta operación, pérdida máxima del día, saldo). Sube de escalón según el capital (saldo + lo que el
        robot tiene en juego) y baja si el capital vuelve a bajar. Para pasar del monto base hace falta además un
        historial REAL de al menos escalon_min_operaciones cerradas con acierto >= escalon_min_acierto."""
        if not self.crece():
            return self.cfg["monto"], self.cfg["perdida_max"], None
        saldo = self.saldo_fresco()
        capital = saldo + en_juego_total
        self.pico(capital)
        monto = self.cfg["monto"]
        cerr = [x for x in self.filas if x["modo"] == "REAL" and x["estado"] in ("gano", "perdio", "empate")]
        acierto = 100 * sum(x["estado"] == "gano" for x in cerr) / len(cerr) if cerr else 0
        if len(cerr) >= self.cfg["escalon_min_ops"] and acierto >= self.cfg["escalon_min_acierto"]:
            for umbral, m in self.cfg["escalones"]:
                if capital >= umbral:
                    monto = max(monto, m)
        if monto != getattr(self, "_monto_log", None):
            log.info("💰 Monto por operación: %s (capital %s, %d cerradas reales, acierto %.1f%%)",
                     f"{monto:,.0f}", f"{capital:,.0f}", len(cerr), acierto)
            self._monto_log = monto
        dia = monto * self.cfg["perdida_dia_ops"] if self.cfg["perdida_dia_ops"] else self.cfg["perdida_max"]
        return monto, dia, saldo

    def pico(self, capital: float) -> float:
        """Capital más alto visto en REAL (se guarda en la PC, sobrevive reinicios). capital=0 solo lo lee."""
        ruta = self.datos / "pico_saldo.json"
        d = json.loads(ruta.read_text()) if ruta.exists() else {}
        if capital > d.get(self.cfg["modo"], 0):
            d[self.cfg["modo"]] = capital
            ruta.write_text(json.dumps(d))
        return d.get(self.cfg["modo"], capital)

    @staticmethod
    def venc_cripto(T: int) -> int:
        """🌙 cripto: la marca de Exnova (:00/:15/:30/:45) más cercana a 10 min o más → 10, 15 o 20 min.
        Probado en investigacion/cripto_venc_resultados.md: 58.4% en los meses que la regla no vio (igual que 10 min
        exactos), y así se puede operar cada señal, no 1 de cada 3. Aprobado por el dueño para la demo (26 dic)."""
        return int(((T + 600 + 899) // 900 * 900 - T) // 60)

    def intentar(self, T, mercado, activo, grupo, patron, dirc, mins, precio, vela, abiertos, pagos):
        clave = f"{mercado}|{pd.Timestamp(vela).strftime('%Y-%m-%dT%H:%MZ')}|{patron}|{dirc}|{int(mins)}"
        ident = f"{self.cfg['modo'][0]}|{clave}"
        if ident in self.ids:
            return
        ahora = self.ex.hora()
        vence = T + 60 * mins
        f = {"id": ident, "clave_papel": clave, "modo": self.cfg["modo"], "mercado": mercado, "activo": activo,
             "grupo": grupo, "patron": patron, "dir": dirc, "min": int(mins), "monto": self.cfg["monto"],
             "moneda": self.moneda, "solicitada": iso(T), "vence": iso(vence), "precio_senal": precio,
             "estado": "omitida", "motivo": "", "version": VERSION}
        if self.cfg["modo"] == "PRACTICE":      # solo se anota para medirlo (multitud.py); no cambia ninguna decisión
            f["multitud"] = self.ex.multitud(activo)
        hoy = self.hoy(ahora)
        # pérdida del día contando lo que ya está en juego: si todas las abiertas salieran mal, ¿pasaría el límite?
        perdido = -sum(x.get("ganancia") or 0 for x in hoy if x["estado"] in ("gano", "perdio", "empate"))
        en_juego = sum(x["monto"] for x in hoy if x["estado"] in ABIERTOS)
        todas = [x for x in self.filas if x["modo"] == self.cfg["modo"]]
        perdido_total = -sum(x.get("ganancia") or 0 for x in todas if x["estado"] in ("gano", "perdio", "empate"))
        en_juego_total = sum(x["monto"] for x in todas if x["estado"] in ABIERTOS)
        monto, perdida_dia, saldo = self.tamano(en_juego_total)
        f["monto"] = monto
        parado = self.datos / "PARADO_TOTAL.txt"
        v = elegir(ahora, vence)
        opcion = v[0] if v else None
        pago = (pagos.get(activo) or {}).get(opcion) if opcion else None
        if self.pausa:
            f["motivo"] = self.pausa
        elif self.crece() and parado.exists():
            f["motivo"] = "parado del todo (PARADO_TOTAL.txt): revisar y borrar ese archivo para volver a operar"
        elif ahora - T > self.cfg["atraso_max"]:
            f["motivo"] = f"llegó tarde ({ahora - T:.0f} s)"
        elif not v:
            f["motivo"] = f"Exnova no tiene vencimiento exacto de {mins} min a esta hora"
        elif not abiertos.get(opcion, {}).get(activo):
            f["motivo"] = f"{activo} cerrado en Exnova para {mins} min ({opcion})"
        elif pago is None or pago < self.cfg["pago_min"]:
            f["motivo"] = f"pago {'desconocido' if pago is None else f'{pago:.0%}'} (< {self.cfg['pago_min']:.0%})"
        elif self.crece() and self.cfg["piso_pico"] and saldo - monto < (pp := self.pico(saldo + en_juego_total) * self.cfg["piso_pico"] / 100) - 1e-9:
            f["motivo"] = (f"el saldo ({saldo:,.0f}) bajaría de {pp:,.0f} = {self.cfg['piso_pico']:g}% del más alto "
                           f"({self.pico(0):,.0f}): PARO DEL TODO hasta revisar")
            parado.write_text(f"{iso(ahora)} {f['motivo']}\nBorra este archivo solo después de revisarlo.\n", encoding="utf-8")
            log.warning("🛑 %s", f["motivo"])
        elif self.cfg["limite_saldo"] and (piso := self.piso_del_dia(ahora)) is not None \
                and self.saldo_fresco() - monto < piso - 1e-9:
            f["motivo"] = (f"el saldo bajaría de {piso:,.0f} (saldo al empezar el día {self.saldo_dia[1]:,.0f}"
                           f" − {self.cfg['perdida_max']:,.0f}): no opero más hoy")
        elif self.cfg["perdida_total"] and perdido_total + en_juego_total + monto > self.cfg["perdida_total"] + 1e-9:
            f["motivo"] = (f"presupuesto total de la prueba ({self.cfg['perdida_total']:g}): perdido {perdido_total:.0f}"
                           f" + en juego {en_juego_total:.0f}")
        elif len(hoy) >= self.cfg["max_dia"]:
            f["motivo"] = f"límite del día ({self.cfg['max_dia']} operaciones)"
        elif perdido + en_juego + monto > perdida_dia + 1e-9:
            f["motivo"] = (f"pérdida máxima del día ({perdida_dia:g}): perdido {perdido:.2f}"
                           f" + en juego {en_juego:.2f} + esta {monto:g}")
        f["opcion"], f["pago"] = opcion, pago
        if f["motivo"]:
            self.anotar(f)
            return
        f["enviada"] = iso(self.ex.hora())
        try:
            ok, idx, resp = self.ex.comprar(monto, activo, dirc, opcion, vence)
        except TiempoAgotado:
            ok, idx, resp = False, None, {}
        f["atraso_s"] = round(pd.Timestamp(f["enviada"]).timestamp() - T, 1)
        if ok:
            f.update(estado="abierta", id_exnova=idx, respuesta=_simple(resp))
            for k in ("value", "open_quote", "price_open"):
                if isinstance(resp.get(k), (int, float)) and resp.get(k) > 0:
                    f["precio_apertura"] = resp[k]
                    break
            for k in ("created", "created_at", "open_time"):
                if resp.get(k):
                    f["abierta"] = iso(float(resp[k]) / (1000 if float(resp[k]) > 1e11 else 1))
                    break
        elif idx is None:
            f.update(estado="sin_confirmar", motivo="Exnova no confirmó a tiempo: se revisa al vencer")
        else:
            f.update(estado="rechazada", motivo=f"Exnova la rechazó: {idx}"[:200])
        self.anotar(f)

    # ---------- resultados ----------
    def resultados(self):
        ahora = self.ex.hora()
        pend = [f for f in self.filas if f["estado"] in ABIERTOS and f["modo"] == self.cfg["modo"]
                and ahora > pd.Timestamp(f["vence"]).timestamp() + 4]
        if not pend or time.time() - self.t_resultados < 15:
            return
        self.t_resultados = time.time()
        cerradas = self.ex.cerradas(50)
        for f in pend:
            op = None
            for c in cerradas:
                cid = c.get("id")
                cids = cid if isinstance(cid, list) else [cid]
                if f.get("id_exnova") is not None and f["id_exnova"] in cids:
                    op = c
                    break
                if f["estado"] == "sin_confirmar" and int(c.get("expired", c.get("exp", 0)) or 0) == int(pd.Timestamp(f["vence"]).timestamp()) \
                        and str(c.get("direction", f["dir"])).lower() == f["dir"].lower() \
                        and str(c.get("active", f["activo"])).split("-")[0] == f["activo"] \
                        and abs(float(c.get("amount", f["monto"]) or 0) - f["monto"]) < 1e-6:
                    # sin número de orden: se reconoce por vencimiento, mercado, dirección y monto
                    # (para no confundirla con una operación hecha a mano en la misma cuenta)
                    op = c
                    break
            if op is None:
                if ahora > pd.Timestamp(f["vence"]).timestamp() + 900:
                    f["estado"] = "sin_resultado" if f["estado"] == "abierta" else "no_abierta"
                    f["motivo"] = "no apareció entre las cerradas de Exnova: revisar a mano"
                    self.guardar()
                continue
            f["id_exnova"] = f.get("id_exnova") or (op.get("id")[0] if isinstance(op.get("id"), list) else op.get("id"))
            f["cierre"] = _simple(op)
            # Exnova da el precio de cierre en exp_value multiplicado por 1.000.000 (3619920000 = 3619.92)
            if isinstance(op.get("exp_value"), (int, float)) and op["exp_value"] > 0:
                f["precio_cierre"] = op["exp_value"] / 1e6
            if not f.get("precio_apertura") and isinstance(op.get("value"), (int, float)) and op["value"] > 0 \
                    and int(op.get("count", 1) or 1) <= 1:
                f["precio_apertura"] = op["value"]
            if not resultado_propio(f):
                win = str(op.get("win", "")).lower()
                monto = float(op.get("amount", f["monto"]) or f["monto"])
                if win == "win":
                    f["estado"], f["ganancia"] = "gano", round(float(op.get("win_amount", 0)) - monto, 4)
                elif win == "equal":
                    f["estado"], f["ganancia"] = "empate", 0.0
                else:
                    f["estado"], f["ganancia"] = "perdio", -monto
            log.info("%s %s %s %s → %s (%+.2f)", "🟢" if f["estado"] == "gano" else "🔴", f["grupo"], f["mercado"], f["dir"],
                     f["estado"], f["ganancia"])
            self.guardar()

    # ---------- subir a GitHub (cifrado) ----------
    def subir(self, forzar=False):
        if not (self.cfg["token"] and len(self.cfg["clave_registro"]) >= 6):
            return
        latido = time.time() - self.t_subida > 600
        if not (forzar or (self.cambio and time.time() - self.t_subida > 45) or latido):
            return
        sal_f = self.datos / "sal.txt"
        if not sal_f.exists():
            sal_f.write_text(base64.b64encode(os.urandom(16)).decode())
        sal = sal_f.read_text().strip()
        if getattr(self, "_llave", None) is None:
            self._llave = _llave(self.cfg["clave_registro"], base64.b64decode(sal))
        estado = {"modo": self.cfg["modo"], "saldo": self.saldo, "moneda": self.moneda, "pausa": self.pausa,
                  "monto": getattr(self, "_monto_log", None) or self.cfg["monto"], "max_dia": self.cfg["max_dia"], "perdida_max": self.cfg["perdida_max"],
                  "perdida_total": self.cfg["perdida_total"], "saldo_inicio_dia": getattr(self, "saldo_dia", (None, None))[1] if self.cfg["limite_saldo"] else None,
                  "perdido_hoy_robot": self.perdido_hoy(),
                  "estrategias": [ESTRATEGIAS[x] for x in self.cfg["estrategias"]] + ([GRUPO_CRIPTO] if self.cfg["cripto"] else []),
                  "version": VERSION}
        cab = {"v": 2, "iter": ITERACIONES, "sal": sal, "tipo": "real", "actualizado": iso(time.time()),
               "verif": _cifrar(self._llave, "lector-ok"), "estado": _cifrar(self._llave, json.dumps(estado, ensure_ascii=False))}
        cuerpo = "\n".join([json.dumps(cab)] + [_cifrar(self._llave, json.dumps(f, ensure_ascii=False, sort_keys=True)) for f in self.filas]) + "\n"
        try:
            gh = requests.Session()
            gh.headers.update({"Authorization": f"Bearer {self.cfg['token']}", "Accept": "application/vnd.github+json",
                               "User-Agent": "lector-robot"})
            api = f"https://api.github.com/repos/{REPO}"
            r = gh.get(f"{api}/contents/{ARCHIVO_REMOTO}?ref={RAMA_DATOS}", timeout=20)
            if r.status_code == 404 and gh.get(f"{api}/branches/{RAMA_DATOS}", timeout=20).status_code == 404:
                base = gh.get(f"{api}/git/ref/heads/main", timeout=20).json()["object"]["sha"]
                gh.post(f"{api}/git/refs", json={"ref": f"refs/heads/{RAMA_DATOS}", "sha": base}, timeout=20).raise_for_status()
            sha = r.json().get("sha") if r.status_code == 200 else None
            datos = {"message": f"Prueba real {iso(time.time())}", "branch": RAMA_DATOS,
                     "content": base64.b64encode(cuerpo.encode()).decode()}
            if sha:
                datos["sha"] = sha
            gh.put(f"{api}/contents/{ARCHIVO_REMOTO}", json=datos, timeout=30).raise_for_status()
            self.cambio, self.t_subida = False, time.time()
        except Exception as e:
            log.warning("No pude subir el registro a GitHub (sigo operando): %r", e)
            self.t_subida = time.time() - 30     # reintenta en ~15 s

    # ---------- bucle ----------
    def correr(self):
        mantener_despierta()
        self.ex.conectar()
        self.moneda = self.ex.moneda()
        self.saldo = self.ex.saldo()
        if str(self.moneda).upper() != self.cfg["moneda"]:
            raise ErrorConfig(f"Tu saldo {self.cfg['modo']} está en {self.moneda} y config.ini dice {self.cfg['moneda']}. "
                              f"No opero para no poner un monto equivocado. Corrige 'moneda' y 'monto' en config.ini.")
        log.info("Modo %s · %s %s por operación · máx %s al día · pérdida máx %s · estrategias %s%s",
                 self.cfg["modo"], self.cfg["monto"], self.moneda, self.cfg["max_dia"], self.cfg["perdida_max"],
                 ",".join(self.cfg["estrategias"]), " + cripto" if self.cfg["cripto"] else "")
        self.subir(forzar=True)
        t_saldo = time.time()
        self.rondas = self.senales_vistas = 0
        self.t_latido = time.time()
        while True:
            if not self.ex.conectado():
                log.warning("Se cayó la conexión con Exnova; reconecto.")
                self.ex.conectar()
            ahora = self.ex.hora()
            T = int(ahora // 300 * 300)
            if T != self.ultima_ronda and ahora - T >= ESPERA_CIERRE_S:
                self.ultima_ronda = T
                self.pausa = self.apagado()
                try:
                    if self.cfg["limite_saldo"]:
                        self.piso_del_dia(ahora)
                except TiempoAgotado:
                    raise
                except Exception as e:
                    log.warning("No pude leer el saldo: %r", e)
                try:
                    self.ronda(T)
                except TiempoAgotado:
                    raise
                except Exception:
                    log.exception("Error en la ronda (sigo)")
            try:
                self.resultados()
            except TiempoAgotado:
                raise
            except Exception:
                log.exception("Error leyendo resultados (sigo)")
            if self.cfg["modo"] == "PRACTICE" and 60 <= ahora - T <= 240:    # lejos del cierre de vela, para no estorbar
                self.ex.seguir_multitud([n for ns in {**ACTIVOS, **(CRIPTO if self.cfg["cripto"] else {})}.values() for n in ns])
            if time.time() - self.t_latido > 3600:
                abiertos = [m for m, e in self.estado_mercados.items() if e == "abierto"]
                log.info("💓 Sigo vivo · última hora: %d rondas, %d señales · abiertos en Exnova: %s",
                         self.rondas, self.senales_vistas, ", ".join(abiertos) or "ninguno")
                if self.cfg["modo"] == "PRACTICE":
                    gente = {m: self.ex.multitud(n[0]) for m, n in {**ACTIVOS, **CRIPTO}.items()}
                    log.info("👥 Multitud (valor de Exnova, segundos de antigüedad): %s",
                             {m: g for m, g in gente.items() if g} or "sin datos")
                self.rondas = self.senales_vistas = 0
                self.t_latido = time.time()
            if time.time() - t_saldo > 300:
                self.saldo, t_saldo = self.ex.saldo(), time.time()
            self.subir()
            time.sleep(0.5)


def revisar(robot: Robot, comprar=False):
    """Revisión sin operar: entra, muestra saldo, qué mercados están abiertos y cuánto pagan.
    Con --compra-de-prueba (solo en PRACTICE) abre UNA operación del monto de config.ini en EUR/USD (u Oro) a 5 min y espera el resultado."""
    ex = robot.ex
    ex.conectar()
    moneda = ex.moneda()
    print(f"\nSaldo {ex.modo_actual()}: {ex.saldo()} {moneda} · config.ini: {robot.cfg['monto']:g} {robot.cfg['moneda']} por operación")
    if str(moneda).upper() != robot.cfg["moneda"]:
        print(f"⚠️ El saldo está en {moneda} y config.ini dice {robot.cfg['moneda']}: el robot NO operaría así. Corrige config.ini.")
        comprar = False
    abiertos, pagos = ex.info(forzar=True)
    for mercado, nombres in {**ACTIVOS, **CRIPTO}.items():
        for n in nombres:
            t, b = abiertos.get("turbo", {}).get(n), abiertos.get("binary", {}).get(n)
            if t is None and b is None:
                continue
            p = pagos.get(n, {})
            print(f"  {mercado:15} {n:8} 1-5 min: {'abierto' if t else 'cerrado'} {p.get('turbo', 0):.0%} · "
                  f"cada 15 min: {'abierto' if b else 'cerrado'} {p.get('binary', 0):.0%}")
    v = ex.velas_5m("EURUSD", 3)
    print("Últimas velas EUR/USD de Exnova:\n", v.tail(3))
    if not comprar:
        return
    if ex.modo != "PRACTICE":
        print("La compra de prueba solo se hace en PRACTICE.")
        return
    activo = next((n for n in ("EURUSD", "USDJPY", "XAUUSD", "BTCUSD") if abiertos.get("turbo", {}).get(n)), None)
    if not activo:
        print("No hay mercado real abierto para la compra de prueba.")
        return
    vence, opcion = disponibles(ex.hora())[4]          # el turbo de 5 min
    ok, ident, resp = ex.comprar(robot.cfg["monto"], activo, "CALL", opcion, vence)
    print(f"Compra de prueba {activo} CALL {robot.cfg['monto']:g} ({opcion}, vence {iso(vence)}): ok={ok} id={ident}\n  respuesta: {_simple(resp)}")
    if not ok:
        return
    print("Esperando el resultado (~5 min)...")
    time.sleep(max(0, vence - ex.hora()) + 8)
    for c in ex.cerradas(20):
        if ident in (c.get("id") if isinstance(c.get("id"), list) else [c.get("id")]):
            print("Resultado:", _simple(c))
            return
    print("No encontré el resultado todavía: míralo en el historial de Exnova.")


def resultado_propio(f: dict) -> bool:
    """Exnova junta en UNA cerrada las operaciones del mismo mercado y vencimiento (cierre.count = 2, montos sumados,
    un solo win/loose). En ese caso cada operación se decide con SU precio de apertura contra el de cierre, y se cobra
    su monto × su pago. Devuelve True si la resolvió así."""
    c = f.get("cierre") or {}
    if int(c.get("count", 1) or 1) <= 1:
        return False
    p0, p1, pago = f.get("precio_apertura"), f.get("precio_cierre"), f.get("pago")
    if not (isinstance(p0, (int, float)) and isinstance(p1, (int, float)) and isinstance(pago, (int, float))):
        return False
    sube = f["dir"].upper() == "CALL"
    if p1 == p0:
        f["estado"], f["ganancia"] = "empate", 0.0
    elif (p1 > p0) == sube:
        f["estado"], f["ganancia"] = "gano", round(f["monto"] * pago, 4)
    else:
        f["estado"], f["ganancia"] = "perdio", -float(f["monto"])
    f["resuelta_por_precio"] = True
    return True


def reparar_juntadas(filas: list) -> int:
    """Corrige filas ya guardadas a las que se les dio el resultado juntado de Exnova."""
    n = 0
    for f in filas:
        if f.get("estado") in ("gano", "perdio", "empate") and not f.get("resuelta_por_precio"):
            antes = (f["estado"], f.get("ganancia"))
            if resultado_propio(f) and antes != (f["estado"], f.get("ganancia")):
                n += 1
    return n


def _simple(d):
    """Solo los datos simples de la respuesta de Exnova (para guardar como prueba de qué pasó)."""
    return {k: v for k, v in (d or {}).items() if isinstance(v, (int, float, str, bool)) or v is None} if isinstance(d, dict) else {}


def mantener_despierta():
    """Windows: que la PC no se duerma mientras corre el robot (la pantalla sí se puede apagar)."""
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
        except Exception:
            pass


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    (AQUI / "datos").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%d/%m %H:%M:%S",
                        handlers=[logging.StreamHandler(sys.stdout),
                                  logging.FileHandler(AQUI / "datos" / "robot.log", encoding="utf-8")])
    cfg = leer_config(AQUI / "config.ini")
    robot = Robot(cfg)
    if "--revisar" in sys.argv or "--compra-de-prueba" in sys.argv:
        revisar(robot, comprar="--compra-de-prueba" in sys.argv)
        return
    try:
        robot.correr()
    except TiempoAgotado as e:
        log.error("Exnova no respondió (%s). Me reinicio en unos segundos.", e)
        robot.guardar()
        sys.exit(3)
    except KeyboardInterrupt:
        log.info("Detenido a mano.")
        sys.exit(9)


if __name__ == "__main__":
    main()
