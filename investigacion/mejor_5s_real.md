# La mejor estrategia posible a 5 segundos
Búsqueda en los primeros 2/3, prueba en el último 1/3. Pago 82%: hace falta más de 54.9%. Los empates no cuentan.

## EUR/USD: 259199 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 44.0%, baja 44.4%, empata 11.7%. De 6160 reglas, superan 54.9% en las dos partes: **5** (con resultados barajados: 8). Las 20 mejores de la búsqueda acertaron 50.4% en la prueba.

| cuando                                                                                       | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:---------------------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| lugar entre piso y techo de 300 s entre 0.933 y 1 y volatilidad ≥ 1.74                       | BAJA      |       371 |      59.6 |        155 |       60.6 |                 55.3 |
| cuerpo < -1.92 y distancia al piso fractal entre 0.429 y 2.45                                | SUBE      |       435 |      57.2 |        146 |       56.8 |                 61.0 |
| cuerpo ≥ 1.9 y movimiento 300 s entre 3.75 y 9.4                                             | BAJA      |       817 |      55.1 |        335 |       55.2 |                 56.6 |
| mecha de abajo entre 0.143 y 0.423 y movimiento 300 s < -15.2                                | SUBE      |       567 |      55.2 |        251 |       55.0 |                 50.4 |
| distancia a la amarilla (EMA 50) < -6.58 y distancia a la roja (EMA 200) entre -8.47 y -3.77 | SUBE      |       510 |      54.9 |        104 |       62.5 |                 55.0 |

Ritmo de los últimos minutos, e indicadores como piso o techo (apostando a que devuelve):

| patrón                                                                |   veces |   gana la 1a % (primeros 2/3) |   gana la 1a % (último 1/3) |   gana la 2a si perdió la 1a % |   neto fijo |   neto doblando una vez |
|:----------------------------------------------------------------------|--------:|------------------------------:|----------------------------:|-------------------------------:|------------:|------------------------:|
| RITMO 2 min con tendencia clara: seguirla                             |   55879 |                          49.7 |                        49.3 |                           51.2 |        -8.7 |                   -14.1 |
| RITMO 2 min con tendencia muy clara: seguirla                         |   18324 |                          48.9 |                        50.5 |                           51.1 |        -8.9 |                   -14.5 |
| RITMO 2 min con tendencia clara y vela en contra: seguirla            |   17184 |                          51.3 |                        50.5 |                           51.6 |        -6.3 |                   -11.1 |
| RITMO 2 min con 65% o más velas de un color: seguirlo                 |   11594 |                          49.2 |                        50.0 |                           51.4 |        -9.1 |                   -14.8 |
| RITMO 2 min repitiendo color (60%+): repetir el último                |   38766 |                          48.3 |                        49.3 |                           50.9 |       -10.3 |                   -16.4 |
| RITMO 2 min alternando color (60%+): apostar al contrario             |   43971 |                          51.0 |                        51.4 |                           52.3 |        -6.2 |                   -10.0 |
| RITMO 3 min con tendencia clara: seguirla                             |   32563 |                          49.4 |                        49.2 |                           51.0 |        -9.0 |                   -14.8 |
| RITMO 3 min con tendencia muy clara: seguirla                         |    6243 |                          48.3 |                        49.7 |                           51.0 |       -10.1 |                   -15.9 |
| RITMO 3 min con tendencia clara y vela en contra: seguirla            |   10268 |                          51.6 |                        50.7 |                           50.6 |        -6.0 |                   -12.3 |
| RITMO 3 min con 65% o más velas de un color: seguirlo                 |    3319 |                          49.3 |                        47.3 |                           50.5 |       -11.2 |                   -18.5 |
| RITMO 3 min repitiendo color (60%+): repetir el último                |   28575 |                          48.7 |                        49.8 |                           50.8 |        -9.6 |                   -15.8 |
| RITMO 3 min alternando color (60%+): apostar al contrario             |   33891 |                          50.6 |                        52.0 |                           52.3 |        -6.2 |                   -10.1 |
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   16369 |                          49.4 |                        49.3 |                           50.8 |        -9.2 |                   -15.2 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   31696 |                          51.4 |                        51.2 |                           51.6 |        -5.8 |                   -10.5 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   15920 |                          49.6 |                        48.4 |                           50.2 |        -9.6 |                   -16.7 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   31696 |                          50.0 |                        51.0 |                           51.1 |        -7.4 |                   -12.9 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    9444 |                          48.9 |                        49.5 |                           51.0 |        -9.4 |                   -15.2 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   18705 |                          50.5 |                        50.7 |                           51.1 |        -7.1 |                   -12.6 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    9201 |                          49.4 |                        48.5 |                           50.0 |        -9.7 |                   -17.1 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   18703 |                          50.2 |                        51.0 |                           50.6 |        -7.3 |                   -13.4 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    5086 |                          50.8 |                        49.2 |                           52.3 |        -7.9 |                   -11.8 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |   10405 |                          52.0 |                        50.9 |                           52.1 |        -5.4 |                    -9.3 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    4951 |                          51.2 |                        48.5 |                           49.5 |        -8.0 |                   -16.0 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |   10407 |                          50.2 |                        50.1 |                           50.7 |        -7.7 |                   -13.9 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2700 |                          51.3 |                        51.7 |                           52.2 |        -5.7 |                    -9.7 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    5310 |                          49.9 |                        50.6 |                           51.7 |        -7.8 |                   -12.6 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2482 |                          49.2 |                        48.5 |                           52.8 |        -9.9 |                   -13.1 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    5312 |                          50.2 |                        51.1 |                           48.3 |        -7.2 |                   -16.6 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    8678 |                          49.0 |                        50.0 |                           52.4 |        -9.0 |                   -12.8 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   17041 |                          52.4 |                        52.2 |                           52.4 |        -4.2 |                    -7.7 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3456 |                          48.7 |                        49.1 |                           52.9 |        -9.9 |                   -13.0 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7300 |                          51.2 |                        51.7 |                           51.5 |        -5.8 |                   -10.6 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    3595 |                          50.4 |                        50.1 |                           51.9 |        -7.6 |                   -12.1 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    7222 |                          51.0 |                        51.6 |                           52.3 |        -6.0 |                    -9.7 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    8583 |                          48.4 |                        48.4 |                           50.1 |       -10.7 |                   -17.8 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   17424 |                          51.3 |                        51.9 |                           50.4 |        -5.5 |                   -11.9 |
| puntos celestes (SAR): pasan de abajo a arriba                        |   10196 |                          50.0 |                        50.3 |                           51.4 |        -7.9 |                   -13.0 |
| puntos celestes (SAR): pasan de arriba a abajo                        |   10194 |                          50.6 |                        50.8 |                           52.0 |        -7.0 |                   -11.3 |

Aviso en vivo de cambio de ritmo (nace una tendencia de 2 minutos):

| precios   |   avisos |   dura (s, mediana) |   dura 1 min o más % |   sigue a los 5 s % |   a los 30 s % |   a los 60 s % |   a los 2 min % |
|:----------|---------:|--------------------:|---------------------:|--------------------:|---------------:|---------------:|----------------:|
| real      |    10849 |                10.0 |                 13.1 |                49.1 |           48.7 |           49.3 |            49.9 |
| barajado  |    11058 |                15.0 |                 13.5 |                50.4 |           49.2 |           48.8 |            48.7 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         79163 |        51.0 |          50.7 |
| 20% más seguro  |         15946 |        51.4 |          50.5 |
| 5% más seguro   |          3973 |        51.1 |          50.7 |
| 1% más seguro   |           787 |        53.0 |          51.7 |

## GBP/USD: 259197 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 44.7%, baja 45.0%, empata 10.2%. De 6247 reglas, superan 54.9% en las dos partes: **12** (con resultados barajados: 3). Las 20 mejores de la búsqueda acertaron 50.5% en la prueba.

