# El mejor robot de código abierto para nuestro estudio (31/12/2026)

Qué buscábamos: un robot que (1) baje velas de Bitstamp, (2) pruebe reglas de velas de 1h y 4h con
costes, (3) funcione en papel sin dinero real, (4) sea de código abierto, activo y comprobable.

## Candidatos (datos públicos de diciembre de 2026)

| Robot | Estrellas GitHub | Licencia | Para qué sirve | ¿Encaja? |
|---|---|---|---|---|
| **Freqtrade** | ~58.000 | GPL-3.0 | Reglas con velas: prueba histórica, optimización, papel (dry-run), Telegram | ✅ El mejor para nosotros |
| NautilusTrader | ~33.000 | LGPL-3.0 | Motor profesional (Rust), muy realista, misma estrategia en prueba y en real | ⚠️ Sin conexión a Bitstamp y difícil de aprender |
| Hummingbot | ~22.000 | Apache-2.0 | Creación de mercado y arbitraje | ❌ No es nuestro estilo |
| Jesse | (menor) | MIT | Investigación y pruebas | ⚠️ Operar en vivo es de pago |
| OctoBot / Superalgos | (menor) | Abiertos | Rejillas, DCA, interfaz gráfica | ❌ Menos control de las reglas |
| TradingAgents (IA con varios agentes) | ~121.000 | Apache-2.0 | Debate de agentes LLM | ❌ No da reglas fijas ni resultados comprobables |

Fuentes: documentación de Freqtrade y CCXT, BacktestScore, qmetrics, comparativas de 2026. Las
estrellas cambian cada día; las licencias se comprobaron en sus repositorios.

## Prueba real con Freqtrade 2026.12

1. Instalado en un entorno aparte. Bajó de Bitstamp 3 años de velas de 1h y 4h de BTC, ETH, SOL, DOGE
   y XLM sin problema (Bitstamp funciona, aunque Freqtrade no lo da como «oficial»).
2. Escribimos nuestra regla «ruptura 20 + contexto 4h» como estrategia de Freqtrade
   (`Ruptura20.py`): zona de entrada, stop en el extremo de 10 velas, objetivo 2R, salida a las 720 velas.
3. Comparamos operación por operación con nuestro motor congelado (`comparar_motores.py`), solo
   compras, de junio de 2023 a diciembre de 2026, una operación a la vez por moneda:

| Moneda | Nuestro motor | Freqtrade | Misma entrada | Salida exacta | Salida ±1 h |
|---|---|---|---|---|---|
| BTC | 160 | 157 | 149 | 138 | 149 |
| ETH | 163 | 162 | 158 | 146 | 156 |
| SOL | 192 | 190 | 186 | 181 | 184 |
| DOGE | 192 | 193 | 185 | 178 | 181 |
| XLM | 195 | 196 | 194 | 188 | 191 |
| Total | 902 | 898 | 872 | 831 | 861 |

Entradas iguales: 872 de 902 (96,7 %). De esas, salida exacta (misma hora y mismo motivo: objetivo,
stop o tiempo) en 831 (95,3 %) y salida con hasta una hora de diferencia en 861 (98,7 %). Las pocas
diferencias vienen de cómo arranca la media EMA y de volver a entrar en la misma vela en que se cerró
la anterior. Cifras generadas por el script en `RESULTADO.md` (31/12/2026, mejora pedida por la
revisión externa: exacta y con tolerancia por separado).

## Pruebas guardadas

- `prueba/ud/data/bitstamp/`: las velas exactas de Bitstamp usadas (1h y 4h, formato feather).
- `prueba/ud/backtest_results/`: el ZIP exacto de la prueba de Freqtrade (operaciones, config y estrategia).
- `HUELLAS.txt`: SHA-256 de cada uno. `python3 comparar_motores.py` repite la comparación con esos archivos.
- `tests/test_bot2027.py` comprueba el cambio de bloque de 4h: la vela de 03:00 a 04:00 UTC usa el
  bloque de 20:00 a 00:00, y la de 04:00 a 05:00 ya usa el de 00:00 a 04:00.

Al principio solo coincidía el 67 %: Freqtrade usa la vela de 4h recién cerrada en la última hora del
bloque y nuestro motor (igual que el script de TradingView) usa la anterior. Alineado eso, casi todo cuadra.

## Conclusión

- **Freqtrade es el mejor robot abierto para nosotros** y ya sirve como segundo motor independiente
  que confirma nuestro motor.
- **Límite importante:** en Bitstamp (contado) Freqtrade solo puede comprar. Las ventas en corto
  solo las hace en futuros de otros mercados (Binance, Bybit, OKX, Kraken...), que no son los datos
  de nuestro estudio. Por eso no sustituye a nuestro bot de 2027, que hace las dos caras y el TSMOM.
- El registro de 2027 no cambia: esto no toca señales ni costes.

## Cómo repetirlo

```
python3 -m venv venv && venv/bin/pip install freqtrade
venv/bin/freqtrade create-userdir --userdir ud && cp Ruptura20.py ud/strategies/
venv/bin/freqtrade download-data -c config.json --userdir ud -t 1h 4h --timerange 20230101-
venv/bin/freqtrade backtesting -c config.json --userdir ud -s Ruptura20 --timerange 20230601-20261231 --export trades
venv/bin/python comparar_motores.py CARPETA_DONDE_ESTA_ud   (sin carpeta: usa prueba/)
```

En la nube de Claude hay un proxy: hay que añadir su certificado al `certifi` del entorno aparte.
`config.json` no lleva claves y está en modo papel (`dry_run: true`).
