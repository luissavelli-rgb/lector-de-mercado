"""Compara precios que se vieron en Exnova (capturas) con Binance al mismo minuto."""
import requests, pandas as pd
from pathlib import Path
VISTOS = [  # (hora UTC aprox. de la captura, símbolo, precio visto en Exnova)
    ("2026-12-18 20:31", "BTCUSDT", 45669.50),
    ("2026-12-18 20:31", "ETHUSDT", 1499.246),
]
out = ["# Exnova vs Binance (mismo minuto)\n", "| hora UTC | moneda | Exnova | Binance mín–máx del minuto ±2 | diferencia |", "|---|---|---|---|---|"]
for h, s, px in VISTOS:
    t = pd.Timestamp(h, tz="UTC")
    for base in ("https://data-api.binance.vision", "https://api.binance.us"):
        try:
            r = requests.get(f"{base}/api/v3/klines", params={"symbol": s, "interval": "1m", "startTime": int((t - pd.Timedelta(minutes=2)).timestamp() * 1000), "limit": 5}, timeout=20)
            if r.status_code == 200 and r.json():
                k = r.json(); lo = min(float(x[3]) for x in k); hi = max(float(x[2]) for x in k); mid = float(k[2][4])
                out.append(f"| {h} | {s} | {px} | {lo}–{hi} ({base.split('//')[1]}) | {100 * (px / mid - 1):+.3f}% |")
                break
        except Exception as e:
            print(e)
Path("investigacion/compara_exnova.md").write_text("\n".join(out))
print("\n".join(out))
