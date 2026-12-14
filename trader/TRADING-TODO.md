# Trading Todo

Actualizado: 14/12/2026. Copia del documento «Trading Todo» de Claude Docs.

## Qué es esto

Este documento junta en un solo sitio todo el trabajo de trading: las reglas, el método, las pruebas, las mejoras y las decisiones, desde el 20/10/2026 hasta el 14/12/2026.

**De dónde sale:**

- El repositorio day-trader-skill (todos los cambios y pruebas guardados).
- Las notas guardadas de las sesiones de trabajo.
- Las preferencias guardadas sobre cómo trabajar.

**Qué no incluye:** no se pueden leer las conversaciones del chat de claude.ai una a una. Si en algún chat se decidió algo que no se guardó en el repositorio ni en las notas, falta aquí. Se puede añadir a mano en este documento.

**Regla de oro:** todo es análisis y simulación. Nada de aquí envía órdenes.

## Reglas de seguridad

Claude analiza y simula. Tú decides y ejecutas a mano.

1. Claude nunca envía órdenes al bróker. Nunca hay ejecución automática.
2. Claude no toca tus alertas ni el script de TradingView. Te da los pasos y tú los cambias.
3. Precios, velas e indicadores salen de TradingView. Si falta un dato decisivo, la señal es **NO EVALUABLE**. Cero números inventados.
4. Cada mensaje termina con: «Análisis y simulación. No se han enviado órdenes ni modificado alertas.»
5. En el repositorio hay dos protecciones automáticas (desde el 28/11/2026): se pasan las pruebas tras cada cambio de código, y cualquier orden al bróker pide confirmación siempre.
6. Se ejecuta en Quantfury, a mano. Quantfury no cobra por tener una operación abierta varios días (confirmado el 02/12/2026).

## El método

La regla se llama **«ruptura 20 + contexto 4h»**. Es la misma del script de TradingView y no se cambia sin tu decisión.

**La regla:**

1. 🟢 **COMPRAR** si la última vela de 4h cerró por encima de su EMA 50 y la vela de 1h **cierra** (no mecha) por encima del máximo de las 20 velas anteriores.
2. 🔴 **VENDER** si la última vela de 4h cerró por debajo de su EMA 50 y la vela de 1h **cierra** por debajo del mínimo de las 20 velas anteriores.
3. **Stop:** mínimo de las 10 últimas velas de 1h (al comprar) o máximo (al vender).
4. **Zona de entrada:** desde el nivel roto hasta 0,5R. Fuera de ella no se persigue.
5. **Objetivo:** 2R (dos veces lo que arriesgas).

**Límites de riesgo:**

- Riesgo máximo del 1 % de la cuenta por operación; 0,75 % en fin de semana.
- Máximo 3 operaciones abiertas a la vez.
- Si pierdes un 2 % en el día, no abres más.
- Sin apalancamiento.

**Cómo se presenta cada señal:**

1. Empieza con la tabla para iPhone: Activo | Último cierre y hora | Estado | Condición arriba | Condición abajo | Caducidad.
2. La primera palabra es siempre 🟢 COMPRA, 🔴 VENTA o ⏸️ ESPERAR. Cerrar un largo = VENDER; cerrar un corto = COMPRAR.
3. Pasos numerados, como para un niño de 10 años: activo, COMPRAR o VENDER, qué vela y qué precio exacto, stop, dónde recoger beneficio, cuánto, qué la anula y hasta cuándo vale.
4. Antes de entrar, comprobación final con veredicto ✅ ENTRAR o ❌ NO ENTRAR.
5. Horas de Madrid. Se dice qué vela cerrada se usó.

**Fichas de alerta de TradingView (8 campos):** Símbolo, Operación (COMPRA o VENTA), Nivel, Marco, Condición, Tipo de alerta, Caducidad y Texto. Siempre se distingue entre:

- **Ficha propuesta:** solo texto, tú decides si la creas.
- **Alerta configurada:** existe de verdad en TradingView.
- **Entrada simulada:** anotada en el registro, sin dinero real.

## Monedas y forma de trabajar

