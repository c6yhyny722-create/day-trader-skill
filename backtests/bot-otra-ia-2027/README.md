# Bot de simulación Bitstamp 2027

Bot de papel para BTC/USD, ETH/USD, SOL/USD, DOGE/USD y XLM/USD. Lee datos públicos y calcula las cinco curvas del estudio. Solo requiere Python 3.10 o posterior. Para mostrar la selección de mes en hora de Madrid, en algunos Windows puede requerirse `python -m pip install tzdata`.

## Ejecutar

1. Descomprimir el ZIP en una carpeta estable.
2. Desde esa carpeta, ejecutar `python bot.py --verificar-fuente` para comprobar los cinco pares y los dos intervalos.
3. Ejecutar `python bot.py`. Se crea `resultados/`, con el cuaderno SQLite, el CSV de entradas, el CSV de cambios diarios y el informe Markdown.
4. Si se configura en un programador, repetir el mismo comando una vez al día a las **09:13, hora de Madrid**, siempre con la misma carpeta de resultados. La primera ejecución del 01/01 admite entradas simuladas desde las 01:00 UTC. El informe del enero completo estará disponible después de las 00:00 UTC del 01/02.

Se puede seleccionar otro informe con `python bot.py --mes 1`. Ejecuta el mismo cálculo y la misma descarga y selecciona el mes del informe; no modifica el horizonte de la simulación. El 1 de cada mes se selecciona automáticamente el último mes completo. En el arranque se muestra enero y, tras el corte final, diciembre. El histórico se vuelve a descargar en cada ejecución y puede tardar varios minutos. Conserva `resultados/registro.sqlite3` para mantener las horas originales de anotación y el historial de revisiones.

## Qué entrega

| Archivo | Contenido |
|---|---|
| `NNNN-informe-2027-MM.md` | Estado de datos, rendimiento, caída y Sharpe, conciliación de la combinación, exposición de cierre y mayor pérdida frente a la estimación de BTC. El cierre anual añade los intervalos por bloques y el resultado del protocolo. |
| `NNNN-diario.csv` | Patrimonio y rendimiento diarios por versión, cambios en dinero por pata, diferencia de conciliación, equivalente BTC por pata, rendimiento diario de BTC, estimación, máximo intradía desde la apertura de BTC y stops perdedores. Indica los pares con velas que faltan. |
| `NNNN-entradas.csv` | Entradas de la simulación base y sus datos congelados. Las otras variantes de 1h usan las entradas de la base marcadas con calma, como en el cuaderno original. |
| `registro.sqlite3` | Velas, cambios de la fuente, entradas oficiales y diferencias frente al recálculo. Las tablas `revisions` y `comparisons` se enlazan mediante `run_id`. |

Los días incompletos o afectados por un hueco previo que impide reconstruir el patrimonio aparecen como «no evaluable». Las velas de 1h de BTC se usan también para la comprobación intradía. Un hueco horario fuera de esa comprobación no vuelve no evaluable el rendimiento de TSMOM si su historial diario está completo.

Las entradas anotadas se conservan con su precio, stop, objetivo, calma y fecha de anotación. Si una vela recuperada cambia una entrada que habría resultado en una ejecución anterior, el recálculo queda visible en el historial. Para una prueba independiente, usa otra carpeta con `--salida`. Empezar una carpeta nueva en mitad del estudio registrará de golpe las entradas históricas con la fecha de esa primera captura.

## Correspondencia con el cuaderno

- Usa el registro y las funciones de referencia publicados en la revisión `10320eaad1a2a0658b578a58071cdd1bbae0d5f1`. Conserva la última vela de 4h cerrada al comienzo de la vela de señal, la validación de la zona también a la apertura, el diferencial y deslizamiento de las cinco monedas, la prioridad de stop y la salida a las 720 velas de `pro.simular` cuando no se ha tocado ningún nivel.
- El coste de negociación de 1h es de 0,08 % de diferencial por operación y 0,02 % de deslizamiento por lado cuando se simula una orden a mercado. TSMOM aplica 0,10 % al cambio de pesos objetivo, incluida su primera entrada, sin financiación.
- Calma y TSMOM usan desviación estándar poblacional, como el código original. Sharpe usa la media diaria dividida por su desviación poblacional y multiplicada por la raíz de 365. La caída incluye el patrimonio inicial de 1 como primer punto. El intervalo anual usa bloques circulares emparejados y 2.000 repeticiones por longitud.
- El diagnóstico BTC conserva el peso firmado de 1h calculado sobre el precio de entrada, como el cuaderno original. TSMOM usa el peso objetivo para el día siguiente. El observado y el estimado se comparan como rendimientos diarios de la misma versión. La subida intradía se mide desde la primera apertura horaria hasta el máximo horario del día.
- Una posición de la regla se valora al cierre de la última vela horaria de cada día. En un corte mensual las posiciones siguen abiertas si corresponde. El cierre anual usa la vela de las 23:00 UTC del 31/12/2027. La muestra de diciembre de 2026 queda fuera de las métricas de 2027.

Referencias: [Registro congelado de 2027](https://github.com/c6yhyny722-create/day-trader-skill/blob/10320eaad1a2a0658b578a58071cdd1bbae0d5f1/backtests/otra-ia-3-2026-12-30/REGISTRO-2027.md), [cuaderno original](https://github.com/c6yhyny722-create/day-trader-skill/blob/10320eaad1a2a0658b578a58071cdd1bbae0d5f1/backtests/cuaderno-2027/apuntar.py) y [API pública de Bitstamp](https://www.bitstamp.net/api/).

Pruebas locales: `python -m unittest -v`.
