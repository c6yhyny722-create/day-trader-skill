# Resumen del estudio para revisarlo con otra IA (30/12/2026)

Copia este archivo entero en otra IA. Explica qué buscamos, qué reglas usamos, cómo las probamos,
qué ha salido y qué le pedimos que revise. Todo es **análisis y simulación**: no se envían órdenes a
ningún bróker y no hay ejecución automática.

---

## 1. Qué buscamos

- Investigación doctoral sobre trading sistemático. Mercado principal: **cripto en velas de 1 hora**
  (BTC, ETH, SOL, DOGE y XLM; son las monedas que el autor puede operar). También se ha mirado oro,
  plata, Nasdaq y acciones grandes de EE. UU.
- La meta es una regla **sencilla, con reglas fijas y sin opinión**, que dé entradas de compra y de
  venta con su stop y su objetivo, y que gane también **en datos que no se usaron para crearla**.
- Las alertas se ven en TradingView (velas de Bitstamp). La decisión final y la orden las pone una
  persona, nunca el programa.
- Los cambios de la regla solo se aprueban en una revisión semanal (el domingo), con garantías.

## 2. La regla actual: «ruptura 20 + contexto 4h»

Velas de 1h cerradas. Las de 4h se forman agrupando las de 1h.

| Paso | Compra | Venta (espejo) |
|---|---|---|
| Contexto | El último cierre de 4h ya cerrado está **por encima** de su EMA 50 (de 4h) | **Por debajo** de la EMA 50 de 4h |
| Señal | El cierre de 1h **supera el máximo** de las 20 velas de 1h anteriores | Cierre **por debajo del mínimo** de las 20 anteriores |
| Zona | Se avisa solo si el precio sigue cerca del nivel roto (hasta 0,5 R por encima) | Igual, por debajo |
| Entrada | Apertura de la vela siguiente (en simulación, con deslizamiento) | Igual |
| Stop | Mínimo de las últimas 10 velas de 1h | Máximo de las últimas 10 velas |
| Objetivo | **2R** (R = distancia entre entrada y stop) | 2R |
| Tamaño | Riesgo fijo del **1 %** de la cuenta por operación | Igual |
| Otras | Una operación a la vez por moneda. Si una vela toca stop y objetivo, cuenta el stop | Igual |

Código de referencia (resumen en Python; el código completo está en `trader-cripto/cripto.py`,
funciones `senal_en`, `senales` y `operaciones`, y en `backtests/algoritmos-pro-2026-12-25/estudio.py`):

```python
# v1 = velas de 1h [{t,o,h,l,c}], v4 = velas de 4h agrupadas de v1
def senal(v1, j, ema50_4h_ultimo_cerrado, c4_ultimo_cerrado):
    alto20 = max(b["h"] for b in v1[j-20:j]); bajo20 = min(b["l"] for b in v1[j-20:j])
    c = v1[j]["c"]
    if c4_ultimo_cerrado > ema50_4h_ultimo_cerrado and c > alto20:
        stop = min(b["l"] for b in v1[j-9:j+1]); return ("COMPRA", stop)
    if c4_ultimo_cerrado < ema50_4h_ultimo_cerrado and c < bajo20:
        stop = max(b["h"] for b in v1[j-9:j+1]); return ("VENTA", stop)
    return None
# entrada = apertura de v1[j+1] ± deslizamiento; objetivo = entrada ± 2R; coste en R = diferencial% * entrada / R
```

## 3. La mejora propuesta: «mezcla» (calma + riesgo según volatilidad)

Idea de Moreira y Muir (2017, *Volatility-Managed Portfolios*) aplicada a cada moneda.

1. **Volatilidad del día** = desviación típica de los rendimientos diarios de los 10 últimos días
   (solo días ya cerrados, nunca el día en curso).
2. **Filtro de calma**: si esa volatilidad está **por encima del percentil 70** de la del último
   año (365 días), ese día **no se opera** esa moneda.
3. **Riesgo según volatilidad**: los días tranquilos, riesgo = 1 % × (mediana de la volatilidad del
   último año / volatilidad actual), limitado entre 0,5 % y 2 %.

```python
riesgo = 0 if vol10 > p70_ultimo_anio else clip(mediana_ultimo_anio / vol10, 0.5, 2.0)  # en %
```

## 4. Cómo se prueba todo (protocolo)

1. **Apuesta escrita antes de mirar**: cada idea se escribe en un `APUESTA.md` con sus números y la
   condición para aprobarla, y se guarda en git **antes** de ver resultados. Después no se cambia
   ningún número.
2. **6 casillas**: (5 monedas operables, las mismas con **costes al doble**, **9 monedas nuevas**
   que nunca se usaron: LINK, XRP, ADA, LTC, BCH, AVAX, DOT, UNI, AAVE) × (2 periodos: **2020 a
   nov-2023**, años no usados para crear la regla, y **dic-2023 a dic-2026**).
3. Una idea **pasa** si mejora en las 6 casillas (y, si es un filtro, también encima de la calma en
   al menos 5 de 6).
4. Medidas: R medio por operación, R total, máxima caída de la cuenta (operaciones ordenadas en el
   tiempo) y **cociente = ganancia / máxima caída**.
5. Costes reales: diferencial y deslizamiento de Bitstamp por moneda.
6. Ajustes vecinos (por ejemplo 15 o 25 velas en vez de 20) para ver que no es suerte de un número.
7. Sharpe deflactado (Bailey y López de Prado) por haber probado muchas ideas.
8. **Cuaderno en vivo** desde el 02/12/2026: se apuntan las señales reales sin tocarlas.

Datos: velas de 1h y diarias de Bitstamp desde 2020 (unas 60.000 velas de 1h por moneda); funding
de Binance; acciones y metales de Yahoo Finance.

