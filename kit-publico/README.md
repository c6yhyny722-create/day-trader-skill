# Ruptura 20 + contexto 4h · kit gratuito

> **Contenido educativo. No es asesoramiento financiero ni una recomendación de inversión.**
> Todos los resultados son **simulaciones** con datos pasados; los resultados pasados no garantizan
> resultados futuros. **La inversión en criptoactivos no está regulada, puede no ser adecuada para
> inversores minoristas y perderse la totalidad del importe invertido.** Úsalo bajo tu responsabilidad.

Este kit acompaña al vídeo «Probé 11.232 estrategias de trading con IA… y casi todas eran humo».
Puedes copiarlo, usarlo y cambiarlo libremente (licencia MIT): solo conserva el archivo `LICENSE`.

## La regla en 3 pasos

1. **Dirección (velas de 4 horas).** Si el cierre de la vela de 4h anterior a la que está en curso está por
   encima de su media exponencial de 50 velas, solo se buscan **compras**; si está por debajo, solo **ventas**.
2. **Señal (velas de 1 hora cerradas).** Compra: una vela cierra por encima del máximo de las 20 velas
   anteriores. Venta: cierra por debajo del mínimo de las 20 anteriores.
3. **Salida.** Stop en el mínimo de las últimas 10 velas (máximo, en ventas). Objetivo a 2R (dos veces
   la distancia al stop). No se mueve nada después. Si el precio ya se ha alejado más de 0,5R del nivel
   roto cuando vas a entrar, no se persigue.

«R» es lo que arriesgas en una operación. Tamaño: arriesga siempre el mismo porcentaje pequeño de tu
cuenta (por ejemplo, 0,5 % o 1 %).

## Lo que salió en la simulación

BTC, ETH, SOL, DOGE y XLM · velas de Bitstamp del 28/11/2023 al 02/12/2026 · con diferencial,
deslizamiento y entrada en la vela siguiente:

| Dato | Valor |
|---|---|
| Resultado medio por operación | +0,09 R (1.191 operaciones) |
| Contra entradas al azar con la misma gestión | gana en el 91 % al 100 % de las pruebas |
| Peor racha (con máximo 3 operaciones a la vez) | 14 pérdidas seguidas |
| Meses en negativo | 16 de 37 |
| Caída máxima arriesgando el 1 % | -20 % |

En otras 9 monedas (LINK, XRP, ADA, LTC, BCH, AVAX, DOT, UNI, AAVE) la regla **pierde** (-0,03 R):
no funciona en cualquier moneda.

## Idea en pruebas (no forma parte de la regla)

**Filtro de calma:** no operar si la volatilidad de BTC de los últimos 10 días está en el 30 % más
alto de su último año. En la simulación sube el resultado medio de +0,09 R a +0,13 R y aprueba el examen
en las 9 monedas nuevas, pero todavía se está comprobando con datos en vivo. Tómalo como hipótesis.

## Cómo usar el indicador en TradingView

1. Abre TradingView, un gráfico de **1 hora** (recomendado `BITSTAMP:BTCUSD`).
2. Abre el **Editor de Pine**, crea un indicador nuevo, borra lo que trae y pega
   `ruptura-20-contexto-4h.pine`. Guarda y pulsa **Añadir al gráfico**.
3. En los ajustes elige tus monedas (formato `EXCHANGE:SIMBOLO`).
4. Si quieres avisos: crea **una sola alerta** con la condición del indicador. El indicador
   **no envía órdenes**; solo avisa.

## Créditos

- Basado en un proyecto de código abierto con licencia MIT de Jake Schincariol.
- Precios públicos de Bitstamp. TradingView, Bitstamp y las demás marcas citadas pertenecen a sus
  titulares, que no patrocinan ni avalan este kit.
- Estudio hecho con ayuda de IA (Claude, de Anthropic).
