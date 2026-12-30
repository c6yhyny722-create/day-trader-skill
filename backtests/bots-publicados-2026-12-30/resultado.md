# Bots publicados: resultado frente a la apuesta (30/12/2026)

Apuesta escrita antes en `APUESTA.md`. Lo primero, con honestidad: los sistemas que más ganan
(Renaissance, Jane Street, los creadores de mercado) no publican su código. Lo publicado con pruebas
serias son tres familias, y se han medido aquí.

## 1. Seguimiento de tendencia diversificado (lo que usan los fondos CTA)

Sharpe neto anual (y caída máxima). Volatilidad objetivo del 10 % por activo; la cartera queda en
unos 3-8 % de volatilidad, así que la ganancia anual es pequeña sin apalancar.

| Grupo y tramo | TSMOM 12 meses | Cruce EMA 16/64 | Comprar y mantener |
|---|---|---|---|
| 13 futuros 2018-2021 | **0,57** (7 %) | 0,55 (6 %) | 1,03 (19 %) |
| 13 futuros 2022-2026 | **0,55** (7 %) | 0,25 (7 %) | 0,54 (17 %) |
| 5 monedas nov 2020-nov 2023 | **0,87** (13 %) | 0,75 (12 %) | 0,89 (77 %) |
| 5 monedas dic 2023-dic 2026 | **0,79** (9 %) | 0,59 (11 %) | 0,36 (73 %) |
| 9 nuevas nov 2020-nov 2023 | **0,93** (9 %) | 0,05 (19 %) | 0,68 (87 %) |
| 9 nuevas dic 2023-dic 2026 | 0,35 (11 %) | 0,72 (8 %) | 0,18 (79 %) |

- **TSMOM 12 meses ✅ pasa** (Sharpe >= 0,5 en 5 de 6 casillas). Cruce EMA 16/64 ❌ (4 de 6).
- Su fuerza no es ganar más que comprar y mantener, sino **perder mucho menos**: caídas del 7-13 %
  frente al 73-89 % de mantener cripto. Y funciona igual en futuros y en cripto, también en las 9
  monedas nuevas (donde nuestra regla de 1h falla).
- Límites: futuros continuos de Yahoo sin ajustar por cambio de contrato; monedas que aún existen.

## 2. Carry de financiación (comprar contado y vender el perpetuo)

Rendimiento anual de la financiación cobrada menos 0,4 % de costes, en %:

| Año | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| BTC | 16,8 | 30,2 | 3,8 | 7,5 | 11,6 | 4,7 | **2,7** |
| ETH | 27,1 | 37,1 | 0,4 | 7,9 | 12,6 | 4,5 | **1,6** |

Fue muy bueno en 2020-2021, pero en 2025-2026 da menos que una letra del Tesoro, con riesgo de
plataforma (FTX). ❌ No merece la pena ahora. Coincide con estudios independientes publicados.

## 3. NostalgiaForInfinity (el bot más famoso de Freqtrade)

No se prueba aquí. Pruebas independientes publicadas (freqle.org, indicatorontrial.com y
pruebas en vivo en github.com/intoApex): en 2022-2025 ganó un +47,6 % total, con un peor año de
-47,7 % y un peor trimestre de -48,9 %; en las pruebas en vivo de 2026 va casi plano. Muchas
versiones, muchos parámetros y caídas enormes. ❌ No recomendable para el estudio.

## Lectura

- El único «bot publicado» con pruebas de un siglo y que pasa aquí es el **seguimiento de tendencia
  a 12 meses con volatilidad objetivo** (TSMOM). Es diario, lento (pocas operaciones) y sirve para
  cripto y futuros a la vez.
- No sustituye a nuestra regla de 1h: es otra pata distinta. Siguiente paso posible: medir si
  combinarlas (por ejemplo, mitad de riesgo en cada una) baja la caída de la cuenta.
