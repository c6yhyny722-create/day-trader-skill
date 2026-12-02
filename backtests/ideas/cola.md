# Cola de ideas para mejorar la regla

Cada idea: qué es, de dónde sale, fecha, resultado y estado. La llena la búsqueda nocturna;
la revisión del domingo instala solo las ✅ que cumplen todas las garantías.
Monedas operables: BTC, ETH, SOL, DOGE y XLM. Métrica: R medio en el mundo real (con fugas).

| Fecha | Idea | Fuente | Resultado (mundo real, 5 monedas, 3 años) | Estado |
|---|---|---|---|---|
| 28/11/2026 | Margen de error del R medio y comparación con entrar al azar | Jakeschincariol/day-trader-skill, PR 53 | Instalado en `validar` (no cambia señales) | ✅ instalado |
| 28/11/2026 | Diario de operaciones reales con deslizamiento | Jakeschincariol/day-trader-skill, PR 78 | Instalado como `diario` (no cambia señales) | ✅ instalado |
| 28/11/2026 | «Analista bajista»: no operar una señal con pegas (stop > 3 ATR, RSI 1h agotado, volumen < 50 % de su media, 4h a menos del 0,2 % de su EMA 50, fin de semana) | Guía «Claude Trading Desk» de 6 agentes (vídeo/carrusel de Prosper AI) | Ninguna pega predice pérdidas: todas siguen ganando. Stop lejos +0,10 R (sin la pega +0,19); RSI agotado +0,14 (sin +0,11); volumen bajo +0,07 (81 ops); 4h casi gira +0,12 (55 ops); fin de semana +0,18 (sin +0,11). Ninguna es peor en los 3 periodos. 1.167 operaciones. Script: `pegas_2026-11-28.py` | ❌ descartada como filtro |
| 28/11/2026 | Vigilar «stop > 3 ATR»: peor en 2 de 3 periodos (P1 +0,09 frente a +0,17; P3 +0,10 frente a +0,29), pero sigue ganando | idem | Pendiente de ver si se repite en las próximas semanas | 👀 en observación |
| 28/11/2026 | *Funding* a favor de la multitud (percentil ≥ 80 al comprar, ≤ 20 al vender) | Lista «awesome-mcp-servers», sección Finanzas (foto «20 repos de Claude») | +0,06 frente a +0,14, pero solo peor en 2 de 3 periodos (P3 +0,15 frente a +0,13). 332 ops | ❌ descartada |
| 28/11/2026 | **No operar si la multitud ya está del mismo lado** (ratio largos/cortos de Binance en el percentil ≥ 80 de 30 días al comprar; ≤ 20 al vender) | idem | **−0,11 frente a +0,15**. Peor en los 3 periodos (−0,21, −0,36, −0,23) y con los umbrales vecinos 75 y 85. 117 ops | ⭐ candidata, semana 1 de 2; aguanta costes al doble |
| 28/11/2026 | No operar tras una «barrida» (el interés abierto cae más de un 1,5 % en la última hora; aproxima liquidaciones) | idem | −0,04 frente a +0,16, peor en P1 y P2, igual en P3. Con umbral −2 % es mejor en P3: no es firme. 208 ops | 👀 en observación |
| 28/11/2026 | Operar solo si los compradores agresivos van a favor (ratio comprador/vendedor de la última hora > 1,05 al comprar, < 0,95 al vender) | idem | +0,18 frente a +0,05, mejor en los 3 periodos y con todos los umbrales vecinos. IC +0,07 a +0,29. Pero quita casi la mitad de las operaciones y el R total baja (117 frente a 141) | 👀 en observación |
| 28/11/2026 | Interés abierto 24 h (sube o baja más de un 3 %) | idem | Sin efecto claro: cambia de signo según el periodo | ❌ descartada |
| 02/12/2026 | Fábrica de 11.232 estrategias (vídeo Hobbiecode): finalista «COMPRA viernes 00:00 Madrid si precio > EMA 200 1h, stop 2 ATR, obj. 3R» | YouTube, Hobbiecode | Búsqueda +0,35 R (252 ops); examen último año +0,23 R (97 ops), caída 14,8 R, gana en las 5 monedas. Pero 7 de 10 finalistas pierden en el examen: posible azar. `backtests/fabrica-estrategias-2026-12-02/` | 👀 en observación |
| 02/12/2026 | Filtro: operar solo si la vela de señal mide ≥ 1,5 ATR(14) | Fábrica de estrategias (vídeo Hobbiecode), finalista «vela de expansión» | +0,139 R frente a +0,075 (2 años) y +0,259 frente a +0,115 (último año); caída 13,6 R frente a 43,2; costes al doble +0,14 R (margen +0,03 a +0,25). Por años P1 +0,19/+0,03, P2 +0,09/+0,12, P3 +0,26/+0,12: falla en P2. Vecinos 1,25 y 1,75 ATR van en la misma línea. Trimestres: mejor en 8 de 12 (los 4 peores, seguidos a mediados de 2025, pierden solo −0,02 a −0,07). Mejora compras (+0,20 frente a +0,12) y ventas (+0,17 frente a +0,06); BTC, ETH, DOGE y XLM mejoran, SOL empeora (+0,04 frente a +0,13). No es efecto de costes: sin costes también mejora (+0,23 frente a +0,13) y un stop amplio solo no ayuda (+0,00). `comparar.py` | ⭐ candidata, semana 1 de 2; no cumple aún «tres periodos» |
| 02/12/2026 | Filtro de horario: no operar señales cuya vela cierra entre las 00:00 y las 08:00 (Madrid) | Vídeo «agente de trading con Claude» (su estrategia del Nasdaq solo entra con Londres y Nueva York abiertas) | Mundo real, 5 monedas, 3 años: +0,127 R (847 ops) frente a +0,089 (1.191). Por años +0,046/+0,033, +0,208/+0,119, +0,130/+0,115: **mejor en los 3**. Las 5 monedas mejoran o igual. Vecinos 00-07, 01-08 y 00-09: +0,11 a +0,13. Costes al doble +0,084 frente a +0,045. Caída 35,1 R frente a 43,2. R total igual (+107 frente a +106) con 344 operaciones menos. Señales de 00-08: -0,005 R (344 ops). | ⭐ candidata, semana 1 de 2 |
| 02/12/2026 | Filtro de noticias: no entrar de 2-4 h antes a 2-4 h después de la Fed (FOMC) o del empleo de EE. UU. | Mismo vídeo (el «agente» frena operaciones con noticias) | Muy pocas operaciones afectadas (17-24 en 3 años): -0,03 a +0,03 R frente a +0,09; con ventanas más anchas sale mejor (+0,22). Sin efecto medible. Fechas del empleo aproximadas (primer viernes). Se mantiene ⏸️ ESPERAR alrededor de datos fuertes por prudencia | ❌ sin efecto medible |
| 02/12/2026 | Ideas del vídeo «Cómo usar Claude para hacer trading» (ETH 4h, EMA 21/89 + RSI 14 + stop ATR, solo compras; el 531 % sale de subir el riesgo al 2 % con apalancamiento y de optimizar sobre los mismos datos, sin examen fuera de muestra) | YouTube | Mundo real, 5 monedas, 3 años (nuestra regla +0,089 R, 1.191 ops, +106 R): solo compras +0,117 R pero R total +67 (las ventas ganan en los años 2 y 3: +0,13 y +0,12); tendencia 4h EMA 21/89 a favor +0,048 (peor, -0,015 en el año 2); RSI 14 1h a favor: sin cambio (nuestras señales ya lo cumplen); RSI no agotado +0,083 (ya descartado el 28/11). Subir el riesgo no mejora la regla: multiplica ganancias y caídas por igual | ❌ nada que instalar |
| 02/12/2026 | Ideas del vídeo «bot con Claude en MetaTrader 5» (Código Trading): tendencia con Vortex(14), entrada por ruptura de Donchian 20, stop 2,5 ATR(12) y objetivo 2 ATR. En el vídeo pierde en casi todos los mercados; solo USD/JPY 15 min gana un poco, elegido entre muchos (sesgo de selección) | YouTube | Mundo real, 5 monedas, 3 años (nuestra regla +0,089 R, 1.191 ops, +106 R): Vortex 1h a favor +0,085 (sin efecto: casi todas nuestras señales ya lo cumplen); Vortex 4h a favor +0,059 (peor en los 3 años); stop 2,5 ATR(12) con objetivo 2R +0,024 (caída 73 R); su salida completa (stop 2,5 ATR, objetivo 2 ATR) -0,031 R, -104 R en total | ❌ nada que instalar |

