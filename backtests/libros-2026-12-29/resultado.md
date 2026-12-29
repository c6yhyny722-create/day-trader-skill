# Ideas de libros: resultado frente a la apuesta (29/12/2026)

Apuesta escrita antes en `APUESTA.md`. Velas 1h y diarias de Bitstamp 2020-dic 2026.
Arreglo tras la primera ejecución (error, no ajuste): la ruptura de Larry Williams daba el stop por
tocado siempre, porque con velas diarias el mínimo del día siempre está por debajo de la apertura.
Se rehízo con velas de 1h para saber qué pasó antes; las reglas no cambiaron.

| Idea (libro) | 5 mon. 20-23 | 5 mon. 23-26 | Coste ×2 20-23 | Coste ×2 23-26 | 9 nuevas 20-23 | 9 nuevas 23-26 | Veredicto |
|---|---|---|---|---|---|---|---|
| Sopa de tortuga a favor del 4h (Raschke y Connors) | -0,324 R | -0,315 | -0,836 | -0,547 | -0,262 | -0,316 | ❌ stop tan cercano que los costes se lo comen |
| Ruptura de volatilidad de L. Williams (diario, con orden en 1h) | -0,030 | -0,078 | -0,086 | -0,136 | -0,037 | -0,061 | ❌ |
| Eficiencia de Kaufman >= 0,3 (mejora del R medio) | +0,004 | +0,008 | +0,021 | +0,011 | +0,013 | +0,011 | 👀 ver abajo |
| Stop 0,75 veces (mejora frente al actual) | -0,071 | -0,042 | -0,078 | -0,048 | -0,037 | +0,010 | ❌ |
| Stop 1,25 veces | +0,070 | -0,046 | +0,071 | -0,029 | -0,017 | +0,006 | ❌ |
| Stop 1,5 veces | +0,098 | -0,069 | +0,114 | -0,049 | -0,046 | +0,004 | ❌ |

## Eficiencia de Kaufman: pasa la letra de la apuesta, pero no sirve

Mejora el R medio en las 6 casillas (y encima de la calma también en las 6), pero deja solo unas 6 de
cada 10 operaciones y la mejora por operación es muy pequeña (+0,01 R). En la cuenta se gana menos:
5 monedas 2023-2026 +82 R frente a +125 R sin el filtro. 👀 Se apunta, no se propone.

## El stop: lo que dicen las ganadoras (análisis MAE de Sweeney)

Antes de llegar al objetivo, la mitad de las ganadoras va en contra menos de 0,4R; 8 de cada 10,
menos de 0,73R; 19 de cada 20, menos de 0,93R. Un stop más corto (0,75) corta muchas ganadoras y
empeora; uno más ancho mejora en 2020-2023 pero empeora en 2023-2026. **El stop actual (extremo de
10 velas) es el mejor equilibrio**: no hay que tocarlo.

## Lectura

Nada de este grupo mejora la regla. Los libros coinciden con lo que ya hacemos (ruptura a favor de la
tendencia, stop fijo desde el principio, riesgo pequeño, objetivo 2R). Lo que sí ha mejorado el
estudio sale de la gestión del riesgo: calma y riesgo según volatilidad (libros 4 y 33 de la tabla).
