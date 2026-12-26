# Candidatas vivas en años nunca usados: 2020 a noviembre de 2023 (26/12/2026)

Velas 1h de Bitstamp anteriores al 03/12/2023 (SOL desde ago-2022, DOGE desde dic-2022). El filtro de
calma necesita un año previo de velas diarias, así que en ese tramo solo cubre 2021-2023; cada filtro
se compara con la regla en las mismas operaciones donde se puede calcular («misma base»).

## R medio por operación en 2020-nov 2023

| Filtro | 5 operables (misma base) | Coste doble | 9 nuevas (misma base) | Operaciones quitadas | Veredicto |
|---|---|---|---|---|---|
| Squeeze Momentum a favor | +0,045 (base +0,061) | +0,006 (base +0,024) | -0,009 (base -0,011) | En las 5 ganaban +0,359 | ❌ falla: en 2020-2023 quita operaciones buenas |
| Hull 55 con pendiente a favor | +0,064 (base +0,061) | +0,026 (base +0,024) | +0,001 (base -0,011) | Nuevas: -0,187 | 🟡 sigue, pero mejora muy poco |
| **Calma de cada moneda** | **+0,084** (base +0,079) | **+0,058** (base +0,049) | **+0,064** (base -0,014) | **Nuevas: -0,323** (247 ops) | ✅ pasa en los 3 grupos |
| Calma de BTC | +0,080 (base +0,089) | +0,040 (base +0,052) | +0,038 (base -0,007) | En las 5 ganaban +0,125 | ❌ falla en las 5 |

En el tramo donde se encontraron (dic 2023-dic 2026), las cuatro mejoran, como ya se sabía; la calma
de cada moneda es la que más: 5 monedas +0,184 frente a +0,109, coste doble +0,144 frente a +0,069 y
9 nuevas +0,007 frente a -0,029.

## Lectura

- **El filtro de calma de cada moneda es la única candidata que aguanta en años que no se usaron.**
  En las 5 monedas la mejora es pequeña (+0,005 R), pero en las 9 nuevas es grande: las operaciones
  que quita perdían -0,323 R. Sigue como candidata principal para la revisión del domingo.
- El Squeeze queda descartado. La Hull se mantiene en observación: mejora, pero tan poco que no
  compensa complicar la regla.
- La calma de BTC (la versión original de la cola del 02/12) falla en las 5 monedas antes de 2023:
  mejor medir la volatilidad de cada moneda.