## Lo descartado de la misma guía, y por qué

- Los 6 agentes (escáner, investigador, toro, oso, riesgo, backtest): ya los tenemos como `escanear`/`oportunidades`, `noticias`, `riesgo` (reglas en código, con pruebas), `fugas` y `validar` (costes, deslizamiento, fuera de muestra, comparación con comprar y mantener y con el azar).
- Controles de datos (precios mal formados, velas repetidas o que faltan): ya los hace `revisar_velas` y `normalizar`.
- BTCC: enlace de afiliado. No aporta nada al estudio; Rodrigo opera en Quantfury.

## Foto «20 repos de GitHub de Claude» (28/11/2026)

Revisados los 20. Casi todos son programas para programar (Cline, Aider, Continue, Open Interpreter,
OpenDevin, Claude Engineer, Task Master, Swarm, SuperClaude, router de modelos, instaladores de MCP).
Hacen lo mismo que Claude Code, que ya usamos. No mejoran las señales.

- Útil: «awesome-mcp-servers», sección Finanzas. Da la idea de probar *funding*, interés abierto y
  liquidaciones (arriba). No se instala ningún servidor de terceros: los datos se bajarían
  directamente de las API públicas, como ya hacemos con Bitstamp.
- «awesome-claude-code»: sin nada de trading. Los ganchos útiles (pruebas tras cada cambio,
  confirmar órdenes) ya están en `.claude/settings.json`.