Desde el 28/11/2026 solo se operan cinco monedas: **BTC, ETH, SOL, DOGE y XLM**. Lo decidiste tras la validación de 33 activos.

- **Solo información:** LINK, XRP, ZEC, HYPE y ADA (salieron 🔴), y todo lo demás. Sus señales salen en una sola línea y nunca son la «mejor opción».
- La lista solo cambia si tú lo pides. Las revisiones solo la proponen.

**Cómo va una operación:**

1. Claude da la señal: COMPRA, VENTA o ESPERAR, con entrada, stop, objetivo 2R, tamaño y ficha.
2. Tú la ejecutas a mano en Quantfury.
3. Le dices a Claude el precio de entrada, el stop y las unidades. Luego, la salida.
4. Claude lo anota en el diario de operaciones reales (`cripto.py diario`) y lo guarda en el repositorio.

**Tareas programadas (desde el 28/11/2026):**

| Hora (Madrid) | Tarea |
| --- | --- |
| Cada hora | Vigía de las 5 monedas, con aviso al móvil |
| 03:07 cada noche | Búsqueda de mejoras en internet, sobre todo para afinar entradas |
| 08:47 cada día | Informe cripto diario |
| Domingo 10:13 | Revisión semanal: decide qué mejoras se instalan |

**Diario de operaciones reales:**

| # | Moneda | Lado | Entrada | Stop | Resultado |
| --- | --- | --- | --- | --- | --- |
| 1 | DOGE | COMPRA | 0,058517 | 0,056532 | Stop el 27/11 a las 16:00 (−1R) |
| 2 | DOT | VENTA | 0,648 (28/11, 13:12) | 0,664 | Sin cierre anotado. DOT está fuera de la lista de 5 |

## Resultados de las pruebas

La regla gana poco pero de forma constante en BTC, ETH, SOL y DOGE: juntas, **+0,14 R por operación** en 905 operaciones, con un margen de +0,05 a +0,24 R. Es decir, la ventaja no parece suerte.

**Qué es el «mundo real»:** el resultado ya descuenta las 6 fugas: diferencial, deslizamiento, retraso de una vela, comisión, swap y exceso de operaciones. La medida que importa es el R medio después de costes, no el porcentaje de aciertos.

**Validación dura de 33 activos (28/11/2026, unos 3 años, 10 pruebas):** 1 🟢 sólido, 14 🟡 frágiles y 18 🔴 no operar.

| Activo | Veredicto | R medio real | Mejor que entrar al azar |
| --- | --- | --- | --- |
| DOGE | 🟢 SÓLIDA | +0,20 | 98 % |
| SOL | 🟡 FRÁGIL | +0,13 | 99 % |
| BTC | 🟡 FRÁGIL | +0,12 | 100 % |
| ETH | 🟡 FRÁGIL | +0,11 | 91 % |
| XLM | 🟡 FRÁGIL | +0,05 | 81 % |
| LINK | 🔴 NO OPERAR | −0,01 | 62 % |

- «Frágil» quiere decir que gana, pero sola tiene pocas operaciones para descartar la suerte.
- Las 6 divisas (EUR/USD, USD/JPY...), plata, LTC, ADA, FIL e INJ pierden. EUR/USD pierde −0,21 R.
- El oro gana un poco (+0,07 R), sobre todo en compras.
- Detalle completo: `backtests/validacion-33-activos-2026-11-28/` en el repositorio.

**Estudio de 3 años por moneda (27/11/2026, sin fugas):** BTC +0,12 R (255 operaciones, 40 % aciertos), ETH +0,12 R, SOL +0,14 R (la más constante), LINK +0,01 R.

**NVDA «ORB 15 min · referencia» (26/11/2026):** ruptura del rango de apertura en acciones. Perdió −0,28 R en 31 operaciones (sep-nov 2026) y ganó +0,05 R en el periodo anterior. Se guarda solo como línea base. En 496 acciones del S&P 500 esta idea no supera a entrar al azar.

**Primera prueba con 83 días:** salía engañosa (BTC −0,10 R). Lección: no sacar conclusiones con poco tiempo.

## Informes y revisiones

