# La mejor estrategia posible a 5 segundos
Búsqueda en los primeros 2/3, prueba en el último 1/3. Pago 82%: hace falta más de 54.9%. Los empates no cuentan.

## EUR/USD: 259199 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 44.0%, baja 44.4%, empata 11.7%. De 4400 reglas, superan 54.9% en las dos partes: **4** (con resultados barajados: 5). Las 20 mejores de la búsqueda acertaron 50.6% en la prueba.

| cuando                                                                                       | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:---------------------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| lugar entre piso y techo de 300 s entre 0.933 y 1 y volatilidad ≥ 1.74                       | BAJA      |       371 |      59.6 |        155 |       60.6 |                 55.3 |
| cuerpo ≥ 1.9 y movimiento 300 s entre 3.75 y 9.4                                             | BAJA      |       817 |      55.1 |        335 |       55.2 |                 56.6 |
| mecha de abajo entre 0.143 y 0.423 y movimiento 300 s < -15.2                                | SUBE      |       567 |      55.2 |        251 |       55.0 |                 50.4 |
| distancia a la amarilla (EMA 50) < -6.58 y distancia a la roja (EMA 200) entre -8.47 y -3.77 | SUBE      |       510 |      54.9 |        104 |       62.5 |                 55.0 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         79163 |        51.0 |          50.7 |
| 20% más seguro  |         15898 |        51.5 |          50.7 |
| 5% más seguro   |          3959 |        51.7 |          50.1 |
| 1% más seguro   |           796 |        51.8 |          52.1 |

## GBP/USD: 259197 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 44.7%, baja 45.0%, empata 10.2%. De 4461 reglas, superan 54.9% en las dos partes: **9** (con resultados barajados: 3). Las 20 mejores de la búsqueda acertaron 52.1% en la prueba.

| cuando                                                                                   | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:-----------------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| distancia a la amarilla (EMA 50) entre 4.16 y 6.57 y volatilidad ≥ 1.7                   | BAJA      |       341 |      57.2 |        146 |       56.8 |                 58.6 |
| mecha de arriba ≥ 0.876 y distancia a la blanca (EMA 5) entre 1.04 y 1.79                | BAJA      |       316 |      55.7 |        126 |       62.7 |                 56.5 |
| cuerpo entre 0.279 y 1.01 y movimiento 300 s ≥ 15.2                                      | BAJA      |       668 |      55.5 |        271 |       57.6 |                 53.1 |
| mecha de arriba ≥ 0.876 y RSI entre 67.1 y 76.4                                          | BAJA      |       348 |      55.5 |        155 |       56.8 |                 51.4 |
| RSI entre 67.1 y 76.4 y volatilidad ≥ 1.7                                                | BAJA      |       315 |      59.0 |        143 |       55.2 |                 59.0 |
| movimiento 15 s entre -2.07 y -0.72 y volatilidad < 0.573                                | SUBE      |       418 |      55.5 |        105 |       55.2 |                 53.8 |
| movimiento 15 s ≥ 3.43 y distancia a la amarilla (EMA 50) ≥ 6.57                         | BAJA      |       489 |      55.2 |        167 |       57.5 |                 55.4 |
| mecha de arriba ≥ 0.876 y distancia a la azul (EMA 15) entre 2.16 y 3.49                 | BAJA      |       331 |      55.0 |        128 |       56.2 |                 48.4 |
| movimiento 30 s entre 1.13 y 2.94 y distancia a la amarilla (EMA 50) entre -6.59 y -4.29 | SUBE      |       316 |      56.6 |        153 |       54.9 |                 57.5 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         79019 |        50.7 |          50.3 |
| 20% más seguro  |         15744 |        51.9 |          51.4 |
| 5% más seguro   |          3914 |        52.4 |          51.5 |
| 1% más seguro   |           791 |        52.0 |          51.8 |

## USD/JPY: 259133 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 45.5%, baja 43.9%, empata 10.6%. De 4479 reglas, superan 54.9% en las dos partes: **28** (con resultados barajados: 7). Las 20 mejores de la búsqueda acertaron 53.4% en la prueba.

