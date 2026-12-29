# Ideas de expertos reconocidos: resultado frente a la apuesta (29/12/2026)

Apuesta escrita antes en `APUESTA.md` (commit anterior), con las fuentes de cada idea. Velas 1h y
diarias de Bitstamp (2020-dic 2026) y funding de Binance (perpetuos USDT, desde 2020). Tramos:
2020-nov 2023 (nunca usado) y dic 2023-dic 2026. Mismas señales, costes y simulador de siempre.

## Filtros sobre nuestra regla (mejora del R medio frente a la regla en las mismas operaciones)

| Idea (fuente) | 5 mon. antes | 5 mon. estudio | Coste ×2 antes | Coste ×2 estudio | 9 nuevas antes | 9 nuevas estudio | Encima de la calma | Veredicto |
|---|---|---|---|---|---|---|---|---|
| ADX > 20 en 1h (Wilder) | +0,045 | -0,026 | +0,056 | -0,021 | -0,025 | -0,014 | 2 de 6 | ❌ |
| ADX > 20 en 4h (Wilder, Elder) | +0,053 | -0,044 | +0,060 | -0,039 | -0,016 | -0,020 | 2 de 6 | ❌ |
| Volumen > 1,5 veces la media (O'Neil, Minervini) | +0,029 | -0,007 | +0,021 | -0,005 | +0,020 | +0,002 | 2 de 6 | ❌ |
| Sin fin de semana | +0,001 | -0,014 | -0,001 | -0,003 | +0,020 | +0,024 | 3 de 6 | ❌ |
| Momento a 30 días (Moskowitz y otros) | +0,072 | +0,035 | +0,069 | +0,040 | -0,005 | +0,028 | 5 de 6 | 👀 falla por poco en una casilla |
| Funding no saturado (derivados cripto) | +0,005 | +0,030 | +0,007 | +0,031 | +0,003 | +0,004 | 4 de 6 | 👀 pasa solo, no encima de la calma |

## Riesgo según la volatilidad (Moreira y Muir, 2017): ✅ PASA

Mismas operaciones y mismo riesgo medio; más riesgo los días tranquilos y menos los agitados
(entre 0,5 y 2 veces el normal).

| Grupo y tramo | R total sin ajustar | R total con el ajuste | Caída máxima sin / con |
|---|---|---|---|
| 5 monedas, 2020-2023 | +48,5 | **+70,9** | 20,1 / 18,3 |
| 5 monedas, 2023-2026 | +128,5 | **+191,2** | 24,0 / 22,3 |
| Coste doble, 2020-2023 | +30,4 | +52,7 | 26,0 / 20,7 |
| Coste doble, 2023-2026 | +80,3 | +140,8 | 25,0 / 23,5 |
| 9 nuevas, 2020-2023 | -8,1 | **+57,3** | 69,2 / 53,5 |
| 9 nuevas, 2023-2026 | -95,9 | -10,4 | 153,7 / 102,9 |

Más ganancia y menos caída en las 6 casillas. Es la misma idea que el filtro de calma (la regla
funciona peor con mucha volatilidad) llevada al tamaño de la posición. Ojo: algunos días el riesgo
llegaría al 2 % por operación; habría que fijar un máximo que el usuario acepte.

## Sistemas diarios completos

| Sistema (fuente) | 5 mon. antes | 5 mon. estudio | Coste ×2 | 9 nuevas antes | 9 nuevas estudio | Veredicto |
|---|---|---|---|---|---|---|
| Tortugas 55/20 (Curtis Faith) | +1,50 R (76 ops) | +0,74 R (72) | +1,49 / +0,73 | -0,02 R | -0,10 R | ❌ solo funciona en las 5 |
| RSI(2) de Connors, solo compras | +2,0 % por op (89) | +0,5 % (121) | +1,9 / +0,4 % | 0,0 % (109) | +1,0 % (179) | 👀 falla por un pelo en una casilla |

## Lectura

- **La idea ganadora es ajustar el riesgo a la volatilidad.** Pasa en todo, encaja con el filtro de
  calma y va a la revisión del domingo junto a él: hay que decidir entre «saltar los días agitados»,
  «riesgo según volatilidad» o una mezcla, con las garantías de siempre.
- Los clásicos de entrada (ADX, volumen, fin de semana) no ayudan a nuestra ruptura en cripto.
- El momento a 30 días y el funding van en la buena dirección, pero no pasan la apuesta.
- El RSI(2) de Connors podría ser un segundo sistema (compra caídas en tendencia alcista, no se
  parece a nuestra regla); falta probarlo bien en 1h y con stop.
