"""Precios en vivo gratuitos (Dukascopy) y calendario económico (Forex Factory)."""
from datetime import datetime, timedelta, timezone
import pandas as pd
import requests
import dukascopy_python as duka

MERCADOS = {
    "EUR/USD": "EUR/USD", "GBP/USD": "GBP/USD", "USD/JPY": "USD/JPY", "AUD/USD": "AUD/USD",
    "USD/CAD": "USD/CAD", "EUR/JPY": "EUR/JPY", "Oro (XAU/USD)": "XAU/USD",
}
MONEDAS = {"EUR/USD": ["EUR", "USD"], "GBP/USD": ["GBP", "USD"], "USD/JPY": ["USD", "JPY"], "AUD/USD": ["AUD", "USD", "CNY"],
           "USD/CAD": ["USD", "CAD"], "EUR/JPY": ["EUR", "JPY"], "Oro (XAU/USD)": ["USD"]}


def velas_5m(instrumento: str, dias: int, hasta=None) -> pd.DataFrame:
    hasta = hasta or datetime.now(timezone.utc)
    v = duka.fetch_candles(instrument=instrumento, interval=5, time_unit=duka.TimeUnit.MINUTE,
                           offer_side=duka.OfferSide.BID, start=hasta - timedelta(days=dias), end=hasta,
                           validate_instrument_name=False)
    df = duka.to_dataframe(v)
    if df.empty:
        return df
    df.index = pd.to_datetime(df.index, utc=True)
    df = df[["open", "high", "low", "close"]].astype(float)
    df = df[~df.index.duplicated()].sort_index()
    return df[df.high > df.low]


def noticias():
    try:
        r = requests.get("https://nfs.faireconomy.media/ff_calendar_thisweek.json", timeout=10,
                         headers={"User-Agent": "lector-mercado/1.0"})
        df = pd.DataFrame(r.json())
        df["hora"] = pd.to_datetime(df["date"], utc=True)
        return df[df.impact == "High"]
    except Exception:
        return None


FESTIVOS = {(12, 25), (1, 1)}   # Navidad y Año Nuevo: el mercado real de divisas y oro no opera (día de Nueva York)


def festivo(ahora=None) -> bool:
    ny = pd.Timestamp(ahora or datetime.now(timezone.utc)).tz_convert("America/New_York")
    return (ny.month, ny.day) in FESTIVOS


def mercado_abierto(ahora=None):
    """El mercado real de divisas cierra del viernes 5 p.m. al domingo 5 p.m. (hora de Nueva York) y en los festivos."""
    ahora = ahora or datetime.now(timezone.utc)
    if festivo(ahora):
        return False
    ny = pd.Timestamp(ahora).tz_convert("America/New_York")
    if ny.day_of_week == 5:
        return False
    if ny.day_of_week == 4 and ny.hour >= 17:
        return False
    if ny.day_of_week == 6 and ny.hour < 17:
        return False
    return True


def velas_1m(instrumento: str, horas: int = 4) -> pd.DataFrame:
    hasta = datetime.now(timezone.utc)
    v = duka.fetch_candles(instrument=instrumento, interval=1, time_unit=duka.TimeUnit.MINUTE,
                           offer_side=duka.OfferSide.BID, start=hasta - timedelta(hours=horas), end=hasta,
                           validate_instrument_name=False)
    df = duka.to_dataframe(v)
    if df.empty:
        return df
    df.index = pd.to_datetime(df.index, utc=True)
    df = df[["open", "high", "low", "close"]].astype(float)
    return df[~df.index.duplicated(keep="last")].sort_index()


# Sesiones en la hora local de cada ciudad; se convierten a Bogotá cada día (incluye cambios de horario).
SESIONES = {
    "Sídney": ("Australia/Sydney", 7, 16),
    "Tokio": ("Asia/Tokyo", 9, 18),
    "Londres": ("Europe/London", 8, 17),
    "Nueva York": ("America/New_York", 8, 17),
}
SESIONES_POR_MERCADO = {
    "EUR/USD": ["Londres", "Nueva York"], "GBP/USD": ["Londres", "Nueva York"], "USD/JPY": ["Tokio", "Nueva York"],
    "AUD/USD": ["Sídney", "Tokio"], "USD/CAD": ["Nueva York"], "EUR/JPY": ["Tokio", "Londres"],
    "Oro (XAU/USD)": ["Londres", "Nueva York"],
}


def horario_sesiones(ahora=None):
    """Lista de (sesión, abre_bogota, cierra_bogota, abierta_ahora) para el día de hoy."""
    ahora = pd.Timestamp(ahora or datetime.now(timezone.utc))
    out = []
    for nombre, (tz, h0, h1) in SESIONES.items():
        local = ahora.tz_convert(tz)
        mejor = None
        for delta in (-1, 0, 1):
            dia = (local + pd.Timedelta(days=delta)).normalize()
            if dia.day_of_week >= 5:
                continue
            a, c = dia + pd.Timedelta(hours=h0), dia + pd.Timedelta(hours=h1)
            if c > ahora and (mejor is None or a < mejor[0]):
                mejor = (a, c)
        if mejor:
            a, c = mejor
            out.append((nombre, a.tz_convert("America/Bogota"), c.tz_convert("America/Bogota"), a <= ahora < c))
    return out


def cierre_semanal(ahora=None):
    """Próximo cierre del mercado real: viernes 5 p.m. de Nueva York, en hora de Bogotá."""
    ny = pd.Timestamp(ahora or datetime.now(timezone.utc)).tz_convert("America/New_York")
    viernes = (ny + pd.Timedelta(days=(4 - ny.day_of_week) % 7)).normalize() + pd.Timedelta(hours=17)
    return viernes.tz_convert("America/Bogota")
