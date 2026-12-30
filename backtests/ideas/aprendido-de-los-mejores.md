# Lo que mejor funciona de verdad (aprendido de los mejores y medido aquí)

Resumen vivo. Cada línea dice qué hacen los profesionales, qué salió al medirlo en nuestra regla y
dónde está el estudio. Solo se cambia la regla con las garantías del domingo.

## Lo que ya hacemos como ellos
- Examen en años anteriores (2020-nov 2023, nunca usados): la regla gana +0,061 R (26/12/2026).
  Toda candidata debe pasarlo antes de la revisión del domingo.
- Reglas fijas y velas cerradas; riesgo fijo por operación (1 %) y stop desde el primer momento.
- Costes contados (diferencial, deslizamiento) y prueba al doble de costes.
- Examen en datos que no se usaron (9 monedas nuevas), 3 periodos y ajustes vecinos.
- Sharpe deflactado: con unas 45 ideas probadas, la regla es real con un 74 % de probabilidad
  (37 % al doble de costes). Lección: desconfiar de lo que solo gana en las 5 monedas.

## Lo que funciona o promete
- ⭐ Tendencia diversificada a 12 meses con volatilidad objetivo (TSMOM, Moskowitz-Ooi-Pedersen): pasa en
  13 futuros y 14 monedas, con caídas del 7-13 % (bots-publicados-2026-12-30). Otra pata, en diario.
- ⭐ Acciones: ruptura diaria de 50 días sobre la media de 200, stop 2 ATR, objetivo 2R; pasa en 27
  acciones grandes 2017-2026 (acciones-diario-2026-12-29). En acciones, la regla de 1h no sirve.
- ⭐ Filtro de calma (volatilidad de cada moneda): candidata principal (cola 02/12). Única que aguanta
  en 2020-2023, años nunca usados (candidatas-2020-2023-2026-12-26).
  Robusta a sus ajustes: la actual y sus vecinas mejoran en todo (calma-variantes-2026-12-26).
- ⭐ Riesgo según la volatilidad (Moreira y Muir, 2017): más R total y menos caída en las 6 casillas,
  también en 2020-2023 (expertos-2026-12-29). Misma idea que la calma, aplicada al tamaño.
- ⭐ Mezcla de calma y riesgo según volatilidad (máximo 2 %): la mejor de las tres formas en
  ganancia por caída (calma-vs-riesgo-2026-12-29). Solo en cripto: en oro, plata, Nasdaq y
  acciones no mejora, y la regla pierde en acciones (mezcla-otros-mercados-2026-12-29).
- 👀 Momento a 30 días, funding no saturado y RSI(2) de Connors: casi pasan (expertos-2026-12-29).
- 👀 BTC manda (altcoins solo a favor de BTC en 4h): casi pasa (mas-estrategias-2026-12-29).
- 👀 Ruptura tras un retroceso corto (moneda débil de su grupo): no pasó la apuesta del 26/12; la
  versión de 5 días sí cumple todo y queda en observación (retroceso-2026-12-26).
- 👀 Cierre fuerte de la vela de ruptura y Chaikin Money Flow a favor: mejoran las 5 monedas, no las
  nuevas (patrón repetido: probablemente ajuste a esas 5).
- 👀 Hull 55 con pendiente a favor: mejora muy poco, también en 2020-2023. El Squeeze falla en
  2020-2023 ❌ (candidatas-2020-2023-2026-12-26).
- El objetivo fijo 2R gana a los trailing, al Gann, al chandelier y a las salidas parciales.

## Lo que NO funciona en nuestra cripto (no volver a probar sin una razón nueva)
- ADX en 1h y 4h, volumen de la ruptura, evitar el fin de semana, Tortugas 55/20 (expertos-2026-12-29).
- RSI(2) en 1h: los costes se comen el movimiento (rsi2-1h-2026-12-29). En diario, en observación.
- Stop a la entrada tras +1R, límite de 3 operaciones abiertas y saltar la noche (mas-estrategias-2026-12-29).
- Sopa de tortuga, ruptura de volatilidad de L. Williams y cambiar la anchura del stop (libros-2026-12-29).
- Dos cierres fuera del canal, EMA de 4h avanzando, stop en el último giro y distancia mínima del stop
  (propuestas de otra IA, otra-ia-2026-12-30).
- Canal con pendiente, ruptura frente a BTC y límite del 2 % de riesgo abierto (otra-ia-2-2026-12-30).
  En perpetuos, la financiación cuesta 0,02-0,04 R por compra y da unos 0,01 R por venta.
- Salir si la ruptura queda invalidada (2 cierres al otro lado del nivel): quita más de lo que
  ahorra (otra-ia-3-2026-12-30). Reglas congeladas para 2027 en `backtests/otra-ia-3-2026-12-30/REGISTRO-2027.md`.
  Tabla de los 50 libros y lo medido de cada uno: `backtests/ideas/libros-50.md`.
- Entrada en el retesteo: falla en 2020-2023 y con llenado realista (retesteo-datos-nuevos-2026-12-26).
- Stop de tiempo; dejar correr con chandelier; piramidar; metaetiquetado con modelo logístico.
- Fuerza relativa entre monedas; tendencia diaria a favor; compresión antes de la ruptura (falla en
  las nuevas); banda semanal BMSB; Choppiness, OBV, Keltner, MFI, Ichimoku 4h;
  stops en Parabolic SAR y Supertrend (indicadores-tv-2026-12-26); VWAP del día, Elder Ray,
  Klinger, Williams %R (indicadores-tv-2-2026-12-26); VIDYA; Pro Scalper; Vortex; Supertrend; RSI; noticias.

## Indicadores de TradingView
- Rodrigo tiene un paquete de TradingView y autoriza usar sus indicadores (26/12/2026). Si una tarea
  no tiene el conector, se programan en Python y se comprueban contra TradingView con unas pocas
  velas (como en indicadores-tv-2026-12-26). Probados todos los de la lista inicial (26/12/2026).