| cuando                                                                                   | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:-----------------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| distancia a la amarilla (EMA 50) entre 4.16 y 6.57 y volatilidad ≥ 1.7                   | BAJA      |       341 |      57.2 |        146 |       56.8 |                 58.6 |
| mecha de arriba ≥ 0.876 y distancia a la blanca (EMA 5) entre 1.04 y 1.79                | BAJA      |       316 |      55.7 |        126 |       62.7 |                 56.5 |
| cuerpo entre 0.279 y 1.01 y movimiento 300 s ≥ 15.2                                      | BAJA      |       668 |      55.5 |        271 |       57.6 |                 53.1 |
| mecha de arriba ≥ 0.876 y RSI entre 67.1 y 76.4                                          | BAJA      |       348 |      55.5 |        155 |       56.8 |                 51.4 |
| RSI entre 67.1 y 76.4 y volatilidad ≥ 1.7                                                | BAJA      |       315 |      59.0 |        143 |       55.2 |                 59.0 |
| movimiento 15 s entre -2.07 y -0.72 y volatilidad < 0.573                                | SUBE      |       418 |      55.5 |        105 |       55.2 |                 53.8 |
| movimiento 15 s ≥ 3.43 y distancia a la amarilla (EMA 50) ≥ 6.57                         | BAJA      |       489 |      55.2 |        167 |       57.5 |                 55.4 |
| mecha de arriba entre 0 y 0.159 y distancia al piso fractal < -4.07                      | SUBE      |       488 |      55.1 |        271 |       58.3 |                 49.8 |
| mecha de arriba ≥ 0.876 y distancia a la azul (EMA 15) entre 2.16 y 3.49                 | BAJA      |       331 |      55.0 |        128 |       56.2 |                 48.4 |
| racha entre 2 y 4 y distancia al techo fractal entre -4.48 y -2.5                        | BAJA      |       755 |      55.0 |        407 |       56.3 |                 55.7 |
| mecha de arriba ≥ 0.876 y distancia al techo fractal entre 1.35 y 4.07                   | BAJA      |       353 |      55.0 |        160 |       56.9 |                 52.3 |
| movimiento 30 s entre 1.13 y 2.94 y distancia a la amarilla (EMA 50) entre -6.59 y -4.29 | SUBE      |       316 |      56.6 |        153 |       54.9 |                 57.5 |

Ritmo de los últimos minutos, e indicadores como piso o techo (apostando a que devuelve):

| patrón                                                                |   veces |   gana la 1a % (primeros 2/3) |   gana la 1a % (último 1/3) |   gana la 2a si perdió la 1a % |   neto fijo |   neto doblando una vez |
|:----------------------------------------------------------------------|--------:|------------------------------:|----------------------------:|-------------------------------:|------------:|------------------------:|
| RITMO 2 min con tendencia clara: seguirla                             |   60100 |                          49.8 |                        49.6 |                           51.3 |        -8.5 |                   -13.9 |
| RITMO 2 min con tendencia muy clara: seguirla                         |   20519 |                          49.8 |                        49.6 |                           52.2 |        -8.6 |                   -12.7 |
| RITMO 2 min con tendencia clara y vela en contra: seguirla            |   19222 |                          51.4 |                        50.2 |                           51.6 |        -6.5 |                   -11.4 |
| RITMO 2 min con 65% o más velas de un color: seguirlo                 |   14278 |                          50.0 |                        49.4 |                           51.2 |        -8.8 |                   -14.6 |
| RITMO 2 min repitiendo color (60%+): repetir el último                |   42595 |                          49.7 |                        49.7 |                           50.7 |        -8.7 |                   -15.1 |
| RITMO 2 min alternando color (60%+): apostar al contrario             |   45611 |                          51.0 |                        50.4 |                           50.9 |        -6.8 |                   -12.8 |
| RITMO 3 min con tendencia clara: seguirla                             |   35731 |                          49.5 |                        49.3 |                           51.0 |        -9.0 |                   -14.9 |
| RITMO 3 min con tendencia muy clara: seguirla                         |    7879 |                          49.9 |                        50.6 |                           52.1 |        -7.9 |                   -12.1 |
| RITMO 3 min con tendencia clara y vela en contra: seguirla            |   11734 |                          51.5 |                        49.4 |                           51.2 |        -6.8 |                   -12.3 |
| RITMO 3 min con 65% o más velas de un color: seguirlo                 |    4126 |                          49.8 |                        48.2 |                           50.4 |        -9.8 |                   -17.1 |
| RITMO 3 min repitiendo color (60%+): repetir el último                |   31975 |                          49.6 |                        49.9 |                           50.2 |        -8.7 |                   -15.8 |
| RITMO 3 min alternando color (60%+): apostar al contrario             |   34429 |                          51.1 |                        50.3 |                           50.6 |        -6.8 |                   -13.2 |
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   16687 |                          50.1 |                        49.2 |                           51.5 |        -8.6 |                   -13.9 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   31319 |                          50.9 |                        50.7 |                           51.5 |        -6.7 |                   -11.8 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   16126 |                          48.3 |                        48.3 |                           50.8 |       -11.0 |                   -17.4 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   31322 |                          50.6 |                        51.4 |                           50.6 |        -6.7 |                   -13.1 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    9336 |                          49.2 |                        49.6 |                           50.3 |        -9.2 |                   -16.2 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   18301 |                          50.0 |                        50.6 |                           50.5 |        -7.8 |                   -14.4 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    9190 |                          49.5 |                        49.4 |                           51.4 |        -9.0 |                   -14.4 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   18303 |                          51.0 |                        52.3 |                           50.9 |        -5.8 |                   -11.7 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    4947 |                          51.0 |                        51.7 |                           50.8 |        -6.2 |                   -12.3 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |    9898 |                          49.8 |                        50.4 |                           50.2 |        -8.2 |                   -15.3 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    5053 |                          50.5 |                        50.4 |                           52.6 |        -7.4 |                   -10.8 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |    9905 |                          51.2 |                        50.0 |                           50.6 |        -6.8 |                   -13.2 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2717 |                          49.7 |                        49.1 |                           48.4 |        -9.0 |                   -18.9 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    5390 |                          50.5 |                        51.2 |                           51.5 |        -7.0 |                   -12.1 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2665 |                          47.9 |                        48.5 |                           49.7 |       -11.4 |                   -19.7 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    5393 |                          50.7 |                        49.1 |                           49.9 |        -7.9 |                   -15.4 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    8648 |                          49.6 |                        50.0 |                           52.5 |        -8.6 |                   -12.2 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   16858 |                          51.8 |                        51.3 |                           51.4 |        -5.5 |                   -10.5 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3426 |                          48.4 |                        48.9 |                           51.9 |       -10.6 |                   -15.3 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7198 |                          50.8 |                        51.5 |                           50.1 |        -6.4 |                   -13.4 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    3618 |                          49.3 |                        50.8 |                           51.9 |        -8.6 |                   -13.2 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    7043 |                          50.6 |                        51.2 |                           52.0 |        -6.8 |                   -11.1 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    8687 |                          48.3 |                        48.8 |                           50.5 |       -10.6 |                   -17.5 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   17146 |                          50.8 |                        50.8 |                           50.1 |        -6.8 |                   -14.0 |
| puntos celestes (SAR): pasan de abajo a arriba                        |   10175 |                          49.6 |                        49.1 |                           50.2 |        -9.2 |                   -16.3 |
| puntos celestes (SAR): pasan de arriba a abajo                        |   10178 |                          49.1 |                        51.5 |                           51.9 |        -8.3 |                   -13.0 |

Aviso en vivo de cambio de ritmo (nace una tendencia de 2 minutos):

| precios   |   avisos |   dura (s, mediana) |   dura 1 min o más % |   sigue a los 5 s % |   a los 30 s % |   a los 60 s % |   a los 2 min % |
|:----------|---------:|--------------------:|---------------------:|--------------------:|---------------:|---------------:|----------------:|
| real      |    11257 |                15.0 |                 13.2 |                49.5 |           49.4 |           49.6 |            49.8 |
| barajado  |    11051 |                15.0 |                 14.4 |                49.7 |           49.6 |           49.2 |            49.5 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         79019 |        50.7 |          50.2 |
| 20% más seguro  |         15658 |        51.6 |          51.2 |
| 5% más seguro   |          3885 |        52.7 |          51.4 |
| 1% más seguro   |           801 |        53.4 |          52.2 |

## USD/JPY: 259133 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 45.5%, baja 43.9%, empata 10.6%. De 6273 reglas, superan 54.9% en las dos partes: **33** (con resultados barajados: 8). Las 20 mejores de la búsqueda acertaron 53.1% en la prueba.

