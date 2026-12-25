# Lo que usan los mejores traders, probado sobre nuestra regla (26/12/2026)

Simulación con velas 1h de Bitstamp hasta el 15/12/2026; mismas señales, salidas y costes que
`backtests/algoritmos-pro-2026-12-25`. Años: dic-23/nov-24, dic-24/nov-25, dic-25/hoy.
Regla actual: 5 monedas +0,121 R (1.184 ops, +144 R, caída 18,8); coste doble +0,081; 9 nuevas -0,027.

| Idea (de quién) | 5 operables | Coste doble | 9 monedas nuevas | Veredicto |
|---|---|---|---|---|
| Compresión antes de la ruptura, tercio o mitad más estrecha (Minervini VCP, Qullamaggie, TTM Squeeze) | +0,166/+0,171 R, mejor en los 3 años, caída 12,8-15,8 | +0,112/+0,115 | **-0,078/-0,081 (peor)**; la expansión gana allí | ❌ no pasa el examen (suerte en las 5) |
| Fuerza relativa: comprar las más fuertes de N días, vender las más débiles (O'Neil, Minervini; momento de Liu, Tsyvinski y Wu) | 3/7/14/30 días: +0,071 a +0,119 (peor); las quitadas ganan más | peor | peor o igual | ❌ (en cripto el momento entre monedas es débil, como dice la literatura) |
| Cierre fuerte: la vela de ruptura cierra en su mitad/tercio/cuarto alto (Raschke, Williams) | +0,143/+0,153/+0,169 R, mejor en los 3 años; quitadas -0,110 a +0,035 | +0,105 a +0,133 | -0,033 a -0,039 (sin mejora) | 👀 observación (no pasa el examen) |
| Tendencia diaria a favor, SMA 50 diaria (Elder, Weinstein) | +0,102 (peor); quitadas +0,205 | peor | igual | ❌ |
| Piramidar: segunda unidad en +0,5R o +1R, stop de la 1.ª a la entrada (tortugas, Livermore) | +132 a +243 R, pero caída 39-60 R (de 18,8) y peor por riesgo | +0,030 a +0,044 | mixto | ❌ (más riesgo, no más ventaja) |

## Hallazgo nuevo (hipótesis, no probada como tal)

Lo contrario de la fuerza relativa funciona: las rupturas de las monedas que **peor** lo han hecho en
los últimos 3 días entre las 5 ganan +0,248 R (335 ops; años +0,272/+0,277/+0,208; coste doble
+0,197) y en las 9 nuevas +0,037 frente a -0,027 (los 3 años en positivo). Lo mismo con la
tendencia diaria: las rupturas contra la media de 50 días ganan más. Encaja con el «retroceso corto
a corto plazo» de la literatura cripto y con la entrada en el retesteo (25/12): **una ruptura que
llega tras un retroceso funciona mejor que una que llega estirada**. Se encontró mirando, así que
hay que probarla como idea nueva, con apuesta escrita antes: vecinos 2/3/5 días, otras parejas y
el cuaderno en directo.

## Fuentes

- Liu, Tsyvinski y Wu, «Common Risk Factors in Cryptocurrency» (NBER w25882).
- Han, Kang y Ryu: con supuestos realistas, el momento de serie temporal es fuerte y el de sección
  cruzada débil; a un mes, lo que gana es el retroceso.
- VCP de Minervini: sin estudios revisados; las definiciones cambian según el código.
- Reglas de las tortugas (piramidar cada 0,5 N, stop a 2 N): sin pruebas que aíslen su efecto.
