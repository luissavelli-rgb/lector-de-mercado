# La línea amarilla (EMA 50) y los indicadores del gráfico de Exnova
Datos: 2026-07-08 → 2026-12-22, precio medio, AUD/USD, EUR/JPY, EUR/USD, GBP/USD, Oro (XAU/USD), USD/CAD, USD/JPY. Comprobación desde 2026-10-27. Con pago 84% se necesita 54.3%. Reglas medidas: 8560.

## La idea: al llegar a la amarilla, la vela siguiente va EN CONTRA

Cada celda: % en contra / % a favor, vence en 1 vela, mercados juntos.

| evento                                        | 5 s         | 10 s        | 15 s        | 30 s        |
|:----------------------------------------------|:------------|:------------|:------------|:------------|
| cualquier toque                               | 46.2 / 45.3 | 47.9 / 47.2 | 48.3 / 47.9 | 49.1 / 48.7 |
| en el minuto del toque                        |             | 47.9 / 47.2 | 48.3 / 48.0 | 49.6 / 48.0 |
| la cruza y cierra del otro lado               | 46.4 / 44.8 | 48.2 / 46.8 | 48.8 / 47.4 | 49.2 / 48.5 |
| toca y cierra del mismo lado                  | 45.9 / 46.2 | 47.4 / 47.8 | 47.5 / 48.8 | 48.9 / 48.9 |
| toque + SAR apunta igual                      | 46.1 / 45.3 | 48.1 / 46.9 | 48.3 / 47.9 | 49.0 / 48.7 |
| toque + piso/techo fractal en el mismo precio | 46.6 / 45.1 | 47.6 / 47.5 | 47.8 / 48.5 | 48.5 / 49.4 |
| toque a favor de la tendencia                 | 46.2 / 45.4 | 47.5 / 47.6 | 48.2 / 48.1 | 49.3 / 48.5 |
| toque limpio (10 velas lejos)                 | 45.4 / 45.2 | 47.9 / 46.9 | 48.6 / 47.4 | 48.8 / 49.1 |
| toque limpio y a favor de la tendencia        | 45.4 / 45.5 | 48.0 / 46.8 | 48.8 / 47.4 | 49.4 / 48.5 |

Casos:

| evento                                        |    5 s |   10 s |   15 s |   30 s |
|:----------------------------------------------|-------:|-------:|-------:|-------:|
| cualquier toque                               | 223842 | 124440 |  88300 |  47578 |
| en el minuto del toque                        |    nan | 124457 |  88308 |  47601 |
| la cruza y cierra del otro lado               | 146494 |  76717 |  52975 |  27075 |
| toca y cierra del mismo lado                  |  77348 |  47723 |  35325 |  20503 |
| toque + SAR apunta igual                      | 100107 |  56202 |  40472 |  21993 |
| toque + piso/techo fractal en el mismo precio |  27958 |  15826 |  11491 |   6174 |
| toque a favor de la tendencia                 | 120713 |  66878 |  47105 |  25215 |
| toque limpio (10 velas lejos)                 |  45339 |  21915 |  14451 |   7064 |
| toque limpio y a favor de la tendencia        |  32218 |  15682 |  10350 |   4930 |

## Lo mismo con líneas FALSAS (EMA 50 corrida 1 y 2 ATR)

| evento                          | 5 s         | 10 s        | 15 s        | 30 s        |
|:--------------------------------|:------------|:------------|:------------|:------------|
| cualquier toque                 | 46.1 / 45.4 | 47.9 / 47.1 | 48.4 / 47.9 | 49.7 / 48.0 |
| en el minuto del toque          |             | 47.9 / 47.2 | 48.7 / 47.8 | 49.5 / 48.2 |
| la cruza y cierra del otro lado | 46.2 / 44.9 | 48.2 / 46.6 | 48.6 / 47.6 | 50.3 / 47.4 |
| toca y cierra del mismo lado    | 45.7 / 46.4 | 47.4 / 47.9 | 48.2 / 48.3 | 48.9 / 48.8 |
| toque limpio (10 velas lejos)   | 45.5 / 45.0 | 47.7 / 47.0 | 48.7 / 47.4 | 50.4 / 47.4 |

## Los otros indicadores (% en contra / % a favor)

