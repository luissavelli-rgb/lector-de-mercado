# Movimiento fijo en la apertura de Nueva York (8:00 a 11:00, hora de Nueva York)
Datos: 1035 días hábiles, 2022-12-27 → 2026-12-22. Búsqueda hasta 2025-08-22; comprobación después. Mercados: EUR/USD, GBP/USD, USD/JPY, AUD/USD, USD/CAD, EUR/JPY, Oro (XAU/USD), S&P 500, Nasdaq 100, Dow Jones. Equilibrio con pago 83%: 54.6%.

## Resumen

| familia              |   reglas |   elegidas | elegidas por azar (mediana, máx)   |   % medio al comprobar |   confirmadas |   confirmadas por azar (total de todas las veces) |   mejor % en búsqueda (≥300 días) | mejor % por azar (mediana, máx)   |
|:---------------------|---------:|-----------:|:-----------------------------------|-----------------------:|--------------:|--------------------------------------------------:|----------------------------------:|:----------------------------------|
| A hora fija          |    14480 |        262 | 11, 29                             |                   53.0 |             9 |                                                 1 |                              64.3 | 57.3, 58.4                        |
| B seguir/contradecir |    16160 |         55 | 20, 30                             |                   51.1 |             0 |                                                 0 |                              57.9 | 57.2, 59.2                        |

## Reglas que aguantan un % alto en las dos partes

| nivel                              |   A |   B |
|:-----------------------------------|----:|----:|
| ≥55% en búsqueda Y en comprobación | 112 | 381 |
| ≥57% en búsqueda Y en comprobación |  18 |  92 |
| ≥60% en búsqueda Y en comprobación |   2 |   9 |
| ≥65% en búsqueda Y en comprobación |   0 |   0 |
| ≥70% en búsqueda Y en comprobación |   0 |   0 |

## Confirmadas

| familia   | mercado    | hora_NY   |   venc | regla   |   nb |   pct_busqueda |   nc |   pct_comprueba |   p_comprueba | confirmada   |
|:----------|:-----------|:----------|-------:|:--------|-----:|---------------:|-----:|----------------:|--------------:|:-------------|
| A         | EUR/USD    | 8:09      |      1 | PUT     |  690 |         58.551 |  345 |          67.536 |         0.000 | True         |
| A         | EUR/USD    | 8:08      |      2 | PUT     |  690 |         56.812 |  345 |          67.536 |         0.000 | True         |
| A         | EUR/JPY    | 8:29      |      1 | PUT     |  690 |         64.348 |  345 |          62.899 |         0.000 | True         |
| A         | AUD/USD    | 10:56     |      3 | CALL    |  689 |         56.459 |  345 |          62.029 |         0.000 | True         |
| A         | AUD/USD    | 10:54     |      5 | CALL    |  689 |         58.055 |  345 |          60.870 |         0.000 | True         |
| A         | EUR/JPY    | 8:27      |      3 | PUT     |  690 |         63.623 |  345 |          60.870 |         0.000 | True         |
| A         | EUR/JPY    | 8:00      |      5 | CALL    |  690 |         58.696 |  345 |          60.000 |         0.000 | True         |
| A         | Nasdaq 100 | 11:00     |      1 | CALL    |  683 |         58.272 |  344 |          59.884 |         0.000 | True         |
| A         | AUD/USD    | 10:55     |      3 | CALL    |  689 |         57.039 |  345 |          59.710 |         0.000 | True         |

## Elegidas en la búsqueda, ordenadas por fuerza (primeras 40)

