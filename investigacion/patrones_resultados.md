# Búsqueda amplia de patrones (1, 5 y 15 min)
Datos: 270 días de velas de 1 min, 7 mercados (2026-03-22 → 2026-12-17); entreno hasta 2026-09-18. Reglas probadas: **1350**. Equilibrio con pago 85%: 54.1%.

**Pasan el entreno:** 84 · **Pasan entreno, prueba y 1 min tarde:** 0

**Placebo** (resultados desordenados, 5 veces): pasan entreno [2, 0, 4, 1, 0], pasan todo [0, 0, 0, 0, 0]

## Las que pasan todo

Ninguna.

## Las que pasan el entreno (¿se sostienen en prueba?)

| patron                       | vela   | vence   | sesion                 | operar    |   n_entreno |   pct_entreno |   n_prueba |   pct_prueba |   pct_prueba_tarde1m |   por_dia | meses_sobre_eq   |
|:-----------------------------|:-------|:--------|:-----------------------|:----------|------------:|--------------:|-----------:|-------------:|---------------------:|----------:|:-----------------|
| vela grande >2 ATR           | 5m     | 10 min  | Londres (7-12)         | en contra |         562 |          61.6 |        231 |         51.9 |                 49.4 |       3.7 | 8/10             |
| vela grande >3 ATR           | 1m     | 3 min   | Londres (7-12)         | en contra |         829 |          60.6 |        234 |         48.3 |                 49.6 |       4.9 | 7/10             |
| vela grande >2 ATR           | 5m     | 15 min  | Londres (7-12)         | en contra |         548 |          60.0 |        226 |         48.2 |                 45.6 |       3.6 | 7/10             |
| vela grande >3 ATR           | 1m     | 1 min   | Londres (7-12)         | en contra |         883 |          59.9 |        239 |         47.3 |                 54.0 |       5.2 | 7/10             |
| vela grande >2 ATR           | 15m    | 15 min  | Londres (7-12)         | en contra |         309 |          59.2 |        168 |         49.4 |                 46.4 |       2.2 | 4/10             |
| vela grande >3 ATR           | 1m     | 2 min   | Londres (7-12)         | en contra |         841 |          59.1 |        237 |         52.3 |                 48.9 |       5.0 | 7/10             |
| vela grande >3 ATR           | 1m     | 5 min   | Londres (7-12)         | en contra |         813 |          58.9 |        231 |         48.9 |                 48.1 |       4.9 | 7/10             |
| vela grande >3 ATR           | 1m     | 1 min   | Londres+NY (12-16)     | en contra |         753 |          58.7 |        254 |         49.6 |                 43.7 |       4.7 | 5/10             |
| vela grande >3 ATR           | 1m     | 5 min   | NY tarde (16-20)       | en contra |         768 |          58.3 |        272 |         51.8 |                 45.2 |       4.8 | 7/10             |
| vela grande >2 ATR           | 5m     | 5 min   | Londres (7-12)         | en contra |         592 |          58.1 |        240 |         51.7 |                 49.2 |       3.9 | 7/10             |
| vela grande >3 ATR           | 5m     | 5 min   | todo el día (0-20 UTC) | en contra |         737 |          58.1 |        328 |         52.4 |                 50.3 |       5.0 | 7/10             |
| vela grande >1.5 ATR         | 15m    | 30 min  | Londres+NY (12-16)     | en contra |         846 |          58.0 |        405 |         57.8 |                 55.8 |       5.8 | 7/10             |
| vela grande >2 ATR           | 5m     | 5 min   | NY tarde (16-20)       | en contra |         455 |          58.0 |        199 |         43.7 |                 41.2 |       3.0 | 3/9              |
| cierra fuera de Bollinger 3σ | 1m     | 5 min   | NY tarde (16-20)       | en contra |         899 |          58.0 |        448 |         49.8 |                 44.6 |       6.3 | 5/10             |
| vela grande >3 ATR           | 1m     | 3 min   | Londres+NY (12-16)     | en contra |         694 |          57.9 |        237 |         47.3 |                 46.4 |       4.3 | 4/10             |
| vela grande >1.5 ATR         | 15m    | 15 min  | Londres (7-12)         | en contra |         819 |          57.9 |        437 |         50.1 |                 48.5 |       5.8 | 4/10             |
| cierra fuera de Bollinger 3σ | 1m     | 1 min   | Londres+NY (12-16)     | en contra |        1131 |          57.8 |        559 |         50.3 |                 46.3 |       7.9 | 6/10             |
| vela grande >3 ATR           | 15m    | 15 min  | todo el día (0-20 UTC) | en contra |         388 |          57.7 |        176 |         56.8 |                 54.5 |       2.6 | 6/9              |
| cierra fuera de Bollinger 3σ | 15m    | 30 min  | todo el día (0-20 UTC) | en contra |         598 |          57.7 |        328 |         57.3 |                 57.3 |       4.3 | 6/10             |
| vela grande >2.5 ATR         | 1m     | 3 min   | Londres+NY (12-16)     | en contra |        1305 |          57.5 |        483 |         46.8 |                 49.1 |       8.3 | 6/10             |
| vela grande >2.5 ATR         | 1m     | 1 min   | Londres+NY (12-16)     | en contra |        1434 |          57.5 |        527 |         47.1 |                 44.8 |       9.1 | 5/10             |
| vela grande >3 ATR           | 1m     | 3 min   | NY tarde (16-20)       | en contra |         789 |          57.4 |        276 |         48.2 |                 45.7 |       5.0 | 5/10             |
| vela grande >2.5 ATR         | 1m     | 3 min   | Londres (7-12)         | en contra |        1721 |          57.4 |        575 |         53.0 |                 53.4 |      10.7 | 8/10             |
| vela grande >3 ATR           | 1m     | 2 min   | NY tarde (16-20)       | en contra |         804 |          57.3 |        283 |         49.8 |                 44.2 |       5.1 | 7/10             |
| cierra fuera de Bollinger 3σ | 15m    | 15 min  | todo el día (0-20 UTC) | en contra |         689 |          57.3 |        375 |         54.1 |                 57.3 |       4.9 | 6/10             |
| vela grande >1.5 ATR         | 15m    | 15 min  | Londres+NY (12-16)     | en contra |         954 |          57.1 |        451 |         55.2 |                 54.5 |       6.5 | 5/10             |
| vela grande >3 ATR           | 1m     | 3 min   | todo el día (0-20 UTC) | en contra |        3750 |          57.1 |       1241 |         51.0 |                 49.2 |      23.2 | 7/10             |
| vela grande >2.5 ATR         | 1m     | 5 min   | NY tarde (16-20)       | en contra |        1490 |          57.1 |        530 |         51.3 |                 49.1 |       9.4 | 6/10             |
| vela grande >3 ATR           | 1m     | 5 min   | todo el día (0-20 UTC) | en contra |        3681 |          57.1 |       1216 |         50.4 |                 48.6 |      22.8 | 6/10             |
| vela grande >2 ATR           | 15m    | 30 min  | Londres+NY (12-16)     | en contra |         391 |          57.0 |        171 |         58.5 |                 59.6 |       2.6 | 6/9              |
| vela grande >2.5 ATR         | 1m     | 2 min   | Londres+NY (12-16)     | en contra |        1340 |          57.0 |        498 |         45.4 |                 46.2 |       8.5 | 5/10             |
| cierra fuera de Bollinger 3σ | 1m     | 2 min   | Londres+NY (12-16)     | en contra |         991 |          57.0 |        491 |         47.5 |                 47.3 |       6.9 | 4/10             |
| vela grande >3 ATR           | 1m     | 5 min   | Londres+NY (12-16)     | en contra |         687 |          56.9 |        230 |         42.2 |                 53.0 |       4.3 | 5/10             |
| racha de 5 velas             | 15m    | 30 min  | Londres+NY (12-16)     | en contra |         503 |          56.9 |        238 |         50.8 |                 54.2 |       3.4 | 7/10             |
| vela grande >2.5 ATR         | 1m     | 2 min   | Londres (7-12)         | en contra |        1749 |          56.8 |        584 |         53.4 |                 53.1 |      10.9 | 8/10             |
| vela grande >3 ATR           | 1m     | 2 min   | todo el día (0-20 UTC) | en contra |        3811 |          56.7 |       1261 |         51.8 |                 48.9 |      23.6 | 7/10             |
| vela grande >3 ATR           | 1m     | 2 min   | Londres+NY (12-16)     | en contra |         709 |          56.7 |        241 |         45.2 |                 44.4 |       4.4 | 4/10             |
| cierra fuera de Bollinger 3σ | 5m     | 5 min   | Londres (7-12)         | en contra |         323 |          56.7 |        127 |         48.8 |                 47.2 |       2.1 | 6/10             |
| vela grande >2.5 ATR         | 1m     | 1 min   | Londres (7-12)         | en contra |        1852 |          56.5 |        593 |         50.8 |                 50.8 |      11.4 | 7/10             |
| vela grande >2.5 ATR         | 1m     | 5 min   | Londres (7-12)         | en contra |        1681 |          56.5 |        562 |         51.4 |                 50.5 |      10.4 | 6/10             |

