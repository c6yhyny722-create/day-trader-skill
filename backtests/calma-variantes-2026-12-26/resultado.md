# Variantes del filtro de calma de cada moneda: resultado frente a la apuesta (26/12/2026)

Apuesta escrita antes en `APUESTA.md` (commit anterior). 18 ajustes (N días de volatilidad 5/10/20,
percentil 60/70/80, año de referencia 180/365 días) × 2 formas (saltar / medio riesgo), en 3 grupos
y 2 tramos: 2020-nov 2023 (nunca usado; la calma empieza en 2021) y dic 2023-dic 2026.

## La versión actual y sus vecinas (modo saltar; mejora del R medio frente a la regla)

| Ajuste | 5 mon. antes | 5 mon. estudio | Coste doble antes | Coste doble estudio | 9 nuevas antes | 9 nuevas estudio |
|---|---|---|---|---|---|---|
| **10 d · P70 · 365 (actual)** | +0,005 | +0,075 | +0,009 | +0,075 | +0,077 | +0,036 |
| 5 d · P70 · 365 | +0,046 | +0,048 | +0,051 | +0,044 | +0,060 | +0,058 |
| 20 d · P70 · 365 | +0,020 | +0,084 | +0,023 | +0,085 | +0,076 | +0,035 |
| 10 d · P60 · 365 | +0,047 | +0,048 | +0,049 | +0,044 | +0,085 | +0,042 |
| 10 d · P80 · 365 | +0,017 | +0,064 | +0,022 | +0,064 | +0,042 | +0,024 |
| 10 d · P70 · 180 | +0,011 | +0,034 | +0,015 | +0,034 | +0,082 | +0,032 |

**✅ Pasa la apuesta**: la versión actual y sus 5 vecinas mejoran en los 3 grupos y los 2 tramos
(30 de 30 casillas en positivo).

## Lo demás

- **Las 12 versiones con 5 o 10 días mejoran en las 72 casillas.** Con 20 días falla en 2020-2023
  si el percentil es 60 o la referencia es de 180 días (-0,005 a -0,022): ventanas largas, peores.
- La zona de 5-10 días y percentil 60 es la más fuerte y estable (5 d · P60 · 365: 5 monedas
  +0,149 frente a +0,079 antes y +0,167 frente a +0,109 en el estudio; 9 nuevas +0,062 y +0,036).
  Pero quita más operaciones (se queda con 6 de cada 10) y elegirla ahora sería elegir la mejor
  tras mirar: se apunta como ajuste a vigilar, no se cambia el actual.
- «Medio riesgo» mejora siempre, pero menos de la mitad que «saltar»: las operaciones de días
  agitados no aportan nada; mejor no hacerlas.
- Con el ajuste actual la regla queda con unas 7 de cada 10 operaciones y gana más en total
  (estudio, 5 monedas: +157 R frente a +131 R).

## Veredicto

El filtro de calma de cada moneda (10 días, percentil 70 del último año, saltar) es robusto: llega a
la revisión del domingo como candidata principal con todas las pruebas de datos nuevos superadas.
Falta lo de siempre: dos semanas seguidas en ✅ y el cuaderno en directo.
