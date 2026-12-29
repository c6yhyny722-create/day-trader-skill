# Apuesta escrita ANTES de mirar (29/12/2026)

Ideas de expertos reconocidos que aún no se habían probado en nuestra regla, con su fuente:

| Idea | Fuente | Cómo se mide aquí |
|---|---|---|
| Fuerza de tendencia ADX > 20 en 1h | J. Welles Wilder, *New Concepts in Technical Trading Systems* (1978) | ADX(14) de la vela de señal |
| ADX > 20 en 4h | Wilder; uso en marco superior (A. Elder, *Trading for a Living*) | ADX(14) de la última vela 4h cerrada |
| Volumen que confirma la ruptura | W. O'Neil, *How to Make Money in Stocks*; M. Minervini, *Trade Like a Stock Market Wizard* | volumen de la vela de señal > 1,5 veces la media de 20 velas |
| No operar en fin de semana | estudios de estacionalidad en cripto (menos liquidez sábado y domingo) | vela de señal cerrada de lunes a viernes (UTC) |
| Momento temporal a 30 días | Moskowitz, Ooi y Pedersen, *Time Series Momentum* (JFE 2012) | rentabilidad de 30 días (día anterior cerrado) a favor de la operación |
| Evitar la multitud apalancada (funding) | literatura de derivados cripto: funding extremo = posiciones saturadas | comprar solo si el último funding ya liquidado no está en su 20 % más alto de 90 días; vender solo si no está en su 20 % más bajo (Binance, perpetuo USDT) |
| Riesgo según volatilidad | Moreira y Muir, *Volatility-Managed Portfolios* (JF 2017) | riesgo = mediana de la volatilidad de 10 días del último año / volatilidad actual, entre 0,5 y 2, con riesgo medio 1 |

Sistemas completos alternativos, en velas diarias:
- Tortugas, sistema 2 (Curtis Faith, *Way of the Turtle*): ruptura de 55 días, stop 2 ATR(20), salida al
  romper el mínimo (máximo) de 20 días.
- RSI(2) de Larry Connors (*Short Term Trading Strategies That Work*): comprar si cierre > media 200 y
  RSI(2) < 10; salir al cerrar por encima de la media de 5. Solo compras.

Pasa un filtro si mejora el R medio frente a la regla en las mismas operaciones en las 6 casillas
(5 monedas, coste doble y 9 nuevas; tramos 2020-nov 2023 y dic 2023-dic 2026). Además, para servir
de algo hoy, debe mejorar también encima del filtro de calma en al menos 5 de las 6.
El riesgo según volatilidad pasa si mejora el R total con el mismo riesgo medio y no empeora la caída
máxima, en las 6 casillas.
Un sistema diario pasa si su R medio es positivo en las 6 casillas.
No se ajusta ningún número después de mirar.
