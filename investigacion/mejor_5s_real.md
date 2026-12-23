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

Cada indicador como piso o techo: ¿la vela siguiente devuelve?

| indicador                                                             |   veces |   devuelve % (primeros 2/3) |   devuelve % (último 1/3) |
|:----------------------------------------------------------------------|--------:|----------------------------:|--------------------------:|
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   16369 |                        49.4 |                      49.3 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   31696 |                        51.4 |                      51.2 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   15920 |                        49.6 |                      48.4 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   31696 |                        50.0 |                      51.0 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    9444 |                        48.9 |                      49.5 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   18705 |                        50.5 |                      50.7 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    9201 |                        49.4 |                      48.5 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   18703 |                        50.2 |                      51.0 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    5086 |                        50.8 |                      49.2 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |   10405 |                        52.0 |                      50.9 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    4951 |                        51.2 |                      48.5 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |   10407 |                        50.2 |                      50.1 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2700 |                        51.3 |                      51.7 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    5310 |                        49.9 |                      50.6 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2482 |                        49.2 |                      48.5 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    5312 |                        50.2 |                      51.1 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    8678 |                        49.0 |                      50.0 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   17041 |                        52.4 |                      52.2 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3456 |                        48.7 |                      49.1 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7300 |                        51.2 |                      51.7 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    3595 |                        50.4 |                      50.1 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    7222 |                        51.0 |                      51.6 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    8583 |                        48.4 |                      48.4 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   17424 |                        51.3 |                      51.9 |
| puntos celestes (SAR): pasan de abajo a arriba                        |   10196 |                        50.0 |                      50.3 |
| puntos celestes (SAR): pasan de arriba a abajo                        |   10194 |                        50.6 |                      50.8 |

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

Cada indicador como piso o techo: ¿la vela siguiente devuelve?

| indicador                                                             |   veces |   devuelve % (primeros 2/3) |   devuelve % (último 1/3) |
|:----------------------------------------------------------------------|--------:|----------------------------:|--------------------------:|
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   16687 |                        50.1 |                      49.2 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   31319 |                        50.9 |                      50.7 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   16126 |                        48.3 |                      48.3 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   31322 |                        50.6 |                      51.4 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    9336 |                        49.2 |                      49.6 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   18301 |                        50.0 |                      50.6 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    9190 |                        49.5 |                      49.4 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   18303 |                        51.0 |                      52.3 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    4947 |                        51.0 |                      51.7 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |    9898 |                        49.8 |                      50.4 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    5053 |                        50.5 |                      50.4 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |    9905 |                        51.2 |                      50.0 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2717 |                        49.7 |                      49.1 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    5390 |                        50.5 |                      51.2 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2665 |                        47.9 |                      48.5 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    5393 |                        50.7 |                      49.1 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    8648 |                        49.6 |                      50.0 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   16858 |                        51.8 |                      51.3 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3426 |                        48.4 |                      48.9 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7198 |                        50.8 |                      51.5 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    3618 |                        49.3 |                      50.8 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    7043 |                        50.6 |                      51.2 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    8687 |                        48.3 |                      48.8 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   17146 |                        50.8 |                      50.8 |
| puntos celestes (SAR): pasan de abajo a arriba                        |   10175 |                        49.6 |                      49.1 |
| puntos celestes (SAR): pasan de arriba a abajo                        |   10178 |                        49.1 |                      51.5 |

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

Cada indicador como piso o techo: ¿la vela siguiente devuelve?

| indicador                                                             |   veces |   devuelve % (primeros 2/3) |   devuelve % (último 1/3) |
|:----------------------------------------------------------------------|--------:|----------------------------:|--------------------------:|
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   16028 |                        47.7 |                      47.8 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   31836 |                        50.5 |                      50.7 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   16614 |                        50.7 |                      49.2 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   31824 |                        51.8 |                      52.9 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    9077 |                        47.3 |                      48.6 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   18688 |                        50.4 |                      50.7 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    9378 |                        49.5 |                      50.9 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   18676 |                        51.4 |                      53.0 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    5185 |                        48.6 |                      49.7 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |   10275 |                        49.0 |                      49.6 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    5165 |                        51.8 |                      53.4 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |   10269 |                        51.7 |                      52.3 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2531 |                        48.5 |                      47.3 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    5263 |                        50.1 |                      50.3 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2614 |                        54.1 |                      50.3 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    5259 |                        51.8 |                      52.9 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    8995 |                        48.0 |                      49.9 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   17433 |                        51.1 |                      52.2 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3496 |                        48.3 |                      51.5 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7256 |                        51.3 |                      51.3 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    3296 |                        48.7 |                      45.4 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    6902 |                        49.7 |                      51.6 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    8385 |                        50.3 |                      49.9 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   16509 |                        52.6 |                      52.2 |
| puntos celestes (SAR): pasan de abajo a arriba                        |    9881 |                        50.7 |                      52.4 |
| puntos celestes (SAR): pasan de arriba a abajo                        |    9885 |                        49.1 |                      51.3 |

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

