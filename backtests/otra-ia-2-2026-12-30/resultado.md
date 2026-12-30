# Segunda respuesta de la revisión externa: resultado frente a la apuesta (30/12/2026)

Apuesta escrita antes en `APUESTA.md`. Mismos datos y simulador; financiación de Binance cada 8 h.

## A. Caída con interés compuesto (la otra IA tenía razón)

Las caídas de más del 100 % de los estudios anteriores eran sumas de % sin interés compuesto. Con la
cuenta real (ganancia / caída máxima desde el pico):

| Casilla | Regla 1 % | Calma 1 % | Mezcla 0,5-2 % |
|---|---|---|---|
| 5 monedas 2020-2023 | +61 % / 34 % | +50 % / 24 % | +97 % / 33 % |
| 5 monedas 2023-2026 | +172 % / 33 % | +295 % / 18 % | +553 % / 21 % |
| Coste doble 2020-2023 | +13 % / 40 % | +33 % / 28 % | +64 % / 35 % |
| Coste doble 2023-2026 | +69 % / 35 % | +179 % / 21 % | +317 % / 25 % |
| 9 nuevas 2020-2023 | -47 % / 72 % | +70 % / 58 % | +113 % / 68 % |
| 9 nuevas 2023-2026 | -80 % / 85 % | -44 % / 75 % | -32 % / 83 % |

Las conclusiones no cambian: la calma mejora a la regla en las 6 casillas y la mezcla gana más con
algo más de caída. En las 9 nuevas, la regla sola habría hundido la cuenta.

## B. Tres ideas de entrada: ninguna pasa ❌

Cambio del R medio frente a la regla (entre paréntesis, R antes de costes de la idea).

| Idea | 5 mon. 20-23 | 5 mon. 23-26 | Coste ×2 20-23 | Coste ×2 23-26 | 9 nuevas 20-23 | 9 nuevas 23-26 |
|---|---|---|---|---|---|---|
| Cierre en el 20 % extremo de la vela | -0,002 | -0,022 | -0,001 | -0,019 | **+0,049** (+0,070) | **+0,026** (+0,019) |
| Canal con pendiente | -0,014 | -0,053 | -0,012 | -0,056 | +0,023 | -0,007 |
| Ruptura también frente a BTC | -0,034 | -0,010 | -0,035 | -0,019 | +0,001 | -0,012 |

El cierre en el extremo es la única que ayuda a las 9 nuevas (en los dos periodos), pero empeora las
5 operables. 👀 Se apunta para el problema de las monedas nuevas, no para nuestra regla.

## C. Riesgo 0,5-1,25 % con límite conjunto del 2 %: no pasa ❌

| Casilla | Calma 1 % con límite | Calma 0,5-1,25 % con límite |
|---|---|---|
| 5 monedas 2020-2023 | +44 % / 20 % (2,15) | +54 % / 19 % (2,87) |
| 5 monedas 2023-2026 | +32 % / 18 % (1,71) | +27 % / 19 % (1,41) |
| Coste doble 2020-2023 | +34 % / 23 % (1,48) | +43 % / 22 % (2,02) |
| Coste doble 2023-2026 | +6 % / 22 % (0,27) | +2 % / 23 % (0,07) |
| 9 nuevas 2020-2023 | +72 % / 36 % (2,03) | +62 % / 40 % (1,57) |
| 9 nuevas 2023-2026 | -18 % / 35 % (-0,51) | -9 % / 32 % (-0,27) |

Mejor cociente solo en 3 de 6 casillas. Aviso importante: **el límite del 2 % de riesgo abierto
quita mucha ganancia** en 2023-2026 (5 monedas: +32 % frente a +295 % sin límite), porque deja
fuera señales que llegan cuando ya hay dos operaciones abiertas. Si se pone un límite, tiene que ser
más alto.

## D. Financiación de los perpetuos (coste real de tener la posición abierta)

R medio por operación sin financiación y lo que añade la financiación (+ cobra, - paga).

| Casilla | Compras: sin → financiación | Ventas: sin → financiación |
|---|---|---|
| 5 monedas 2020-2023 | +0,112 → -0,038 | +0,007 → +0,012 |
| 5 monedas 2023-2026 | +0,122 → -0,020 | +0,085 → +0,007 |
| 9 nuevas 2020-2023 | -0,012 → -0,028 | -0,006 → +0,007 |
| 9 nuevas 2023-2026 | -0,070 → -0,015 | -0,014 → +0,004 |

- En perpetuos, **las compras pagan** unos 0,02-0,04 R por operación y **las ventas cobran** algo
  (0,004-0,012 R), porque casi siempre la tasa es positiva.
- En las 5 monedas, compras y ventas siguen ganando después de la financiación (compras 2023-2026:
  +0,102; ventas: +0,092).
- En contado (Bitstamp) las compras no pagan financiación; los cortos solo se pueden hacer en
  derivados. Falta la diferencia de precio entre perpetuo y contado (no evaluable con estos datos).

## E. Selección de monedas por liquidez

No se prueba aún: hace falta el universo histórico de Bitstamp, con las monedas que dejaron de
cotizar. Queda pendiente.
