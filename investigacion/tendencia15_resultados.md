# Tendencia a 15 min: ¿hay un patrón con ventaja?
Datos: 300 días, 7 mercados, velas de 5 min. Reglas probadas: **130**. Equilibrio con pago 85%: 54.1%.

**Pasan el entreno:** 2 · **Pasan entreno Y prueba:** 1

**Placebo** (mismo proceso con resultados desordenados, 5 veces): pasan entreno [0, 0, 0, 2, 0], pasan todo [0, 0, 0, 0, 0]

## Las que pasan entreno y prueba

| entrada                                         | filtro     | sesion                 |   n_entreno |   pct_entreno |   n_prueba |   pct_prueba |   lb_prueba | meses_buenos   | por_mercado                                                                                                                    |
|:------------------------------------------------|:-----------|:-----------------------|------------:|--------------:|-----------:|-------------:|------------:|:---------------|:-------------------------------------------------------------------------------------------------------------------------------|
| E8 contra-tendencia: impulso >2 ATR se devuelve | sin filtro | Londres+NY (12-16 UTC) |        2300 |          55.3 |       1309 |         54.2 |        51.9 | 10/11          | EUR/USD 57%(510) · GBP/USD 52%(522) · USD/JPY 55%(496) · AUD/USD 55%(546) · USD/CAD 53%(621) · EUR/JPY 55%(422) · Oro 56%(492) |

## Las 15 con más % en entreno (para ver si se sostienen en prueba)

| entrada                                            | filtro                  | sesion                 |   n_entreno |   pct_entreno |   n_prueba |   pct_prueba |   lb_prueba | meses_buenos   |
|:---------------------------------------------------|:------------------------|:-----------------------|------------:|--------------:|-----------:|-------------:|------------:|:---------------|
| E8 contra-tendencia: impulso >2 ATR se devuelve    | sin filtro              | Londres+NY (12-16 UTC) |        2300 |          55.3 |       1309 |         54.2 |        51.9 | 10/11          |
| E7 contra-tendencia: muy lejos de EMA20 (>2.5 ATR) | sin filtro              | Tokio (0-6 UTC)        |        2575 |          55.2 |       1466 |         49.9 |        47.8 | 9/11           |
| E7 contra-tendencia: muy lejos de EMA20 (>2.5 ATR) | sin filtro              | Londres+NY (12-16 UTC) |        1447 |          54.8 |        876 |         53.8 |        51.0 | 10/11          |
| E7 contra-tendencia: muy lejos de EMA20 (>2.5 ATR) | sin filtro              | todo el día (6-20 UTC) |        5184 |          53.5 |       2845 |         52.5 |        51.0 | 10/11          |
| E7 contra-tendencia: muy lejos de EMA20 (>2.5 ATR) | sin filtro              | Londres (7-12 UTC)     |        1841 |          53.1 |       1000 |         51.9 |        49.3 | 9/11           |
| E8 contra-tendencia: impulso >2 ATR se devuelve    | sin filtro              | todo el día (6-20 UTC) |        7620 |          53.1 |       4155 |         52.4 |        51.1 | 11/11          |
| E8 contra-tendencia: impulso >2 ATR se devuelve    | sin filtro              | Londres (7-12 UTC)     |        2736 |          52.6 |       1504 |         50.5 |        48.4 | 8/11           |
| E7 contra-tendencia: muy lejos de EMA20 (>2.5 ATR) | sin filtro              | NY tarde (16-20 UTC)   |        1451 |          52.5 |        732 |         52.0 |        49.0 | 8/11           |
| E8 contra-tendencia: impulso >2 ATR se devuelve    | sin filtro              | Tokio (0-6 UTC)        |        3916 |          51.5 |       2064 |         49.6 |        47.8 | 7/11           |
| E2 toca EMA20 y cierra del lado de la tendencia    | a favor de tendencia 5m | NY tarde (16-20 UTC)   |        1872 |          50.6 |        888 |         45.9 |        43.2 | 5/11           |
| E2 toca EMA20 y cierra del lado de la tendencia    | sin filtro              | NY tarde (16-20 UTC)   |        1872 |          50.6 |        888 |         45.9 |        43.2 | 5/11           |
| E8 contra-tendencia: impulso >2 ATR se devuelve    | sin filtro              | NY tarde (16-20 UTC)   |        1801 |          50.1 |        961 |         53.0 |        50.3 | 8/11           |
| E2 toca EMA20 y cierra del lado de la tendencia    | a favor de 5m y 1h      | NY tarde (16-20 UTC)   |        1031 |          49.7 |        497 |         44.7 |        41.0 | 4/11           |
| E2 toca EMA20 y cierra del lado de la tendencia    | a favor de tendencia 1h | NY tarde (16-20 UTC)   |        1031 |          49.7 |        497 |         44.7 |        41.0 | 4/11           |
| E6 3 velas seguidas del mismo color                | a favor de tendencia 1h | Londres (7-12 UTC)     |        3953 |          49.4 |       2105 |         47.5 |        45.7 | 4/11           |

## Referencia: la regla 🌊 que está en el app (E1, a favor de 5m, todo el día)

| entrada                                          | filtro     | sesion                 |   n_entreno |   pct_entreno |   n_prueba |   pct_prueba |   lb_prueba | meses_buenos   |
|:-------------------------------------------------|:-----------|:-----------------------|------------:|--------------:|-----------:|-------------:|------------:|:---------------|
| E1 retroceso a EMA20 + vela a favor (la del app) | sin filtro | todo el día (6-20 UTC) |        5030 |          47.1 |       2393 |         48.2 |        46.5 | 2/11           |