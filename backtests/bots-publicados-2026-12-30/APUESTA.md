# Apuesta escrita ANTES de mirar (30/12/2026)

Búsqueda de los «mejores bots» publicados con pruebas reales. Lo que tiene evidencia seria y se
puede medir con nuestros datos:

1. **Seguimiento de tendencia diversificado** (el «bot» de los fondos CTA): Moskowitz, Ooi y Pedersen
   (2012, *Time Series Momentum*); Hurst, Ooi y Pedersen (2017, *A Century of Evidence on
   Trend-Following*); Carver (*Systematic Trading*). Dos versiones, en velas diarias:
   - **TSMOM 12 meses**: posición = signo del rendimiento de los últimos 252 días hábiles (365 en
     cripto).
   - **Cruce EMA 16/64** (Carver): posición = signo de EMA16 - EMA64.
   Tamaño: cada activo con volatilidad objetivo del 10 % anual (volatilidad de 60 días, con tope de
   4 veces), cartera de pesos iguales. Se decide con el cierre del día y se gana el día siguiente.
   Costes por unidad movida: cripto 0,10 %, futuros 0,03 %. Compras y ventas.
   Grupos y tramos: 13 futuros de Yahoo (oro, plata, crudo, cobre, gas, Nasdaq, S&P 500, bono a 10 y
   30 años, euro, yen, maíz, soja) en 2018-2021 y 2022-2026; 5 monedas y 9 nuevas de Bitstamp en
   nov 2020-nov 2023 y dic 2023-dic 2026.
   Pasa si el Sharpe neto es >= 0,5 en al menos 5 de las 6 casillas. Se compara con comprar y
   mantener. Aviso: los futuros continuos de Yahoo no están ajustados por cambio de contrato (los
   saltos del cambio entran como ruido), y el crudo tuvo precio negativo en abril de 2020 (días con
   precio <= 0 fuera).
2. **Carry de financiación** (comprar contado y vender el perpetuo; BIS 2023, Christin y Routledge):
   con la financiación de Binance, rendimiento por año de BTC y ETH menos 0,4 % de costes al año.
   Solo se informa, frente al interés sin riesgo (no hay apuesta).
3. **NostalgiaForInfinity** (el bot de Freqtrade más conocido): no se prueba aquí (velas de 5 min de
   Binance y su motor); se recogen las pruebas independientes publicadas.

No se cambia ningún número después de mirar.
