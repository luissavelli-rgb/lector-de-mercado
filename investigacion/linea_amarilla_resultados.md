# La línea amarilla (EMA 50) y los indicadores del gráfico de Exnova
Datos: 2022-12-26 → 2026-12-23, precio medio, EUR/USD, GBP/USD, USD/JPY, AUD/USD, USD/CAD, EUR/JPY, Oro (XAU/USD). Comprobación desde 2025-08-24. Con pago 84% se necesita 54.3%. Reglas medidas: 15264.

## La idea: al llegar a la amarilla, la vela siguiente va EN CONTRA

Cada celda: % en contra / % a favor, vence en 1 vela, mercados juntos.

| evento                                        | 1 min       | 2 min       | 5 min       | 15 min      | 30 min      | 60 min      |
|:----------------------------------------------|:------------|:------------|:------------|:------------|:------------|:------------|
| cualquier toque                               | 49.1 / 48.5 | 49.7 / 48.8 | 50.0 / 49.2 | 50.2 / 49.3 | 50.3 / 49.4 | 50.3 / 49.5 |
| en el minuto del toque                        |             |             | 50.3 / 48.9 | 51.1 / 48.5 | 51.1 / 48.6 | 50.4 / 49.4 |
| la cruza y cierra del otro lado               | 49.6 / 48.1 | 50.2 / 48.3 | 50.6 / 48.6 | 51.2 / 48.4 | 51.2 / 48.5 | 50.8 / 49.0 |
| toca y cierra del mismo lado                  | 48.5 / 49.2 | 49.1 / 49.4 | 49.4 / 49.8 | 49.3 / 50.2 | 49.4 / 50.3 | 49.8 / 49.9 |
| toque + SAR apunta igual                      | 48.9 / 48.7 | 49.3 / 49.2 | 49.7 / 49.5 | 49.6 / 49.9 | 49.8 / 49.9 | 49.1 / 50.6 |
| toque + piso/techo fractal en el mismo precio | 49.1 / 48.6 | 49.9 / 48.6 | 50.2 / 49.0 | 50.6 / 49.0 | 50.4 / 49.3 | 49.9 / 49.9 |
| toque a favor de la tendencia                 | 49.2 / 48.5 | 49.8 / 48.7 | 50.0 / 49.2 | 50.5 / 49.1 | 50.8 / 48.9 | 50.4 / 49.3 |
| toque limpio (10 velas lejos)                 | 49.7 / 48.0 | 50.3 / 48.2 | 50.7 / 48.5 | 51.7 / 47.9 | 50.2 / 49.6 | 52.1 / 47.6 |
| toque limpio y a favor de la tendencia        | 49.8 / 47.9 | 50.4 / 48.1 | 50.6 / 48.7 | 51.7 / 47.9 | 50.5 / 49.3 | 51.7 / 48.0 |

Casos:

| evento                                        |   1 min |   2 min |   5 min |   15 min |   30 min |   60 min |
|:----------------------------------------------|--------:|--------:|--------:|---------:|---------:|---------:|
| cualquier toque                               | 1375288 |  711534 |  292971 |   102408 |    51213 |    25204 |
| en el minuto del toque                        |     nan |     nan |  293051 |   102223 |    51215 |    25286 |
| la cruza y cierra del otro lado               |  767484 |  384395 |  152220 |    51398 |    25362 |    12452 |
| toca y cierra del mismo lado                  |  607804 |  327139 |  140751 |    51010 |    25851 |    12752 |
| toque + SAR apunta igual                      |  643123 |  334823 |  138199 |    48286 |    24077 |    11640 |
| toque + piso/techo fractal en el mismo precio |  183376 |   96923 |   40649 |    14237 |     7147 |     3561 |
| toque a favor de la tendencia                 |  736449 |  381513 |  156769 |    54955 |    27626 |    13749 |
| toque limpio (10 velas lejos)                 |  200159 |   98271 |   38468 |    13236 |     6924 |     3867 |
| toque limpio y a favor de la tendencia        |  147294 |   72838 |   28144 |     9661 |     5099 |     2783 |

## Lo mismo con líneas FALSAS (EMA 50 corrida 1 y 2 ATR)

