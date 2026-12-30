# Apuesta escrita ANTES de mirar (30/12/2026)

Segunda respuesta de la revisión externa (otra IA). Se prueba tal como la escribió; los detalles que
faltaban se fijan aquí antes de mirar.

## A. Caída con interés compuesto
La caída de los estudios anteriores suma los % de cada operación (sin interés compuesto), por eso
puede pasar del 100 %. Se rehace con la cuenta real: capital × (1 + riesgo × R) operación a
operación, caída desde el máximo en %. Solo se informa; no se aprueba nada con esto.

## B. Tres ideas de entrada (cada una por separado sobre la regla)
1. **Cierre en el extremo de la vela de ruptura**: compras, (cierre - mínimo) >= 80 % del rango;
   ventas, <= 20 %. Rango cero: fuera.
2. **Canal con pendiente**: compras, máximo y mínimo de las 20 velas anteriores estrictamente mayores
   que los de las 20 anteriores a esas; ventas, estrictamente menores.
3. **Ruptura también frente a BTC**: en cada moneda que no sea BTC, el cociente moneda/BTC (cierres
   de 1h alineados) debe cerrar por encima del máximo de sus 20 cierres anteriores (compras) o por
   debajo del mínimo (ventas). BTC sigue con la regla. Sin cierre alineado: fuera.
Pasa si mejora el R medio en las 6 casillas. Se informa también del R antes de costes en las 9 nuevas.

## C. Tamaño con límite conjunto
Cuenta con todas las monedas del grupo en una sola curva y límite de riesgo abierto del 2 % (suma
del riesgo inicial de las operaciones abiertas). Si una señal no cabe, se reduce al riesgo libre; si
queda por debajo del 0,25 %, se salta.
- Referencia: calma con 1 % fijo.
- Propuesta: calma con riesgo 1 % × mediana/volatilidad, entre 0,5 % y 1,25 %.
La propuesta pasa si su cociente (ganancia/caída, con interés compuesto) supera al de la referencia
en al menos 5 de 6 casillas y su caída no pasa de 1,25 veces la de la referencia en ninguna.

## D. Coste de financiación de los cortos (y de los largos)
Con la financiación histórica de los perpetuos de Binance (cada 8 h): por operación, suma de las
tasas cobradas mientras estuvo abierta (los cortos cobran si la tasa es positiva y pagan si es
negativa), pasada a R. Se informa del R medio de compras y ventas con y sin financiación. No se
modela la diferencia de precio entre perpetuo y contado.

Casillas: 5 monedas, coste doble y 9 nuevas × (2020-nov 2023, dic 2023-dic 2026).
No se cambia ningún número después de mirar.
