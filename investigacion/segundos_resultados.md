# ¿Los segundos antes de la señal dicen cuáles ganan? · 4 estrategias probadas

300 días, 7 mercados, ticks reales de Dukascopy (BID). 9,303 señales con ticks completos (prueba: 6,111 hasta 10 Sep 2026, comprobación: 3,192 después). Salida = apertura de la vela de 1 min al vencer (en +10 s se usa la misma salida). Pago 83% → equilibrio 54.6%. Empate = pérdida.

## Sin filtro (punto de partida)

| Estrategia | Prueba | Comprobación | Comprob. +10 s | Comprob. +60 s | Comprob. (velas 1 min, como el registro) |
|---|---|---|---|---|---|
| ⏰ Horarios | 63.1% (1852) | 63.3% (934) | 63.4% (934) | 60.3% (933) | 64.0% (935) |
| ⚡ Vela gigante | 56.3% (733) | 59.0% (329) | 58.4% (329) | 59.6% (329) | 59.0% (329) |
| 🔄 Rebote 15m | 55.4% (2593) | 54.6% (1480) | 54.9% (1480) | 53.9% (1480) | 54.8% (1480) |
| 🧲 Rebote 30m | 58.2% (929) | 56.2% (447) | 54.8% (447) | 54.6% (447) | 56.2% (447) |
| Las 4 juntas | 58.3% (6107) | 57.8% (3190) | 57.7% (3190) | 56.5% (3189) | 58.1% (3191) |

## Filtros probados

- 1,582 filtros (medida × tercio × estrategia, y combinaciones segundos × marco mayor; cada uno como 'solo' y como 'sin').
- Para pasar en la prueba hace falta z ≥ 4.00 (corregido por 1,582 filtros).
- **Pasan en la prueba: 0** · placebo (resultados barajados, 5 veces): 0, 1, 1, 1, 1.
- **Pasan todo** (prueba corregida + mejor que sin filtro en comprobación + sobre 54.6% + sigue mejor entrando 10 s tarde): **0**.
- Sin corregir (z ≥ 2.33): 6 filtros lucen bien en la prueba · placebo: 45, 37, 23, 21, 8. De esos 6, 67% mejoran también en comprobación (si no hubiera nada real, sería ~50%).

- segundos: 476 filtros, ninguno luce bien sin corregir
- marco mayor: 136 filtros, 2 lucen bien sin corregir, de esos 100% repiten
- segundos × marco mayor: 970 filtros, 4 lucen bien sin corregir, de esos 50% repiten

### Los 25 mejores en la prueba (y qué pasó después)