| evento                          | 1 min       | 2 min       | 5 min       | 15 min      | 30 min      | 60 min      |
|:--------------------------------|:------------|:------------|:------------|:------------|:------------|:------------|
| cualquier toque                 | 49.1 / 48.6 | 49.8 / 48.8 | 49.9 / 49.2 | 50.4 / 49.2 | 50.2 / 49.5 | 50.0 / 49.8 |
| en el minuto del toque          |             |             | 50.5 / 48.7 | 50.9 / 48.7 | 51.1 / 48.7 | 50.8 / 49.0 |
| la cruza y cierra del otro lado | 49.6 / 48.1 | 50.3 / 48.2 | 50.6 / 48.6 | 51.4 / 48.2 | 51.0 / 48.8 | 50.6 / 49.3 |
| toca y cierra del mismo lado    | 48.6 / 49.2 | 49.1 / 49.4 | 49.2 / 50.0 | 49.4 / 50.1 | 49.5 / 50.3 | 49.5 / 50.3 |
| toque limpio (10 velas lejos)   | 49.8 / 48.0 | 50.7 / 47.8 | 50.9 / 48.3 | 52.1 / 47.5 | 51.4 / 48.3 | 51.3 / 48.5 |

## Los otros indicadores (% en contra / % a favor)

| linea                     | evento                          | 1 min       | 2 min       | 5 min       | 15 min      | 30 min      | 60 min      |
|:--------------------------|:--------------------------------|:------------|:------------|:------------|:------------|:------------|:------------|
| 4 medias en orden         | se acaban de ordenar            | 49.7 / 48.0 | 50.3 / 48.3 | 50.9 / 48.3 | 50.8 / 48.9 | 50.9 / 48.8 | 50.4 / 49.4 |
| Cruce EMA 15 / EMA 50     | acaba de cruzar                 | 49.7 / 48.0 | 50.5 / 48.1 | 51.0 / 48.1 | 51.8 / 47.9 | 51.3 / 48.4 | 52.3 / 47.7 |
| Cruce EMA 5 / EMA 15      | acaba de cruzar                 | 49.6 / 48.1 | 50.3 / 48.2 | 50.7 / 48.5 | 51.1 / 48.5 | 51.3 / 48.4 | 50.7 / 49.1 |
| Cruce EMA 50 / EMA 200    | acaba de cruzar                 | 49.8 / 48.1 | 50.2 / 48.5 | 50.9 / 48.4 | 51.5 / 48.2 | 50.5 / 49.3 | 50.5 / 49.4 |
| EMA 15 (azul)             | cualquier toque                 | 48.9 / 48.7 | 49.5 / 49.0 | 49.8 / 49.3 | 50.0 / 49.6 | 50.3 / 49.5 | 50.3 / 49.5 |
| EMA 15 (azul)             | la cruza y cierra del otro lado | 49.3 / 48.3 | 50.1 / 48.4 | 50.3 / 48.8 | 50.7 / 48.9 | 51.1 / 48.6 | 50.7 / 49.2 |
| EMA 15 (azul)             | toca y cierra del mismo lado    | 48.5 / 49.2 | 48.8 / 49.7 | 49.2 / 49.9 | 49.3 / 50.3 | 49.4 / 50.3 | 49.9 / 49.9 |
| EMA 15 (azul)             | toque limpio (10 velas lejos)   | 49.1 / 48.6 | 49.9 / 48.6 | 50.4 / 48.8 | 50.3 / 49.1 | 51.0 / 48.6 | 49.5 / 50.3 |
| EMA 200 (roja)            | cualquier toque                 | 49.2 / 48.5 | 49.8 / 48.7 | 50.1 / 49.1 | 50.2 / 49.4 | 50.1 / 49.6 | 50.5 / 49.3 |
| EMA 200 (roja)            | en el minuto del toque          |             |             | 50.7 / 48.5 | 51.1 / 48.5 | 51.0 / 48.8 | 50.9 / 48.9 |
| EMA 200 (roja)            | la cruza y cierra del otro lado | 49.7 / 48.0 | 50.3 / 48.3 | 50.7 / 48.4 | 50.7 / 48.9 | 50.6 / 49.2 | 50.3 / 49.5 |
| EMA 200 (roja)            | toca y cierra del mismo lado    | 48.6 / 49.2 | 49.3 / 49.3 | 49.4 / 49.8 | 49.7 / 49.9 | 49.6 / 50.1 | 50.7 / 49.0 |
| EMA 200 (roja)            | toque limpio (10 velas lejos)   | 50.2 / 47.5 | 50.9 / 47.6 | 51.1 / 48.1 | 51.7 / 48.0 | 51.1 / 48.5 | 51.5 / 48.2 |
| EMA 5 (blanca)            | cualquier toque                 | 48.8 / 48.9 | 49.3 / 49.2 | 49.5 / 49.7 | 49.9 / 49.6 | 49.8 / 49.9 | 49.8 / 50.0 |
| EMA 5 (blanca)            | la cruza y cierra del otro lado | 49.2 / 48.5 | 49.8 / 48.6 | 50.0 / 49.1 | 50.7 / 48.8 | 50.5 / 49.2 | 50.2 / 49.6 |
| EMA 5 (blanca)            | toca y cierra del mismo lado    | 48.3 / 49.3 | 48.7 / 49.8 | 48.9 / 50.2 | 49.2 / 50.4 | 49.0 / 50.7 | 49.4 / 50.4 |
| EMA 5 (blanca)            | toque limpio (10 velas lejos)   | 48.2 / 49.3 | 48.9 / 49.5 | 49.0 / 50.2 | 48.9 / 50.6 | 51.2 / 48.3 | 49.3 / 50.7 |
| Fractal: piso             | cierra por debajo               | 50.1 / 47.7 | 50.8 / 47.7 | 51.5 / 47.6 | 52.5 / 47.1 | 51.7 / 48.0 | 52.7 / 47.1 |
| Fractal: piso             | toca y cierra encima            | 48.8 / 48.7 | 49.6 / 48.8 | 49.9 / 49.3 | 50.4 / 49.2 | 50.0 / 49.7 | 51.5 / 48.3 |
| Fractal: techo            | cierra por encima               | 49.6 / 48.1 | 50.3 / 48.2 | 50.5 / 48.7 | 50.9 / 48.7 | 50.5 / 49.2 | 50.3 / 49.6 |
| Fractal: techo            | toca y cierra debajo            | 48.4 / 49.1 | 48.9 / 49.5 | 49.4 / 49.7 | 49.3 / 50.2 | 48.8 / 50.9 | 48.4 / 51.4 |
| Parabolic SAR             | el punto cambia de lado         | 49.5 / 48.2 | 50.0 / 48.6 | 50.3 / 48.8 | 50.3 / 49.3 | 50.5 / 49.2 | 50.1 / 49.7 |
| Precio lejos de la EMA 50 | pasa de 2 ATR                   | 50.2 / 47.5 | 50.8 / 47.7 | 51.2 / 48.0 | 51.9 / 47.7 | 51.5 / 48.2 | 51.4 / 48.4 |
| Precio lejos de la EMA 50 | pasa de 3 ATR                   | 50.4 / 47.3 | 51.1 / 47.4 | 51.2 / 48.0 | 52.7 / 46.9 | 51.4 / 48.3 | 51.1 / 48.8 |
| Precio lejos de la EMA 50 | pasa de 4 ATR                   | 50.8 / 47.0 | 51.5 / 47.1 | 51.5 / 47.7 | 52.0 / 47.7 | 52.2 / 47.5 | 49.9 / 50.0 |
| Precio lejos de la EMA 50 | pasa de 6 ATR                   | 51.2 / 46.6 | 52.3 / 46.6 | 50.6 / 48.7 | 52.4 / 47.3 | 52.5 / 47.2 | 49.7 / 50.3 |