Hay dos tipos de revisión: el informe diario de las 08:47 y la revisión intradía cuando la pides.

**Informe diario (formato aprobado el 27/11/2026, todo en español desde el 28/11/2026):**

1. A. Resumen en una línea: señales activas y mejor opción.
2. B. Tabla de las monedas por ranking: # | Moneda | Ahora | Disparo | Distancia | Regla 3 años.
3. C. 🔥 Señales activas: entrada, zona, stop, objetivo 2R, tamaño y fila de registro.
4. D. 👀 Las 3 más cerca de disparar.
5. E. BTC, SOL y LINK a fondo. E2: oro, plata y EUR/USD.
6. F. 📰 Noticias.
7. G. 📋 Fichas propuestas de 8 campos.
8. Cierre: «Análisis y simulación. No se han enviado órdenes ni modificado alertas.»

**Marcas de cada activo:** 🟢 la regla gana en el mundo real, ⚪ a la par, 🔴 pierde. Los 🟢 van primero y la «mejor opción» siempre es un 🟢. Las monedas «ℹ️ solo información» cuentan como 🔴.

**Revisión intradía:** contexto con velas de 4h y confirmación solo con velas de 1h **cerradas**. Las reglas se fijan antes de que pase nada. Se dan fichas de alerta y gestión de riesgo, en hora de Madrid.

**Las dos tareas existen como skills de Claude:** «informe-diario-cripto» y «revision-cripto-intradia».

## Alertas de TradingView

Desde el 14/12/2026 hay dos alertas activas. Solo la de 1h sigue la regla probada.

| Alerta | Marco | Para qué |
| --- | --- | --- |
| 10 cripto 1h · ruptura 20 + contexto 4h | 1h, sobre BITSTAMP:BTCUSD | **Señales para operar.** Avisa de BTC, ETH, SOL, DOGE y XLM |
| Escáner Tendencia 4h (17 cripto) | 4h, sobre BITSTAMP:BTCUSD | **Solo información.** Regla frágil: no operar con ella |

**Alerta de 1h (creada el 14/12/2026):**

- Condición: indicador «10 cripto 1h» → «Cualquier llamada a la función alert()». Intervalo 1 hora. Sin caducidad. Aviso en la app, emergente y con sonido.
- En el indicador están desactivadas XRP, HYPE, ZEC, LINK y ADA (solo información).
- El aviso empieza por 🟢 COMPRA o 🔴 VENTA, con la hora de cierre de la vela en Madrid, la zona de entrada y la invalidación.
- En el iPhone, la opción «alert()» está en el recuadro «Cruce», no en el de los valores del indicador.
- La alerta guarda los ajustes del indicador al crearla. Si se cambian las monedas, hay que borrarla y crearla otra vez.
- Crear una sola alerta con este indicador. Con dos, cada aviso llega repetido.

**Escáner de 4h (prueba del 14/12/2026):** compra cuando la EMA 20 cruza sobre la EMA 50 con ADX > 20 y BTC sobre su EMA 200; vende en el cruce contrario. Sin stop.

- 283 operaciones en 3 años: +6,1 % de media, pero las 5 mejores son del mismo día (06/11/2024). Sin las 10 mejores, −0,03 %.
- Últimos 2 años: +0,2 % por operación, con un margen que cruza el 0. Caída de hasta −23 %.
- Con un 10 % por compra llegó a pedir el 140 % del capital.
- Detalle: `backtests/escaner-4h-2026-12-14/` en el repositorio.

**Borradas el 14/12/2026:** las alertas de precio caducadas «BTC 1h · posible COMPRA · rompe 48.300» y «BTC 1h · posible VENTA · rompe 46.200».

**Ojo con el gráfico:** tiene otros 14 indicadores (Head and Shoulders, Pro Scalper, Fib, etc.) con etiquetas como «SELL», «COMPRAR» o «A SHORT». No están probados. Para decidir, solo cuenta el aviso de «10 cripto 1h».

## Herramientas del repositorio

El repositorio day-trader-skill tiene 13 herramientas. La principal para tu caso es **trader-cripto**.

