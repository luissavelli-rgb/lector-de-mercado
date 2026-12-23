# La mejor estrategia posible a 5 segundos
Búsqueda en los primeros 2/3, prueba en el último 1/3. Pago 82%: hace falta más de 54.9%. Los empates no cuentan.

## EUR/NZD (OTC): 135230 velas, 2026-12-16 → 2026-12-23 (prueba desde 2026-12-21)

Sube 49.7%, baja 49.5%, empata 0.8%. De 5794 reglas, superan 54.9% en las dos partes: **1** (con resultados barajados: 3). Las 20 mejores de la búsqueda acertaron 49.8% en la prueba.

| cuando                                                        | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:--------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| mecha de arriba ≥ 0.736 y movimiento 30 s entre -2.3 y -0.948 | BAJA      |       360 |      56.1 |        182 |       59.9 |                 58.2 |

Ritmo de los últimos minutos, e indicadores como piso o techo (apostando a que devuelve):

| patrón                                                                |   veces |   gana la 1a % (primeros 2/3) |   gana la 1a % (último 1/3) |   gana la 2a si perdió la 1a % |   neto fijo |   neto doblando una vez |
|:----------------------------------------------------------------------|--------:|------------------------------:|----------------------------:|-------------------------------:|------------:|------------------------:|
| RITMO 2 min con tendencia clara: seguirla                             |   24198 |                          50.1 |                        50.0 |                           50.3 |        -8.8 |                   -17.1 |
| RITMO 2 min con tendencia muy clara: seguirla                         |    6657 |                          49.8 |                        51.0 |                           51.2 |        -8.6 |                   -15.3 |
| RITMO 2 min con tendencia clara y vela en contra: seguirla            |    8447 |                          50.6 |                        49.8 |                           49.2 |        -8.3 |                   -18.5 |
| RITMO 2 min con 65% o más velas de un color: seguirlo                 |   19804 |                          50.9 |                        50.8 |                           50.3 |        -7.4 |                   -15.7 |
| RITMO 2 min repitiendo color (60%+): repetir el último                |   20837 |                          50.0 |                        49.8 |                           49.7 |        -9.1 |                   -18.5 |
| RITMO 2 min alternando color (60%+): apostar al contrario             |   20286 |                          49.8 |                        50.1 |                           49.4 |        -9.1 |                   -19.0 |
| RITMO 3 min con tendencia clara: seguirla                             |   13395 |                          50.4 |                        50.7 |                           49.6 |        -8.1 |                   -17.5 |
| RITMO 3 min con tendencia muy clara: seguirla                         |    2043 |                          48.3 |                        51.2 |                           49.8 |       -10.3 |                   -19.7 |
| RITMO 3 min con tendencia clara y vela en contra: seguirla            |    4800 |                          50.3 |                        49.9 |                           48.9 |        -8.6 |                   -19.3 |
| RITMO 3 min con 65% o más velas de un color: seguirlo                 |    8615 |                          50.0 |                        51.3 |                           49.9 |        -8.2 |                   -17.0 |
| RITMO 3 min repitiendo color (60%+): repetir el último                |   16056 |                          49.8 |                        50.2 |                           50.0 |        -9.0 |                   -17.8 |
| RITMO 3 min alternando color (60%+): apostar al contrario             |   15653 |                          49.7 |                        50.1 |                           50.0 |        -9.2 |                   -18.1 |
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   12840 |                          50.9 |                        48.0 |                           49.9 |        -9.0 |                   -18.1 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   17977 |                          50.0 |                        49.5 |                           49.6 |        -9.2 |                   -18.8 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   13170 |                          50.3 |                        51.1 |                           50.1 |        -7.9 |                   -16.4 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   17978 |                          49.9 |                        49.7 |                           49.9 |        -9.3 |                   -18.4 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    7572 |                          50.5 |                        48.6 |                           50.6 |        -9.1 |                   -16.9 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   10729 |                          50.0 |                        50.0 |                           49.6 |        -8.9 |                   -18.4 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    7633 |                          51.0 |                        49.8 |                           49.4 |        -7.8 |                   -17.7 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   10730 |                          50.4 |                        48.7 |                           50.0 |        -9.2 |                   -18.0 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    4211 |                          51.5 |                        49.8 |                           50.6 |        -7.3 |                   -14.8 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |    5941 |                          50.1 |                        49.4 |                           48.4 |        -9.2 |                   -20.9 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    4226 |                          51.7 |                        49.8 |                           47.1 |        -7.0 |                   -20.7 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |    5942 |                          49.8 |                        48.7 |                           49.0 |       -10.0 |                   -20.8 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    2137 |                          51.2 |                        48.6 |                           51.6 |        -8.4 |                   -14.4 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    3003 |                          50.5 |                        50.4 |                           50.3 |        -8.1 |                   -16.4 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    2114 |                          49.8 |                        49.5 |                           53.3 |        -9.4 |                   -12.5 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    3004 |                          50.0 |                        49.4 |                           49.2 |        -9.3 |                   -19.7 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    5729 |                          49.2 |                        52.0 |                           49.5 |        -8.6 |                   -18.4 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |    8114 |                          49.7 |                        49.9 |                           48.3 |        -9.4 |                   -21.4 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    3041 |                          51.4 |                        50.2 |                           50.6 |        -7.1 |                   -14.8 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    4078 |                          50.0 |                        50.8 |                           49.2 |        -8.4 |                   -18.7 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    2935 |                          50.1 |                        51.9 |                           48.6 |        -7.7 |                   -18.9 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    4081 |                          50.9 |                        48.2 |                           50.2 |        -8.9 |                   -17.3 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    5435 |                          50.4 |                        49.7 |                           49.1 |        -8.7 |                   -19.0 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |    7993 |                          50.0 |                        49.0 |                           48.1 |        -9.5 |                   -21.8 |
| puntos celestes (SAR): pasan de abajo a arriba                        |    6463 |                          51.6 |                        49.3 |                           49.9 |        -7.5 |                   -16.3 |
| puntos celestes (SAR): pasan de arriba a abajo                        |    6460 |                          49.7 |                        49.4 |                           51.3 |        -9.6 |                   -16.2 |

