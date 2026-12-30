# Propuestas de la revisión externa: resultado frente a la apuesta (30/12/2026)

Apuesta escrita antes en `APUESTA.md`. Mismos datos (Bitstamp 2020-dic 2026) y mismo simulador.

## 1. Ideas de entrada y stop: ninguna pasa ❌

Mejora del R medio por operación frente a la regla (positivo = mejor).

| Idea | 5 mon. 20-23 | 5 mon. 23-26 | Coste ×2 20-23 | Coste ×2 23-26 | 9 nuevas 20-23 | 9 nuevas 23-26 | Veredicto |
|---|---|---|---|---|---|---|---|
| Dos cierres fuera del canal | +0,020 | -0,030 | +0,026 | -0,034 | +0,015 | -0,024 | ❌ mejora en 2020-2023, empeora en 2023-2026 |
| EMA 50 de 4h avanzando 3 pasos | -0,051 | -0,028 | -0,062 | -0,028 | -0,011 | +0,010 | ❌ |
| Stop en el último giro | -0,020 | -0,020 | -0,022 | -0,021 | -0,010 | -0,016 | ❌ empeora en las 6 |
| Distancia mínima del stop (10 × diferencial) | -0,009 | -0,003 | -0,008 | 0,000 | +0,005 | +0,001 | ❌ casi no cambia nada |

Una vez más, el stop de 10 velas gana a otra forma de poner el stop.

## 2. Tamaño: la versión prudente (0,5-1 %) pasa ✅, pero no aporta sobre la calma sola

Ganancia total en % de la cuenta / caída máxima en % (cociente).

| Casilla | Regla 1 % | Calma 1 % | Calma, riesgo 0,5-1 % | Mezcla 0,5-2 % |
|---|---|---|---|---|
| 5 monedas 2020-2023 | +48 / 28 (1,74) | +48 / 29 (1,66) | +50 / 27 (1,82) | +82 / 40 (2,08) |
| 5 monedas 2023-2026 | +129 / 35 (3,70) | +156 / 20 (7,63) | +151 / 20 (7,57) | +220 / 25 (8,70) |
| Coste doble 2020-2023 | +30 / 33 (0,92) | +35 / 32 (1,11) | +38 / 31 (1,23) | +64 / 44 (1,47) |
| Coste doble 2023-2026 | +80 / 38 (2,14) | +121 / 22 (5,42) | +116 / 22 (5,34) | +174 / 27 (6,35) |
| 9 nuevas 2020-2023 | -8 / 105 (-0,08) | +75 / 80 (0,93) | +74 / 79 (0,94) | +120 / 96 (1,24) |
| 9 nuevas 2023-2026 | -96 / 138 (-0,70) | -14 / 120 (-0,12) | -15 / 119 (-0,12) | +38 / 152 (0,25) |

- La versión 0,5-1 % cumple la apuesta: mejor cociente que la regla en las 6 casillas y menos caída
  en las 6. Pero da casi lo mismo que la calma con 1 % fijo: **lo que funciona es no operar los días
  agitados**; bajar el tamaño entre 0,5 y 1 % apenas cambia nada.
- El techo del 2 % sigue dando el mejor cociente en las 6 casillas, a cambio de más caída (hasta 40 %
  frente a 28 % en 2020-2023). Es una elección de riesgo, no de método.

## 3. Por qué la regla no gana en las 9 monedas nuevas

R medio antes y después de costes:

| Grupo | Lado | 2020-2023 antes → después | 2023-2026 antes → después |
|---|---|---|---|
| 5 monedas | Compras | +0,140 → +0,112 | +0,157 → +0,122 |
| 5 monedas | Ventas | +0,036 → +0,007 | +0,129 → +0,085 |
| 9 nuevas | Compras | +0,021 → -0,012 | -0,042 → -0,070 |
| 9 nuevas | Ventas | +0,020 → -0,006 | +0,023 → -0,014 |

- Los costes son parecidos en los dos grupos (unos 0,03 R por operación).
- La diferencia está **antes de costes**: en las nuevas, las rupturas casi no tienen ventaja (+0,02 R
  frente a +0,14 R). Los costes solo terminan de quitar ese poco.
- Está concentrado: UNI (-0,23 y -0,08), DOT (-0,15 y -0,05) y LTC en 2023-2026 (-0,22) pierden mucho;
  AVAX (+0,17 y +0,08) y LINK (+0,01 y +0,05) ganan.
- Conclusión: no es un fallo de costes ni de cálculo. La ruptura de 1h funciona en unas monedas y no
  en otras. Con el filtro de calma, las 9 nuevas pasan de -8 % a +75 % en 2020-2023.

## 4. Comprobaciones de método pedidas

| Punto | Comprobación | Resultado |
|---|---|---|
| Mirada al futuro en 4h | `cripto.contexto` usa la última vela de 4h anterior a la que contiene la vela de 1h | ✅ Sin mirada al futuro. Es algo prudente: la última hora de cada bloque usa el bloque anterior |
| Zona de 0,5R | Se mira al cierre de la señal y otra vez con la apertura de entrada (`simular`) | ✅ La alerta y el simulador usan la misma R (cierre - stop) |
| Saltos de precio en el stop | Si la vela abre más allá del stop, sale a la apertura, con deslizamiento | ✅ |
| Operaciones abiertas al final | No se cuentan | ✅ |
| Cuaderno: +11,4 y -8,4 frente a +2,9 | Valores exactos: +11,350 y -8,429 = +2,921 | ✅ Es redondeo |
| «4 de 6» y «6 de 6» de la mezcla | 4 de 6: mejor cociente de las cuatro formas. 6 de 6: mejor que la regla sola | ✅ Comparan con cosas distintas |
| Coste de vender en corto | Se usan precios de contado con el mismo coste que en compras | ⚠️ Pendiente: un corto real en Bitstamp no existe; habría que medir el coste del instrumento real (futuros o CFD) |
| Monedas que dejaron de cotizar | Las 9 nuevas siguen cotizando hoy | ⚠️ Hay sesgo de supervivencia también en cripto |