| cuando                                                                                        | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:----------------------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| RSI entre 24.1 y 33.6 y volatilidad ≥ 1.94                                                    | SUBE      |       369 |      62.6 |        184 |       60.3 |                 64.7 |
| distancia a la amarilla (EMA 50) entre -6.23 y -3.86 y volatilidad ≥ 1.94                     | SUBE      |       495 |      58.0 |        254 |       58.7 |                 61.4 |
| mecha de abajo entre 0 y 0.158 y movimiento 30 s < -4.88                                      | SUBE      |       427 |      58.5 |        207 |       58.0 |                 55.9 |
| mecha de abajo entre 0 y 0.158 y distancia a la azul (EMA 15) < -3.52                         | SUBE      |       392 |      57.9 |        221 |       57.9 |                 53.8 |
| movimiento 300 s entre -13.5 y -8.59 y volatilidad ≥ 1.94                                     | SUBE      |       546 |      57.3 |        317 |       57.7 |                 56.3 |
| distancia a la azul (EMA 15) < -3.52 y lugar entre piso y techo de 300 s entre 0.0824 y 0.307 | SUBE      |       506 |      57.1 |        162 |       58.6 |                 52.4 |
| movimiento 30 s < -4.88 y lugar entre piso y techo de 300 s entre 0.0824 y 0.307              | SUBE      |       661 |      56.9 |        258 |       58.5 |                 53.9 |
| cuerpo < -2.05 y mecha de abajo entre 0 y 0.158                                               | SUBE      |       433 |      56.8 |        209 |       57.4 |                 52.0 |
| movimiento 30 s < -4.88 y movimiento 300 s entre -3.52 y 4.49                                 | SUBE      |       875 |      56.0 |        358 |       58.1 |                 54.7 |
| mecha de abajo entre 0 y 0.158 y movimiento 15 s < -3.58                                      | SUBE      |       377 |      56.0 |        182 |       59.9 |                 54.5 |
| mecha de arriba entre 0 y 0.158 y distancia a la azul (EMA 15) < -3.52                        | SUBE      |       390 |      55.9 |        188 |       56.9 |                 51.3 |
| mecha de abajo entre 0 y 0.158 y RSI < 24.1                                                   | SUBE      |       456 |      55.7 |        297 |       55.9 |                 51.9 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         78869 |        51.7 |          51.1 |
| 20% más seguro  |         15896 |        53.5 |          51.8 |
| 5% más seguro   |          3959 |        53.6 |          51.5 |
| 1% más seguro   |           801 |        53.4 |          51.2 |

## AUD/USD: 259186 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 42.0%, baja 42.3%, empata 15.7%. De 4286 reglas, superan 54.9% en las dos partes: **3** (con resultados barajados: 0). Las 20 mejores de la búsqueda acertaron 50.3% en la prueba.

| cuando                                                      | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| racha entre 1 y 2 y movimiento 15 s entre -2.08 y -0.778    | BAJA      |       745 |      55.8 |        460 |       55.4 |                 56.7 |
| RSI entre 66.7 y 75.8 y segundo del minuto entre 50 y 55    | BAJA      |       958 |      55.4 |        457 |       56.9 |                 53.8 |
| movimiento 300 s < -15.6 y segundo del minuto entre 40 y 50 | BAJA      |       446 |      55.2 |        126 |       55.6 |                 48.7 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         75970 |        50.8 |          50.4 |
| 20% más seguro  |         15409 |        51.1 |          50.0 |
| 5% más seguro   |          3841 |        51.1 |          50.8 |
| 1% más seguro   |           753 |        49.0 |          47.0 |

## USD/CAD: 259194 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 43.0%, baja 42.9%, empata 14.1%. De 4311 reglas, superan 54.9% en las dos partes: **3** (con resultados barajados: 2). Las 20 mejores de la búsqueda acertaron 51.0% en la prueba.

| cuando                                                                     | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:---------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| cuerpo ≥ 2.2 y segundo del minuto entre 5 y 15                             | SUBE      |       445 |      55.7 |        150 |       55.3 |                 53.7 |
| cuerpo entre 1.03 y 2.2 y mecha de arriba entre 0.371 y 0.863              | SUBE      |      1042 |      56.1 |        633 |       55.1 |                 51.5 |
| movimiento 15 s entre -0.742 y 0.74 y lugar entre piso y techo de 60 s < 0 | SUBE      |      1684 |      55.2 |        386 |       54.9 |                 58.0 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         79375 |        51.3 |          50.5 |
| 20% más seguro  |         15792 |        52.4 |          51.1 |
| 5% más seguro   |          3930 |        52.7 |          51.6 |
| 1% más seguro   |           772 |        51.9 |          51.9 |

