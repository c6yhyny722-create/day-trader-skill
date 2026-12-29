# RSI(2) de Connors en 1h con stop: resultado frente a la apuesta (29/12/2026)

Apuesta escrita antes en `APUESTA.md`. Velas 1h de Bitstamp 2020-dic 2026, costes de siempre.
Único arreglo tras la primera ejecución: saltar las velas con ATR = 0 (velas planas de datos viejos,
donde el riesgo no se puede medir); no cambia ninguna regla.

| Versión | 5 mon. 2020-23 | 5 mon. 2023-26 | Coste ×2 2020-23 | Coste ×2 2023-26 | 9 nuevas 2020-23 | 9 nuevas 2023-26 |
|---|---|---|---|---|---|---|
| Solo compras | -0,012 R (2.766 ops) | -0,065 (2.837) | -0,089 | -0,141 | -0,076 | -0,053 |
| Compras y ventas | -0,039 | -0,065 | -0,121 | -0,142 | -0,045 | -0,041 |

Gana unas 6 de cada 10 operaciones y dura unas 4 horas, pero pierde en las 6 casillas.

## Veredicto: ❌ descartado

- En 1h el movimiento que recoge es muy pequeño y las comisiones se lo comen: cada operación paga
  cerca de 0,08 R en costes; al doblarlos el resultado cae otro tanto, así que antes de costes apenas
  ganaría +0,01 o +0,02 R.
- En velas diarias (expertos-2026-12-29) sí ganaba en las 5 monedas: el RSI(2) solo tiene sentido
  donde el movimiento es grande comparado con los costes. Queda en observación solo en diario.
