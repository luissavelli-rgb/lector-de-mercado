"""🌙 Fuera de horario: 🌙 Rebote cripto (EN PRUEBA EN VIVO desde el 19 dic 2026).

Bitcoin y Ethereum REALES (no OTC) en Exnova, abiertos 24/7 (también noches y fines de semana).
Regla (investigacion/cripto_resultados.md, 1.350 reglas, 300 días de Binance):
- Una vela de 5 min CIERRA por encima del máximo de las 60 velas anteriores (5 horas) → PUT;
  por debajo del mínimo → CALL. Vence en 10 min. A cualquier hora, cualquier día.
- 58.0% al elegirla, 58.2% al comprobarla en meses que no se usaron, 57.2% entrando 1 min tarde;
  11/11 meses sobre el equilibrio; BTC y ETH, entre semana y fin de semana, 57-60%.
- Equilibrio con pago 86%: 53.8%. Empate = pérdida.

Cada vuelta del bucle (5 min):
    python cripto_vivo.py est/cripto.json est/cripto_registro.json
- escribe cripto.json (precios, techo/piso de 5 h, señales activas) para la app,
- anota TODAS las señales en cripto_registro.json (público, en prueba; nunca se borra nada),
- manda el aviso push (tipo "cripto": cada quien lo apaga en la app).
No opera en ningún bróker.
"""
import json
from urllib.parse import quote
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests

import pronostico

MONEDAS = {"Bitcoin": ("BTCUSDT", "BTC-USD", 1), "Ethereum": ("ETHUSDT", "ETH-USD", 2)}   # nombre: (Binance, Coinbase, decimales)
N = 60                 # velas de 5 min que forman el techo/piso (5 horas)
VENC = 10              # minutos
PAGO = 0.86
EQ = 100 / (1 + PAGO)
INICIO = pd.Timestamp("2026-12-19 00:00", tz="UTC")
VALE_MIN = 3           # la señal sirve hasta 3 min después del cierre de la vela (1 min tarde: 57.2%)
CERCA_ATR = 0.3        # "atenta": el precio está a menos de 0.3 velas normales del techo/piso
ESTUDIO = {"entreno": 58.0, "prueba": 58.2, "tarde1m": 57.2, "n_entreno": 4190, "n_prueba": 2106, "meses": "11/11",
           "por_dia": 27, "periodo": "300 días de Binance (feb–dic 2026), BTC y ETH",
           "detalle": "BTC 57% entre semana · 60% fin de semana · ETH 57% · 59%"}
FUENTES = [
    ("Binance", "https://data-api.binance.vision/api/v3/klines?symbol={b}&interval=5m&limit=500"),
    ("Binance US", "https://api.binance.us/api/v3/klines?symbol={b}&interval=5m&limit=500"),
    ("Coinbase", "https://api.exchange.coinbase.com/products/{c}/candles?granularity=300"),
]


def _iso(t):
    return pd.Timestamp(t).strftime("%Y-%m-%dT%H:%M:%SZ")


def velas(nombre, ahora):
    """Velas de 5 min CERRADAS (índice = hora de apertura)."""
    b, c, _ = MONEDAS[nombre]
    for fuente, url in FUENTES:
        try:
            r = requests.get(url.format(b=b, c=c), timeout=20, headers={"User-Agent": "lector-de-mercado"})
            if r.status_code != 200:
                print(f"  {nombre}: {fuente} {r.status_code}")
                continue
            js = r.json()
            if fuente == "Coinbase":   # [t, low, high, open, close, vol], del más nuevo al más viejo
                df = pd.DataFrame(js, columns=["t", "low", "high", "open", "close", "v"])
                df.index = pd.to_datetime(df.t, unit="s", utc=True)
            else:                      # [open_time_ms, open, high, low, close, ...]
                df = pd.DataFrame([x[:5] for x in js], columns=["t", "open", "high", "low", "close"])
                df.index = pd.to_datetime(df.t.astype("int64"), unit="ms", utc=True)
            df = df[["open", "high", "low", "close"]].astype(float).sort_index()
            df = df[~df.index.duplicated()]
            vivo = float(df.close.iloc[-1])                     # precio de la vela de 5 min en curso
            df = df[df.index + pd.Timedelta(minutes=5) <= ahora]   # las señales usan solo velas cerradas
            if len(df) > N + 5:
                df.attrs["vivo"] = vivo
                return df, fuente
        except Exception as x:
            print(f"  {nombre}: {fuente} falló: {x!r}"[:200])
    return None, None


