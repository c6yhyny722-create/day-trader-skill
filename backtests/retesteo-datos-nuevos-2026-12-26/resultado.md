# Entrada en el retesteo con datos nunca usados (26/12/2026)

La idea salió el 25/12/2026 con velas 1h del 03/12/2023 al 15/12/2026 («estudio»). Aquí se prueba con
velas de Bitstamp **anteriores** (desde 2020; SOL desde ago-2022, DOGE desde dic-2022) y posteriores
al 15/12/2026 (solo 11 días: informativo). También una versión realista: la orden limitada solo se
llena si el precio pasa el nivel un 0,05 % o un 0,1 %.

## 5 monedas operables (R medio por operación)

| Variante | Antes (2020-nov 2023) | Estudio | Coste doble, antes |
|---|---|---|---|
| Regla actual | **+0,061** (954 ops; años -0,081/+0,122/+0,066/+0,097) | +0,108 | +0,024 |
| Retesteo 6 velas | +0,002 | +0,119 | -0,037 |
| Retesteo 12 velas | +0,029 | +0,124 | -0,011 |
| Retesteo 6, llena con 0,05 % | +0,007 | +0,075 | -0,033 |
| Retesteo 12, llena con 0,05 % | +0,015 | +0,099 (peor que la regla) | -0,025 |
| Retesteo 12, llena con 0,1 % | -0,004 | +0,083 | -0,043 |

9 monedas nuevas, antes: regla -0,011; retesteo 12 +0,007; retesteo 6 -0,021; versiones realistas
-0,024 a -0,052.

## Veredicto: ❌ descartada

- En los datos que nunca se usaron, el retesteo **empeora** la regla (+0,029 frente a +0,061).
- Con un llenado realista empeora incluso en el periodo donde se encontró (+0,099 frente a +0,108):
  la mejora del 25/12 venía en buena parte de suponer que la orden se llena con solo tocar el nivel.
- Buena noticia para la regla actual: en 2020-2023, que no se usaron para crearla, sigue ganando
  (+0,061 R, 3 de 4 años en positivo), aunque menos y con un margen que toca el cero. Al doble de
  costes queda en +0,024.
- Después del 15/12/2026: 13 operaciones, -0,338 R (muestra demasiado pequeña para sacar nada).

Lección: probar cada candidata en los años anteriores a 2023-12 antes de llevarla al domingo.
Datos: 60.000 velas 1h por moneda (`cripto.bajar_velas(m, 3600, 60000)`).