Aviso en vivo de cambio de ritmo (nace una tendencia de 2 minutos):

| precios   |   avisos |   dura (s, mediana) |   dura 1 min o más % |   sigue a los 5 s % |   a los 30 s % |   a los 60 s % |   a los 2 min % |
|:----------|---------:|--------------------:|---------------------:|--------------------:|---------------:|---------------:|----------------:|
| real      |     5014 |                10.0 |                 11.5 |                49.3 |           50.8 |           50.8 |            50.0 |
| barajado  |     4769 |                10.0 |                 11.0 |                48.6 |           48.7 |           48.6 |            49.3 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         44785 |        50.2 |          50.1 |
| 20% más seguro  |          8987 |        50.1 |          50.2 |
| 5% más seguro   |          2244 |        50.8 |          50.9 |
| 1% más seguro   |           447 |        47.0 |          49.8 |

## USD/JPY (OTC): 135606 velas, 2026-12-16 → 2026-12-23 (prueba desde 2026-12-21)

Sube 49.5%, baja 49.8%, empata 0.6%. De 5806 reglas, superan 54.9% en las dos partes: **4** (con resultados barajados: 5). Las 20 mejores de la búsqueda acertaron 50.5% en la prueba.

| cuando                                                                         | apuesta   |   n_busca |   busca % |   n_prueba |   prueba % |   prueba 1 s tarde % |
|:-------------------------------------------------------------------------------|:----------|----------:|----------:|-----------:|-----------:|---------------------:|
| cuerpo entre 0.385 y 0.967 y movimiento 15 s ≥ 2.84                            | BAJA      |       536 |      56.7 |        240 |       58.8 |                 57.1 |
| mecha de arriba entre 0.222 y 0.457 y distancia a la amarilla (EMA 50) < -5.86 | BAJA      |       309 |      56.3 |        147 |       60.5 |                 53.7 |
| movimiento 60 s < -5.84 y distancia a la blanca (EMA 5) < -1.46                | SUBE      |       369 |      55.3 |        149 |       55.7 |                 51.0 |
| mecha de arriba entre 0.0119 y 0.222 y movimiento 60 s < -5.84                 | SUBE      |       751 |      55.0 |        280 |       55.7 |                 53.4 |