## 5. Resultados principales

### La regla base

| Casilla | 2020-nov 2023 | dic 2023-dic 2026 |
|---|---|---|
| 5 monedas (R medio por operación) | +0,066 | +0,102 |
| 5 monedas, costes al doble | +0,028 | +0,063 |
| 9 monedas nuevas | -0,009 | -0,040 |

- En años nunca usados (2020-2023) la regla gana +0,061 R por operación de media.
- Sharpe deflactado: probabilidad del 74 % de que la ventaja sea real (37 % con costes al doble).
- **Punto débil**: en las 9 monedas nuevas no gana. La regla puede estar algo ajustada a las 5.

### La mezcla (comparación de cuentas, riesgo máximo 2 %)

- Mejor cociente ganancia/caída en 4 de 6 casillas y mejor que la regla sola en las 6.
- Ejemplo, 5 monedas 2023-2026: cociente **8,70** con la mezcla frente a 3,70 con la regla sola.
- Riesgo medio usado: 1,24-1,36 %. Coste: más caída en algún periodo (40 % frente a 28 % en
  2020-2023, 5 monedas).
- El filtro de calma y sus 5 ajustes vecinos mejoran en las 30 casillas probadas.

### En vivo (cuaderno, 02/12 a 28/12/2026, 5 monedas)

| | Operaciones | Ganadas | Resultado |
|---|---|---|---|
| Regla sin filtro | 43 | 16 | +2,9 R |
| Con filtro de calma | 18 | 10 | +11,4 R |
| Las que quitó el filtro | 25 | 6 | -8,4 R |

Solo 43 operaciones: es una pista, no una prueba (harían falta unas 100).

### Fuera de cripto

- La regla de 1h **pierde en acciones** (AMZN -0,34 R, META -0,38, TSLA -0,18 por operación,
  2024-2026) y la mezcla no la arregla. En **oro** gana (+0,13 R).
- Regla propia para acciones, en **velas diarias** (solo compras): comprar en la apertura siguiente
  si el cierre supera el **máximo de 50 días** y está **por encima de la media de 200 días**; stop a
  **2 ATR(20)**; objetivo **2R**. En 27 acciones grandes 2017-2026: 7 conocidas +0,60 R y +0,25 R
  (dos mitades); 20 nuevas +0,22 R y +0,10 R; con costes al doble, igual. Pasa en las 6 casillas.
  Ojo: sesgo de supervivencia (son las grandes de hoy).

## 6. Lo que se ha probado y NO mejora (más de 60 ideas)

- **Filtros de entrada**: ADX, volumen de la ruptura, RSI, Squeeze, Choppiness, OBV, Keltner, MFI,
  Ichimoku, VWAP, Elder Ray, Klinger, Williams %R, VIDYA, Vortex, Supertrend, fuerza relativa entre
  monedas, tendencia diaria, compresión previa, eficiencia de Kaufman, evitar fin de semana o noche.
- **Entradas**: retesteo del nivel roto, sopa de tortuga (falsa ruptura), ruptura de volatilidad de
  Larry Williams, Tortugas 55/20, RSI(2) en 1h.
- **Salidas y stops**: trailing, chandelier, Parabolic SAR, Supertrend, salidas parciales, stop de
  tiempo, stop a la entrada tras +1R, stop más corto (0,75×) o más ancho (1,25× y 1,5×). **El stop
  de 10 velas y el objetivo fijo de 2R son lo mejor**: la mitad de las ganadoras no va en contra
  más de 0,4R y 19 de cada 20 no pasan de 0,93R.
- **Gestión**: piramidar, límite de 3 operaciones abiertas, metaetiquetado con modelo logístico.
- Patrón repetido: muchas confirmaciones mejoran las 5 monedas pero fallan en las nuevas o en
  2020-2023. Lo único robusto en todos los datos es **controlar la volatilidad** (calma y tamaño).

En observación (casi pasan): momento a 30 días, funding no saturado, RSI(2) diario, «BTC manda»
(altcoins solo a favor de BTC en 4h), ruptura tras retroceso de 5 días, Hull 55.

## 7. Qué le pido a la otra IA

1. **Revisar los métodos**: ¿hay mirada al futuro (look-ahead), sesgo de supervivencia o algún
   fallo en cómo se cuentan entradas, stops y costes?
2. **Opinar sobre la mezcla**: ¿es razonable aprobarla? ¿Qué riesgo máximo usaría (2 % o menos)?
3. **Proponer 3-5 ideas nuevas medibles**, sobre todo para mejorar las **entradas** (compra y
   venta) y los **stops**, que no estén ya en la lista del punto 6, con reglas exactas (números
   concretos) para poder probarlas con el mismo protocolo.
4. **Explicar por qué la regla falla en las 9 monedas nuevas** y cómo comprobarlo.
5. Para acciones: ¿cómo mejorar la ruptura diaria de 50 días y quitar el sesgo de supervivencia?
6. Responder en español sencillo, con tablas, sin inventar números: si falta un dato, decir
   «no evaluable».

## 8. Dónde está cada cosa (repositorio `day-trader-skill`)

| Qué | Dónde |
|---|---|
| Regla y simulador base | `trader-cripto/cripto.py`, `backtests/algoritmos-pro-2026-12-25/` |
| Script de alertas de TradingView | `pine/10-cripto-1h/` |
| Lista de ideas y veredictos | `backtests/ideas/cola.md` |
| Resumen de lo aprendido | `backtests/ideas/aprendido-de-los-mejores.md` |
| Los 50 libros y lo medido de cada uno | `backtests/ideas/libros-50.md` |
| Cuaderno en vivo | `backtests/cuaderno-candidatas/` |
| Cada estudio (apuesta, código, resultado) | `backtests/<nombre>-<fecha>/` |
