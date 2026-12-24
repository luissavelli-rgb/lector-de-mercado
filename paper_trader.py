"""Operador de papel (paper trading) del Lector de Mercado.

Cada 5 minutos (GitHub Actions) toma TODAS las señales que la app recomienda con reglas fijas
(⏰ horarios con ventaja, ⚡ vela gigante y 🔄 rebote 15 min, esta última en prueba), las "opera" en papel y anota el resultado en
registro/operaciones.csv. NO se conecta a Exnova ni a ningún bróker: solo lee precios de Dukascopy.

Reglas del registro (para que sea honesto):
- Solo se anotan señales con entrada desde INICIO_REGISTRO. Nada de antes, nada elegido a mano.
- Una fila anotada no se borra ni se cambia, salvo para poner el resultado cuando vence.
- Empate = pérdida. Precio de cierre BID de Dukascopy (el de Exnova puede variar un poco).
- "registrado" guarda cuándo se anotó; si el robot se atrasó, se ve en "atraso_min".

Solo para miembros: el registro se guarda CIFRADO (AES-256-GCM, clave derivada con PBKDF2 del código de
miembros, que vive como secreto CLAVE_REGISTRO en GitHub). El repositorio es público, pero sin el código el
archivo no se puede leer. La página del registro (docs/) lo descifra en el teléfono con el código.

Uso: CLAVE_REGISTRO=... python paper_trader.py [ruta.enc]
"""
import base64
import hashlib
import hmac
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from datos import MERCADOS, velas_5m
from historial import senales

REGLAS = "v1"   # cambia si algún día se cambian las reglas; las filas viejas guardan la versión con que se anotaron
INICIO_REGISTRO = pd.Timestamp("2026-12-17 05:30", tz="UTC")   # 12:30 a.m. Bogotá, primer día del registro
DIAS_DATOS = 6          # velas que se bajan en cada vuelta (alcanza para ATR, piso/techo y recuperar atrasos)
CALENTAMIENTO = pd.Timedelta(hours=24)    # al borde de la ventana el ATR y la separación entre señales aún no son fiables:
                                          # ahí "aparecían" señales viejas que nunca se avisaron (24 el 23 dic 2026)
ATRASO_FANTASMA_MIN = 5 * 24 * 60         # filas anotadas más de 5 días tarde: son esas señales falsas, se quitan
SIN_DATOS_TRAS = pd.Timedelta(hours=12)   # si a las 12 h de vencer aún no hay vela de salida, se marca "sin datos"
# Las que la app recomienda. 🎯 piso/techo no entra: la app las muestra en gris ("sin ventaja, solo demo")
# y son ~300 al día; su acierto ya se ve en la pestaña Historial de la app.
GRUPOS = ["⏰ Horarios", "⚡ Vela gigante", "🔄 Rebote 15m", "🧲 Rebote 30m"]   # 🔄 en prueba desde el 17 dic, 🧲 desde el 18 dic; 🌊 tendencia se dejó (ganó 48% en 10 meses)
COLUMNAS = ["id", "mercado", "grupo", "patron", "dir", "min", "vela", "entrada", "vence",
            "precio_entrada", "precio_salida", "resultado", "registrado", "atraso_min", "reglas", "velas"]
# "velas": las velas de 5 min de 30 min antes de la entrada hasta 10 min después del vencimiento
# ([minutos desde 1970, abre, máx, mín, cierra]); se guardan al cerrar la operación, como prueba de lo que pasó.


def _clave(mercado, vela, patron, dirc, mins):
    return f"{mercado}|{pd.Timestamp(vela).strftime('%Y-%m-%dT%H:%MZ')}|{patron}|{dirc}|{int(mins)}"


ITERACIONES = 210_000
LATIDO = pd.Timedelta(minutes=30)   # aunque no haya nada nuevo, se reescribe cada 30 min para mostrar que el robot vive


def _llave(clave: str, sal: bytes) -> bytes:
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=sal, iterations=ITERACIONES)
    return kdf.derive(clave.encode("utf-8"))


def _cifrar_fila(llave: bytes, texto: str) -> str:
    # Nonce derivado del contenido (como AES-SIV): la misma fila da siempre el mismo texto cifrado,
    # así git guarda solo lo que cambió y el archivo no crece de más. Solo revela si dos filas son idénticas.
    b = texto.encode("utf-8")
    iv = hmac.new(llave, b, hashlib.sha256).digest()[:12]
    return base64.b64encode(iv).decode() + "." + base64.b64encode(AESGCM(llave).encrypt(iv, b, None)).decode()


def _descifrar_fila(llave: bytes, linea: str) -> str:
    iv, ct = (base64.b64decode(x) for x in linea.split("."))
    return AESGCM(llave).decrypt(iv, ct, None).decode("utf-8")


def _leer(ruta: Path):
    lineas = ruta.read_text().splitlines()
    return json.loads(lineas[0]), [x for x in lineas[1:] if x.strip()]