## EUR/JPY: 259199 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 47.4%, baja 46.8%, empata 5.8%. De 4514 reglas, superan 54.9% en las dos partes: **12** (con resultados barajados: 1). Las 20 mejores de la búsqueda acertaron 50.9% en la prueba.

| cuando                                                                                    | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:------------------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| mecha de arriba ≥ 0.85 y RSI entre 34.4 y 43.7                                            | SUBE      |       637 |      56.8 |        316 |       58.9 |                 54.6 |
| mecha de arriba ≥ 0.85 y lugar entre piso y techo de 300 s entre 0.0795 y 0.289           | SUBE      |       656 |      56.4 |        327 |       57.5 |                 49.7 |
| movimiento 30 s < -4.14 y distancia a la roja (EMA 200) entre -6.62 y -2.55               | SUBE      |      1040 |      56.2 |        460 |       56.5 |                 54.8 |
| movimiento 15 s entre 0.72 y 1.78 y movimiento 300 s < -12.4                              | SUBE      |       369 |      55.8 |        147 |       60.5 |                 56.8 |
| distancia a la azul (EMA 15) < -3 y distancia a la roja (EMA 200) entre -6.62 y -2.55     | SUBE      |      1018 |      56.5 |        468 |       55.6 |                 52.3 |
| movimiento 30 s < -4.14 y lugar entre piso y techo de 60 s entre 0.0588 y 0.267           | SUBE      |      1055 |      55.5 |        463 |       56.2 |                 53.4 |
| mecha de arriba ≥ 0.85 y distancia a la amarilla (EMA 50) entre -3.47 y -1.38             | SUBE      |       663 |      56.0 |        329 |       55.3 |                 50.9 |
| distancia a la blanca (EMA 5) < -1.56 y distancia a la roja (EMA 200) entre -6.62 y -2.55 | SUBE      |      1023 |      56.3 |        440 |       55.2 |                 55.4 |
| RSI entre 25.6 y 34.4 y volatilidad ≥ 1.69                                                | SUBE      |       369 |      57.5 |        227 |       55.1 |                 53.9 |
| mecha de arriba ≥ 0.85 y volatilidad entre 0.709 y 0.84                                   | SUBE      |       611 |      55.6 |        233 |       54.9 |                 53.9 |
| mecha de abajo entre 0 y 0.216 y movimiento 15 s < -2.98                                  | SUBE      |       956 |      54.9 |        507 |       55.8 |                 54.9 |
| mecha de arriba ≥ 0.85 y segundo del minuto entre 5 y 15                                  | SUBE      |       492 |      57.1 |        255 |       54.9 |                 51.2 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         82590 |        50.7 |          50.6 |
| 20% más seguro  |         16590 |        51.5 |          51.1 |
| 5% más seguro   |          4173 |        50.6 |          50.8 |
| 1% más seguro   |           835 |        52.6 |          53.3 |

## Oro (XAU/USD): 259199 velas, 2026-07-08 → 2026-12-22 (prueba desde 2026-10-28)

Sube 49.6%, baja 49.9%, empata 0.4%. De 4772 reglas, superan 54.9% en las dos partes: **8** (con resultados barajados: 3). Las 20 mejores de la búsqueda acertaron 51.7% en la prueba.

