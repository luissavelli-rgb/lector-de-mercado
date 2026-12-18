# Las 4 estrategias con MARGEN (forex) vs. binarias

300 días de velas de 1 min (Dukascopy), 7 mercados. Mismas entradas que la app. Entreno = primeros 2/3 (hasta 10 Sep 2026), comprobación = último 1/3 (no se usó para elegir).

- **Margen:** stop y objetivo en ATR de 5 min, salida por tiempo opcional, todo cerrado a las 4:55 p.m. NY (sin swap). Spread pagado una vez: EUR/USD y AUD/USD 1,5 pip, GBP/USD y USD/CAD 2 pips, USD/JPY 0,015, EUR/JPY 0,02, oro 0,50. Si el mismo minuto toca stop y objetivo, cuenta el stop.
- **Binaria:** se arriesga 1 y se gana 0.83 (empate = pérdida). Equilibrio 54.6%.
- **R promedio** = ganancia por cada unidad arriesgada (1 R = lo que se pierde en el stop / el monto de la binaria). **PF** = ganado ÷ perdido. **Caída** = peor bajada desde un máximo, en R.

Spread medio de cada mercado medido en ATR de 5 min (cuánto se come antes de empezar): AUD/USD 0.49, EUR/JPY 0.36, EUR/USD 0.41, GBP/USD 0.40, Oro (XAU/USD) 0.09, USD/CAD 0.50, USD/JPY 0.37.

## ⏰ Horarios

Mejores 5 en el entreno (R promedio): S4/TNone/dia +0.063, S2/TNone/dia +0.044, S3/TNone/dia +0.034, S4/T3/dia +0.022, S4/T6/dia +0.015

| Forma | Entreno ops | Entreno R prom | Prueba ops | Prueba acierto | Prueba PF | Prueba R prom | Prueba total R | Prueba peor caída |
|---|---|---|---|---|---|---|---|---|
| Binaria (como hoy) | 1856 | +0.163 | 935 | 64.0% | 1.47 | +0.170 | +159 | 10 |
| Margen elegido: stop 4, objetivo None, salida dia | 1856 | +0.063 | 935 | 43.0% | 1.13 | +0.060 | +56 | 37 |
|   …el mismo sin spread | 1856 | +0.149 | 935 | 45.8% | 1.33 | +0.140 | +131 | 27 |
| Margen simple: stop 1, objetivo 1, salida al vencimiento | 1856 | -0.191 | 935 | 48.9% | 0.61 | -0.193 | -181 | 189 |

## ⚡ Vela gigante

Mejores 5 en el entreno (R promedio): S4/T2/240 -0.080, S4/T2/2xvenc -0.081, S4/T2/60 -0.081, S4/T6/venc -0.082, S4/T2/dia -0.083

| Forma | Entreno ops | Entreno R prom | Prueba ops | Prueba acierto | Prueba PF | Prueba R prom | Prueba total R | Prueba peor caída |
|---|---|---|---|---|---|---|---|---|
| Binaria (como hoy) | 735 | +0.033 | 329 | 59.0% | 1.19 | +0.079 | +26 | 15 |
| Margen elegido: stop 4, objetivo 2, salida 240 | 735 | -0.080 | 329 | 66.3% | 0.70 | -0.106 | -35 | 38 |
|   …el mismo sin spread | 735 | +0.049 | 329 | 66.6% | 1.08 | +0.023 | +8 | 16 |
| Margen simple: stop 1, objetivo 1, salida al vencimiento | 735 | -0.460 | 329 | 45.9% | 0.33 | -0.519 | -171 | 171 |

## 🔄 Rebote 15m

Mejores 5 en el entreno (R promedio): S4/TNone/dia -0.026, S3/TNone/dia -0.028, S4/T6/240 -0.039, S4/TNone/240 -0.041, S4/T4/240 -0.041

| Forma | Entreno ops | Entreno R prom | Prueba ops | Prueba acierto | Prueba PF | Prueba R prom | Prueba total R | Prueba peor caída |
|---|---|---|---|---|---|---|---|---|
| Binaria (como hoy) | 2593 | +0.018 | 1480 | 54.8% | 1.01 | +0.003 | +4 | 73 |
| Margen elegido: stop 4, objetivo None, salida dia | 2593 | -0.026 | 1480 | 42.6% | 0.93 | -0.036 | -53 | 123 |
|   …el mismo sin spread | 2593 | +0.062 | 1480 | 44.3% | 1.12 | +0.054 | +79 | 71 |
| Margen simple: stop 1, objetivo 1, salida al vencimiento | 2593 | -0.304 | 1480 | 48.3% | 0.48 | -0.310 | -459 | 460 |

## 🧲 Rebote 30m

Mejores 5 en el entreno (R promedio): S1.5/TNone/dia +0.044, S3/TNone/dia +0.030, S4/TNone/dia +0.022, S3/T6/240 +0.017, S3/TNone/240 +0.010

| Forma | Entreno ops | Entreno R prom | Prueba ops | Prueba acierto | Prueba PF | Prueba R prom | Prueba total R | Prueba peor caída |
|---|---|---|---|---|---|---|---|---|
| Binaria (como hoy) | 929 | +0.078 | 447 | 56.2% | 1.06 | +0.028 | +12 | 21 |
| Margen elegido: stop 1.5, objetivo None, salida dia | 929 | +0.044 | 447 | 26.2% | 0.89 | -0.095 | -42 | 115 |
|   …el mismo sin spread | 929 | +0.263 | 447 | 26.6% | 1.17 | +0.121 | +54 | 64 |
| Margen simple: stop 1, objetivo 1, salida al vencimiento | 929 | -0.236 | 447 | 53.5% | 0.61 | -0.227 | -101 | 104 |

## Resumen (comprobación, último 1/3)

| Estrategia | Binaria R prom | Binaria PF | Binaria caída | Margen R prom | Margen PF | Margen caída |
|---|---|---|---|---|---|---|
| ⏰ Horarios | +0.170 | 1.47 | 10 | +0.060 | 1.13 | 37 |
| ⚡ Vela gigante | +0.079 | 1.19 | 15 | -0.106 | 0.70 | 38 |
| 🔄 Rebote 15m | +0.003 | 1.01 | 73 | -0.036 | 0.93 | 123 |
| 🧲 Rebote 30m | +0.028 | 1.06 | 21 | -0.095 | 0.89 | 115 |
| **Las 4 juntas** (3191 ops) | +0.063 | 1.15 | 39 | -0.023 | 0.96 | 187 |

Por mercado (comprobación, margen elegido vs binaria, R promedio):

| Mercado | Ops | Binaria | Margen |
|---|---|---|---|
| USD/JPY | 679 | +0.078 | -0.109 |
| Oro (XAU/USD) | 538 | +0.088 | +0.093 |
| EUR/USD | 393 | +0.076 | +0.039 |
| GBP/USD | 386 | +0.019 | -0.084 |
| USD/CAD | 442 | +0.064 | -0.104 |
| AUD/USD | 422 | +0.036 | -0.032 |
| EUR/JPY | 331 | +0.062 | +0.079 |