| cuando                                                                                        | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:----------------------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| RSI entre 24.1 y 33.6 y volatilidad ≥ 1.94                                                    | SUBE      |       369 |      62.6 |        184 |       60.3 |                 64.7 |
| distancia a la amarilla (EMA 50) entre -6.23 y -3.86 y volatilidad ≥ 1.94                     | SUBE      |       495 |      58.0 |        254 |       58.7 |                 61.4 |
| mecha de abajo entre 0 y 0.158 y movimiento 30 s < -4.88                                      | SUBE      |       427 |      58.5 |        207 |       58.0 |                 55.9 |
| mecha de abajo entre 0 y 0.158 y distancia a la azul (EMA 15) < -3.52                         | SUBE      |       392 |      57.9 |        221 |       57.9 |                 53.8 |
| mecha de abajo entre 0 y 0.158 y distancia al piso fractal < -4.01                            | SUBE      |       465 |      57.6 |        277 |       57.4 |                 54.4 |
| movimiento 300 s entre -13.5 y -8.59 y volatilidad ≥ 1.94                                     | SUBE      |       546 |      57.3 |        317 |       57.7 |                 56.3 |
| distancia a la azul (EMA 15) < -3.52 y lugar entre piso y techo de 300 s entre 0.0824 y 0.307 | SUBE      |       506 |      57.1 |        162 |       58.6 |                 52.4 |
| movimiento 30 s < -4.88 y lugar entre piso y techo de 300 s entre 0.0824 y 0.307              | SUBE      |       661 |      56.9 |        258 |       58.5 |                 53.9 |
| cuerpo < -2.05 y mecha de abajo entre 0 y 0.158                                               | SUBE      |       433 |      56.8 |        209 |       57.4 |                 52.0 |
| movimiento 30 s < -4.88 y velas desde que cambiaron los puntos entre -25 y -15                | SUBE      |       551 |      56.3 |        196 |       57.1 |                 57.6 |
| movimiento 30 s < -4.88 y movimiento 300 s entre -3.52 y 4.49                                 | SUBE      |       875 |      56.0 |        358 |       58.1 |                 54.7 |
| mecha de abajo entre 0 y 0.158 y movimiento 15 s < -3.58                                      | SUBE      |       377 |      56.0 |        182 |       59.9 |                 54.5 |

Ritmo de los últimos minutos, e indicadores como piso o techo (apostando a que devuelve):

| patrón                                                                |   veces |   gana la 1a % (primeros 2/3) |   gana la 1a % (último 1/3) |   gana la 2a si perdió la 1a % |   neto fijo |   neto doblando una vez |
|:----------------------------------------------------------------------|--------:|------------------------------:|----------------------------:|-------------------------------:|------------:|------------------------:|
| RITMO 2 min con tendencia clara: seguirla                             |   57273 |                          48.9 |                        49.3 |                           50.0 |        -9.6 |                   -17.0 |
| RITMO 2 min con tendencia muy clara: seguirla                         |   19209 |                          48.3 |                        49.0 |                           48.6 |       -10.4 |                   -20.1 |
| RITMO 2 min con tendencia clara y vela en contra: seguirla            |   18233 |                          50.3 |                        50.8 |                           49.9 |        -7.4 |                   -15.0 |
| RITMO 2 min con 65% o más velas de un color: seguirlo                 |   14419 |                          49.0 |                        49.1 |                           49.8 |       -10.1 |                   -18.6 |
| RITMO 2 min repitiendo color (60%+): repetir el último                |   38468 |                          48.8 |                        48.4 |                           51.1 |       -10.5 |                   -16.5 |
| RITMO 2 min alternando color (60%+): apostar al contrario             |   44867 |                          51.2 |                        52.2 |                           51.3 |        -5.7 |                   -11.0 |
| RITMO 3 min con tendencia clara: seguirla                             |   32892 |                          48.8 |                        49.5 |                           50.3 |        -9.6 |                   -16.7 |
| RITMO 3 min con tendencia muy clara: seguirla                         |    6981 |                          47.9 |                        49.0 |                           49.7 |       -10.9 |                   -18.8 |
| RITMO 3 min con tendencia clara y vela en contra: seguirla            |   10602 |                          50.0 |                        51.3 |                           50.4 |        -7.5 |                   -14.4 |
| RITMO 3 min con 65% o más velas de un color: seguirlo                 |    4530 |                          47.8 |                        49.3 |                           51.1 |       -11.3 |                   -17.9 |
| RITMO 3 min repitiendo color (60%+): repetir el último                |   27933 |                          48.9 |                        48.0 |                           50.6 |       -10.5 |                   -17.3 |
| RITMO 3 min alternando color (60%+): apostar al contrario             |   35169 |                          51.1 |                        52.4 |                           50.9 |        -5.5 |                   -11.4 |
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   16028 |                          47.7 |                        47.8 |                           50.5 |       -11.9 |                   -18.9 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   31836 |                          50.5 |                        50.7 |                           50.6 |        -7.2 |                   -13.6 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   16614 |                          50.7 |                        49.2 |                           52.0 |        -8.0 |                   -12.5 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   31824 |                          51.8 |                        52.9 |                           52.4 |        -4.5 |                    -8.2 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    9077 |                          47.3 |                        48.6 |                           51.5 |       -11.8 |                   -17.1 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   18688 |                          50.4 |                        50.7 |                           50.0 |        -7.3 |                   -14.6 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    9378 |                          49.5 |                        50.9 |                           51.5 |        -8.1 |                   -13.2 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   18676 |                          51.4 |                        53.0 |                           52.8 |        -4.9 |                    -8.0 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    5185 |                          48.6 |                        49.7 |                           48.3 |        -9.7 |                   -19.9 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |   10275 |                          49.0 |                        49.6 |                           50.1 |        -9.4 |                   -16.7 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    5165 |                          51.8 |                        53.4 |                           53.3 |        -4.2 |                    -6.5 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |   10269 |                          51.7 |                        52.3 |                           52.4 |        -4.9 |                    -8.6 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2531 |                          48.5 |                        47.3 |                           50.5 |       -11.3 |                   -18.2 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    5263 |                          50.1 |                        50.3 |                           48.9 |        -7.9 |                   -16.9 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2614 |                          54.1 |                        50.3 |                           52.7 |        -3.9 |                    -7.1 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    5259 |                          51.8 |                        52.9 |                           53.2 |        -4.5 |                    -7.0 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    8995 |                          48.0 |                        49.9 |                           50.9 |       -10.2 |                   -16.4 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   17433 |                          51.1 |                        52.2 |                           50.9 |        -5.7 |                   -11.5 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3496 |                          48.3 |                        51.5 |                           52.6 |        -9.0 |                   -12.4 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7256 |                          51.3 |                        51.3 |                           52.6 |        -5.9 |                    -9.3 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    3296 |                          48.7 |                        45.4 |                           50.8 |       -12.5 |                   -19.2 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    6902 |                          49.7 |                        51.6 |                           50.5 |        -7.4 |                   -13.9 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    8385 |                          50.3 |                        49.9 |                           53.2 |        -7.8 |                   -10.4 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   16509 |                          52.6 |                        52.2 |                           52.1 |        -4.1 |                    -8.1 |
| puntos celestes (SAR): pasan de abajo a arriba                        |    9881 |                          50.7 |                        52.4 |                           53.2 |        -6.0 |                    -8.5 |
| puntos celestes (SAR): pasan de arriba a abajo                        |    9885 |                          49.1 |                        51.3 |                           50.6 |        -8.3 |                   -14.9 |

Aviso en vivo de cambio de ritmo (nace una tendencia de 2 minutos):

| precios   |   avisos |   dura (s, mediana) |   dura 1 min o más % |   sigue a los 5 s % |   a los 30 s % |   a los 60 s % |   a los 2 min % |
|:----------|---------:|--------------------:|---------------------:|--------------------:|---------------:|---------------:|----------------:|
| real      |    11157 |                15.0 |                 12.5 |                49.3 |           48.3 |           47.7 |            47.5 |
| barajado  |    11294 |                15.0 |                 14.5 |                50.0 |           50.2 |           49.2 |            49.5 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         78869 |        51.8 |          51.2 |
| 20% más seguro  |         15863 |        53.3 |          51.5 |
| 5% más seguro   |          3954 |        53.4 |          51.8 |
| 1% más seguro   |           809 |        53.6 |          50.7 |