def cargar(ruta: Path, clave: str) -> pd.DataFrame:
    """Formato: 1.ª línea = cabecera JSON (sal, iteraciones, actualizado); luego una operación cifrada por línea."""
    if not (ruta.exists() and ruta.stat().st_size):
        return pd.DataFrame(columns=COLUMNAS)
    cab, lineas = _leer(ruta)
    llave = _llave(clave, base64.b64decode(cab["sal"]))
    filas = [json.loads(_descifrar_fila(llave, x)) for x in lineas]   # código equivocado -> InvalidTag
    return pd.DataFrame(filas, columns=COLUMNAS)


def guardar(registro: pd.DataFrame, ruta: Path, clave: str, ahora) -> bool:
    """Escribe el registro cifrado. Devuelve False si no hacía falta (sin cambios y latido reciente)."""
    filas = json.loads(registro.to_json(orient="records", double_precision=7))
    cab = None
    cab_antes = {}
    if ruta.exists() and ruta.stat().st_size:
        cab, viejas = _leer(ruta)
        cab_antes = dict(cab)
        llave = _llave(clave, base64.b64decode(cab["sal"]))
    else:
        cab = {"v": 2, "iter": ITERACIONES, "sal": base64.b64encode(os.urandom(16)).decode(),
               "reglas": REGLAS, "inicio": _iso(INICIO_REGISTRO)}
        llave, viejas = _llave(clave, base64.b64decode(cab["sal"])), []
    cab["verif"] = _cifrar_fila(llave, "lector-ok")   # para que un código malo falle aunque el registro esté vacío
    nuevas = [_cifrar_fila(llave, json.dumps(f, ensure_ascii=False, sort_keys=True)) for f in filas]
    reciente = "actualizado" in cab and ahora - pd.Timestamp(cab["actualizado"]) < LATIDO
    if nuevas == viejas and reciente and "verif" in cab_antes:
        return False
    cab["actualizado"] = _iso(ahora)
    ruta.write_text("\n".join([json.dumps(cab)] + nuevas) + "\n")
    return True


def _iso(t):
    return pd.Timestamp(t).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def _bajar(inst, intentos=3):
    for k in range(intentos):
        try:
            return velas_5m(inst, DIAS_DATOS)
        except Exception as e:   # Dukascopy a veces falla un momento
            print(f"  {inst}: error {e!r}, reintento {k + 1}")
            time.sleep(5 * (k + 1))
    return None


def quitar_fantasmas(registro: pd.DataFrame) -> pd.DataFrame:
    """Única excepción a "una fila no se borra": señales que solo existieron por el borde de la ventana de 6 días."""
    if not len(registro):
        return registro.copy()
    malas = registro["atraso_min"].astype(int) > ATRASO_FANTASMA_MIN
    if malas.any():
        print(f"Filas quitadas (anotadas más de 5 días tarde, nunca avisadas): {int(malas.sum())}")
    return registro[~malas].reset_index(drop=True)


