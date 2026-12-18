"""Horario de Exnova: cuándo cada mercado REAL (no OTC) se puede operar en Exnova.

Exnova no publica sus horarios y no tiene API pública. Este horario se arma mirando la lista de activos
de la plataforma a distintas horas (opciones binarias y digitales, filtro Forex) y con los reportes del
botón "🚫 No está en Exnova" de la app. Si Exnova cambia, se corrige aquí y listo.

Las horas son de Bogotá (UTC-5, sin horario de verano). Cada mercado tiene ventanas CERRADAS diarias
(de lunes a viernes; el fin de semana todo es OTC). "visto" dice qué se comprobó y cuándo.
Un mercado sin datos queda como None (desconocido): se muestra, pero con la etiqueta "sin confirmar".
"""
from datetime import time

import pandas as pd

BOGOTA = "America/Bogota"

HORARIO = {
    # mercado: (lista de (cierra, abre) en hora de Bogotá, nota de lo visto)
    "EUR/USD": ([("15:30", "21:00")], "17 dic: solo OTC a las 6:57 y 8:28 p. m.; real abierto a las 9:06 p. m. (binaria 84%, digital 85%); 18 dic: ya solo OTC a las 3:30 p. m. (cierra a más tardar 3:30 p. m.)"),
    "USD/JPY": ([("15:30", "21:00")], "17 dic: solo OTC a las 6:57 y 8:28 p. m.; real abierto a las 9:06 p. m. (binaria 84%); 18 dic: ya solo OTC a las 3:30 p. m. (cierra a más tardar 3:30 p. m.)"),
    "AUD/USD": ([("15:30", "23:00")], "17 dic: solo OTC a las 6:57 y 8:28 p. m.; Exnova decía que abre a las 11 p. m. (18 dic: ya solo OTC a las 3:30 p. m. (cierra a más tardar 3:30 p. m.))"),
    "Oro (XAU/USD)": ([], "17 dic: abierto (real) a las 6:57 y 8:28 p. m., pago 83%"),
    # USD/CAD: a las 6:57 y 8:28 p. m. del 17 dic solo OTC; a las 9:06 p. m. no se alcanzó a ver
    "GBP/USD": ([("15:30", "21:00")], "17 dic: solo OTC a las 6:57 y 8:28 p. m.; real abierto a las 9:06 p. m. (digital 83%); 18 dic: ya solo OTC a las 3:30 p. m. (cierra a más tardar 3:30 p. m.)"),
    "USD/CAD": ([("15:30", "21:00")], "17 dic: solo OTC a las 6:57 y 8:28 p. m.; hora de apertura sin confirmar; 18 dic: solo OTC a las 3:30 p. m."),
    "EUR/JPY": ([("15:30", "21:00")], "17 dic: solo OTC a las 6:57 y 8:28 p. m.; real abierto a las 9:06 p. m. (binaria 84%, digital 83%); 18 dic: ya solo OTC a las 3:30 p. m. (cierra a más tardar 3:30 p. m.)"),
}
CONFIRMADO = {"EUR/USD", "USD/JPY", "GBP/USD", "EUR/JPY", "AUD/USD", "Oro (XAU/USD)"}   # con hora de apertura vista en Exnova


def _t(s):
    h, m = s.split(":")
    return time(int(h), int(m))


def estado(mercado: str, ahora: pd.Timestamp) -> dict:
    """{"abierto": True/False, "abre": iso o None, "confirmado": bool, "nota": str}"""
    ventanas, nota = HORARIO.get(mercado, ([], "sin datos"))
    loc = ahora.tz_convert(BOGOTA)
    hhmm = loc.time()
    for cierra, abre in ventanas:
        c, a = _t(cierra), _t(abre)
        dentro = (c <= hhmm < a) if c < a else (hhmm >= c or hhmm < a)
        if dentro:
            t_abre = loc.normalize() + pd.Timedelta(hours=a.hour, minutes=a.minute)
            if t_abre <= loc:
                t_abre += pd.Timedelta(days=1)
            return {"abierto": False, "abre": t_abre.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "confirmado": mercado in CONFIRMADO, "nota": nota}
    return {"abierto": True, "abre": None, "confirmado": mercado in CONFIRMADO, "nota": nota}


def abierto(mercado: str, ahora: pd.Timestamp) -> bool:
    return estado(mercado, ahora)["abierto"]