Cada indicador como piso o techo: ¿la vela siguiente devuelve?

| indicador                                                             |   veces |   devuelve % (primeros 2/3) |   devuelve % (último 1/3) |
|:----------------------------------------------------------------------|--------:|----------------------------:|--------------------------:|
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   16231 |                        48.5 |                      49.0 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   31712 |                        51.1 |                      52.2 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   15954 |                        48.7 |                      49.0 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   31721 |                        50.6 |                      50.2 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    9479 |                        48.3 |                      49.5 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   19042 |                        50.7 |                      52.4 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    9408 |                        48.9 |                      47.7 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   19049 |                        50.6 |                      50.0 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    5292 |                        47.7 |                      49.5 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |   10567 |                        50.6 |                      51.6 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    5015 |                        49.9 |                      49.1 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |   10579 |                        51.5 |                      51.4 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2597 |                        48.6 |                      49.6 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    5395 |                        50.7 |                      53.6 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2632 |                        51.0 |                      45.2 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    5403 |                        49.8 |                      52.9 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    8437 |                        48.7 |                      50.9 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   17397 |                        51.9 |                      52.4 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3434 |                        50.8 |                      48.3 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7255 |                        52.3 |                      49.4 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    3512 |                        49.5 |                      49.6 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    7392 |                        50.8 |                      53.6 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    8571 |                        49.1 |                      48.2 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   17667 |                        51.6 |                      51.2 |
| puntos celestes (SAR): pasan de abajo a arriba                        |    9995 |                        50.2 |                      50.9 |
| puntos celestes (SAR): pasan de arriba a abajo                        |    9992 |                        50.9 |                      51.5 |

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

Cada indicador como piso o techo: ¿la vela siguiente devuelve?

| indicador                                                             |   veces |   devuelve % (primeros 2/3) |   devuelve % (último 1/3) |
|:----------------------------------------------------------------------|--------:|----------------------------:|--------------------------:|
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   13748 |                        49.0 |                      49.6 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   29751 |                        50.7 |                      50.9 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   14134 |                        50.2 |                      48.5 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   29746 |                        50.5 |                      51.0 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    7537 |                        49.1 |                      50.2 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   17334 |                        49.1 |                      50.3 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    7851 |                        51.8 |                      48.2 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   17333 |                        49.4 |                      50.6 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    4139 |                        49.1 |                      49.7 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |    9604 |                        49.0 |                      49.7 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    4065 |                        50.0 |                      48.0 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |    9598 |                        48.9 |                      50.7 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2030 |                        50.1 |                      50.4 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    4879 |                        50.2 |                      47.8 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2074 |                        50.1 |                      47.8 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    4878 |                        47.8 |                      51.7 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    7814 |                        48.0 |                      49.0 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   17317 |                        51.0 |                      50.1 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3042 |                        48.1 |                      47.8 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7000 |                        49.3 |                      50.8 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    2934 |                        49.3 |                      49.3 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    6872 |                        50.6 |                      50.4 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    7840 |                        49.1 |                      48.8 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   17116 |                        50.7 |                      52.0 |
| puntos celestes (SAR): pasan de abajo a arriba                        |    9798 |                        49.4 |                      51.6 |
| puntos celestes (SAR): pasan de arriba a abajo                        |    9802 |                        47.9 |                      50.7 |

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

Cada indicador como piso o techo: ¿la vela siguiente devuelve?