## AUD/USD: 259186 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 42.0%, baja 42.3%, empata 15.7%. De 6026 reglas, superan 54.9% en las dos partes: **5** (con resultados barajados: 2). Las 20 mejores de la búsqueda acertaron 49.8% en la prueba.

| cuando                                                                                                | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:------------------------------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| lugar entre piso y techo de 60 s entre 0.97 y 1 y velas desde que cambiaron los puntos entre -15 y -6 | BAJA      |       353 |      57.2 |        102 |       57.8 |                 53.5 |
| distancia a la azul (EMA 15) entre 0.876 y 2.16 y distancia al techo fractal entre -4.39 y -2.43      | BAJA      |       502 |      55.6 |        143 |       56.6 |                 55.6 |
| racha entre 1 y 2 y movimiento 15 s entre -2.08 y -0.778                                              | BAJA      |       745 |      55.8 |        460 |       55.4 |                 56.7 |
| RSI entre 66.7 y 75.8 y segundo del minuto entre 50 y 55                                              | BAJA      |       958 |      55.4 |        457 |       56.9 |                 53.8 |
| movimiento 300 s < -15.6 y segundo del minuto entre 40 y 50                                           | BAJA      |       446 |      55.2 |        126 |       55.6 |                 48.7 |

Ritmo de los últimos minutos, e indicadores como piso o techo (apostando a que devuelve):

| patrón                                                                |   veces |   gana la 1a % (primeros 2/3) |   gana la 1a % (último 1/3) |   gana la 2a si perdió la 1a % |   neto fijo |   neto doblando una vez |
|:----------------------------------------------------------------------|--------:|------------------------------:|----------------------------:|-------------------------------:|------------:|------------------------:|
| RITMO 2 min con tendencia clara: seguirla                             |   55712 |                          49.6 |                        49.7 |                           50.9 |        -8.2 |                   -13.5 |
| RITMO 2 min con tendencia muy clara: seguirla                         |   18735 |                          49.4 |                        49.4 |                           50.5 |        -8.4 |                   -14.3 |
| RITMO 2 min con tendencia clara y vela en contra: seguirla            |   15893 |                          50.3 |                        50.6 |                           51.0 |        -7.1 |                   -12.4 |
| RITMO 2 min con 65% o más velas de un color: seguirlo                 |    9036 |                          50.0 |                        51.1 |                           52.2 |        -7.3 |                   -11.4 |
| RITMO 2 min repitiendo color (60%+): repetir el último                |   37046 |                          49.2 |                        48.6 |                           51.7 |        -9.6 |                   -14.3 |
| RITMO 2 min alternando color (60%+): apostar al contrario             |   38261 |                          50.9 |                        51.8 |                           50.9 |        -5.8 |                   -11.4 |
| RITMO 3 min con tendencia clara: seguirla                             |   32594 |                          49.7 |                        50.2 |                           50.6 |        -7.8 |                   -13.6 |
| RITMO 3 min con tendencia muy clara: seguirla                         |    6517 |                          49.0 |                        48.9 |                           50.0 |        -9.1 |                   -15.5 |
| RITMO 3 min con tendencia clara y vela en contra: seguirla            |    9376 |                          50.8 |                        50.5 |                           50.2 |        -6.7 |                   -13.1 |
| RITMO 3 min con 65% o más velas de un color: seguirlo                 |    2776 |                          52.5 |                        50.5 |                           50.8 |        -5.9 |                   -12.2 |
| RITMO 3 min repitiendo color (60%+): repetir el último                |   28147 |                          49.5 |                        49.3 |                           51.4 |        -8.8 |                   -13.9 |
| RITMO 3 min alternando color (60%+): apostar al contrario             |   29306 |                          51.1 |                        51.8 |                           50.9 |        -5.7 |                   -11.2 |
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   16231 |                          48.5 |                        49.0 |                           52.0 |        -9.8 |                   -13.9 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   31712 |                          51.1 |                        52.2 |                           51.3 |        -5.4 |                   -10.1 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   15954 |                          48.7 |                        49.0 |                           51.0 |        -9.6 |                   -15.2 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   31721 |                          50.6 |                        50.2 |                           51.1 |        -7.0 |                   -12.1 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    9479 |                          48.3 |                        49.5 |                           50.8 |        -9.5 |                   -15.2 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   19042 |                          50.7 |                        52.4 |                           51.3 |        -5.7 |                   -10.4 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    9408 |                          48.9 |                        47.7 |                           50.9 |       -10.3 |                   -16.2 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   19049 |                          50.6 |                        50.0 |                           51.4 |        -7.1 |                   -11.8 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    5292 |                          47.7 |                        49.5 |                           50.7 |       -10.1 |                   -16.0 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |   10567 |                          50.6 |                        51.6 |                           52.0 |        -6.2 |                   -10.1 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    5015 |                          49.9 |                        49.1 |                           51.9 |        -8.5 |                   -12.7 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |   10579 |                          51.5 |                        51.4 |                           50.3 |        -5.4 |                   -11.4 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2597 |                          48.6 |                        49.6 |                           52.5 |        -9.4 |                   -12.9 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    5395 |                          50.7 |                        53.6 |                           50.4 |        -5.1 |                   -11.0 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2632 |                          51.0 |                        45.2 |                           49.5 |        -9.8 |                   -17.6 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    5403 |                          49.8 |                        52.9 |                           50.8 |        -6.4 |                   -11.8 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    8437 |                          48.7 |                        50.9 |                           50.8 |        -8.4 |                   -14.0 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   17397 |                          51.9 |                        52.4 |                           50.3 |        -4.4 |                   -10.3 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3434 |                          50.8 |                        48.3 |                           50.0 |        -8.1 |                   -15.0 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7255 |                          52.3 |                        49.4 |                           48.7 |        -5.5 |                   -13.4 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    3512 |                          49.5 |                        49.6 |                           52.7 |        -8.6 |                   -11.8 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    7392 |                          50.8 |                        53.6 |                           51.7 |        -5.0 |                    -9.1 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    8571 |                          49.1 |                        48.2 |                           51.0 |        -9.7 |                   -15.3 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   17667 |                          51.6 |                        51.2 |                           50.4 |        -5.4 |                   -11.2 |
| puntos celestes (SAR): pasan de abajo a arriba                        |    9995 |                          50.2 |                        50.9 |                           49.6 |        -7.0 |                   -14.2 |
| puntos celestes (SAR): pasan de arriba a abajo                        |    9992 |                          50.9 |                        51.5 |                           49.5 |        -6.0 |                   -13.2 |

Aviso en vivo de cambio de ritmo (nace una tendencia de 2 minutos):

| precios   |   avisos |   dura (s, mediana) |   dura 1 min o más % |   sigue a los 5 s % |   a los 30 s % |   a los 60 s % |   a los 2 min % |
|:----------|---------:|--------------------:|---------------------:|--------------------:|---------------:|---------------:|----------------:|
| real      |    10743 |                10.0 |                 13.0 |                49.4 |           49.6 |           49.7 |            49.4 |
| barajado  |    10950 |                15.0 |                 14.2 |                50.0 |           50.1 |           49.7 |            49.7 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         75970 |        50.7 |          50.3 |
| 20% más seguro  |         15167 |        51.1 |          50.6 |
| 5% más seguro   |          3747 |        51.2 |          51.6 |
| 1% más seguro   |           727 |        52.8 |          52.6 |

## USD/CAD: 259194 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 43.0%, baja 42.9%, empata 14.1%. De 6056 reglas, superan 54.9% en las dos partes: **3** (con resultados barajados: 2). Las 20 mejores de la búsqueda acertaron 50.0% en la prueba.

| cuando                                                                     | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:---------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| cuerpo ≥ 2.2 y segundo del minuto entre 5 y 15                             | SUBE      |       445 |      55.7 |        150 |       55.3 |                 53.7 |
| cuerpo entre 1.03 y 2.2 y mecha de arriba entre 0.371 y 0.863              | SUBE      |      1042 |      56.1 |        633 |       55.1 |                 51.5 |
| movimiento 15 s entre -0.742 y 0.74 y lugar entre piso y techo de 60 s < 0 | SUBE      |      1684 |      55.2 |        386 |       54.9 |                 58.0 |