| linea                     | evento                          | 5 s         | 10 s        | 15 s        | 30 s        |
|:--------------------------|:--------------------------------|:------------|:------------|:------------|:------------|
| 4 medias en orden         | se acaban de ordenar            | 45.9 / 44.6 | 48.5 / 46.2 | 49.1 / 47.2 | 49.3 / 48.2 |
| Cruce EMA 15 / EMA 50     | acaba de cruzar                 | 45.6 / 44.7 | 47.7 / 46.9 | 49.3 / 47.1 | 49.4 / 48.2 |
| Cruce EMA 5 / EMA 15      | acaba de cruzar                 | 45.9 / 44.8 | 48.1 / 46.6 | 48.3 / 47.8 | 49.6 / 48.1 |
| Cruce EMA 50 / EMA 200    | acaba de cruzar                 | 45.4 / 45.0 | 48.3 / 46.0 | 49.2 / 46.9 | 46.7 / 50.1 |
| EMA 15 (azul)             | cualquier toque                 | 46.0 / 45.4 | 47.9 / 47.2 | 48.2 / 48.1 | 49.1 / 48.5 |
| EMA 15 (azul)             | la cruza y cierra del otro lado | 46.4 / 44.8 | 48.2 / 46.8 | 48.3 / 48.0 | 49.5 / 48.0 |
| EMA 15 (azul)             | toca y cierra del mismo lado    | 45.3 / 46.7 | 47.5 / 47.8 | 48.1 / 48.3 | 48.5 / 49.3 |
| EMA 15 (azul)             | toque limpio (10 velas lejos)   | 45.0 / 44.8 | 47.3 / 47.4 | 48.3 / 47.9 | 48.3 / 49.2 |
| EMA 200 (roja)            | cualquier toque                 | 46.0 / 45.6 | 48.0 / 47.1 | 48.2 / 48.1 | 49.7 / 48.1 |
| EMA 200 (roja)            | en el minuto del toque          |             | 48.0 / 47.2 | 48.7 / 47.8 | 50.0 / 47.7 |
| EMA 200 (roja)            | la cruza y cierra del otro lado | 46.2 / 45.1 | 48.5 / 46.4 | 48.4 / 48.0 | 50.3 / 47.6 |
| EMA 200 (roja)            | toca y cierra del mismo lado    | 45.5 / 46.7 | 47.3 / 48.1 | 47.9 / 48.4 | 48.8 / 48.9 |
| EMA 200 (roja)            | toque limpio (10 velas lejos)   | 45.9 / 45.1 | 47.7 / 46.7 | 47.9 / 48.5 | 51.3 / 46.9 |
| EMA 5 (blanca)            | cualquier toque                 | 46.0 / 45.4 | 47.8 / 47.2 | 48.3 / 48.1 | 49.2 / 48.4 |
| EMA 5 (blanca)            | la cruza y cierra del otro lado | 46.4 / 44.6 | 48.2 / 46.7 | 48.5 / 47.7 | 49.6 / 48.1 |
| EMA 5 (blanca)            | toca y cierra del mismo lado    | 45.2 / 46.9 | 47.1 / 48.1 | 47.9 / 48.6 | 48.8 / 48.9 |
| EMA 5 (blanca)            | toque limpio (10 velas lejos)   | 43.0 / 42.9 | 46.1 / 47.5 | 47.3 / 48.4 | 46.1 / 51.4 |
| Fractal: piso             | cierra por debajo               | 47.0 / 44.5 | 48.4 / 46.9 | 48.4 / 48.0 | 49.7 / 48.2 |
| Fractal: piso             | toca y cierra encima            | 45.3 / 46.2 | 47.1 / 47.8 | 48.1 / 48.2 | 48.2 / 49.3 |
| Fractal: techo            | cierra por encima               | 47.1 / 44.5 | 48.5 / 46.6 | 48.5 / 47.9 | 50.0 / 47.9 |
| Fractal: techo            | toca y cierra debajo            | 44.8 / 46.5 | 47.4 / 47.6 | 48.1 / 48.2 | 48.4 / 49.4 |
| Parabolic SAR             | el punto cambia de lado         | 46.1 / 45.4 | 48.1 / 47.0 | 48.7 / 47.8 | 49.1 / 48.6 |
| Precio lejos de la EMA 50 | pasa de 2 ATR                   | 46.2 / 44.7 | 48.3 / 46.4 | 48.8 / 47.4 | 51.1 / 46.5 |
| Precio lejos de la EMA 50 | pasa de 3 ATR                   | 46.1 / 44.6 | 48.3 / 46.5 | 49.1 / 47.1 | 50.9 / 46.6 |
| Precio lejos de la EMA 50 | pasa de 4 ATR                   | 45.9 / 44.2 | 48.2 / 46.3 | 49.4 / 47.0 | 50.8 / 47.0 |
| Precio lejos de la EMA 50 | pasa de 6 ATR                   | 45.3 / 43.3 | 48.4 / 45.9 | 49.4 / 46.7 | 49.6 / 48.0 |

## Búsqueda amplia
Elegidas: 142 (de líneas falsas: 23). Confirmadas: 12 (falsas: 0). Confirmadas Y por encima de 54.3% en las dos partes: 0 (falsas: 0).

### Confirmadas y rentables

Ninguna.

### Las 25 mejores de la búsqueda (≥200 casos) y qué hicieron después