Ritmo de los últimos minutos, e indicadores como piso o techo (apostando a que devuelve):

| patrón                                                                |   veces |   gana la 1a % (primeros 2/3) |   gana la 1a % (último 1/3) |   gana la 2a si perdió la 1a % |   neto fijo |   neto doblando una vez |
|:----------------------------------------------------------------------|--------:|------------------------------:|----------------------------:|-------------------------------:|------------:|------------------------:|
| RITMO 2 min con tendencia clara: seguirla                             |   24885 |                          49.8 |                        50.3 |                           50.1 |        -9.0 |                   -17.7 |
| RITMO 2 min con tendencia muy clara: seguirla                         |    7118 |                          50.4 |                        50.4 |                           50.5 |        -8.2 |                   -16.2 |
| RITMO 2 min con tendencia clara y vela en contra: seguirla            |    8892 |                          50.3 |                        51.1 |                           50.4 |        -8.0 |                   -16.1 |
| RITMO 2 min con 65% o más velas de un color: seguirlo                 |   18534 |                          50.3 |                        50.0 |                           50.4 |        -8.6 |                   -16.7 |
| RITMO 2 min repitiendo color (60%+): repetir el último                |   19702 |                          49.4 |                        48.7 |                           50.3 |       -10.4 |                   -18.9 |
| RITMO 2 min alternando color (60%+): apostar al contrario             |   22011 |                          49.7 |                        50.5 |                           49.7 |        -9.0 |                   -18.5 |
| RITMO 3 min con tendencia clara: seguirla                             |   13734 |                          49.6 |                        49.5 |                           50.4 |        -9.7 |                   -18.0 |
| RITMO 3 min con tendencia muy clara: seguirla                         |    2449 |                          49.8 |                        48.2 |                           50.4 |       -10.3 |                   -18.5 |
| RITMO 3 min con tendencia clara y vela en contra: seguirla            |    5111 |                          50.2 |                        50.7 |                           50.1 |        -8.3 |                   -17.0 |
| RITMO 3 min con 65% o más velas de un color: seguirlo                 |    7882 |                          51.1 |                        49.8 |                           50.3 |        -7.8 |                   -16.0 |
| RITMO 3 min repitiendo color (60%+): repetir el último                |   15258 |                          50.3 |                        48.5 |                           49.8 |        -9.4 |                   -18.8 |
| RITMO 3 min alternando color (60%+): apostar al contrario             |   17536 |                          50.3 |                        50.9 |                           49.8 |        -8.1 |                   -17.2 |
| blanca (EMA 5): llega subiendo (techo) y rebota                       |   10762 |                          50.4 |                        48.5 |                           50.2 |        -9.4 |                   -18.0 |
| blanca (EMA 5): llega subiendo (techo) y la cruza                     |   17812 |                          50.6 |                        50.1 |                           51.0 |        -8.1 |                   -15.1 |
| blanca (EMA 5): llega bajando (piso) y rebota                         |   10701 |                          49.0 |                        50.7 |                           51.0 |        -9.7 |                   -16.8 |
| blanca (EMA 5): llega bajando (piso) y la cruza                       |   17810 |                          50.5 |                        51.9 |                           49.7 |        -7.2 |                   -16.5 |
| azul (EMA 15): llega subiendo (techo) y rebota                        |    6115 |                          48.5 |                        48.2 |                           51.2 |       -11.8 |                   -18.8 |
| azul (EMA 15): llega subiendo (techo) y la cruza                      |   10617 |                          51.6 |                        50.2 |                           50.6 |        -6.9 |                   -14.5 |
| azul (EMA 15): llega bajando (piso) y rebota                          |    6320 |                          48.6 |                        51.6 |                           48.8 |        -9.7 |                   -20.8 |
| azul (EMA 15): llega bajando (piso) y la cruza                        |   10615 |                          49.7 |                        49.5 |                           50.7 |        -9.6 |                   -17.3 |
| amarilla (EMA 50): llega subiendo (techo) y rebota                    |    3413 |                          51.3 |                        48.9 |                           50.8 |        -8.0 |                   -15.4 |
| amarilla (EMA 50): llega subiendo (techo) y la cruza                  |    5842 |                          51.0 |                        49.7 |                           52.9 |        -7.9 |                   -11.6 |
| amarilla (EMA 50): llega bajando (piso) y rebota                      |    3314 |                          49.2 |                        51.2 |                           48.1 |        -9.0 |                   -21.3 |
| amarilla (EMA 50): llega bajando (piso) y la cruza                    |    5843 |                          49.9 |                        47.9 |                           49.6 |       -10.3 |                   -20.0 |
| roja (EMA 200): llega subiendo (techo) y rebota                       |    1669 |                          48.7 |                        50.4 |                           52.3 |       -10.3 |                   -15.0 |
| roja (EMA 200): llega subiendo (techo) y la cruza                     |    2983 |                          48.9 |                        50.9 |                           53.8 |        -9.8 |                   -11.8 |
| roja (EMA 200): llega bajando (piso) y rebota                         |    1687 |                          46.1 |                        53.5 |                           52.0 |       -11.6 |                   -17.0 |
| roja (EMA 200): llega bajando (piso) y la cruza                       |    2986 |                          50.5 |                        52.2 |                           50.7 |        -7.1 |                   -14.6 |
| banda verde o roja (techo fractal): llega subiendo (techo) y rebota   |    4518 |                          50.1 |                        47.1 |                           49.5 |       -10.7 |                   -20.7 |
| banda verde o roja (techo fractal): llega subiendo (techo) y la cruza |    8361 |                          50.5 |                        51.2 |                           52.5 |        -7.5 |                   -11.9 |
| banda verde o roja (techo fractal): llega bajando (piso) y rebota     |    2435 |                          48.6 |                        49.8 |                           50.3 |       -10.8 |                   -19.3 |
| banda verde o roja (techo fractal): llega bajando (piso) y la cruza   |    4240 |                          50.8 |                        50.2 |                           49.2 |        -7.9 |                   -18.2 |
| banda verde o roja (piso fractal): llega subiendo (techo) y rebota    |    2534 |                          48.1 |                        49.4 |                           50.3 |       -11.6 |                   -20.3 |
| banda verde o roja (piso fractal): llega subiendo (techo) y la cruza  |    4306 |                          51.1 |                        48.9 |                           50.8 |        -8.2 |                   -15.6 |
| banda verde o roja (piso fractal): llega bajando (piso) y rebota      |    4594 |                          48.6 |                        51.1 |                           50.0 |       -10.0 |                   -18.9 |
| banda verde o roja (piso fractal): llega bajando (piso) y la cruza    |    8498 |                          49.5 |                        51.0 |                           49.6 |        -8.9 |                   -18.6 |
| puntos celestes (SAR): pasan de abajo a arriba                        |    6224 |                          48.0 |                        51.7 |                           50.7 |       -10.3 |                   -18.0 |
| puntos celestes (SAR): pasan de arriba a abajo                        |    6223 |                          50.7 |                        50.2 |                           50.7 |        -8.0 |                   -15.6 |

Aviso en vivo de cambio de ritmo (nace una tendencia de 2 minutos):

| precios   |   avisos |   dura (s, mediana) |   dura 1 min o más % |   sigue a los 5 s % |   a los 30 s % |   a los 60 s % |   a los 2 min % |
|:----------|---------:|--------------------:|---------------------:|--------------------:|---------------:|---------------:|----------------:|
| real      |     5092 |                10.0 |                 11.4 |                49.5 |           50.1 |           50.2 |            50.4 |
| barajado  |     5118 |                10.0 |                 11.7 |                49.6 |           50.3 |           51.0 |            49.8 |

Modelo que aprende, en el último 1/3:

| opera en        |   operaciones |   acierto % |   1 s tarde % |
|:----------------|--------------:|------------:|--------------:|
| todas las velas |         44871 |        49.7 |          49.5 |
| 20% más seguro  |          8967 |        49.1 |          48.9 |
| 5% más seguro   |          2240 |        48.2 |          50.1 |
| 1% más seguro   |           451 |        49.4 |          52.1 |