- Descartados los servidores con órdenes reales o pago por consulta (x402): no encajan con «solo simulación».

### Prueba del 28/11/2026 (`funding_oi_2026-11-28.py`)

- Datos: archivo público de Binance (`data.binance.vision`): *funding* y métricas cada 5 min, de oct-2023 a nov-2026.
  Binance y Bybit en directo bloquean este servidor por país; OKX solo guarda 3 meses.
- 1.167 operaciones reales (fugas, entrada en la vela siguiente). Sin filtro: +0,12 R.
- Quitando «multitud del mismo lado» y «barrida»: +0,19 R con 856 operaciones (R total +160 frente a +141).
- **Costes al doble** (28/11/2026, `... x2`): la regla sola baja a +0,08 R (IC −0,01 a +0,16).
  Sin «multitud igual»: +0,10 R (IC +0,02 a +0,19); sin «multitud igual» ni «barrida»: +0,14 R
  (IC +0,04 a +0,23). «Multitud igual» sigue peor en los 3 periodos (−0,13, −0,25, −0,10). ✅ Aguanta.
- Caída máxima (suma de R en fila, 5 monedas): normal −23,6 R sin filtro, −21,2 sin «multitud igual»,
  −23,8 con los dos filtros; al doble de costes −28,3, −25,0 y −26,7. El filtro no la empeora.
- Falta antes de instalar: ✅ otra semana y **una fuente en directo**:
  el archivo de Binance se publica con un día de retraso. Opciones: el mismo ratio de OKX
  (`/api/v5/rubik/stat/contracts/long-short-account-ratio`, distinto mercado: habría que reprobar)
  o que Rodrigo lo mire en TradingView/Binance antes de entrar.
- Para repetir: bajar a una carpeta `f/` los `fundingRate` mensuales y a `m/` los `metrics` diarios
  de BTC, ETH, SOL, DOGE y XLM (USDT, futuros `um`), y ejecutar el script con esa carpeta.