| Herramienta | Para qué sirve |
| --- | --- |
| trader-cripto | Señales de la regla en cripto, estudios de 3 años, fugas, validación dura, diario y riesgo |
| tv-estrategia | Hoja de reglas y comprobación de velas cerradas en hora de Madrid con TradingView |
| Script Pine «10 cripto 1h» (v2.1) | Escáner en TradingView. Avisa de rupturas con la hora de cierre de Madrid y sin avisos repetidos |
| trader-scanner | Busca acciones de EE. UU. con rupturas, banderas o rebotes |
| trader-news | Noticias y documentos de la SEC de cada acción |
| trader-entry y trader-exit | Momento de entrada, stop y objetivo en acciones |
| trader-timemachine | Simula 10.000 veces una operación antes de arriesgar |
| trader-budget y trader-risk | Tamaño de la posición y control de límites |
| trader-alerts | Avisos de precio |
| trader-broker | Prepara órdenes, pero solo con tu sí. No se usa: tú operas a mano |
| trader-analyst y trader-pelosi | Resultados de empresas y compras de congresistas (solo acciones) |

**Comandos más usados de trader-cripto:**

- `escanear`: tabla de las monedas.
- `senal MONEDA`: señal, plan y fichas.
- `oportunidades`: ranking de las monedas.
- `afondo MONEDA`: estudio de 3 años.
- `fugas`: del backtest ideal al mundo real.
- `validar`: las 10 pruebas y el veredicto.
- `tamano` y `riesgo`: cuánto comprar y si cumple los límites.
- `diario`: anota tus operaciones reales.

## Mejoras hasta hoy

La mejor mejora encontrada es el **filtro de calma de BTC**: es la única candidata que ha pasado el examen en monedas nuevas. Todavía no está instalada.

**Candidatas a mejorar la regla (estado del 02/12/2026):**

| Idea | Resultado | Estado |
| --- | --- | --- |
| Filtro de calma: no operar si la volatilidad de BTC de 10 días está en su 30 % más alto del año | +0,131 R frente a +0,089. Mejor en los 3 años. Caída 24,5 R frente a 43,2. Pasa el examen en 9 monedas nuevas | ⭐ Candidata principal |
| No operar si la multitud ya está del mismo lado (ratio largos/cortos de Binance) | −0,11 R frente a +0,15. Aguanta costes al doble | ⭐ Candidata. Falta una fuente en directo |
| No operar velas que cierran de 00:00 a 08:00 (Madrid) | Mejor en las 5 monedas, pero no pasa el examen en monedas nuevas | 👀 En observación |
| Operar solo si la vela de señal mide 1,5 ATR o más | No pasa el examen en monedas nuevas | 👀 En observación |
| Compradores agresivos a favor; «barrida»; «techo» entre 1R y 2R; stop mayor de 3 ATR; compra del viernes con EMA 200 | Señales interesantes pero con pocos datos o no firmes | 👀 En observación |

**Ideas probadas y descartadas:** funding, interés abierto 24 h, «analista bajista», filtro de noticias de la Fed, EMA 21/89, Vortex, Donchian + Gann, EMA 50/200 + RSI + MACD, salida en dos partes, Supertrend, bajar riesgo tras 2 pérdidas y volatilidad activa. Ninguna mejora la regla.

**Garantías para instalar un cambio de la regla:**

1. Probado en el mundo real, en tres periodos y caminando hacia delante.
2. Aguanta costes al doble y ajustes vecinos.
3. Al menos 100 operaciones y caída máxima no peor de un 20 %.
4. Mejora también en 9 monedas que no se usaron (LINK, XRP, ADA, LTC, BCH, AVAX, DOT, UNI, AAVE), con la apuesta escrita antes de mirar.
5. ✅ dos semanas seguidas. Como mucho un cambio por semana.
6. Con 30 operaciones cerradas en el cuaderno en vivo, no va claramente en contra.
7. Historial con la forma de deshacerlo y 4 semanas de vigilancia.

**Cronología (lo más nuevo primero):**