Ritmo de los últimos minutos, e indicadores como piso o techo (apostando a que devuelve):

| patrón                                                                |   veces |   gana la 1a % (primeros 2/3) |   gana la 1a % (último 1/3) |   gana la 2a si perdió la 1a % |   neto fijo |   neto doblando una vez |
|:----------------------------------------------------------------------|--------:|------------------------------:|----------------------------:|-------------------------------:|------------:|------------------------:|
| RITMO 2 min con tendencia clara: seguirla                             |   67979 |                          50.4 |                        49.6 |                           51.1 |        -7.4 |                   -12.6 |
| RITMO 2 min con tendencia muy clara: seguirla                         |   26984 |                          50.6 |                        49.3 |                           51.7 |        -7.2 |                   -11.4 |
| RITMO 2 min con tendencia clara y vela en contra: seguirla            |   20168 |                          51.9 |                        50.5 |                           50.5 |        -5.6 |                   -11.7 |
| RITMO 2 min con 65% o más velas de un color: seguirlo                 |   10635 |                          48.6 |                        49.2 |                           51.1 |       -10.1 |                   -16.3 |
| RITMO 2 min repitiendo color (60%+): repetir el último                |   37733 |                          49.8 |                        49.5 |                           50.9 |        -8.5 |                   -14.3 |
| RITMO 2 min alternando color (60%+): apostar al contrario             |   38242 |                          51.0 |                        51.0 |                           50.7 |        -6.4 |                   -12.4 |
| RITMO 3 min con tendencia clara: seguirla                             |   42487 |                          50.1 |                        49.9 |                           50.9 |        -7.6 |                   -13.0 |
| RITMO 3 min con tendencia muy clara: seguirla                         |   11663 |                          49.8 |                        50.9 |                           51.0 |        -7.4 |                   -12.4 |
| RITMO 3 min con tendencia clara y vela en contra: seguirla            |   12804 |                          51.4 |                        50.8 |                           50.1 |        -5.9 |                   -12.3 |
| RITMO 3 min con 65% o más velas de un color: seguirlo                 |    3067 |                          48.7 |                        48.9 |                           49.1 |       -10.3 |                   -19.6 |
| RITMO 3 min repitiendo color (60%+): repetir el último                |   28838 |                          49.3 |                        48.9 |                           50.8 |        -9.3 |                   -15.4 |
| RITMO 3 min alternando color (60%+): apostar al contrario             |   29343 |                          50.8 |                        50.8 |                           50.8 |        -6.7 |                   -12.6 |
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   13748 |                          49.0 |                        49.6 |                           51.6 |        -9.1 |                   -14.0 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   29751 |                          50.7 |                        50.9 |                           50.2 |        -6.6 |                   -13.1 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   14134 |                          50.2 |                        48.5 |                           50.4 |        -8.8 |                   -15.4 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   29746 |                          50.5 |                        51.0 |                           51.2 |        -6.8 |                   -11.9 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    7537 |                          49.1 |                        50.2 |                           49.8 |        -8.6 |                   -16.1 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   17334 |                          49.1 |                        50.3 |                           50.1 |        -8.6 |                   -15.4 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    7851 |                          51.8 |                        48.2 |                           49.9 |        -7.6 |                   -14.8 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   17333 |                          49.4 |                        50.6 |                           50.5 |        -8.1 |                   -14.3 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    4139 |                          49.1 |                        49.7 |                           51.0 |        -9.1 |                   -14.9 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |    9604 |                          49.0 |                        49.7 |                           50.1 |        -9.1 |                   -16.0 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    4065 |                          50.0 |                        48.0 |                           50.2 |        -9.4 |                   -16.4 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |    9598 |                          48.9 |                        50.7 |                           51.3 |        -8.6 |                   -13.8 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2030 |                          50.1 |                        50.4 |                           52.1 |        -7.5 |                   -11.6 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    4879 |                          50.2 |                        47.8 |                           47.4 |        -8.9 |                   -19.7 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2074 |                          50.1 |                        47.8 |                           50.5 |        -9.5 |                   -15.9 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    4878 |                          47.8 |                        51.7 |                           49.8 |        -9.1 |                   -16.2 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    7814 |                          48.0 |                        49.0 |                           50.4 |       -10.3 |                   -16.9 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   17317 |                          51.0 |                        50.1 |                           50.9 |        -6.7 |                   -12.3 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3042 |                          48.1 |                        47.8 |                           51.9 |       -11.2 |                   -15.7 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7000 |                          49.3 |                        50.8 |                           51.6 |        -7.9 |                   -12.5 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    2934 |                          49.3 |                        49.3 |                           51.1 |        -9.3 |                   -14.9 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    6872 |                          50.6 |                        50.4 |                           51.3 |        -6.9 |                   -12.0 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    7840 |                          49.1 |                        48.8 |                           52.9 |        -9.5 |                   -12.4 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   17116 |                          50.7 |                        52.0 |                           51.4 |        -5.9 |                   -10.6 |
| puntos celestes (SAR): pasan de abajo a arriba                        |    9798 |                          49.4 |                        51.6 |                           50.0 |        -7.5 |                   -14.5 |
| puntos celestes (SAR): pasan de arriba a abajo                        |    9802 |                          47.9 |                        50.7 |                           49.9 |        -9.5 |                   -16.9 |

Aviso en vivo de cambio de ritmo (nace una tendencia de 2 minutos):

| precios   |   avisos |   dura (s, mediana) |   dura 1 min o más % |   sigue a los 5 s % |   a los 30 s % |   a los 60 s % |   a los 2 min % |
|:----------|---------:|--------------------:|---------------------:|--------------------:|---------------:|---------------:|----------------:|
| real      |    11525 |                15.0 |                 15.6 |                50.2 |           51.2 |           50.5 |            49.4 |
| barajado  |    11366 |                15.0 |                 15.4 |                50.4 |           49.8 |           49.6 |            50.1 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         79375 |        51.1 |          50.4 |
| 20% más seguro  |         15803 |        51.9 |          50.6 |
| 5% más seguro   |          3945 |        52.2 |          51.1 |
| 1% más seguro   |           786 |        51.1 |          52.2 |

## EUR/JPY: 259199 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 47.4%, baja 46.8%, empata 5.8%. De 6321 reglas, superan 54.9% en las dos partes: **17** (con resultados barajados: 2). Las 20 mejores de la búsqueda acertaron 50.4% en la prueba.

| cuando                                                                                    | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:------------------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| mecha de arriba ≥ 0.85 y RSI entre 34.4 y 43.7                                            | SUBE      |       637 |      56.8 |        316 |       58.9 |                 54.6 |
| mecha de arriba ≥ 0.85 y lugar entre piso y techo de 300 s entre 0.0795 y 0.289           | SUBE      |       656 |      56.4 |        327 |       57.5 |                 49.7 |
| cuerpo ≥ 1.71 y velas desde que cambiaron los puntos entre 14 y 23                        | BAJA      |       325 |      56.3 |        150 |       58.7 |                 60.1 |
| movimiento 30 s < -4.14 y distancia a la roja (EMA 200) entre -6.62 y -2.55               | SUBE      |      1040 |      56.2 |        460 |       56.5 |                 54.8 |
| movimiento 15 s entre 0.72 y 1.78 y movimiento 300 s < -12.4                              | SUBE      |       369 |      55.8 |        147 |       60.5 |                 56.8 |
| racha entre 1 y 3 y velas desde que cambiaron los puntos < -23                            | SUBE      |       424 |      55.7 |        182 |       56.0 |                 55.4 |
| RSI ≥ 74.9 y distancia al techo fractal entre -0.491 y 1.11                               | BAJA      |       529 |      55.6 |        232 |       55.6 |                 51.3 |
| distancia a la azul (EMA 15) < -3 y distancia a la roja (EMA 200) entre -6.62 y -2.55     | SUBE      |      1018 |      56.5 |        468 |       55.6 |                 52.3 |
| movimiento 30 s < -4.14 y lugar entre piso y techo de 60 s entre 0.0588 y 0.267           | SUBE      |      1055 |      55.5 |        463 |       56.2 |                 53.4 |
| mecha de arriba ≥ 0.85 y distancia a la amarilla (EMA 50) entre -3.47 y -1.38             | SUBE      |       663 |      56.0 |        329 |       55.3 |                 50.9 |
| distancia a la blanca (EMA 5) < -1.56 y distancia a la roja (EMA 200) entre -6.62 y -2.55 | SUBE      |      1023 |      56.3 |        440 |       55.2 |                 55.4 |
| mecha de arriba ≥ 0.85 y velas desde que cambiaron los puntos entre -14 y -6              | SUBE      |       455 |      55.2 |        244 |       59.4 |                 57.3 |