| familia   | mercado       | hora_NY   |   venc | regla   |   nb |   pct_busqueda |   nc |   pct_comprueba |   p_comprueba | confirmada   |
|:----------|:--------------|:----------|-------:|:--------|-----:|---------------:|-----:|----------------:|--------------:|:-------------|
| A         | EUR/JPY       | 8:29      |      1 | PUT     |  690 |         64.348 |  345 |          62.899 |         0.000 | True         |
| A         | EUR/JPY       | 8:27      |      3 | PUT     |  690 |         63.623 |  345 |          60.870 |         0.000 | True         |
| A         | EUR/USD       | 8:00      |      5 | CALL    |  690 |         62.029 |  345 |          59.130 |         0.000 | False        |
| A         | EUR/JPY       | 8:28      |      2 | PUT     |  690 |         61.884 |  345 |          57.971 |         0.002 | False        |
| A         | EUR/JPY       | 8:25      |      5 | PUT     |  690 |         61.449 |  345 |          59.130 |         0.000 | False        |
| A         | EUR/JPY       | 10:56     |      5 | CALL    |  689 |         61.393 |  345 |          55.652 |         0.020 | False        |
| A         | EUR/USD       | 8:02      |      3 | CALL    |  690 |         60.435 |  345 |          51.304 |         0.333 | False        |
| A         | EUR/JPY       | 10:57     |      5 | CALL    |  689 |         60.377 |  345 |          55.652 |         0.020 | False        |
| A         | EUR/USD       | 8:01      |      3 | CALL    |  690 |         60.290 |  345 |          51.304 |         0.333 | False        |
| A         | EUR/JPY       | 10:55     |      5 | CALL    |  689 |         60.232 |  345 |          55.362 |         0.026 | False        |
| A         | EUR/USD       | 8:02      |      2 | CALL    |  690 |         60.000 |  345 |          50.145 |         0.500 | False        |
| A         | EUR/JPY       | 10:54     |     10 | CALL    |  689 |         59.507 |  345 |          57.101 |         0.005 | False        |
| A         | EUR/USD       | 8:00      |      3 | CALL    |  690 |         59.420 |  345 |          57.681 |         0.003 | False        |
| A         | Nasdaq 100    | 10:50     |      3 | PUT     |  683 |         59.444 |  344 |          56.395 |         0.010 | False        |
| A         | EUR/JPY       | 10:53     |     15 | CALL    |  689 |         59.361 |  345 |          56.812 |         0.007 | False        |
| A         | USD/JPY       | 10:52     |     10 | CALL    |  689 |         59.216 |  345 |          53.043 |         0.141 | False        |
| A         | EUR/USD       | 8:02      |      5 | CALL    |  690 |         59.130 |  345 |          52.464 |         0.195 | False        |
| A         | Nasdaq 100    | 11:00     |      3 | CALL    |  683 |         59.151 |  344 |          48.547 |         0.723 | False        |
| A         | USD/JPY       | 10:58     |      3 | CALL    |  689 |         59.071 |  345 |          51.014 |         0.373 | False        |
| A         | EUR/JPY       | 10:58     |      3 | CALL    |  689 |         58.926 |  345 |          52.464 |         0.195 | False        |
| A         | EUR/JPY       | 10:55     |     15 | CALL    |  689 |         58.926 |  345 |          54.783 |         0.042 | False        |
| A         | Oro (XAU/USD) | 9:59      |      1 | PUT     |  686 |         58.892 |  344 |          59.593 |         0.000 | False        |
| A         | EUR/USD       | 8:01      |      2 | CALL    |  690 |         58.841 |  345 |          51.594 |         0.295 | False        |
| A         | S&P 500       | 10:59     |      5 | CALL    |  683 |         58.858 |  343 |          50.729 |         0.415 | False        |
| A         | EUR/JPY       | 10:54     |     15 | CALL    |  689 |         58.781 |  345 |          55.652 |         0.020 | False        |
| A         | USD/CAD       | 8:29      |      1 | PUT     |  690 |         58.696 |  345 |          54.493 |         0.053 | False        |
| A         | EUR/JPY       | 8:00      |      5 | CALL    |  690 |         58.696 |  345 |          60.000 |         0.000 | True         |
| A         | Nasdaq 100    | 10:59     |      5 | CALL    |  683 |         58.712 |  344 |          50.872 |         0.394 | False        |
| A         | EUR/JPY       | 10:52     |     10 | CALL    |  689 |         58.636 |  345 |          56.232 |         0.012 | False        |
| A         | EUR/USD       | 8:09      |      1 | PUT     |  690 |         58.551 |  345 |          67.536 |         0.000 | True         |
| A         | EUR/USD       | 8:02      |      1 | CALL    |  690 |         58.551 |  345 |          50.145 |         0.500 | False        |
| A         | EUR/JPY       | 10:55     |     30 | CALL    |  689 |         58.491 |  345 |          55.652 |         0.020 | False        |
| A         | Nasdaq 100    | 10:59     |     15 | CALL    |  682 |         58.504 |  344 |          54.651 |         0.047 | False        |
| A         | EUR/JPY       | 8:20      |     10 | PUT     |  690 |         58.406 |  345 |          53.333 |         0.118 | False        |
| A         | USD/JPY       | 10:56     |      5 | CALL    |  689 |         58.345 |  345 |          50.725 |         0.415 | False        |
| A         | EUR/JPY       | 10:51     |     10 | CALL    |  689 |         58.345 |  345 |          57.971 |         0.002 | False        |
| A         | USD/CAD       | 8:28      |      2 | PUT     |  690 |         58.261 |  345 |          55.652 |         0.020 | False        |
| A         | Nasdaq 100    | 11:00     |      1 | CALL    |  683 |         58.272 |  344 |          59.884 |         0.000 | True         |
| A         | Nasdaq 100    | 10:57     |     10 | CALL    |  683 |         58.272 |  342 |          54.971 |         0.037 | False        |
| A         | Nasdaq 100    | 9:23      |      5 | PUT     |  684 |         58.187 |  344 |          54.942 |         0.038 | False        |

