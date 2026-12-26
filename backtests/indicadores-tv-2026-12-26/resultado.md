# Indicadores de TradingView aún no probados, sobre nuestra regla (26/12/2026)

Mismas señales, costes y simulador que `backtests/algoritmos-pro-2026-12-25`. Velas 1h de Bitstamp
hasta el 15/12/2026. Las fórmulas se comprobaron contra TradingView (BITSTAMP:BTCUSD 1h, velas del
15/12): Choppiness 36,68 / 41,55 / 42,52, Parabolic SAR 45.062,9 / 43.632,4 / 43.667,0 y
Supertrend 45.574,3, idénticos.

Regla actual: 5 monedas +0,121 R (1.184 ops); coste doble +0,081; 9 nuevas -0,027.

| Indicador (uso) | 5 operables | Coste doble | 9 nuevas | Veredicto |
|---|---|---|---|---|
| Chaikin Money Flow 20 a favor (filtro) | **+0,148 R**, 1.010 ops, mejor en los 3 años; quitadas -0,036 | +0,113 (quitadas -0,106) | -0,042 (peor; quitadas +0,030) | 👀 observación: no pasa el examen |
| Choppiness 14 < 61,8 / 50 / 38,2 (filtro de tendencia) | +0,116 / +0,100 / +0,051 (peor) | peor | -0,028 / -0,009 / +0,010 | ❌ |
| OBV sobre su media 20 a favor | +0,106 (peor) | peor | peor | ❌ |
| Keltner 20, 2 ATR: cierre fuera del canal | +0,087 (peor) | peor | -0,006 (mejor) | ❌ (no pasa en las operables) |
| MFI 14 no agotado | +0,112 (peor) | peor | peor | ❌ |
| Ichimoku 4h: fuera de la nube a favor | +0,106 (peor) | peor | -0,021 | ❌ |
| Stop en Parabolic SAR (0,02/0,2) | +0,100 R, caída 22,9 | +0,054 | -0,045 | ❌ (el stop de 10 velas es mejor) |
| Stop en Supertrend (10, 3) | +0,089 R, caída 23,5 | +0,055 | -0,029 | ❌ |

Patrón que se repite (cierre fuerte, compresión y ahora CMF): lo que confirma la fuerza de la
vela de ruptura mejora las 5 monedas pero no las 9 nuevas. Probablemente es ajuste a esas 5 monedas,
no una ventaja real.
