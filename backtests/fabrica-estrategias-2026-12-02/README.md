# Fábrica de estrategias (vídeo de Hobbiecode) · 02/12/2026

Solo simulación. Nada aquí envía órdenes.

Vídeo: «Claude creó 12.000 Estrategias de Trading y me quedé con la Mejor». Tres prompts:
1) miles de estrategias sobre una idea, 2) Monte Carlo + permutación de parámetros, 3) robot de MetaTrader 5.

## Cómo se adaptó

- BTC, ETH, SOL, DOGE y XLM, velas de 1h de Bitstamp, 28/11/2023 a 02/12/2026.
- Búsqueda: hasta el 30/11/2025. **Examen**: del 01/12/2025 al 02/12/2026, sin mirarlo hasta el final
  (esto no está en el vídeo).
- Entrada en la apertura de la vela siguiente, stop a k ATR(14), objetivo a r R, cierre a las 48 h,
  coste 0,1 % ida y vuelta. Resultado en R (riesgo fijo del 1 %).
- 156 ideas de 12 familias × compra/venta × 3 filtros (ninguno, contexto 4h, EMA 200) × 12 salidas = 11.232.
- Paso 2 como el vídeo: ≥100 operaciones, Monte Carlo 10.000 vueltas con reposición (≥95 % ganadoras),
  la mejor por idea+lado+filtro, 150 vecinos al ±20 % (≥80 % ganadores) y costes al doble.
  10 finalistas por R ganado / R de caída, una por idea.
- El paso 3 (MetaTrader 5) no se hace: el usuario no usa robots ni MT5.

## Embudo

| Paso | Estrategias |
|---|---|
| Probadas | 11.232 |
| Ganan en la búsqueda | 2.923 |
| Con 100+ operaciones | 2.818 |
| Pasan Monte Carlo | 247 |
| Únicas | 57 |
| Estables (vecinos y costes al doble) | 52 |
| Finalistas | 10 |
| **Siguen ganando en el examen** | **3 de 10** |

Control: de 400 ganadoras del paso 1 tomadas al azar, solo 164 (41 %) siguen ganando en el examen.

## Finalistas

| Estrategia | Búsqueda (ops, R medio) | Examen (ops, R medio, caída) |
|---|---|---|
| Viernes 00:00 Madrid, COMPRA, precio > EMA 200, stop 2 ATR, obj. 3R | 252, +0,35 | 97, **+0,23**, 14,8 R |
| Vela de expansión 2,5 ATR, COMPRA, contexto 4h, 3 ATR, 3R | 378, +0,22 | 172, +0,07, 21,0 R |
| Sentido del día a las 14 UTC, VENTA, EMA 200, 3 ATR, 3R | 907, +0,11 | 525, +0,09, 65,2 R |
| Keltner 20/2,5, COMPRA, contexto 4h | 525, +0,20 | 196, −0,01 |
| Pivote R2 ruptura, COMPRA, contexto 4h | 433, +0,21 | 198, −0,07 |
| Precio cruza EMA 200, VENTA, contexto 4h | 290, +0,25 | 152, −0,09 |
| ADX/DI 20, VENTA, EMA 200, obj. 1R | 292, +0,12 | 162, −0,10 |
| Donchian 30, VENTA, EMA 200 | 1.109, +0,13 | 608, −0,04 |
| Cruce EMA 5/200, VENTA, contexto 4h | 290, +0,21 | 131, −0,03 |
| ROC 6 > 3 %, VENTA, EMA 200 | 680, +0,10 | 283, −0,01 |

Detalle por moneda, Monte Carlo y vecinos: `resultado.json`. Las 11.232: `todas.csv`.

## Conclusión

- El método del vídeo encuentra sobre todo suerte: 7 de 10 finalistas pierden el año siguiente.
- Única candidata con caída aceptable: **COMPRA el viernes a las 00:00 (Madrid) si el precio está
  sobre la EMA 200 de 1h**. Gana en las 5 monedas en el examen. Pero es 1 de 11.232: puede ser azar.
  Queda en observación (cola de ideas); no cambia la regla actual.

Repetir: `python3 fabrica.py CARPETA_DATOS .` (CARPETA_DATOS con BTC-1h.json … XLM-1h.json). ~15 min.