## Hora fija entre 9:00 y 9:30: promedio de todos los mercados

| hora_NY   |   pct_busqueda |   pct_comprueba |
|:----------|---------------:|----------------:|
| 9:00      |           51.2 |            50.1 |
| 9:05      |           51.8 |            49.0 |
| 9:10      |           51.5 |            50.4 |
| 9:15      |           51.7 |            49.4 |
| 9:20      |           51.7 |            50.2 |
| 9:25      |           51.6 |            50.5 |
| 9:30      |           51.7 |            49.7 |

## Cuánto se mueve en los 5 min siguientes (contra el promedio de 8 a 11) y % de días que sube

| mercado       | 8:00            | 8:30            | 9:00            | 9:30            | 10:00           | 10:30           | minuto más movido   |
|:--------------|:----------------|:----------------|:----------------|:----------------|:----------------|:----------------|:--------------------|
| EUR/USD       | 0.9x · sube 61% | 1.4x · sube 50% | 1.0x · sube 51% | 0.9x · sube 52% | 1.5x · sube 49% | 1.0x · sube 49% | 10:00 (1.5x)        |
| GBP/USD       | 0.8x · sube 56% | 1.3x · sube 52% | 1.0x · sube 51% | 1.1x · sube 52% | 1.3x · sube 50% | 1.1x · sube 49% | 10:00 (1.3x)        |
| USD/JPY       | 0.8x · sube 46% | 1.5x · sube 49% | 1.1x · sube 47% | 1.1x · sube 49% | 1.5x · sube 50% | 1.1x · sube 49% | 8:30 (1.5x)         |
| AUD/USD       | 0.8x · sube 55% | 1.2x · sube 50% | 1.0x · sube 52% | 1.2x · sube 48% | 1.5x · sube 49% | 1.1x · sube 49% | 10:00 (1.5x)        |
| USD/CAD       | 0.8x · sube 46% | 1.3x · sube 53% | 1.0x · sube 48% | 1.4x · sube 50% | 1.4x · sube 52% | 1.1x · sube 49% | 10:00 (1.4x)        |
| EUR/JPY       | 0.9x · sube 59% | 1.3x · sube 53% | 1.0x · sube 50% | 1.1x · sube 52% | 1.4x · sube 51% | 1.1x · sube 51% | 10:00 (1.4x)        |
| Oro (XAU/USD) | 0.7x · sube 54% | 1.3x · sube 50% | 1.0x · sube 49% | 1.4x · sube 50% | 1.4x · sube 49% | 1.1x · sube 53% | 10:00 (1.4x)        |
| S&P 500       | 0.7x · sube 49% | 1.1x · sube 47% | 0.7x · sube 51% | 2.0x · sube 53% | 1.5x · sube 50% | 1.3x · sube 50% | 9:30 (2.0x)         |
| Nasdaq 100    | 0.6x · sube 49% | 1.0x · sube 47% | 0.7x · sube 52% | 2.3x · sube 52% | 1.6x · sube 50% | 1.3x · sube 52% | 9:30 (2.3x)         |
| Dow Jones     | 0.6x · sube 49% | 0.9x · sube 48% | 0.7x · sube 49% | 2.8x · sube 55% | 1.5x · sube 48% | 1.3x · sube 49% | 9:29 (2.8x)         |

