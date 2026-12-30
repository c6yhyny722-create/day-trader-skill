# Registro de reglas para el tramo nuevo de 2027 (escrito el 30/12/2026, antes de empezar)

Del 01/01/2027 00:00 al 31/12/2027 23:59 UTC. Solo simulación: no se envían órdenes.
Nada de esto se cambia durante el año. Lo que se mide se apunta desde el primer día en el cuaderno.

## Reglas congeladas
| Pieza | Regla |
|---|---|
| Monedas | BTC, ETH, SOL, DOGE y XLM (pares en USD de Bitstamp) |
| Velas | 1h cerradas; 4h formadas agrupando las de 1h (la última de 4h cerrada antes del bloque de la vela) |
| Señal de compra | Cierre de 4h > EMA 50 de 4h y cierre de 1h > máximo de las 20 velas anteriores |
| Señal de venta | Cierre de 4h < EMA 50 de 4h y cierre de 1h < mínimo de las 20 velas anteriores |
| Zona | Cierre y apertura de entrada a no más de 0,5R del nivel roto |
| Entrada | Apertura de la vela siguiente, con el deslizamiento de cada moneda |
| Stop | Extremo de las 10 últimas velas de 1h; si la vela abre más allá, sale a la apertura |
| Objetivo | 2R. Si una vela toca stop y objetivo, cuenta el stop |
| Calma | Volatilidad de 10 días cerrados <= percentil 70 de su último año; si no, no se opera ese día |
| Tamaño | Referencia: 1 % fijo. Variante: 1 % × mediana del año / volatilidad, entre 0,5 % y 2 % |
| Operaciones | Una a la vez por moneda, sin límite conjunto |
| Costes | Diferencial y deslizamiento de `cripto.fugas_de` (y el doble como prueba) |

## Qué se compara al final de 2027
1. Regla sin filtro, calma 1 % y mezcla hasta 2 %: ganancia y caída con interés compuesto, y el
   cociente.
2. Intervalo del 95 % de la diferencia calma - regla, con bloques de 14 días.
3. Por moneda y por lado.
La calma se confirma si mejora el cociente de la regla en 2027. Si no, se declara no concluyente.

## Pendiente fuera de este registro
Universo por volumen con monedas retiradas, coste real de los cortos con el instrumento del bróker y
réplica en otro mercado.