| indicador                                                             |   veces |   devuelve % (primeros 2/3) |   devuelve % (último 1/3) |
|:----------------------------------------------------------------------|--------:|----------------------------:|--------------------------:|
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   20220 |                        48.2 |                      49.0 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   33259 |                        50.9 |                      50.5 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   20239 |                        49.5 |                      49.6 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   33259 |                        51.2 |                      50.2 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |   12010 |                        48.3 |                      48.9 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   20000 |                        50.6 |                      50.6 |
| azul (EMA 15): llega bajando (piso) y rebota                          |   11842 |                        49.3 |                      49.5 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   20000 |                        51.4 |                      51.2 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    6672 |                        49.5 |                      49.3 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |   11231 |                        50.7 |                      51.5 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    6573 |                        49.4 |                      49.9 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |   11234 |                        52.6 |                      52.0 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    3457 |                        47.9 |                      46.7 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    5833 |                        49.9 |                      51.1 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    3440 |                        48.2 |                      48.3 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    5826 |                        50.1 |                      50.3 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    9752 |                        48.2 |                      48.9 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   16645 |                        50.9 |                      51.4 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    4586 |                        48.2 |                      48.3 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7620 |                        50.8 |                      50.6 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    4568 |                        49.7 |                      49.0 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    7541 |                        50.7 |                      50.8 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    9540 |                        49.9 |                      51.7 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   16373 |                        52.5 |                      51.8 |
| puntos celestes (SAR): pasan de abajo a arriba                        |   10943 |                        51.2 |                      51.4 |
| puntos celestes (SAR): pasan de arriba a abajo                        |   10939 |                        49.3 |                      49.6 |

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

Cada indicador como piso o techo: ¿la vela siguiente devuelve?

| indicador                                                             |   veces |   devuelve % (primeros 2/3) |   devuelve % (último 1/3) |
|:----------------------------------------------------------------------|--------:|----------------------------:|--------------------------:|
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   24088 |                        49.0 |                      50.2 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   34585 |                        50.6 |                      51.9 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   23787 |                        49.2 |                      48.7 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   34582 |                        51.1 |                      51.2 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |   14171 |                        49.3 |                      51.2 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   20651 |                        51.4 |                      52.1 |
| azul (EMA 15): llega bajando (piso) y rebota                          |   14051 |                        49.8 |                      50.1 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   20648 |                        51.3 |                      52.1 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    7535 |                        48.8 |                      50.2 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |   11258 |                        51.6 |                      51.2 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    7666 |                        50.1 |                      49.6 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |   11268 |                        51.6 |                      51.6 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    3708 |                        50.6 |                      51.2 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    5498 |                        52.1 |                      52.1 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    3600 |                        48.7 |                      51.3 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    5505 |                        51.1 |                      50.6 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |   10471 |                        49.1 |                      49.6 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   15245 |                        52.3 |                      52.0 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    4911 |                        48.7 |                      47.5 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    7505 |                        51.2 |                      50.8 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    5109 |                        49.8 |                      49.9 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    7422 |                        49.4 |                      52.5 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |   10565 |                        50.5 |                      50.6 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   15342 |                        51.6 |                      52.2 |
| puntos celestes (SAR): pasan de abajo a arriba                        |   11486 |                        50.6 |                      50.7 |
| puntos celestes (SAR): pasan de arriba a abajo                        |   11493 |                        51.4 |                      51.6 |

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

Cada indicador como piso o techo: ¿la vela siguiente devuelve?

| indicador                                                             |   veces |   devuelve % (primeros 2/3) |   devuelve % (último 1/3) |
|:----------------------------------------------------------------------|--------:|----------------------------:|--------------------------:|
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   18428 |                        46.3 |                      52.1 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   95725 |                        43.0 |                      47.5 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   19309 |                        45.4 |                      51.3 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   95725 |                        42.6 |                      47.6 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    9021 |                        55.0 |                      52.4 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   57466 |                        41.1 |                      47.9 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    8869 |                        52.7 |                      53.0 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   57466 |                        40.0 |                      47.3 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    4765 |                        59.1 |                      55.6 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |   32150 |                        39.9 |                      48.0 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    4498 |                        56.6 |                      53.7 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |   32151 |                        39.2 |                      47.2 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2280 |                        61.6 |                      55.3 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |   16408 |                        40.3 |                      48.4 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2207 |                        58.5 |                      54.6 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |   16408 |                        38.9 |                      46.5 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |   27972 |                        34.2 |                      50.6 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |   74641 |                        50.7 |                      47.7 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3827 |                        54.5 |                      50.9 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |   20989 |                        41.8 |                      48.3 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    3909 |                        57.5 |                      51.9 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |   20938 |                        42.9 |                      48.1 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |   37338 |                        34.8 |                      51.8 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |   77227 |                        51.4 |                      47.8 |
| puntos celestes (SAR): pasan de abajo a arriba                        |   33443 |                        40.6 |                      47.8 |
| puntos celestes (SAR): pasan de arriba a abajo                        |   33443 |                        42.0 |                      48.4 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |        317553 |        54.9 |          52.3 |
| 20% más seguro  |         58376 |        60.4 |          54.8 |
| 5% más seguro   |         13680 |        64.3 |          55.4 |
| 1% más seguro   |          2591 |        69.4 |          57.9 |