## Los 13 ⏰ de la app en los años anteriores a su búsqueda

| mercado       | entrada Londres   |   min | dir   |   % en la app |   2023 |   2024 |   2025 |   % antes (nunca visto) |   días antes |   ganadas antes |   mínimo probable |   % feb-dic 2026 |
|:--------------|:------------------|------:|:------|--------------:|-------:|-------:|-------:|------------------------:|-------------:|----------------:|------------------:|-----------------:|
| USD/JPY       | 8:20              |    60 | CALL  |          61.9 |   51.7 |   57.3 |   54.4 |                    54.5 |          814 |             444 |              51.7 |             61.9 |
| Oro (XAU/USD) | 9:35              |    60 | PUT   |          66.8 |   46.7 |   45.6 |   52.3 |                    48.5 |          809 |             392 |              45.6 |             66.8 |
| USD/JPY       | 9:50              |     5 | CALL  |          64.7 |   53.3 |   54.6 |   48.3 |                    52.7 |          814 |             429 |              49.8 |             64.7 |
| Oro (XAU/USD) | 10:20             |    10 | PUT   |          71.5 |   52.1 |   57.9 |   62.4 |                    57.7 |          809 |             467 |              54.8 |             71.5 |
| EUR/USD       | 13:05             |     5 | PUT   |          63.3 |   49.0 |   50.8 |   62.2 |                    54.2 |          814 |             441 |              51.3 |             63.3 |
| EUR/JPY       | 13:05             |     5 | PUT   |          62.3 |   52.5 |   54.2 |   56.8 |                    54.7 |          814 |             445 |              51.8 |             62.3 |
| USD/JPY       | 15:10             |    60 | CALL  |          65.4 |   51.4 |   57.1 |   56.8 |                    55.2 |          813 |             449 |              52.3 |             65.6 |
| GBP/USD       | 15:25             |    30 | PUT   |          63.6 |   55.6 |   51.0 |   53.7 |                    53.3 |          813 |             433 |              50.4 |             63.3 |
| USD/CAD       | 16:50             |    10 | PUT   |          63.6 |   57.9 |   57.9 |   62.5 |                    59.7 |          813 |             485 |              56.8 |             63.7 |
| Oro (XAU/USD) | 16:55             |    60 | PUT   |          61.5 |   50.8 |   45.9 |   43.4 |                    46.5 |          808 |             376 |              43.7 |             61.2 |
| AUD/USD       | 17:30             |    15 | PUT   |          60.7 |   48.6 |   51.9 |   49.0 |                    50.1 |          814 |             408 |              47.2 |             60.5 |
| USD/JPY       | 17:35             |    60 | CALL  |          62.1 |   52.5 |   46.9 |   52.9 |                    51.2 |          814 |             417 |              48.3 |             62.3 |
| USD/JPY       | 20:00             |    60 | CALL  |          64.5 |   57.5 |   53.8 |   54.8 |                    55.8 |          814 |             454 |              52.9 |             64.2 |

Los 13 juntos, antes de feb 2026: **53.4%** de 10563 casos.

Tiempo: 40 min