Ritmo de los últimos minutos, e indicadores como piso o techo (apostando a que devuelve):

| patrón                                                                |   veces |   gana la 1a % (primeros 2/3) |   gana la 1a % (último 1/3) |   gana la 2a si perdió la 1a % |   neto fijo |   neto doblando una vez |
|:----------------------------------------------------------------------|--------:|------------------------------:|----------------------------:|-------------------------------:|------------:|------------------------:|
| RITMO 2 min con tendencia clara: seguirla                             |   48736 |                          48.6 |                        49.3 |                           49.3 |       -10.5 |                   -19.8 |
| RITMO 2 min con tendencia muy clara: seguirla                         |   14289 |                          48.1 |                        48.6 |                           49.7 |       -11.5 |                   -20.2 |
| RITMO 2 min con tendencia clara y vela en contra: seguirla            |   16496 |                          50.0 |                        48.9 |                           49.0 |        -9.1 |                   -18.9 |
| RITMO 2 min con 65% o más velas de un color: seguirlo                 |   21017 |                          49.6 |                        48.9 |                           50.1 |        -9.8 |                   -18.1 |
| RITMO 2 min repitiendo color (60%+): repetir el último                |   42218 |                          49.2 |                        49.6 |                           50.5 |        -9.6 |                   -16.9 |
| RITMO 2 min alternando color (60%+): apostar al contrario             |   45159 |                          50.8 |                        50.3 |                           51.4 |        -7.3 |                   -12.9 |
| RITMO 3 min con tendencia clara: seguirla                             |   26642 |                          48.1 |                        49.1 |                           49.5 |       -11.2 |                   -20.3 |
| RITMO 3 min con tendencia muy clara: seguirla                         |    4612 |                          46.7 |                        48.7 |                           48.2 |       -13.0 |                   -24.8 |
| RITMO 3 min con tendencia clara y vela en contra: seguirla            |    9275 |                          49.4 |                        47.8 |                           49.4 |       -10.4 |                   -19.7 |
| RITMO 3 min con 65% o más velas de un color: seguirlo                 |    7109 |                          49.0 |                        48.1 |                           50.1 |       -11.0 |                   -19.5 |
| RITMO 3 min repitiendo color (60%+): repetir el último                |   30526 |                          49.5 |                        49.5 |                           50.4 |        -9.3 |                   -16.7 |
| RITMO 3 min alternando color (60%+): apostar al contrario             |   33926 |                          50.9 |                        50.7 |                           51.3 |        -7.0 |                   -12.8 |
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   20220 |                          48.2 |                        49.0 |                           49.7 |       -11.1 |                   -19.9 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   33259 |                          50.9 |                        50.5 |                           50.1 |        -7.2 |                   -15.0 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   20239 |                          49.5 |                        49.6 |                           51.2 |        -9.3 |                   -15.5 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   33259 |                          51.2 |                        50.2 |                           50.8 |        -7.0 |                   -13.5 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |   12010 |                          48.3 |                        48.9 |                           49.9 |       -11.1 |                   -19.5 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   20000 |                          50.6 |                        50.6 |                           50.2 |        -7.4 |                   -15.0 |
| azul (EMA 15): llega bajando (piso) y rebota                          |   11842 |                          49.3 |                        49.5 |                           50.6 |        -9.5 |                   -16.6 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   20000 |                          51.4 |                        51.2 |                           50.9 |        -6.2 |                   -12.6 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    6672 |                          49.5 |                        49.3 |                           50.2 |        -9.5 |                   -17.3 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |   11231 |                          50.7 |                        51.5 |                           50.6 |        -6.8 |                   -13.7 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    6573 |                          49.4 |                        49.9 |                           51.4 |        -9.2 |                   -15.1 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |   11234 |                          52.6 |                        52.0 |                           51.5 |        -4.3 |                    -9.6 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    3457 |                          47.9 |                        46.7 |                           47.5 |       -12.8 |                   -25.7 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    5833 |                          49.9 |                        51.1 |                           51.9 |        -8.0 |                   -13.0 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    3440 |                          48.2 |                        48.3 |                           48.7 |       -11.7 |                   -22.2 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    5826 |                          50.1 |                        50.3 |                           51.3 |        -8.1 |                   -14.0 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    9752 |                          48.2 |                        48.9 |                           50.2 |       -11.2 |                   -19.1 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   16645 |                          50.9 |                        51.4 |                           51.4 |        -6.7 |                   -12.2 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    4586 |                          48.2 |                        48.3 |                           51.9 |       -11.5 |                   -16.7 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7620 |                          50.8 |                        50.6 |                           51.7 |        -7.2 |                   -12.3 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    4568 |                          49.7 |                        49.0 |                           49.7 |        -9.4 |                   -18.2 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    7541 |                          50.7 |                        50.8 |                           50.3 |        -7.2 |                   -14.6 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    9540 |                          49.9 |                        51.7 |                           50.8 |        -7.7 |                   -14.3 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   16373 |                          52.5 |                        51.8 |                           51.8 |        -4.6 |                    -9.4 |
| puntos celestes (SAR): pasan de abajo a arriba                        |   10943 |                          51.2 |                        51.4 |                           51.0 |        -6.3 |                   -12.6 |
| puntos celestes (SAR): pasan de arriba a abajo                        |   10939 |                          49.3 |                        49.6 |                           50.0 |        -9.6 |                   -17.7 |

Aviso en vivo de cambio de ritmo (nace una tendencia de 2 minutos):

| precios   |   avisos |   dura (s, mediana) |   dura 1 min o más % |   sigue a los 5 s % |   a los 30 s % |   a los 60 s % |   a los 2 min % |
|:----------|---------:|--------------------:|---------------------:|--------------------:|---------------:|---------------:|----------------:|
| real      |    10080 |                10.0 |                 11.2 |                48.7 |           48.3 |           49.3 |            49.6 |
| barajado  |    10365 |                10.0 |                 13.2 |                49.9 |           49.4 |           49.3 |            48.6 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         82590 |        50.7 |          50.7 |
| 20% más seguro  |         16594 |        51.6 |          51.1 |
| 5% más seguro   |          4162 |        51.1 |          50.6 |
| 1% más seguro   |           836 |        54.5 |          53.3 |

## Oro (XAU/USD): 259199 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 49.6%, baja 49.9%, empata 0.4%. De 6633 reglas, superan 54.9% en las dos partes: **13** (con resultados barajados: 4). Las 20 mejores de la búsqueda acertaron 52.3% en la prueba.

