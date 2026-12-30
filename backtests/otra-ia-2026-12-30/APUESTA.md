# Apuesta escrita ANTES de mirar (30/12/2026)

Propuestas de una revisión externa hecha por otra IA a partir de `backtests/RESUMEN-PARA-OTRA-IA.md`.
Se prueban tal como las escribió; donde faltaba un detalle, se fija aquí antes de mirar.

## Ideas de entrada y stop (cada una por separado, el resto igual que la regla base)

1. **Dos cierres fuera del canal**: tras la señal, la vela de 1h siguiente también debe cerrar más
   allá del mismo nivel roto, con el contexto 4h aún a favor y su cierre dentro de la zona de 0,5R
   (zona con el nivel original). Stop: extremo de las 10 últimas velas hasta la de confirmación,
   incluida. Entrada en la apertura siguiente a la confirmación.
2. **EMA 50 de 4h avanzando**: además, la EMA 50 de 4h debe haber subido (compras) o bajado
   (ventas) en cada uno de los 3 últimos pasos entre cierres de 4h ya cerrados. Un empate la anula.
3. **Stop en el último giro confirmado**: el mínimo (compras) o máximo (ventas) local más reciente
   con 2 velas más altas (o más bajas) a cada lado, con las 5 velas dentro de las 10 últimas. Si no
   hay giro, el stop de la regla. R, zona y objetivo se recalculan con ese stop.
4. **Distancia mínima del stop**: no entrar si la distancia entre la apertura de entrada y el stop es
   menor que 10 veces el diferencial de la moneda. Detalle fijado aquí: no hay diferencial
   histórico con hora, así que se usa el diferencial fijo de cada moneda de `cripto.fugas_de` (el
   normal también en la casilla de coste doble, para que las dos miren las mismas operaciones).

Pasa si mejora el R medio de la regla en las 6 casillas (5 monedas, coste doble, 9 nuevas × 2020-nov
2023 y dic 2023-dic 2026). Las ideas 2 y 4, que son filtros, también deben mejorar encima de la
calma en al menos 5 de 6.

## Tamaño (punto 2 de la revisión)

Tres versiones: regla con 1 % fijo; calma con 1 % fijo; calma con riesgo entre 0,5 % y 1 %
(1 % × mediana del año / volatilidad, con techo 1 %). Se mide ganancia, caída y cociente de cada
casilla. La tercera pasa si su cociente supera al de la regla en las 6 y su caída no es mayor que la
de la regla en al menos 5. Se compara también con la mezcla de techo 2 %.

## Diagnóstico de las 9 monedas nuevas (punto 4)

Por moneda, periodo y lado: operaciones, R antes de costes, coste en R y R después de costes.
Sin aprobar nada: sirve para saber si pierden por costes o porque las rupturas fallan.

No se cambia ningún número después de mirar.