| Estrategia | Filtro | Prueba | Comprob. (base) | +10 s (base) | +60 s | Ganancia /100 comprob. (base) | ¿Pasa todo? |
|---|---|---|---|---|---|---|---|
| Las 4 juntas | c_mov15m · solo tercio alto | 62.0% (2034) z=3.4 | 61.7% (1015) (57.8) | 61.5% (57.7) | 59.1% | +12.9 (+5.8) | — |
| ⚡ Vela gigante | s_mov10s a favor × c_mov1m a favor · solo | 72.4% (98) z=3.2 | 55.2% (29) (59.0) | 58.6% (58.4) | 55.2% | +1.0 (+7.9) | — |
| ⏰ Horarios | c_mov1h · solo tercio medio | 69.5% (459) z=2.8 | 67.9% (215) (63.3) | 68.4% (63.4) | 65.6% | +24.3 (+15.8) | — |
| ⏰ Horarios | s_mov30s a favor × c_mov1m en contra · solo | 71.2% (236) z=2.6 | 61.7% (120) (63.3) | 60.0% (63.4) | 59.2% | +12.9 (+15.8) | — |
| ⏰ Horarios | s_mov5s en contra × c_mov1h en contra · solo | 68.0% (550) z=2.4 | 68.7% (252) (63.3) | 69.4% (63.4) | 62.7% | +25.6 (+15.8) | — |
| ⏰ Horarios | s_racha5s en contra × c_mov1h en contra · solo | 68.0% (550) z=2.4 | 68.7% (252) (63.3) | 69.4% (63.4) | 62.7% | +25.6 (+15.8) | — |
| ⏰ Horarios | s_mov30s a favor × c_mov1h en contra · solo | 68.4% (434) z=2.3 | 68.2% (192) (63.3) | 68.2% (63.4) | 67.7% | +24.9 (+15.8) | — |
| ⏰ Horarios | c_mov1h · sin tercio alto | 67.5% (606) z=2.2 | 68.8% (301) (63.3) | 69.1% (63.4) | 66.1% | +25.9 (+15.8) | — |
| Las 4 juntas | s_mov5s en contra × c_mov15m a favor · solo | 62.9% (547) z=2.2 | 64.5% (245) (57.8) | 65.7% (57.7) | 60.4% | +18.0 (+5.8) | — |
| Las 4 juntas | s_racha5s en contra × c_mov15m a favor · solo | 62.9% (547) z=2.2 | 64.5% (245) (57.8) | 65.7% (57.7) | 60.4% | +18.0 (+5.8) | — |
| Las 4 juntas | s_mov30s a favor × c_mov5m a favor · solo | 62.5% (624) z=2.1 | 64.7% (326) (57.8) | 63.8% (57.7) | 62.2% | +18.4 (+5.8) | — |
| ⏰ Horarios | s_acelera a favor × c_mov1h en contra · solo | 68.0% (441) z=2.1 | 67.0% (206) (63.3) | 67.5% (63.4) | 64.1% | +22.6 (+15.8) | — |
| ⚡ Vela gigante | s_mov60s a favor × c_mov1m a favor · solo | 64.1% (167) z=2.0 | 55.4% (65) (59.0) | 58.5% (58.4) | 53.8% | +1.4 (+7.9) | — |
| Las 4 juntas | c_mov15m · sin tercio medio | 59.8% (4070) z=2.0 | 60.0% (2064) (57.8) | 59.4% (57.7) | 58.3% | +9.8 (+5.8) | — |
| ⚡ Vela gigante | s_racha5s a favor × c_mov1m a favor · solo | 67.1% (82) z=2.0 | 44.8% (29) (59.0) | 48.3% (58.4) | 48.3% | -18.0 (+7.9) | — |
| ⚡ Vela gigante | s_mov5s a favor × c_mov1m a favor · solo | 67.1% (82) z=2.0 | 44.8% (29) (59.0) | 48.3% (58.4) | 48.3% | -18.0 (+7.9) | — |
| Las 4 juntas | s_racha5s en contra × c_mov4h a favor · solo | 61.1% (1187) z=2.0 | 59.2% (633) (57.8) | 58.8% (57.7) | 57.0% | +8.4 (+5.8) | — |
| Las 4 juntas | s_mov5s en contra × c_mov4h a favor · solo | 61.1% (1187) z=2.0 | 59.2% (633) (57.8) | 58.8% (57.7) | 57.0% | +8.4 (+5.8) | — |
| Las 4 juntas | s_mov30s a favor × c_mov15m a favor · solo | 62.7% (474) z=1.9 | 62.6% (254) (57.8) | 62.6% (57.7) | 61.3% | +14.6 (+5.8) | — |
| ⏰ Horarios | s_acelera a favor × c_mov1m en contra · solo | 67.5% (461) z=1.9 | 61.4% (241) (63.3) | 61.8% (63.4) | 57.3% | +12.4 (+15.8) | — |
| ⏰ Horarios | c_mov5m · solo tercio medio | 67.7% (409) z=1.9 | 56.9% (216) (63.3) | 58.3% (63.4) | 56.0% | +4.2 (+15.8) | — |
| 🧲 Rebote 30m | s_mov10s en contra × c_mov4h a favor · solo | 67.6% (102) z=1.9 | 69.0% (42) (56.2) | 66.7% (54.8) | 57.1% | +26.4 (+2.8) | — |
| ⚡ Vela gigante | c_mov1m · solo tercio alto | 63.6% (173) z=1.9 | 53.8% (65) (59.0) | 56.9% (58.4) | 52.3% | -1.5 (+7.9) | — |
| ⚡ Vela gigante | s_mov60s a favor × c_mov4h a favor · solo | 73.3% (30) z=1.9 | 50.0% (16) (59.0) | 50.0% (58.4) | 43.8% | -8.5 (+7.9) | — |
| ⚡ Vela gigante | s_mov60s · solo tercio alto | 63.4% (172) z=1.9 | 57.1% (70) (59.0) | 60.0% (58.4) | 55.7% | +4.6 (+7.9) | — |

## Una máquina mirando todo junto (gradient boosting)

Aprende con la prueba (todas las medidas de segundos + marcos mayores + estrategia) y se juzga en comprobación. AUC 0.50 = no distingue ganadoras de perdedoras; 0.55 ya sería algo; 0.60+ sería fuerte.

- Con segundos + marcos mayores: AUC **0.531**; el tercio que más le gusta gana **61.7%** (980) vs 57.8% todas (3190).
- Solo marcos mayores (sin segundos): AUC 0.531; su tercio favorito gana 61.0% (1058).
- Solo segundos: AUC 0.519; su tercio favorito gana 61.7% (1043).
- Placebo (aprende con resultados barajados): AUC 0.507.

Dentro de cada estrategia (lo que importa: ¿ayuda a elegir CUÁLES señales de una misma estrategia tomar?). Cada celda: AUC · acierto del tercio favorito (n) vs todas.

| Estrategia | Solo segundos | Solo marcos mayores | Todo junto |
|---|---|---|---|
| ⏰ Horarios | 0.490 · 62.0% (297) vs 63.3% | 0.513 · 64.1% (290) vs 63.3% | 0.523 · 64.8% (287) vs 63.3% |
| ⚡ Vela gigante | 0.460 · 60.4% (106) vs 59.0% | 0.496 · 59.2% (120) vs 59.0% | 0.438 · 53.4% (118) vs 59.0% |
| 🔄 Rebote 15m | 0.499 · 56.8% (495) vs 54.6% | 0.508 · 55.1% (485) vs 54.6% | 0.518 · 55.4% (437) vs 54.6% |
| 🧲 Rebote 30m | 0.512 · 59.5% (158) vs 56.2% | 0.532 · 60.4% (149) vs 56.2% | 0.550 · 63.2% (152) vs 56.2% |

