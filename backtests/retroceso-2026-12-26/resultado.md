# Ruptura tras un retroceso corto: resultado frente a la apuesta (26/12/2026)

Apuesta escrita antes en `APUESTA.md` (guardada en un commit anterior). Velas 1h de Bitstamp hasta
el 15/12/2026; mismas señales, costes y simulador que `backtests/algoritmos-pro-2026-12-25`.
Regla actual: 5 monedas +0,121 R (1.184 ops); coste doble +0,081; 9 nuevas -0,027.

## Versión «grupo» (la moneda en la mitad más débil de su grupo para comprar, más fuerte para vender)

| N días | 5 monedas | Años (base +0,101/+0,133/+0,129) | Coste doble | Gana al azar | 9 nuevas | ¿Pasa? |
|---|---|---|---|---|---|---|
| 2 | +0,203 (560 ops) | +0,152/+0,223/+0,226 | +0,152 | 97 % | -0,038 (peor) | ❌ falla en las nuevas |
| **3** | +0,152 (559) | +0,100/+0,197/+0,154 | +0,106 | **75 %** | -0,008 (mejor) | ❌ no gana bastante al azar |
| 5 | +0,209 (555) | +0,115/+0,276/+0,228 | +0,166 | 98 % | +0,018 (mejor) | ✅ las 4 condiciones |
| 7 | +0,175 (563) | +0,063/+0,275/+0,180 | +0,123 | 87 % | -0,008 (mejor) | (no entraba en la apuesta) |

## Versión «propia» (la moneda bajó en N días para comprar, subió para vender)

Inestable: N = 2 y 3 mejoran las 5 monedas pero empeoran las nuevas (-0,101 / -0,018); N = 5 es
muy mala en todo (-0,056 en las 5, -0,258 en las nuevas). ❌

## Veredicto

**No pasa la apuesta tal como se escribió** (pedía N = 3 y sus vecinos 2 y 5 a la vez). La versión de
5 días cumple las cuatro condiciones por sí sola y la de 3 y 7 van en la misma dirección, pero
elegir ahora la de 5 sería escoger el mejor resultado después de verlo. Queda en 👀 observación:
- se vigila en el cuaderno en directo (¿las señales de las monedas débiles de su grupo ganan más?);
- se podría volver a probar con datos nuevos (velas posteriores al 15/12/2026) dentro de unos meses,
  con N = 5 fijado de antemano.
No cambia la regla.