## Las 20 con más % en la prueba (≥150 casos) — ojo: elegir por la prueba es hacer trampa, solo para mirar

| patron                         | vela   | vence   | sesion                 | operar    |   n_entreno |   pct_entreno |   n_prueba |   pct_prueba |   pct_prueba_tarde1m |   por_dia | meses_sobre_eq   | pasa_entreno   |
|:-------------------------------|:-------|:--------|:-----------------------|:----------|------------:|--------------:|-----------:|-------------:|---------------------:|----------:|:-----------------|:---------------|
| vela grande >2 ATR             | 5m     | 10 min  | Londres+NY (12-16)     | en contra |         644 |          51.7 |        289 |         61.2 |                 60.2 |       4.3 | 7/10             | False          |
| cierra fuera de Bollinger 3σ   | 5m     | 10 min  | Londres+NY (12-16)     | en contra |         324 |          43.2 |        155 |         60.6 |                 58.7 |       2.2 | 4/9              | False          |
| RSI extremo (>80 / <20)        | 5m     | 10 min  | Tokio (0-6)            | en contra |         378 |          53.7 |        216 |         59.3 |                 56.5 |       2.8 | 6/9              | False          |
| vela grande >2 ATR             | 15m    | 15 min  | Tokio (0-6)            | en contra |         372 |          55.1 |        235 |         58.7 |                 58.7 |       2.8 | 6/9              | True           |
| vela grande >2 ATR             | 15m    | 30 min  | Londres+NY (12-16)     | en contra |         391 |          57.0 |        171 |         58.5 |                 59.6 |       2.6 | 6/9              | True           |
| vela grande >2.5 ATR           | 5m     | 5 min   | Londres+NY (12-16)     | en contra |         313 |          54.3 |        154 |         58.4 |                 57.8 |       2.2 | 6/9              | False          |
| vela grande >2 ATR             | 5m     | 15 min  | Londres+NY (12-16)     | en contra |         620 |          51.8 |        282 |         57.8 |                 56.0 |       4.2 | 5/10             | False          |
| vela grande >1.5 ATR           | 15m    | 30 min  | Londres+NY (12-16)     | en contra |         846 |          58.0 |        405 |         57.8 |                 55.8 |       5.8 | 7/10             | True           |
| cierra fuera de Bollinger 3σ   | 15m    | 30 min  | todo el día (0-20 UTC) | en contra |         598 |          57.7 |        328 |         57.3 |                 57.3 |       4.3 | 6/10             | True           |
| vela grande >2 ATR             | 15m    | 30 min  | todo el día (0-20 UTC) | en contra |        1281 |          54.1 |        665 |         57.1 |                 55.0 |       9.1 | 6/10             | False          |
| vela grande >3 ATR             | 1m     | 1 min   | NY tarde (16-20)       | en contra |         859 |          54.9 |        298 |         57.0 |                 44.0 |       5.4 | 6/10             | False          |
| vela grande >3 ATR             | 1m     | 5 min   | Londres+NY (12-16)     | a favor   |         687 |          42.2 |        230 |         57.0 |                 46.5 |       4.3 | 2/10             | False          |
| cierra fuera de Bollinger 3σ   | 5m     | 15 min  | Londres+NY (12-16)     | en contra |         314 |          49.4 |        153 |         56.9 |                 57.5 |       2.2 | 5/9              | False          |
| vela grande >3 ATR             | 15m    | 15 min  | todo el día (0-20 UTC) | en contra |         388 |          57.7 |        176 |         56.8 |                 54.5 |       2.6 | 6/9              | True           |
| cierra fuera de Bollinger 2.5σ | 15m    | 30 min  | Tokio (0-6)            | en contra |         605 |          54.0 |        363 |         56.7 |                 54.3 |       4.5 | 7/10             | False          |
| vela grande >3 ATR             | 1m     | 3 min   | Tokio (0-6)            | en contra |        1244 |          55.5 |        435 |         56.6 |                 53.1 |       7.8 | 5/10             | True           |
| vela grande >2 ATR             | 15m    | 30 min  | Londres (7-12)         | en contra |         285 |          56.1 |        161 |         56.5 |                 51.6 |       2.1 | 6/10             | False          |
| vela grande >1.5 ATR           | 15m    | 15 min  | Tokio (0-6)            | en contra |         988 |          53.9 |        567 |         56.1 |                 52.9 |       7.2 | 5/10             | False          |
| vela grande >3 ATR             | 5m     | 10 min  | todo el día (0-20 UTC) | en contra |         692 |          54.6 |        316 |         56.0 |                 53.8 |       4.7 | 6/10             | False          |
| RSI extremo (>80 / <20)        | 5m     | 5 min   | Tokio (0-6)            | en contra |         594 |          50.5 |        334 |         56.0 |                 57.8 |       4.3 | 3/10             | False          |