## Búsqueda amplia
Elegidas: 790 (de líneas falsas: 336). Confirmadas: 332 (falsas: 138). Confirmadas Y por encima de 54.3% en las dos partes: 0 (falsas: 0).

### Confirmadas y rentables

Ninguna.

### Las 25 mejores de la búsqueda (≥200 casos) y qué hicieron después

| mercado       | linea                     | evento                        | vela   | vence   | sesion            | apuesta   |   mejor_busqueda |   n_busqueda |   mejor_comprueba |   n_comprueba |   mejor_tarde | confirmada   |
|:--------------|:--------------------------|:------------------------------|:-------|:--------|:------------------|:----------|-----------------:|-------------:|------------------:|--------------:|--------------:|:-------------|
| Oro (XAU/USD) | EMA 5 (blanca)            | toque limpio (10 velas lejos) | 1 min  | 3 min   | 7-11 a. m. Bogotá | en contra |             56.9 |          635 |              47.6 |           296 |          49.0 | False        |
| EUR/JPY       | Fractal: techo            | toca y cierra debajo          | 60 min | 60 min  | todo el día       | a favor   |             55.5 |          865 |              54.4 |           480 |          52.7 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 6 ATR                 | 2 min  | 2 min   | todo el día       | en contra |             55.4 |         1551 |              56.6 |           631 |          51.5 | False        |
| EUR/USD       | Precio lejos de la EMA 50 | pasa de 4 ATR                 | 15 min | 15 min  | todo el día       | en contra |             55.3 |         1298 |              53.8 |           574 |          52.4 | False        |
| USD/CAD       | Fractal: piso             | cierra por debajo             | 30 min | 90 min  | todo el día       | en contra |             55.1 |         1640 |              51.1 |           748 |          51.1 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 6 ATR                 | 2 min  | 4 min   | todo el día       | en contra |             55.0 |         1550 |              53.4 |           631 |          53.2 | False        |
| AUD/USD       | Precio lejos de la EMA 50 | pasa de 3 ATR                 | 15 min | 45 min  | todo el día       | en contra |             54.7 |         2234 |              50.8 |          1055 |          50.9 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 6 ATR                 | 1 min  | 2 min   | todo el día       | en contra |             54.7 |         3709 |              54.1 |          1382 |          51.6 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 6 ATR                 | 2 min  | 6 min   | todo el día       | en contra |             54.4 |         1550 |              55.2 |           631 |          53.7 | False        |
| EUR/USD       | Precio lejos de la EMA 50 | pasa de 3 ATR                 | 15 min | 15 min  | todo el día       | en contra |             54.3 |         2326 |              53.5 |          1147 |          52.7 | False        |
| USD/JPY       | Precio lejos de la EMA 50 | pasa de 6 ATR                 | 2 min  | 2 min   | todo el día       | en contra |             54.2 |         1895 |              51.8 |          1039 |          48.6 | False        |
| Oro (XAU/USD) | Fractal: piso             | cierra por debajo             | 15 min | 15 min  | todo el día       | en contra |             54.2 |         2918 |              54.9 |          1537 |          54.4 | False        |
| USD/JPY       | Precio lejos de la EMA 50 | pasa de 6 ATR                 | 1 min  | 3 min   | todo el día       | en contra |             54.2 |         4616 |              52.3 |          2592 |          51.1 | False        |
| EUR/JPY       | Fractal: piso             | cierra por debajo             | 5 min  | 5 min   | 7-11 a. m. Bogotá | en contra |             54.0 |         1803 |              53.6 |           952 |          50.6 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 6 ATR                 | 1 min  | 3 min   | todo el día       | en contra |             54.0 |         3709 |              53.1 |          1383 |          50.2 | False        |
| EUR/JPY       | Fractal: piso             | cierra por debajo             | 15 min | 30 min  | todo el día       | en contra |             54.0 |         2854 |              54.0 |          1379 |          53.7 | False        |
| USD/JPY       | Fractal: piso             | cierra por debajo             | 15 min | 15 min  | todo el día       | en contra |             53.8 |         2848 |              54.2 |          1324 |          54.7 | False        |
| EUR/JPY       | Cruce EMA 15 / EMA 50     | acaba de cruzar               | 2 min  | 2 min   | 7-11 a. m. Bogotá | en contra |             53.8 |         1934 |              52.0 |          1005 |          50.0 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 3 ATR                 | 15 min | 15 min  | todo el día       | en contra |             53.8 |         2208 |              56.0 |          1045 |          53.3 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 3 ATR                 | 2 min  | 4 min   | 7-11 a. m. Bogotá | en contra |             53.8 |         3278 |              52.1 |          1552 |          50.5 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 6 ATR                 | 1 min  | 1 min   | todo el día       | en contra |             53.7 |         3708 |              54.2 |          1383 |          50.6 | False        |
| GBP/USD       | Precio lejos de la EMA 50 | pasa de 6 ATR                 | 1 min  | 3 min   | todo el día       | en contra |             53.7 |         4971 |              51.3 |          2368 |          50.4 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 3 ATR                 | 2 min  | 2 min   | 7-11 a. m. Bogotá | en contra |             53.4 |         3279 |              52.8 |          1552 |          50.6 | False        |
| GBP/USD       | Precio lejos de la EMA 50 | pasa de 3 ATR                 | 15 min | 15 min  | todo el día       | en contra |             53.4 |         2269 |              52.0 |          1121 |          53.4 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 4 ATR                 | 1 min  | 3 min   | todo el día       | en contra |             53.4 |        19693 |              53.5 |          8487 |          51.3 | True         |

Tiempo: 1 min