| Fecha | Qué se hizo |
| --- | --- |
| 14/12/2026 | Prueba del escáner de 4h: frágil, solo información. Alerta de la regla de 1h creada. Alertas de precio caducadas borradas |
| 14/12/2026 | Documento «Trading Todo» creado y guardado en el repositorio |
| 05/12/2026 | Escáner Pine v2.1: mejoras técnicas con la zona y las ventas de la regla probada. Material para un vídeo |
| 02/12/2026 | Cuaderno en vivo de candidatas y examen en monedas nuevas. Pasa el filtro de calma de BTC |
| 02/12/2026 | Fábrica de 11.232 estrategias: solo 3 de 10 finalistas siguen ganando en el examen |
| 02/12/2026 | Siete vídeos y un curso probados. Añadidas dos garantías nuevas |
| 28/11/2026 | Protecciones: pruebas tras cada cambio y confirmación de órdenes |
| 28/11/2026 | Pruebas de funding, interés abierto y multitud con 3 años de Binance |
| 28/11/2026 | Lista de 5 monedas operables. Todo en español. Búsqueda de mejoras cada noche |
| 28/11/2026 | Validación de 33 activos con 10 pruebas, margen de error y comparación con el azar |
| 28/11/2026 | Diario de operaciones reales en R |
| 27/11/2026 | Las 6 fugas del mundo real y costes por activo. Oro, plata y EUR/USD añadidos |
| 27/11/2026 | trader-cripto: estudio de 3 años y ranking de monedas. Formato del informe diario aprobado |
| 26/11/2026 | Script Pine «10 cripto 1h» v2.0, backtest de BTC 1h y referencia NVDA ORB |
| 26/11/2026 | tv-estrategia: hoja de reglas y comprobación de velas cerradas en hora de Madrid |
| 20/10/2026 | Punto de partida: paquete de 11 herramientas de trading para acciones |

## Lecciones aprendidas

Casi todo lo que promete mucho dinero rápido no aguanta una prueba honesta.

- **Vídeos y cursos:** de 7 vídeos y un curso probados, casi nada mejoró la regla. Los resultados enormes (531 %, 35.944 %) salían de subir el riesgo o de ajustar la estrategia a los mismos datos.
- **Fábricas de estrategias:** de 11.232 estrategias, 7 de cada 10 finalistas perdieron en datos que no se habían visto. Si pruebas muchas, alguna gana por suerte.
- **Vembit + Claude (reel de Instagram, 28/11/2026):** Vembit es un bróker nuevo (octubre de 2026), sin regulación, con apalancamiento de hasta 1000x y depósitos solo en cripto. No tiene relación oficial con Anthropic. Conclusión: no poner dinero ahí. Si algún día se opera con un bróker nuevo, que esté regulado (CNMV, FCA, BaFin...).
- **Claude no adivina el mercado:** sirve para analizar, probar ideas con datos y mantener la disciplina. La ventaja de la regla es pequeña (unos +0,14 R) y solo se nota con muchas operaciones.
- **Pocos datos engañan:** con 83 días, BTC parecía perder. Con 3 años, gana.
- **Las infografías traen resultados de ejemplo:** no son de fiar. Solo cuenta lo que se prueba aquí con datos reales.

## Lo que falta

El último cambio guardado en el repositorio es del 05/12/2026. Desde entonces no hay nada nuevo registrado.

- [ ] Anotar el cierre de la venta de DOT del 28/11 en el diario.
- [ ] Decidir en la revisión del domingo si se instala el filtro de calma de BTC.
- [ ] Buscar una fuente en directo para el filtro de la multitud (o mirarlo tú en TradingView o Binance antes de entrar).
- [ ] Llegar a 30 operaciones cerradas en el cuaderno en vivo de candidatas (el 02/12 había 0).
- [ ] Añadir aquí lo que se decidió en chats y no se guardó en el repositorio.

## Fuentes

- Repositorio day-trader-skill: rama principal, historial del 20/10/2026 al 05/12/2026.
- `trader-cripto/SKILL.md`, `backtests/ideas/cola.md`, `backtests/validacion-33-activos-2026-11-28/`, `backtests/fabrica-estrategias-2026-12-02/`, `trader/diario.json`.
- Notas guardadas de las sesiones de trabajo (26/11/2026 al 02/12/2026).
