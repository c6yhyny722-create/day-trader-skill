# Indicadores del gráfico de TradingView · 15/12/2026

Solo simulación. Nada se ha instalado en la regla ni se ha tocado el gráfico, las alertas o los scripts.

Velas de 1h de Bitstamp, 3 años (dic-2023 a dic-2026), BTC, ETH, SOL, DOGE y XLM. Entrada en la
apertura de la vela siguiente, costes 0,06 % por lado (y al doble). Periodos: año 1 (dic-2023/nov-2024),
año 2 (dic-2024/nov-2025), año 3 (dic-2025/hoy). Código: `estudio.py`; números completos: `resultado.json`.

## Resumen

| Indicador | Resultado medio por operación | ¿Supera al azar? | Veredicto |
|---|---|---|---|
| Pro Scalper v9.0 | -0,064 R (2.009 ops, margen -0,11 a -0,01) | 91 % (el azar pierde más: -0,11 R) | 🔴 RUIDO: pierde |
| Volumatic VIDYA (sola) | +0,15 % (1.875 ops, margen -0,33 a +0,75) | 96 % | 🔴 RUIDO para operar sola |
| Volumatic VIDYA (filtro de nuestra regla) | +0,107 R frente a +0,119 R | 26 % | ❌ no mejora la regla |
| Bull Market Support Band (filtro) | +0,060 R frente a +0,119 R | 7 % | ❌ empeora la regla |
| ProScalper | NO EVALUABLE | - | NO EVALUABLE |

## 1. Pro Scalper v9.0 [MTF Dashboard | Premium]

Código abierto (estrategia). Puntuación 0-7, retroceso a la EMA 21, sesiones de Londres y Nueva York,
stop en el extremo de 8 velas (entre 0,5 y 2,5 ATR), salidas 50 % en 1R, 25 % en 2R, 25 % en 3R y stop
que sigue al precio tras 1R. Hecho para oro y divisas en 5-15 minutos; aquí, en 1h como su gráfico.

| Prueba | Ops | R medio | Año 1 | Año 2 | Año 3 |
|---|---|---|---|---|---|
| Ajustes del script | 2.009 | -0,064 | -0,033 | -0,045 | -0,110 |
| Costes al doble | 2.009 | -0,178 | -0,154 | -0,144 | -0,233 |
| Puntuación 4 | 3.566 | -0,078 | | | |
| Puntuación 6 | 650 | +0,014 (margen -0,07 a +0,10) | +0,071 | +0,006 | -0,031 |
| Stop 6 / 10 velas | 2.030 / 1.978 | -0,071 / -0,039 | | | |
| Seguimiento 1,0 / 1,5 ATR | 2.014 / 1.989 | -0,065 / -0,063 | | | |
| Sin filtro de sesiones | 3.440 | -0,069 | | | |

Pierde en los 3 años y en las 5 monedas (BTC -0,11, ETH -0,03, SOL -0,11, DOGE -0,05, XLM -0,02).
Acierta el 49 %, pero la salida en 1R recorta las ganancias. Entrar al azar con las mismas salidas da
-0,11 R: el indicador es algo mejor que el azar, pero sigue perdiendo dinero. La «puntuación 6» no
pierde, pero el margen incluye el cero y el año 3 es negativo.

## 2. Volumatic VIDYA [BigBeluga]

Código abierto. Línea VIDYA ± 2 ATR(200): COMPRA cuando el cierre cruza la banda de arriba, VENTA
cuando cruza la de abajo. Sola: siempre dentro, gira en cada cambio.

| Prueba | Ops | Media por operación | Año 1 | Año 2 | Año 3 |
|---|---|---|---|---|---|
| Ajustes del script | 1.875 | +0,15 % | +1,01 % | -0,21 % | -0,33 % |
| Costes al doble | 1.875 | +0,03 % | +0,89 % | -0,33 % | -0,45 % |
| Solo compras | 939 | +0,44 % | +2,56 % | -0,40 % | -0,77 % |
| Vecinos (largo 8/12, momento 15/25, banda 1,5/2,5) | 1.444-2.395 | +0,09 % a +0,35 % | todos + | todos - | todos - |

Todo lo ganado viene del año 1, y sobre todo de XLM (+1,11 % por operación). En BTC, ETH y SOL pierde.
Los años 2 y 3 pierden con todos los ajustes. Supera al azar en el 96 %, pero el margen incluye el cero.

Como filtro de nuestra regla (solo operar si VIDYA va a favor): +0,107 R frente a +0,119 R; las
operaciones que quita ganan +0,188 R. Peor con todos los vecinos y con costes al doble. En las 9 monedas
nuevas sí ayuda (0,000 frente a -0,021 R; mejora en 8 de 9), pero no pasa en las 5 monedas operables.

## 3. Bull Market Support Band (filtro)

Media simple de 20 semanas y exponencial de 21 semanas, con la última semana cerrada. Tres formas:
cierre semanal por encima de toda la banda (estricto), por encima de su parte baja (suave) y precio de
1h frente a la banda (precio). Vecinos 15/16 y 25/26 semanas.

| Filtro | Ops | R medio | Quitadas | Supera al azar |
|---|---|---|---|---|
| Sin filtro (nuestra regla) | 1.180 | +0,119 | | |
| Estricto 20/21 | 607 | +0,060 | +0,183 | 7 % |
| Suave 20/21 | 670 | +0,081 | +0,170 | 15 % |
| Precio 20/21 | 715 | +0,105 | +0,142 | 34 % |
| Los 9 ajustes | 593-745 | +0,047 a +0,114 | todas mejores | 4-43 % |

Empeora la regla con todos los ajustes, con costes al doble y en las 9 monedas nuevas (-0,020 a -0,046
frente a -0,021). Las operaciones «contra la banda» son de las mejores de la regla: no conviene quitarlas.

## 4. ProScalper

3.234 líneas, más de 200 ajustes, hecho para velas de 1 minuto. No dibuja sus entradas: solo da avisos
internos. Pasarlo a Python sin errores no es fiable y ejecutarlo en TradingView con las entradas a la
vista gastaría casi toda la cuota. NO EVALUABLE.

## Conclusión

Ninguno de los indicadores probados mejora nuestra regla ni gana por sí solo después de costes. Sirven
como mucho para mirar el gráfico. La regla «ruptura 20 + contexto 4h» sigue igual.