## Comportamiento base: ¿la siguiente vela repite el color?

| vela   | sesion                 |   siguiente vela del mismo color % |   casos |
|:-------|:-----------------------|-----------------------------------:|--------:|
| 1m     | todo el día (0-20 UTC) |                               49.5 | 1468252 |
| 1m     | Tokio (0-6)            |                               49.6 |  428587 |
| 1m     | Londres (7-12)         |                               49.5 |  372650 |
| 1m     | Londres+NY (12-16)     |                               49.4 |  305102 |
| 1m     | NY tarde (16-20)       |                               49.2 |  287516 |
| 5m     | todo el día (0-20 UTC) |                               49.3 |  312433 |
| 5m     | Tokio (0-6)            |                               49.9 |   92839 |
| 5m     | Londres (7-12)         |                               48.9 |   78591 |
| 5m     | Londres+NY (12-16)     |                               49.2 |   63255 |
| 5m     | NY tarde (16-20)       |                               49.1 |   61957 |
| 15m    | todo el día (0-20 UTC) |                               48.9 |  106052 |
| 15m    | Tokio (0-6)            |                               49.6 |   31600 |
| 15m    | Londres (7-12)         |                               49.0 |   26579 |
| 15m    | Londres+NY (12-16)     |                               49.0 |   21374 |
| 15m    | NY tarde (16-20)       |                               48.2 |   21194 |

Tiempo total: 4 min