| cuando                                                                                       | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:---------------------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| movimiento 300 s < -11.3 y distancia a la blanca (EMA 5) entre 0.331 y 0.832                 | BAJA      |       306 |      57.8 |        178 |       57.3 |                 52.0 |
| racha ≥ 5 y distancia a la roja (EMA 200) entre 6.61 y 9.93                                  | BAJA      |       386 |      57.3 |        147 |       57.8 |                 61.9 |
| mecha de arriba ≥ 0.818 y distancia al techo fractal entre 0.914 y 3.23                      | BAJA      |       410 |      57.3 |        201 |       57.2 |                 57.9 |
| racha entre -1 y 1 y distancia al techo fractal ≥ 3.23                                       | BAJA      |       534 |      56.9 |        267 |       57.3 |                 57.3 |
| movimiento 15 s entre -0.654 y 0.652 y RSI ≥ 74.1                                            | BAJA      |       542 |      56.1 |        215 |       62.3 |                 58.9 |
| cuerpo ≥ 1.58 y movimiento 15 s entre -0.654 y 0.652                                         | BAJA      |       301 |      55.8 |        165 |       58.8 |                 57.3 |
| mecha de arriba ≥ 0.818 y distancia a la blanca (EMA 5) entre 0.832 y 1.41                   | BAJA      |       320 |      56.2 |        149 |       55.7 |                 57.6 |
| mecha de arriba ≥ 0.818 y movimiento 30 s entre 2.32 y 3.78                                  | BAJA      |       338 |      55.6 |        163 |       55.8 |                 56.4 |
| cuerpo ≥ 1.58 y distancia al techo fractal entre -2.21 y -0.564                              | BAJA      |       456 |      55.7 |        280 |       55.4 |                 56.6 |
| cuerpo ≥ 1.58 y distancia a la roja (EMA 200) entre 6.61 y 9.93                              | BAJA      |       481 |      55.3 |        233 |       59.2 |                 56.7 |
| lugar entre piso y techo de 300 s < 0.0104 y volatilidad entre 0.743 y 0.851                 | SUBE      |       601 |      55.9 |        360 |       55.3 |                 53.4 |
| lugar entre piso y techo de 300 s ≥ 0.99 y velas desde que cambiaron los puntos entre 5 y 13 | BAJA      |      1224 |      55.2 |        563 |       57.5 |                 55.6 |

Ritmo de los últimos minutos, e indicadores como piso o techo (apostando a que devuelve):

| patrón                                                                |   veces |   gana la 1a % (primeros 2/3) |   gana la 1a % (último 1/3) |   gana la 2a si perdió la 1a % |   neto fijo |   neto doblando una vez |
|:----------------------------------------------------------------------|--------:|------------------------------:|----------------------------:|-------------------------------:|------------:|------------------------:|
| RITMO 2 min con tendencia clara: seguirla                             |   46463 |                          49.0 |                        48.6 |                           49.7 |       -11.0 |                   -20.7 |
| RITMO 2 min con tendencia muy clara: seguirla                         |   12457 |                          48.3 |                        48.2 |                           49.3 |       -12.1 |                   -22.7 |
| RITMO 2 min con tendencia clara y vela en contra: seguirla            |   16911 |                          50.0 |                        49.8 |                           50.5 |        -9.1 |                   -17.2 |
| RITMO 2 min con 65% o más velas de un color: seguirlo                 |   33620 |                          49.5 |                        48.1 |                           50.2 |       -10.7 |                   -19.4 |
| RITMO 2 min repitiendo color (60%+): repetir el último                |   35409 |                          49.5 |                        48.6 |                           50.0 |       -10.4 |                   -19.4 |
| RITMO 2 min alternando color (60%+): apostar al contrario             |   44899 |                          50.7 |                        50.8 |                           51.3 |        -7.6 |                   -14.0 |
| RITMO 3 min con tendencia clara: seguirla                             |   24985 |                          48.6 |                        48.7 |                           49.6 |       -11.5 |                   -21.5 |
| RITMO 3 min con tendencia muy clara: seguirla                         |    3532 |                          46.7 |                        47.3 |                           49.0 |       -14.5 |                   -26.0 |
| RITMO 3 min con tendencia clara y vela en contra: seguirla            |    9218 |                          49.0 |                        49.7 |                           50.5 |       -10.4 |                   -18.6 |
| RITMO 3 min con 65% o más velas de un color: seguirlo                 |   13517 |                          49.1 |                        48.2 |                           50.2 |       -11.1 |                   -19.9 |
| RITMO 3 min repitiendo color (60%+): repetir el último                |   26549 |                          49.3 |                        47.8 |                           50.4 |       -11.0 |                   -19.3 |
| RITMO 3 min alternando color (60%+): apostar al contrario             |   36454 |                          50.9 |                        51.3 |                           51.1 |        -7.0 |                   -13.8 |
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   24088 |                          49.0 |                        50.2 |                           50.8 |       -10.0 |                   -17.5 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   34585 |                          50.6 |                        51.9 |                           51.7 |        -7.1 |                   -12.8 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   23787 |                          49.2 |                        48.7 |                           49.9 |       -10.7 |                   -20.0 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   34582 |                          51.1 |                        51.2 |                           51.4 |        -6.8 |                   -13.1 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |   14171 |                          49.3 |                        51.2 |                           51.8 |        -9.2 |                   -14.8 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   20651 |                          51.4 |                        52.1 |                           51.9 |        -6.0 |                   -11.2 |
| azul (EMA 15): llega bajando (piso) y rebota                          |   14051 |                          49.8 |                        50.1 |                           50.3 |        -9.2 |                   -17.6 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   20648 |                          51.3 |                        52.1 |                           50.9 |        -6.1 |                   -13.3 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    7535 |                          48.8 |                        50.2 |                           50.6 |       -10.3 |                   -18.2 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |   11258 |                          51.6 |                        51.2 |                           51.9 |        -6.3 |                   -11.5 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    7666 |                          50.1 |                        49.6 |                           50.7 |        -9.1 |                   -16.7 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |   11268 |                          51.6 |                        51.6 |                           50.9 |        -6.1 |                   -13.1 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    3708 |                          50.6 |                        51.2 |                           50.0 |        -7.6 |                   -16.4 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    5498 |                          52.1 |                        52.1 |                           52.9 |        -5.1 |                    -8.6 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    3600 |                          48.7 |                        51.3 |                           50.5 |        -9.9 |                   -18.0 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    5505 |                          51.1 |                        50.6 |                           50.5 |        -7.3 |                   -15.2 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |   10471 |                          49.1 |                        49.6 |                           51.8 |       -10.3 |                   -16.2 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   15245 |                          52.3 |                        52.0 |                           52.6 |        -5.0 |                    -9.0 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    4911 |                          48.7 |                        47.5 |                           49.3 |       -11.9 |                   -22.5 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7505 |                          51.2 |                        50.8 |                           50.4 |        -7.0 |                   -15.0 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    5109 |                          49.8 |                        49.9 |                           50.2 |        -9.3 |                   -18.0 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    7422 |                          49.4 |                        52.5 |                           51.4 |        -8.2 |                   -14.5 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |   10565 |                          50.5 |                        50.6 |                           51.4 |        -8.0 |                   -14.3 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   15342 |                          51.6 |                        52.2 |                           50.4 |        -5.7 |                   -13.6 |
| puntos celestes (SAR): pasan de abajo a arriba                        |   11486 |                          50.6 |                        50.7 |                           51.4 |        -7.8 |                   -14.2 |
| puntos celestes (SAR): pasan de arriba a abajo                        |   11493 |                          51.4 |                        51.6 |                           51.5 |        -6.3 |                   -12.2 |

Aviso en vivo de cambio de ritmo (nace una tendencia de 2 minutos):

| precios   |   avisos |   dura (s, mediana) |   dura 1 min o más % |   sigue a los 5 s % |   a los 30 s % |   a los 60 s % |   a los 2 min % |
|:----------|---------:|--------------------:|---------------------:|--------------------:|---------------:|---------------:|----------------:|
| real      |     9748 |                10.0 |                 11.4 |                48.6 |           47.6 |           49.1 |            49.7 |
| barajado  |    10101 |                15.0 |                 12.8 |                49.7 |           49.4 |           48.6 |            48.8 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         86151 |        51.0 |          50.9 |
| 20% más seguro  |         17236 |        51.8 |          51.7 |
| 5% más seguro   |          4313 |        50.8 |          50.8 |
| 1% más seguro   |           863 |        50.1 |          48.7 |

## Bitcoin: 1036440 velas, 2026-10-23 → 2026-12-21 (prueba desde 2026-12-02)

Sube 41.7%, baja 41.9%, empata 16.4%. De 6525 reglas, superan 54.9% en las dos partes: **680** (con resultados barajados: 3). Las 20 mejores de la búsqueda acertaron 55.6% en la prueba.