| cuando                                                                       | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:-----------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| movimiento 300 s < -11.3 y distancia a la blanca (EMA 5) entre 0.331 y 0.832 | BAJA      |       306 |      57.8 |        178 |       57.3 |                 52.0 |
| racha ≥ 5 y distancia a la roja (EMA 200) entre 6.61 y 9.93                  | BAJA      |       386 |      57.3 |        147 |       57.8 |                 61.9 |
| movimiento 15 s entre -0.654 y 0.652 y RSI ≥ 74.1                            | BAJA      |       542 |      56.1 |        215 |       62.3 |                 58.9 |
| cuerpo ≥ 1.58 y movimiento 15 s entre -0.654 y 0.652                         | BAJA      |       301 |      55.8 |        165 |       58.8 |                 57.3 |
| mecha de arriba ≥ 0.818 y distancia a la blanca (EMA 5) entre 0.832 y 1.41   | BAJA      |       320 |      56.2 |        149 |       55.7 |                 57.6 |
| mecha de arriba ≥ 0.818 y movimiento 30 s entre 2.32 y 3.78                  | BAJA      |       338 |      55.6 |        163 |       55.8 |                 56.4 |
| cuerpo ≥ 1.58 y distancia a la roja (EMA 200) entre 6.61 y 9.93              | BAJA      |       481 |      55.3 |        233 |       59.2 |                 56.7 |
| lugar entre piso y techo de 300 s < 0.0104 y volatilidad entre 0.743 y 0.851 | SUBE      |       601 |      55.9 |        360 |       55.3 |                 53.4 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         86151 |        50.9 |          50.7 |
| 20% más seguro  |         17238 |        51.5 |          51.6 |
| 5% más seguro   |          4308 |        51.7 |          52.2 |
| 1% más seguro   |           861 |        51.2 |          50.9 |

## Bitcoin: 1036440 velas, 2026-10-23 → 2026-12-21 (prueba desde 2026-12-02)

Sube 41.7%, baja 41.9%, empata 16.4%. De 4602 reglas, superan 54.9% en las dos partes: **514** (con resultados barajados: 1). Las 20 mejores de la búsqueda acertaron 57.2% en la prueba.

| cuando                                                                                              | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:----------------------------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| lugar entre piso y techo de 300 s entre 0 y 0.000279 y volatilidad entre 0.192 y 0.466              | BAJA      |      1609 |      75.8 |        134 |       70.9 |                 59.3 |
| cuerpo entre 1.45 y 3.53 y movimiento 60 s entre -14.2 y -8.33                                      | SUBE      |       740 |      68.5 |        111 |       69.4 |                 68.2 |
| cuerpo entre 1.45 y 3.53 y movimiento 300 s entre -53.7 y -20.7                                     | SUBE      |      1567 |      68.0 |        212 |       68.9 |                 58.7 |
| movimiento 60 s entre 2.91 y 8.15 y distancia a la blanca (EMA 5) entre -3.31 y -1.71               | BAJA      |       907 |      67.3 |        120 |       66.7 |                 60.3 |
| mecha de arriba entre 0 y 0.00864 y distancia a la blanca (EMA 5) ≥ 3.36                            | SUBE      |      1502 |      79.5 |        114 |       66.7 |                 60.7 |
| movimiento 15 s < -6.43 y lugar entre piso y techo de 300 s entre 0 y 0.000279                      | BAJA      |      1229 |      79.3 |        104 |       66.3 |                 58.2 |
| cuerpo entre -3.46 y -1.45 y movimiento 300 s entre 19.4 y 49.5                                     | BAJA      |      1526 |      70.0 |        214 |       65.9 |                 58.8 |
| distancia a la blanca (EMA 5) entre 0.568 y 1.71 y distancia a la azul (EMA 15) entre -4.18 y -1.66 | SUBE      |       907 |      65.6 |        111 |       68.5 |                 59.8 |
| cuerpo entre -3.46 y -1.45 y movimiento 60 s entre 8.15 y 14.1                                      | BAJA      |       863 |      72.1 |        122 |       65.6 |                 59.7 |
| cuerpo entre 1.45 y 3.53 y movimiento 30 s entre -9.41 y -5.27                                      | SUBE      |       538 |      69.7 |        144 |       65.3 |                 62.4 |
| cuerpo entre -3.46 y -1.45 y distancia a la roja (EMA 200) entre 16.7 y 44.8                        | BAJA      |      1455 |      68.9 |        133 |       64.7 |                 59.1 |
| cuerpo entre -1.45 y -0.08 y movimiento 30 s < -9.41                                                | BAJA      |       983 |      69.0 |        107 |       64.5 |                 59.4 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |        317553 |        54.8 |          52.3 |
| 20% más seguro  |         58411 |        60.4 |          54.6 |
| 5% más seguro   |         13695 |        63.9 |          54.8 |
| 1% más seguro   |          2621 |        68.2 |          57.0 |
