# Apuesta escrita ANTES de mirar (26/12/2026)

Filtro de calma de cada moneda: volatilidad de N días (desviación de los rendimientos diarios, día
anterior cerrado) frente a su percentil P de los últimos L días.

Rejilla: N = 5, 10, 20 días; P = 60, 70, 80; L = 180, 365 días. Y dos formas de usarlo:
«saltar» (no operar si no hay calma) y «medio riesgo» (operar con la mitad de riesgo).

Pasa si la versión actual (N 10, P 70, L 365, saltar) y sus vecinas directas (cambiando solo un
ajuste un paso) mejoran el R medio frente a la regla en las mismas operaciones, en los 3 grupos
(5 monedas, coste doble, 9 nuevas) y en los 2 tramos (2020-nov 2023 y dic 2023-dic 2026). Se
admite una vecina que falle por poco (menos de 0,01 R). No se elige otra versión por ser la mejor:
solo se cambiaría de ajuste si la actual falla y otra zona entera de la rejilla pasa.