def actualizar(registro: pd.DataFrame, ahora: pd.Timestamp, velas_por_mercado: dict) -> tuple[pd.DataFrame, int, int]:
    """Agrega las señales nuevas y pone el resultado a las que vencieron. Devuelve (registro, nuevas, cerradas)."""
    registro = quitar_fantasmas(registro)
    registro["velas"] = registro["velas"].astype(object) if "velas" in registro else None
    ids = set(registro["id"])
    pos = {k: i for i, k in enumerate(registro["id"])}
    nuevas, cerradas = [], 0
    for mercado, m5 in velas_por_mercado.items():
        if m5 is None or m5.empty:
            continue
        m5 = m5[m5.index + pd.Timedelta(minutes=5) <= ahora]          # solo velas cerradas
        s = senales(m5, mercado)
        if s.empty:
            continue
        s = s[(s.entrada >= INICIO_REGISTRO) & s.grupo.isin(GRUPOS) & (s.vela >= m5.index[0] + CALENTAMIENTO)]
        for r in s.itertuples():
            k = _clave(mercado, r.vela, r.patron, r.dir, r.min)
            vencida = r.gano is not None and not (isinstance(r.gano, float) and np.isnan(r.gano))
            res = ("gano" if r.gano else "perdio") if vencida else "pendiente"
            if k not in ids:
                nuevas.append({
                    "id": k, "mercado": mercado, "grupo": r.grupo, "patron": r.patron, "dir": r.dir, "min": int(r.min),
                    "vela": _iso(r.vela), "entrada": _iso(r.entrada), "vence": _iso(r.vence),
                    "precio_entrada": float(r.precio_entrada),
                    "precio_salida": float(r.precio_salida) if vencida else np.nan,
                    "resultado": res, "registrado": _iso(ahora),
                    "atraso_min": max(0, int((ahora - r.entrada).total_seconds() // 60)), "reglas": REGLAS,
                })
                ids.add(k)
            elif vencida and k in pos and registro.at[pos[k], "resultado"] == "pendiente":
                registro.at[pos[k], "precio_salida"] = float(r.precio_salida)
                registro.at[pos[k], "resultado"] = res
                cerradas += 1
        poner_velas(registro, mercado, m5)
    # pendientes que nunca tuvieron vela de salida (hueco de datos, fin de semana)
    if len(registro):
        vence = pd.to_datetime(registro["vence"], utc=True)
        viejas = (registro["resultado"] == "pendiente") & (vence < ahora - SIN_DATOS_TRAS)
        registro.loc[viejas, "resultado"] = "sin_datos"
    if nuevas:
        registro = pd.concat([registro, pd.DataFrame(nuevas)], ignore_index=True)
    if len(registro):
        registro = registro.sort_values(["entrada", "mercado", "grupo"], kind="stable").reset_index(drop=True)
    registro = registro[COLUMNAS]
    registro["atraso_min"] = registro["atraso_min"].astype(int)
    registro["min"] = registro["min"].astype(int)
    return registro, len(nuevas), cerradas


def recorte_velas(m5: pd.DataFrame, desde, hasta) -> list:
    """Velas de 5 min entre dos horas, compactas para guardarlas en la fila."""
    x = m5[(m5.index >= desde) & (m5.index < hasta)]
    dec = 6 if len(x) and float(x.close.iloc[-1]) < 50 else 3
    return [[int(t.timestamp() // 60), *(round(float(v), dec) for v in r)]
            for t, r in zip(x.index, x[["open", "high", "low", "close"]].values)]


def poner_velas(registro: pd.DataFrame, mercado: str, m5: pd.DataFrame) -> None:
    """A las operaciones cerradas de este mercado que no tienen sus velas, se las pone (si están en los datos)."""
    if not len(registro) or m5 is None or m5.empty:
        return
    for i in registro.index[(registro["mercado"] == mercado) & registro["resultado"].isin(["gano", "perdio"])]:
        v = registro.at[i, "velas"]
        if isinstance(v, list) and v:
            continue
        ent, ven = pd.Timestamp(registro.at[i, "entrada"]), pd.Timestamp(registro.at[i, "vence"])
        desde, hasta = ent - pd.Timedelta(minutes=35), ven + pd.Timedelta(minutes=10)
        if m5.index[0] > desde or m5.index[-1] + pd.Timedelta(minutes=5) < hasta:
            continue   # todavía no (o ya no) están todas las velas
        registro.at[i, "velas"] = recorte_velas(m5, desde, hasta)


def anotar_resueltas(registro: pd.DataFrame, antes: dict, ahora) -> None:
    """Las operaciones que se cerraron en esta vuelta (y vencieron hace <30 min) se dejan en un archivo PRIVADO
    del runner (RESULTADOS_NUEVOS, nunca se publica) para que notify.py avise ganada/perdida solo a los miembros."""
    ruta = os.environ.get("RESULTADOS_NUEVOS")
    if not ruta or not len(registro):
        return
    vence = pd.to_datetime(registro["vence"], utc=True)
    hechas = registro[registro.resultado.isin(["gano", "perdio"]) & (vence > ahora - pd.Timedelta(minutes=30))]
    nuevas = [{"id": r.id, "mercado": r.mercado, "grupo": r.grupo, "dir": r.dir, "min": int(r.min), "resultado": r.resultado}
              for r in hechas.itertuples() if antes.get(r.id) not in ("gano", "perdio")]
    previo = json.loads(Path(ruta).read_text()) if Path(ruta).exists() else []
    Path(ruta).write_text(json.dumps(previo + nuevas, ensure_ascii=False))


def main():
    clave = os.environ.get("CLAVE_REGISTRO", "")
    if len(clave) < 6:
        sys.exit("Falta CLAVE_REGISTRO (código de miembros, mínimo 6 caracteres). No se guarda nada sin cifrar.")
    ruta = Path(sys.argv[1] if len(sys.argv) > 1 else "operaciones.enc")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    registro = cargar(ruta, clave)
    velas = {}
    for mercado, inst in MERCADOS.items():
        velas[mercado] = _bajar(inst)
        n = 0 if velas[mercado] is None else len(velas[mercado])
        print(f"{mercado}: {n} velas")
    if all(v is None or v.empty for v in velas.values()):
        print("Sin datos de ningún mercado; no se cambia el registro.")
        return
    antes = dict(zip(registro["id"], registro["resultado"]))
    registro, nuevas, cerradas = actualizar(registro, ahora, velas)
    anotar_resueltas(registro, antes, ahora)
    if not guardar(registro, ruta, clave, ahora):
        print("Sin cambios (latido reciente): no se reescribe.")
    hechas = registro[registro.resultado.isin(["gano", "perdio"])]
    print(f"Nuevas: {nuevas} · cerradas: {cerradas} · total: {len(registro)} · "
          f"acierto: {100 * (hechas.resultado == 'gano').mean():.1f}% de {len(hechas)}" if len(hechas) else
          f"Nuevas: {nuevas} · cerradas: {cerradas} · total: {len(registro)}")


if __name__ == "__main__":
    main()