def senales(df):
    """[(cierre de la vela, 'CALL'/'PUT', precio de entrada)] sin solaparse (una cada 10 min por moneda)."""
    techo = df.high.shift(1).rolling(N).max()
    piso = df.low.shift(1).rolling(N).min()
    out, ultimo = [], None
    for t, c, tc, pi in zip(df.index, df.close, techo, piso):
        if pd.isna(tc):
            continue
        d = "PUT" if c > tc else "CALL" if c < pi else None
        cierre = t + pd.Timedelta(minutes=5)
        if d and (ultimo is None or cierre - ultimo >= pd.Timedelta(minutes=VENC)):
            out.append((cierre, d, float(c)))
            ultimo = cierre
    return out


def _atr(df, n=14):
    pc = df.close.shift(1)
    tr = pd.concat([df.high - df.low, (df.high - pc).abs(), (df.low - pc).abs()], axis=1).max(axis=1)
    return float(tr.rolling(n).mean().iloc[-1])


def actualizar_registro(reg, nombre, df):
    ops = reg["ops"]
    mias = [o for o in ops if o["moneda"] == nombre]
    ultimo = pd.Timestamp(mias[-1]["vela"]) if mias else None
    cierre_precio = dict(zip(df.index + pd.Timedelta(minutes=5), df.close))
    nuevas = 0
    for cierre, d, p0 in senales(df):
        if cierre < INICIO or (ultimo is not None and cierre - ultimo < pd.Timedelta(minutes=VENC)):
            continue
        ops.append({"id": f"cri|{nombre}|{_iso(cierre)}", "moneda": nombre, "dir": d, "vela": _iso(cierre),
                    "vence": _iso(cierre + pd.Timedelta(minutes=VENC)), "entrada": p0, "salida": None, "resultado": None})
        ultimo = cierre
        nuevas += 1
    for o in ops:
        if o["moneda"] == nombre and o["resultado"] is None:
            p1 = cierre_precio.get(pd.Timestamp(o["vence"]))
            if p1 is not None:
                o["salida"] = float(p1)
                sube = p1 > o["entrada"]
                o["resultado"] = "gano" if (sube if o["dir"] == "CALL" else p1 < o["entrada"]) else "perdio"
        if o["moneda"] == nombre and o["resultado"] and not o.get("velas"):   # prueba: velas de 5 min alrededor
            v, d = pd.Timestamp(o["vela"]), MONEDAS[nombre][2]
            x = df[(df.index >= v - pd.Timedelta(minutes=35)) & (df.index < pd.Timestamp(o["vence"]) + pd.Timedelta(minutes=10))]
            if len(x) and x.index[-1] + pd.Timedelta(minutes=5) >= pd.Timestamp(o["vence"]) + pd.Timedelta(minutes=10):
                o["velas"] = [[int(t.timestamp() // 60), *(round(float(y), d) for y in r)]
                              for t, r in zip(x.index, x[["open", "high", "low", "close"]].values)]
    return nuevas


def resumen(ops):
    cerr = [o for o in ops if o["resultado"]]
    g = sum(o["resultado"] == "gano" for o in cerr)
    por = {}
    for m in MONEDAS:
        c = [o for o in cerr if o["moneda"] == m]
        por[m] = {"n": len(c), "g": sum(o["resultado"] == "gano" for o in c)}
    return {"n": len(cerr), "g": g, "pct": round(100 * g / len(cerr), 1) if cerr else None,
            "pendientes": sum(o["resultado"] is None for o in ops), "por_moneda": por}


def avisar(activas, monedas, ruta_env, ahora):
    clave = os.environ.get("ONESIGNAL_KEY", "")
    cercas = [m for m in monedas if m.get("cerca")]
    if not clave or not (activas or cercas):
        return
    import notify   # mismo envío que el resto de avisos (filtro por etiqueta no_cripto)
    env = json.loads(ruta_env.read_text()) if ruta_env.exists() else {}
    for a in activas:
        if a["id"] in env:
            continue
        tit = f"🌙 Ahora: {a['moneda']} {notify.flecha(a['dir'])} 10 min"
        txt = (f"Rompió el {'techo' if a['dir'] == 'PUT' else 'piso'} de 5 h: apuesta a que regresa. "
               f"Acertó {ESTUDIO['prueba']:.0f}% en datos nuevos. Vale ~2 min. 🧪 En prueba.")
        ruta = "trades/" + quote(a["id"], safe="")   # al tocarlo abre ese trade con su gráfico en vivo y el porqué
        if notify.enviar(clave, tit, txt, ruta, ttl=240, tema=a["id"], tipo="cripto"):
            env[a["id"]] = ahora.isoformat()
            notify.seguidores(clave, "cri|" + a["moneda"], f"{a['moneda']} {notify.flecha(a['dir'])} 10 min",
                              "Rompió el nivel: entra ya, al precio que haya. 🧪 En prueba.", ruta, ahora, tema=a["id"])
    disparadas = {a["moneda"] for a in activas}
    for k in [k for k in env if k.startswith("prep|")]:   # ✋ el precio se alejó sin romper: cancelar
        _, mon, lado = k.split("|")
        if mon in disparadas:
            env.pop(k)
            continue
        if any(m["nombre"] == mon and m.get("cerca") == lado for m in monedas):
            continue
        if notify.enviar(clave, f"✋ Cancelada: {mon} ya no está cerca del {lado}",
                         "El precio se alejó sin romperlo. Ignora esta y sigue con lo tuyo: te aviso cuando salga otra.",
                         "cripto", ttl=600, tema=k, tipo=["cripto", "prepara"], dato="cancela"):
            env.pop(k)
    for m in cercas:   # 🚨 prepárate: una vez mientras siga cerca
        k = f"prep|{m['nombre']}|{m['cerca']}"
        if k in env:
            continue
        techo = m["cerca"] == "techo"
        nivel = m["techo"] if techo else m["piso"]
        tit = f"🚨 Prepárate: {m['nombre']} cerca del {m['cerca']} de 5 h"
        txt = (f"Por qué: está a menos de un tercio de vela normal del {'máximo' if techo else 'mínimo'} de 5 horas. "
               f"Gatillo: si la vela de 5 min CIERRA {'por encima' if techo else 'por debajo'} de {nivel:,} → "
               f"{'⬇️ PUT' if techo else '⬆️ CALL'} 10 min. Si se aleja sin romperlo, se cancela y te aviso. 🧪 En prueba.")
        if notify.enviar(clave, tit, txt, "cripto", ttl=900, tema=k, tipo=["cripto", "prepara"]):
            env[k] = ahora.isoformat()
    limite = (ahora - timedelta(days=2)).isoformat()
    viejo = (ahora - timedelta(hours=3)).isoformat()   # un "prepárate" no queda abierto más de 3 h
    ruta_env.write_text(json.dumps({k: v for k, v in env.items() if v >= limite and not (k.startswith("prep|") and v < viejo)}, indent=0))
    notify.guardar_estado(ruta_env.with_name("avisos_estado.json"), ahora)


def main():
    ruta = Path(sys.argv[1] if len(sys.argv) > 1 else "cripto.json")
    ruta_reg = Path(sys.argv[2] if len(sys.argv) > 2 else "cripto_registro.json")
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    reg = json.loads(ruta_reg.read_text()) if ruta_reg.exists() else {"inicio": _iso(INICIO), "ops": []}
    monedas, activas, fuentes = [], [], set()
    for nombre, (_, _, dec) in MONEDAS.items():
        df, fuente = velas(nombre, ahora)
        if df is None:
            monedas.append({"nombre": nombre, "error": "sin datos"})
            continue
        fuentes.add(fuente)
        n = actualizar_registro(reg, nombre, df)
        u = df.iloc[-N:]
        techo, piso, precio, atr = float(u.high.max()), float(u.low.min()), float(df.attrs.get("vivo", df.close.iloc[-1])), _atr(df)
        cerca = "techo" if techo - precio < CERCA_ATR * atr else "piso" if precio - piso < CERCA_ATR * atr else None
        monedas.append({"nombre": nombre, "dec": dec, "precio": round(precio, dec), "techo": round(techo, dec),
                        "piso": round(piso, dec), "atr": round(atr, dec), "cerca": cerca, "ultima": _iso(df.index[-1] + pd.Timedelta(minutes=5)),
                        "velas": [[_iso(t), *(round(float(x), dec) for x in r)] for t, r in
                                  zip(df.index[-72:], df[["open", "high", "low", "close"]].values[-72:])]})
        try:                                          # 📷 Análisis en vivo
            monedas[-1]["pronostico"] = pronostico.ahora(df, nombre, EQ)
        except Exception as ex:
            print(f"  pronóstico {nombre}: {ex!r}")
        for o in reg["ops"]:
            if o["moneda"] == nombre and ahora - pd.Timestamp(o["vela"]) <= pd.Timedelta(minutes=VALE_MIN):
                activas.append({**o, "hasta": _iso(pd.Timestamp(o["vela"]) + pd.Timedelta(minutes=VALE_MIN))})
        print(f"  {nombre}: {precio} ({fuente}) · {n} señales nuevas")
    reg["ops"] = reg["ops"][-3000:]
    res = resumen(reg["ops"])
    estado = {"generado": _iso(ahora), "fuente": ", ".join(sorted(fuentes)) or None, "pago": PAGO, "equilibrio": round(EQ, 1),
              "vence_min": VENC, "estudio": ESTUDIO, "monedas": monedas, "activas": activas,
              "registro": {**res, "ultimas": reg["ops"][-40:][::-1]}}
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta_reg.write_text(json.dumps(reg, ensure_ascii=False, separators=(",", ":")))
    ruta.write_text(json.dumps(estado, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"cripto.json: {len(activas)} activas · registro {res['g']}/{res['n']}")
    avisar(activas, monedas, ruta.with_name("enviadas_cripto.json"), datetime.now(timezone.utc))


if __name__ == "__main__":
    main()
