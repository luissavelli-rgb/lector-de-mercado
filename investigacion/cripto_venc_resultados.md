# 🌙 Rebote cripto con los vencimientos de Exnova
Binance 1 min, 300 días (2026-03-01 → 2026-12-25); entreno hasta 2026-09-17, prueba después. Equilibrio con pago 86%: **53.8%**. Empate = pérdida. `lb90` = peor caso razonable (Wilson 90%); `lb_corr` corrige por probar 4 variantes.

## Por variante

| var                             | parte   |      n |   pct |   lb90 |   lb_corr |   pct_1min_tarde |   por_dia |
|:--------------------------------|:--------|-------:|------:|-------:|----------:|-----------------:|----------:|
| A 10 min fijo                   | entreno | 4112.0 |  57.8 |   56.6 |      56.1 |             55.2 |      20.7 |
| A 10 min fijo                   | prueba  | 2019.0 |  58.3 |   56.5 |      55.8 |             57.5 |      20.4 |
| B marca binary más cercana ≥10  | entreno | 4112.0 |  58.0 |   56.7 |      56.2 |             56.2 |      20.7 |
| B marca binary más cercana ≥10  | prueba  | 2019.0 |  58.4 |   56.6 |      56.0 |             57.2 |      20.4 |
| C 15 min (solo :00/:15/:30/:45) | entreno | 1168.0 |  58.6 |   56.2 |      55.3 |             55.9 |       5.9 |
| C 15 min (solo :00/:15/:30/:45) | prueba  |  548.0 |  56.9 |   53.4 |      52.2 |             54.0 |       5.5 |
| D turbo 5 min                   | entreno | 4112.0 |  56.2 |   55.0 |      54.5 |             53.4 |      20.7 |
| D turbo 5 min                   | prueba  | 2019.0 |  57.8 |   56.0 |      55.3 |             55.2 |      20.4 |

## B por vencimiento que le tocó

| parte   |   min |      n |   pct |   lb90 |   lb_corr |   pct_1min_tarde |   por_dia |
|:--------|------:|-------:|------:|-------:|----------:|-----------------:|----------:|
| entreno |    10 | 1518.0 |  54.9 |   52.8 |      52.1 |             52.6 |       7.6 |
| entreno |    15 | 1168.0 |  58.6 |   56.2 |      55.3 |             55.9 |       5.9 |
| entreno |    20 | 1426.0 |  60.7 |   58.5 |      57.7 |             60.4 |       7.2 |
| prueba  |    10 |  801.0 |  57.9 |   55.0 |      54.0 |             58.1 |       8.1 |
| prueba  |    15 |  548.0 |  56.9 |   53.4 |      52.2 |             54.0 |       5.5 |
| prueba  |    20 |  670.0 |  60.3 |   57.2 |      56.0 |             58.7 |       6.8 |

## Por moneda

| var                             | parte   | moneda   |      n |   pct |   lb90 |   lb_corr |   pct_1min_tarde |   por_dia |
|:--------------------------------|:--------|:---------|-------:|------:|-------:|----------:|-----------------:|----------:|
| A 10 min fijo                   | entreno | BTC      | 2273.0 |  57.9 |   56.2 |      55.6 |             54.7 |      11.4 |
| A 10 min fijo                   | entreno | ETH      | 1839.0 |  57.7 |   55.8 |      55.1 |             55.9 |       9.2 |
| A 10 min fijo                   | prueba  | BTC      | 1080.0 |  58.1 |   55.7 |      54.8 |             57.3 |      10.9 |
| A 10 min fijo                   | prueba  | ETH      |  939.0 |  58.5 |   55.8 |      54.8 |             57.7 |       9.5 |
| B marca binary más cercana ≥10  | entreno | BTC      | 2273.0 |  58.2 |   56.5 |      55.8 |             55.6 |      11.4 |
| B marca binary más cercana ≥10  | entreno | ETH      | 1839.0 |  57.7 |   55.8 |      55.1 |             57.0 |       9.2 |
| B marca binary más cercana ≥10  | prueba  | BTC      | 1080.0 |  58.1 |   55.6 |      54.7 |             56.4 |      10.9 |
| B marca binary más cercana ≥10  | prueba  | ETH      |  939.0 |  58.9 |   56.2 |      55.3 |             58.0 |       9.5 |
| C 15 min (solo :00/:15/:30/:45) | entreno | BTC      |  661.0 |  58.9 |   55.7 |      54.5 |             54.9 |       3.3 |
| C 15 min (solo :00/:15/:30/:45) | entreno | ETH      |  507.0 |  58.2 |   54.5 |      53.2 |             57.2 |       2.5 |
| C 15 min (solo :00/:15/:30/:45) | prueba  | BTC      |  284.0 |  58.5 |   53.6 |      51.8 |             54.9 |       2.9 |
| C 15 min (solo :00/:15/:30/:45) | prueba  | ETH      |  264.0 |  55.3 |   50.2 |      48.4 |             53.0 |       2.7 |
| D turbo 5 min                   | entreno | BTC      | 2273.0 |  55.0 |   53.3 |      52.7 |             51.9 |      11.4 |
| D turbo 5 min                   | entreno | ETH      | 1839.0 |  57.7 |   55.8 |      55.1 |             55.2 |       9.2 |
| D turbo 5 min                   | prueba  | BTC      | 1080.0 |  56.8 |   54.3 |      53.4 |             53.2 |      10.9 |
| D turbo 5 min                   | prueba  | ETH      |  939.0 |  59.0 |   56.3 |      55.4 |             57.4 |       9.5 |

## Prueba, % por mes

| mes     |   A 10 min fijo |   B marca binary más cercana ≥10 |   C 15 min (solo :00/:15/:30/:45) |   D turbo 5 min |
|:--------|----------------:|---------------------------------:|----------------------------------:|----------------:|
| 2026-09 |            59.4 |                             62.1 |                              63.6 |            57.4 |
| 2026-10 |            58.4 |                             58.1 |                              52.6 |            59.3 |
| 2026-11 |            59.3 |                             58.8 |                              63.9 |            56.9 |
| 2026-12 |            56.2 |                             56.2 |                              50.8 |            57.1 |