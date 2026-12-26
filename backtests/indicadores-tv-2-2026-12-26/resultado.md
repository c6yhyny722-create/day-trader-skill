# Segunda tanda de indicadores de TradingView sobre nuestra regla (26/12/2026)

Mismas señales, costes y simulador que `backtests/algoritmos-pro-2026-12-25`. Velas 1h de Bitstamp
hasta el 15/12/2026. Fórmulas comprobadas contra TradingView (BITSTAMP:BTCUSD 1h, vela del 15/12
01:00 UTC): VWAP 44.675,93, Hull 55 44.862,70, Williams %R -60,74, Klinger -5,959 / señal -11,586 y
momento del Squeeze -1.434,11, idénticos.

Regla actual: 5 monedas +0,121 R (1.184 ops); coste doble +0,081; 9 nuevas -0,027.

| Indicador (filtro) | 5 operables | Coste doble | 9 nuevas | Veredicto |
|---|---|---|---|---|
| **Squeeze Momentum a favor** (LazyBear) | +0,135 R (quita 52 que pierden -0,169) | +0,096 (quitadas -0,234) | -0,023 (quitadas -0,094) | 🟡 pequeña candidata: mejora en los 3 grupos, pero quita pocas y el efecto puede ser ruido |
| **Hull MA 55 con pendiente a favor** | +0,128 R (quita 43 que pierden -0,059) | +0,091 (quitadas -0,184) | -0,022 (quitadas -0,139) | 🟡 pequeña candidata (casi lo mismo que el Squeeze) |
| Salida del squeeze (estuvo en squeeze las 6 velas anteriores) | +0,171 R (459 ops) | +0,118 | -0,029 (igual) | 👀 no pasa el examen |
| VWAP del día a favor | +0,127 (quita 11) | +0,087 | -0,033 (peor) | ❌ |
| Elder Ray | +0,134 | +0,089 | -0,037 (peor) | ❌ |
| Klinger por encima de su señal | +0,127 | +0,086 | -0,047 (peor; quitadas +0,088) | ❌ |
| Williams %R no agotado | -0,032 (solo 85 ops: quita casi todo) | peor | peor | ❌ (las rupturas siempre parecen «agotadas»; como el RSI) |

Lectura: lo único que mejora también en las monedas nuevas es no entrar cuando el impulso de corto
plazo va en contra (Squeeze o Hull). El efecto es pequeño (unas 50 operaciones de 1.184) y, con
este tamaño, puede ser suerte. Va a la revisión del domingo como candidata menor, sin prisa.
