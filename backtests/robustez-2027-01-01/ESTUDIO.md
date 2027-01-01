# Pruebas de fiabilidad de la regla (01/01/2027)

Búsqueda pedida: robots de todo el mundo, abiertos o de pago, que hagan el estudio más fiable.

## Qué se encontró

| Robot o plataforma | Tipo | Conclusión |
|---|---|---|
| Freqtrade | Abierto | Ya es nuestro verificador (ver `robot-abierto-2026-12-31/`) |
| StrategyQuant X, Build Alpha | De pago | Su valor son las pruebas de fiabilidad: Montecarlo, ajustes vecinos (System Parameter Permutation), walk-forward. Las repetimos aquí, gratis y con nuestros datos |
| QuantConnect LEAN | Abierto, con nube de pago | Motor muy bueno, pero sin datos de Bitstamp (Coinbase, Kraken, Bitfinex, Binance) |
| NautilusTrader | Abierto | Sin conexión a Bitstamp |
| Darwinex, Collective2 | Resultados auditados en vivo | Referencia realista: sistemas auditados con un 7-19 % al año y caídas del 20-25 % |
| Bots que prometen ganancias enormes | Varios | Sin resultados auditados: no sirven para un estudio serio |

Lo que más fiabilidad da no es otro robot: son las pruebas de sobreajuste de Bailey y López de Prado
(Sharpe deflactado y PBO), que usan los fondos cuantitativos.

## Prueba hecha (`robustez.py`, resultados en `robustez.json`)

Regla base sin filtro de calma, 105 ajustes vecinos (ruptura 10-50, stop 5-20, EMA 30/50/100), 5
monedas, velas de 1h de Bitstamp, 2020 a 2026, costes reales, R cerrado por día (1 % por operación,
sumando las operaciones solapadas).

| Prueba | Resultado | Lectura |
|---|---|---|
| Ajustes vecinos con ganancia | 89,5 % | ✅ La idea funciona casi con cualquier ajuste |
| Puesto de 20/10/50 | 33 de 105 (Sharpe 0,58; mediana 0,50) | ✅ No se eligió el mejor a posteriori |
| Probabilidad de sobreajuste (PBO, 16 bloques) | 11,7 % | ✅ Baja (por debajo del 50 % es buena señal) |
| Sharpe deflactado, 105 intentos | 0,36 | ⚠️ No llega a 0,95: no hay prueba estadística fuerte |
| Sharpe deflactado, 1000 intentos | 0,18 | ⚠️ Igual, contando todas las ideas del estudio |
| Caída real / Montecarlo p95 | 287 R / 120 R | ⚠️ Las pérdidas vienen juntas (rachas de mercado), no al azar |

Elección año a año (el mejor ajuste de los 2 años anteriores, probado en el siguiente):

| Año | Elegido por datos | R elegido | R de 20/10/50 | R mediana de la rejilla |
|---|---|---|---|---|
| 2022 | 50/20/100 | +60,2 | -66,8 | -27,8 |
| 2023 | 10/20/100 | +245,6 | +72,4 | +60,5 |
| 2024 | 30/20/100 | +77,0 | +144,5 | +91,7 |
| 2025 | 10/20/100 | +174,9 | +281,6 | +192,1 |
| 2026 | 25/10/50 | +47,7 | +126,5 | -29,1 |
| Total | | +605,4 | +558,2 | +287,4 |

## Conclusión

1. La regla no está sobreajustada: funciona en casi todos los ajustes y el PBO es bajo.
2. Pero su ventaja, sola y sin filtro, todavía no es estadísticamente fuerte (Sharpe deflactado bajo).
3. Las pérdidas llegan en rachas: la caída real es más del doble de la que daría el azar. Por eso
   ayudan el filtro de calma y el TSMOM, que reducen la caída en los estudios anteriores.
4. Reajustar cada año no mejora de forma clara a dejar 20/10/50 fijo: no hace falta reoptimizar.
5. El registro de 2027 no cambia. Siguiente paso (candidata, tipo B): pasar estas mismas pruebas a
   «regla con calma» y a «mitad y mitad».

Repetir: `python3 robustez.py CARPETA_CON_FEATHER salida.json` (necesita numpy, pandas y scipy).

## Segunda prueba: las versiones del registro (`robustez2.py`, resultados en `robustez2.json`)

Igual que el cuaderno: una operación a la vez por moneda, filtro de calma (volatilidad de 10 días por
encima del percentil 70 del año anterior: no se entra), TSMOM con su escala 3,6469 y coste del 0,10 %.
Mismos 105 ajustes de la regla, 2020 a 2026. R contado el día en que cierra cada operación.

| Prueba | Regla base 1 % | Regla con calma 1 % | Mitad y mitad |
|---|---|---|---|
| Ganancia al año | 27,2 % | 31,1 % | 29,9 % |
| Sharpe anual (mediana de los 105) | 0,92 (0,56) | 1,09 (0,81) | 1,28 (1,08) |
| Puesto de 20/10/50 | 11 de 105 | 16 de 105 | 10 de 105 |
| Ajustes con ganancia | 83,8 % | 98,1 % | 100 % |
| Probabilidad de sobreajuste (PBO) | 19,2 % | 35,1 % | 29,2 % |
| Sharpe deflactado, 105 intentos | 0,52 | 0,87 | **0,99** ✅ |
| Sharpe deflactado, 1000 intentos | 0,26 | 0,73 | **0,98** ✅ |
| Caída máxima real | 33,8 % | 23,9 % | 25,8 % |
| Caída Montecarlo p95 | 59,9 % | 50,1 % | 41,0 % |

TSMOM solo (sin rejilla): Sharpe 0,80, 23,3 % al año, caída 42,2 %.

Año a año, mitad y mitad (ganancia %): elegido por los 2 años anteriores / 20/10/50 fijo / mediana.

| Año | Elegido | Elegido % | Fijo % | Mediana % |
|---|---|---|---|---|
| 2022 | 30/14/50 | +20,4 | +28,3 | +24,2 |
| 2023 | 20/10/100 | +0,7 | -1,2 | -1,1 |
| 2024 | 25/10/100 | +20,9 | +46,5 | +34,8 |
| 2025 | 20/7/50 | +8,5 | +20,4 | +11,2 |
| 2026 | 30/7/50 | +40,2 | +45,3 | +28,1 |

### Lectura

1. **Mitad y mitad es la única versión que pasa el Sharpe deflactado (0,98 incluso contando 1000
   intentos)**, gana con los 105 ajustes y tiene la caída de Montecarlo más baja. Es la versión con
   más respaldo estadístico del estudio.
2. La regla con calma se queda cerca (0,73 a 0,87); la regla base sola no llega.
3. Dejar 20/10/50 fijo gana a reoptimizar cada año en 4 de 5 años: no hay que reoptimizar.
4. Cautelas: 2020-2026 incluye los años con los que se diseñaron la calma y el TSMOM (por eso se cuentan
   1000 intentos); el TSMOM no tiene rejilla propia; el R se cuenta al cierre, no a mercado cada día.
   La prueba de verdad es 2027, que está congelado y se apunta cada día.
