# Mejoras del bot 2027

Pedido el 30/12/2026: mejorar el bot todo lo posible con el tiempo, los datos y las estadísticas,
avisar de cada mejora y preparar el texto para aplicarla también en el bot de la otra IA.

## Dos tipos de mejora

| Tipo | Ejemplos | Cuándo se aplica |
|---|---|---|
| A. No cambian las señales | Avisos, fichas más claras, datos más fiables, rapidez, informes, comprobaciones | Enseguida: pruebas en verde, petición de unión y merge |
| B. Cambian las señales o el tamaño | Entradas, stops, filtros, riesgo, monedas | NUNCA en el registro de 2027 (está congelado). Se prueban como **candidatas en la sombra** (se apunta lo que habrían hecho, junto a la versión oficial) y, si pasan todas las garantías de la revisión del domingo y lo confirman en vivo, entran en la versión de 2028 |

El código del registro está copiado en `backtests/cuaderno-2027/congelado/`: lo que se cambie en
trader-cripto no altera 2027. Tras cualquier cambio, `backtests/bot-otra-ia-2027/comparar.py` debe
decir COINCIDEN.

## Revisión semanal (domingos)

1. Estadísticas de la semana del cuaderno y del bot: R por operación, caída, lo que quitó la calma,
   estimado frente a observado de BTC, incidencias de datos.
2. Ideas de la búsqueda nocturna y de la cola (`backtests/ideas/cola.md`) que afecten al bot.
3. Tipo A: se instalan. Tipo B: se prueban como candidatas en la sombra.
4. Se apunta aquí abajo cada mejora y el texto para pasársela a la otra IA.

Autorización permanente del usuario (31/12/2026): las mejoras de tipo A se instalan directamente, sin
preguntar (rama, pruebas, petición de unión y merge). No cambia los límites: nada de órdenes a
brókeres, nada de tocar alertas, y el registro de 2027 sigue congelado.

## Registro de mejoras

| Fecha | Mejora | Tipo | Estado | ¿Pasar a la otra IA? |
|---|---|---|---|---|
| 30/12/2026 | Código del registro congelado en `cuaderno-2027/congelado/` | A | Instalada | No (su bot ya es independiente) |
| 31/12/2026 | Ficha del TSMOM el primer día: el cambio es la entrada entera (antes restaba una posición que la cuenta no tenía) | A | Instalada al unir esta petición | Solo que lo compruebe en el suyo |
| 31/12/2026 | `revisar.py`: huella del código congelado y estadísticas de la semana | A | Instalada al unir esta petición | Opcional |
| 31/12/2026 | Freqtrade como segundo motor que verifica la regla (solo compras): 96 % de entradas iguales (`robot-abierto-2026-12-31/`) | A | Instalada | Sí, opcional: le puede servir para verificar su bot |
| 01/01/2027 | Pedidas por la otra IA: salidas exactas y con tolerancia por separado, velas y ZIP guardados con huella, prueba automática del cambio de bloque de 4h | A | Instalada | Ya la propuso ella |
| 01/01/2027 | Pruebas de fiabilidad (PBO, Sharpe deflactado, Montecarlo, año a año) en `robustez-2027-01-01/` | A | Instalada | Sí: resultados para su revisión |
| 01/01/2027 | Fiabilidad de las versiones del registro: mitad y mitad pasa el Sharpe deflactado (0,98 con 1000 intentos) | A | Instalada | Sí: resultados para su revisión |