| cuando                                                                                                | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:------------------------------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| lugar entre piso y techo de 300 s entre 0 y 0.000279 y volatilidad entre 0.192 y 0.466                | BAJA      |      1609 |      75.8 |        134 |       70.9 |                 59.3 |
| lugar entre piso y techo de 60 s entre 0.871 y 1 y distancia al piso fractal entre -2.93 y 0.00234    | SUBE      |      5771 |      79.7 |        337 |       68.8 |                 55.3 |
| cuerpo entre 1.45 y 3.53 y movimiento 60 s entre -14.2 y -8.33                                        | SUBE      |       740 |      68.5 |        111 |       69.4 |                 68.2 |
| cuerpo entre 1.45 y 3.53 y movimiento 300 s entre -53.7 y -20.7                                       | SUBE      |      1567 |      68.0 |        212 |       68.9 |                 58.7 |
| movimiento 30 s entre 1.79 y 5.23 y distancia al piso fractal entre -2.93 y 0.00234                   | SUBE      |       908 |      71.0 |        102 |       67.6 |                 54.9 |
| movimiento 60 s entre 2.91 y 8.15 y distancia a la blanca (EMA 5) entre -3.31 y -1.71                 | BAJA      |       907 |      67.3 |        120 |       66.7 |                 60.3 |
| mecha de arriba entre 0 y 0.00864 y distancia a la blanca (EMA 5) ≥ 3.36                              | SUBE      |      1502 |      79.5 |        114 |       66.7 |                 60.7 |
| movimiento 15 s < -6.43 y lugar entre piso y techo de 300 s entre 0 y 0.000279                        | BAJA      |      1229 |      79.3 |        104 |       66.3 |                 58.2 |
| cuerpo entre -3.46 y -1.45 y movimiento 300 s entre 19.4 y 49.5                                       | BAJA      |      1526 |      70.0 |        214 |       65.9 |                 58.8 |
| distancia a la blanca (EMA 5) entre 0.568 y 1.71 y distancia a la azul (EMA 15) entre -4.18 y -1.66   | SUBE      |       907 |      65.6 |        111 |       68.5 |                 59.8 |
| cuerpo entre -3.46 y -1.45 y movimiento 60 s entre 8.15 y 14.1                                        | BAJA      |       863 |      72.1 |        122 |       65.6 |                 59.7 |
| distancia a la blanca (EMA 5) entre -3.31 y -1.71 y velas desde que cambiaron los puntos entre 8 y 21 | BAJA      |      1377 |      65.5 |        231 |       65.8 |                 61.6 |

Ritmo de los últimos minutos, e indicadores como piso o techo (apostando a que devuelve):

| patrón                                                                |   veces |   gana la 1a % (primeros 2/3) |   gana la 1a % (último 1/3) |   gana la 2a si perdió la 1a % |   neto fijo |   neto doblando una vez |
|:----------------------------------------------------------------------|--------:|------------------------------:|----------------------------:|-------------------------------:|------------:|------------------------:|
| RITMO 2 min con tendencia clara: seguirla                             |  364014 |                          53.2 |                        49.7 |                           48.1 |        -3.8 |                   -11.5 |
| RITMO 2 min con tendencia muy clara: seguirla                         |  208340 |                          54.4 |                        50.2 |                           50.2 |        -1.8 |                    -6.3 |
| RITMO 2 min con tendencia clara y vela en contra: seguirla            |  105794 |                          51.8 |                        46.6 |                           41.9 |        -6.9 |                   -23.3 |
| RITMO 2 min con 65% o más velas de un color: seguirlo                 |   76241 |                          52.9 |                        50.6 |                           47.1 |        -5.2 |                   -17.2 |
| RITMO 2 min repitiendo color (60%+): repetir el último                |  259759 |                          56.7 |                        53.6 |                           46.6 |         1.2 |                    -9.0 |
| RITMO 2 min alternando color (60%+): apostar al contrario             |   79518 |                          46.3 |                        49.2 |                           47.3 |       -11.7 |                   -24.1 |
| RITMO 3 min con tendencia clara: seguirla                             |  265219 |                          52.9 |                        49.2 |                           48.6 |        -4.0 |                   -10.7 |
| RITMO 3 min con tendencia muy clara: seguirla                         |  133908 |                          54.2 |                        49.7 |                           52.8 |        -1.6 |                    -3.4 |
| RITMO 3 min con tendencia clara y vela en contra: seguirla            |   77595 |                          52.7 |                        45.9 |                           41.0 |        -5.7 |                   -22.4 |
| RITMO 3 min con 65% o más velas de un color: seguirlo                 |   27800 |                          53.1 |                        49.9 |                           47.3 |        -5.5 |                   -17.4 |
| RITMO 3 min repitiendo color (60%+): repetir el último                |  243164 |                          57.0 |                        54.0 |                           46.4 |         1.8 |                    -8.4 |
| RITMO 3 min alternando color (60%+): apostar al contrario             |   52558 |                          46.8 |                        49.6 |                           48.0 |       -10.9 |                   -22.3 |
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   18428 |                          46.3 |                        52.1 |                           54.0 |        -9.1 |                   -10.5 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   95725 |                          43.0 |                        47.5 |                           45.6 |       -16.2 |                   -30.9 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   19309 |                          45.4 |                        51.3 |                           54.6 |       -10.1 |                   -10.6 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   95725 |                          42.6 |                        47.6 |                           44.7 |       -16.4 |                   -32.8 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    9021 |                          55.0 |                        52.4 |                           51.1 |        -2.4 |                    -8.3 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   57466 |                          41.1 |                        47.9 |                           45.5 |       -17.7 |                   -32.8 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    8869 |                          52.7 |                        53.0 |                           50.6 |        -3.5 |                   -10.1 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   57466 |                          40.0 |                        47.3 |                           44.7 |       -19.1 |                   -35.8 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    4765 |                          59.1 |                        55.6 |                           48.8 |         3.5 |                    -5.2 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |   32150 |                          39.9 |                        48.0 |                           44.9 |       -18.7 |                   -34.9 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    4498 |                          56.6 |                        53.7 |                           48.1 |        -0.1 |                   -10.3 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |   32151 |                          39.2 |                        47.2 |                           43.8 |       -19.7 |                   -37.9 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2280 |                          61.6 |                        55.3 |                           49.3 |         5.2 |                    -2.7 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |   16408 |                          40.3 |                        48.4 |                           44.0 |       -18.2 |                   -35.5 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2207 |                          58.5 |                        54.6 |                           47.5 |         2.2 |                    -8.6 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |   16408 |                          38.9 |                        46.5 |                           45.2 |       -20.5 |                   -36.3 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |   27972 |                          34.2 |                        50.6 |                           59.7 |       -22.4 |                   -16.9 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   74641 |                          50.7 |                        47.7 |                           44.1 |        -7.7 |                   -21.4 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3827 |                          54.5 |                        50.9 |                           49.3 |        -4.2 |                   -12.7 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |   20989 |                          41.8 |                        48.3 |                           45.4 |       -16.7 |                   -32.4 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    3909 |                          57.5 |                        51.9 |                           49.7 |        -0.9 |                    -8.7 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |   20938 |                          42.9 |                        48.1 |                           45.8 |       -16.0 |                   -30.9 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |   37338 |                          34.8 |                        51.8 |                           63.6 |       -19.5 |                   -10.2 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   77227 |                          51.4 |                        47.8 |                           43.6 |        -7.0 |                   -21.5 |
| puntos celestes (SAR): pasan de abajo a arriba                        |   33443 |                          40.6 |                        47.8 |                           44.0 |       -18.3 |                   -35.9 |
| puntos celestes (SAR): pasan de arriba a abajo                        |   33443 |                          42.0 |                        48.4 |                           45.5 |       -16.7 |                   -31.5 |

Aviso en vivo de cambio de ritmo (nace una tendencia de 2 minutos):

| precios   |   avisos |   dura (s, mediana) |   dura 1 min o más % |   sigue a los 5 s % |   a los 30 s % |   a los 60 s % |   a los 2 min % |
|:----------|---------:|--------------------:|---------------------:|--------------------:|---------------:|---------------:|----------------:|
| real      |    45346 |                20.0 |                 22.3 |                54.8 |           52.0 |           50.7 |            49.9 |
| barajado  |    46926 |                15.0 |                 19.5 |                49.5 |           49.5 |           49.6 |            49.6 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |        317553 |        54.9 |          52.3 |
| 20% más seguro  |         58376 |        60.4 |          54.8 |
| 5% más seguro   |         13680 |        64.3 |          55.4 |
| 1% más seguro   |          2591 |        69.4 |          57.9 |