| mercado       | linea                     | evento               | vela   | vence   | sesion            | apuesta   |   mejor_busqueda |   n_busqueda |   mejor_comprueba |   n_comprueba |   mejor_tarde | confirmada   |
|:--------------|:--------------------------|:---------------------|:-------|:--------|:------------------|:----------|-----------------:|-------------:|------------------:|--------------:|--------------:|:-------------|
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 6 ATR        | 5 s    | 1 min   | 8-11 a. m. Bogotá | en contra |             56.5 |         1217 |              53.8 |           775 |          52.6 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 4 ATR        | 15 s   | 30 s    | 8-11 a. m. Bogotá | en contra |             55.6 |         1316 |              51.8 |           792 |          53.0 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 6 ATR        | 5 s    | 15 s    | 8-11 a. m. Bogotá | en contra |             55.5 |         1217 |              54.5 |           775 |          53.2 | False        |
| USD/JPY       | Precio lejos de la EMA 50 | pasa de 6 ATR        | 10 s   | 2 min   | 8-11 a. m. Bogotá | en contra |             55.5 |         1163 |              55.9 |           413 |          56.9 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 2 ATR        | 30 s   | 1 min   | 8-11 a. m. Bogotá | en contra |             55.1 |         1840 |              49.1 |           996 |          49.3 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 4 ATR        | 10 s   | 1 min   | 8-11 a. m. Bogotá | en contra |             54.8 |         2141 |              53.3 |          1296 |          51.6 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 2 ATR        | 30 s   | 30 s    | 8-11 a. m. Bogotá | en contra |             54.6 |         1840 |              51.5 |           996 |          50.8 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 4 ATR        | 10 s   | 30 s    | 8-11 a. m. Bogotá | en contra |             54.6 |         2141 |              53.0 |          1296 |          53.6 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 3 ATR        | 15 s   | 15 s    | 8-11 a. m. Bogotá | en contra |             54.4 |         2557 |              50.4 |          1377 |          51.1 | False        |
| USD/JPY       | Fractal: piso             | cierra por debajo    | 15 s   | 3 min   | 8-11 a. m. Bogotá | en contra |             54.3 |         3042 |              55.3 |          1543 |          55.9 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 4 ATR        | 10 s   | 20 s    | 8-11 a. m. Bogotá | en contra |             54.3 |         2141 |              51.9 |          1296 |          52.4 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 3 ATR        | 15 s   | 45 s    | 8-11 a. m. Bogotá | en contra |             54.1 |         2557 |              49.5 |          1377 |          52.1 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 3 ATR        | 15 s   | 30 s    | 8-11 a. m. Bogotá | en contra |             54.0 |         2557 |              50.0 |          1377 |          51.2 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 3 ATR        | 15 s   | 90 s    | 8-11 a. m. Bogotá | en contra |             53.8 |         2551 |              51.1 |          1376 |          50.6 | False        |
| EUR/JPY       | Precio lejos de la EMA 50 | pasa de 6 ATR        | 5 s    | 1 min   | 8-11 a. m. Bogotá | en contra |             53.7 |         2142 |              51.9 |           965 |          51.2 | False        |
| USD/JPY       | Precio lejos de la EMA 50 | pasa de 4 ATR        | 15 s   | 90 s    | 8-11 a. m. Bogotá | en contra |             53.4 |         1974 |              55.6 |           888 |          53.8 | False        |
| Oro (XAU/USD) | Fractal: techo            | cierra por encima    | 10 s   | 20 s    | 8-11 a. m. Bogotá | en contra |             53.4 |         5043 |              51.9 |          2487 |          53.0 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 4 ATR        | 5 s    | 30 s    | 8-11 a. m. Bogotá | en contra |             53.4 |         5163 |              52.5 |          2890 |          51.3 | False        |
| TODOS         | Precio lejos de la EMA 50 | pasa de 4 ATR        | 30 s   | 6 min   | 8-11 a. m. Bogotá | en contra |             53.2 |         5094 |              52.2 |          2674 |          52.2 | False        |
| Oro (XAU/USD) | 4 medias en orden         | se acaban de ordenar | 10 s   | 20 s    | 8-11 a. m. Bogotá | en contra |             53.2 |         2852 |              49.8 |          1474 |          50.1 | False        |
| Oro (XAU/USD) | Precio lejos de la EMA 50 | pasa de 4 ATR        | 5 s    | 1 min   | 8-11 a. m. Bogotá | en contra |             53.1 |         5163 |              51.3 |          2890 |          50.8 | False        |
| TODOS         | Precio lejos de la EMA 50 | pasa de 3 ATR        | 30 s   | 6 min   | 8-11 a. m. Bogotá | en contra |             53.1 |         8821 |              51.9 |          4476 |          51.9 | False        |
| USD/JPY       | Precio lejos de la EMA 50 | pasa de 6 ATR        | 5 s    | 1 min   | 8-11 a. m. Bogotá | en contra |             53.0 |         3799 |              52.5 |          1494 |          52.0 | False        |
| Oro (XAU/USD) | Fractal: piso             | cierra por debajo    | 15 s   | 30 s    | 8-11 a. m. Bogotá | en contra |             53.0 |         3297 |              50.8 |          1772 |          49.5 | False        |
| USD/JPY       | Precio lejos de la EMA 50 | pasa de 6 ATR        | 5 s    | 30 s    | 8-11 a. m. Bogotá | en contra |             52.9 |         3799 |              51.6 |          1494 |          51.4 | False        |

Tiempo: 0 min
