# Registro de reglas para el tramo nuevo de 2027 (escrito el 30/12/2026, antes de empezar)

Del 01/01/2027 00:00 al 31/12/2027 23:59 UTC. Solo simulación: no se envían órdenes.
Nada de esto se cambia durante el año. Lo que se mide se apunta desde el primer día en el cuaderno.

## Reglas congeladas
| Pieza | Regla |
|---|---|
| Monedas | BTC, ETH, SOL, DOGE y XLM (pares en USD de Bitstamp) |
| Velas | 1h cerradas; 4h formadas agrupando las de 1h (la última de 4h cerrada antes del bloque de la vela) |
| Señal de compra | Cierre de 4h > EMA 50 de 4h y cierre de 1h > máximo de las 20 velas anteriores |
| Señal de venta | Cierre de 4h < EMA 50 de 4h y cierre de 1h < mínimo de las 20 velas anteriores |
| Zona | Cierre y apertura de entrada a no más de 0,5R del nivel roto |
| Entrada | Apertura de la vela siguiente, con el deslizamiento de cada moneda |
| Stop | Extremo de las 10 últimas velas de 1h; si la vela abre más allá, sale a la apertura |
| Objetivo | 2R. Si una vela toca stop y objetivo, cuenta el stop |
| Calma | Volatilidad de 10 días cerrados <= percentil 70 de su último año; si no, no se opera ese día |
| Tamaño | Referencia: 1 % fijo. Variante: 1 % × mediana del año / volatilidad, entre 0,5 % y 2 % |
| Operaciones | Una a la vez por moneda, sin límite conjunto |
| Costes | Diferencial y deslizamiento de `cripto.fugas_de` (y el doble como prueba) |

## Variante añadida el 30/12/2026 (antes de empezar): combinación mitad y mitad

Origen: `backtests/bots-publicados-2026-12-30/` (TSMOM) y medida de la combinación el 30/12/2026
(correlación diaria 0,05 con la regla; medida después de mirar, por eso 2027 decide).

| Pieza | Regla |
|---|---|
| Pata 1 | La regla de arriba con calma, riesgo **0,5 %** por operación |
| Pata 2 | TSMOM diario en las mismas 5 monedas: posición = signo del rendimiento de los últimos 365 días, decidida con el cierre diario de Bitstamp (00:00 UTC) y mantenida hasta el cierre siguiente |
| Tamaño pata 2 | Por moneda, volatilidad objetivo del 10 % anual (volatilidad de 60 días, tope 4 veces); cartera de pesos iguales, escalada para que su riesgo diario sea la mitad del total. Escala fijada aquí: la de la pata 1 en 2023-2026 (desviación diaria de la pata 1 / de la pata 2 en ese tramo) |
| Costes pata 2 | 0,10 % por unidad movida |
| Ventas | Compras y ventas en las dos patas (las ventas, solo en simulación) |

Se compara con la regla con calma al 1 % y con TSMOM solo: ganancia, caída con interés compuesto,
Sharpe y cociente. La combinación se confirma si su Sharpe y su cociente superan a los de las dos
patas por separado en 2027. Si no, no concluyente.

## Precisiones del 30/12/2026, antes de empezar (pedidas por la revisión externa)

| Punto | Definición |
|---|---|
| Momento de cada señal | Se guarda la hora UTC del cierre de la vela de señal, la última vela usada y el primer momento ejecutable (apertura de la vela siguiente). El script corre una vez al día y reconstruye las velas de 1h ya cerradas: las entradas son simuladas a la apertura siguiente, no ejecuciones reales. Comprobado: repetir el 29/12/2026 hora a hora con solo las velas cerradas da las mismas señales (173 vistas, 0 diferencias; `apuntar.py --comprobar-dia`). |
| Calma | Velas diarias cerradas. Volatilidad = desviación típica de los 10 últimos rendimientos logarítmicos diarios. Umbral = percentil 70 (interpolación lineal de numpy) de las 365 volatilidades anteriores, sin la actual. Igual al umbral = se opera. Se mira el día anterior al de la señal. Solo bloquea entradas nuevas; una operación abierta sigue con su stop y su objetivo. |
| TSMOM: orden del tamaño | Por moneda: peso = signo × mín(10 % / volatilidad de 60 días, 4) (el 4 es por moneda); cartera = media de las 5; se multiplica por la escala 3,6469; en mitad y mitad, por 0,5. La escala se calculó con datos de antes de 2027, con costes y tope incluidos. |
| Riesgo | El 0,5 % (o 1 %, o hasta 2 % en la mezcla) es sobre el capital total. Sin límite conjunto de operaciones abiertas. Las dos patas usan el mismo capital. |
| Costes TSMOM | 0,10 % del cambio de posición (en unidades de capital) cada día que cambia, incluida la entrada del primer día. No se cuenta la financiación de los cortos (no evaluable; en perpetuos, del orden de +0,01 R a favor de las ventas). |
| Stop y objetivo en la misma vela | Cuenta el stop. |
| Medición | Curva diaria en UTC. La regla se apunta el día en que se cierra cada operación; las abiertas se informan aparte valoradas a mercado (R latente) y, a 31/12/2027, se valoran al último cierre. Se empieza el 01/01/2027 sin posiciones. |
| Sharpe | Media / desviación de los rendimientos diarios × raíz de 365, igual en todas las versiones. |
| Intervalos | Remuestreo con los mismos bloques de fechas para todas las versiones; se recalcula la diferencia que decide (Sharpe y cociente) en cada remuestreo. Principal: bloques de 14 días; comprobación: 7 y 28. |

### Precisiones del 30/12/2026 (segunda revisión externa)

| Punto | Definición |
|---|---|
| Curva diaria | Cada operación de la regla, abierta o cerrada, suma cada día UTC su cambio de valor en R, valorada al cierre de la última vela de 1h del día e incluido el coste de salida estimado. El día de cierre suma lo que falta hasta su R final (comprobado: diferencia máxima 0,00005 R). Sharpe y caída salen de esta curva. El tamaño se fija sobre el patrimonio total; la curva se capitaliza día a día. |
| Tope 4x | Es un tope por moneda ANTES de la escala. Máximo teórico bruto del TSMOM: 14,5876x solo y 7,2938x en mitad y mitad, más la regla de 1h. La exposición final se apunta cada día (bruta, neta y equivalente BTC). A 30/12/2026: TSMOM solo bruta 0,51x. |
| Rebalanceo TSMOM | Señal y volatilidad con el cierre diario de Bitstamp de las 00:00 UTC del día d (365 días y 60 rendimientos simples; anualizada con raíz de 365). La nueva posición gana o pierde desde ese cierre (rendimiento del día d+1). El 0,10 % se cobra sobre el cambio del peso objetivo; el cambio de peso por movimiento de precios no se cobra (simplificación). |
| Entradas de 1h | Solo a la apertura de la vela siguiente; no hay órdenes pendientes. Si esa apertura queda fuera de la zona de 0,5R o más allá del stop, no hay entrada y la señal se descarta. La calma se decide el día de la señal, así que nada cruza a un día bloqueado. Un salto más allá del stop con la operación abierta se cierra al precio de la vela según la simulación del estudio (cuenta el stop). |
| Financiación | El TSMOM y la mezcla son resultados simulados con comisión de negociación y SIN financiación. Su efecto en 2027 es no evaluable. |
| Incidencias | Día incompleto = alguna moneda con menos de 24 velas de 1h o sin vela diaria. Se apunta en la vigilancia. Si al cierre de 2027 faltan datos de un día en alguna moneda, esa versión se marca «no evaluable» para ese día y se dice. |
| Exposición BTC | Beta de cada moneda frente a BTC con los 90 últimos rendimientos diarios cerrados. Equivalente BTC = suma de peso con signo x beta, por pata y conjunta. |
| Dinero real | No se usa en 2027 con este protocolo: falta límite conjunto de riesgo, medir ejecución, financiación y margen. |

### Precisiones del 30/12/2026 (tercera revisión externa)

| Punto | Definición |
|---|---|
| Huecos de datos | Cada ejecución vuelve a bajar todas las velas desde Bitstamp y recalcula desde el principio (sin duplicados; solo horas UTC exactas). Si falta una vela y la fuente la da más tarde, se recupera sola y se recalcula desde el hueco; lo ya apuntado (entrada, stop, objetivo, calma, hora de apuntado) no cambia y la diferencia queda en el historial del repositorio. Día incompleto = menos de 24 horas UTC distintas o sin vela diaria. Si un tramo sigue sin reconstruir al cierre y afecta a una versión, esa versión queda «no evaluable». |
| Arranque | Se cuentan señales cuya vela de señal empieza el 01/01/2027 00:00 UTC o después. Una señal de la vela de las 23:00 UTC del 31/12/2026 no cuenta. La primera entrada posible es a las 01:00 UTC del 01/01/2027 (apertura de la vela siguiente a la de las 00:00). |
| Día de cada cambio | El cambio de valor de una vela se asigna al día UTC en que CIERRA. La vela de las 23:00 del día d cierra a las 00:00 del d+1 y cuenta en el día d. |
| TSMOM, ejemplo | La vela diaria del 31/12/2026 (00:00 del 31/12 a 00:00 del 01/01) da el peso con su cierre. Ese peso gana o pierde el rendimiento de la vela del 01/01/2027. El 01/01/2027 se paga la entrada entera (se parte sin posiciones). |
| Cierre | Solo velas que cierran hasta el 01/01/2028 00:00 UTC. Las operaciones abiertas se valoran al cierre de la vela de 1h de las 23:00 UTC del 31/12/2027. |
| Patrimonio | Curva en dinero, empezando en 1. Cada operación arriesga su porcentaje del patrimonio al cierre del día anterior a su entrada; su cambio de cada día = cambio de R x ese importe. El TSMOM usa el patrimonio del día anterior. Las dos patas comparten patrimonio. Comprobado en diciembre de 2026: suma de las partes = cambio del patrimonio (diferencia 2e-16; ejemplo 03/12/2026 con 9 operaciones). |
| Exposición a BTC | Cada día se guarda, al cierre del día y por pata, el equivalente BTC con las betas de 90 días disponibles ese día. Al día siguiente se compara la estimación (equivalente x rendimiento de BTC) con el resultado observado, junto con la mayor subida intradía de BTC y los stops perdedores de ese día. |

Nota: el equivalente BTC de la regla del 30/12/2026 (-0,34) incluye DOS ventas abiertas, BTC (-0,080 x 1,00) y XLM (-0,405 x 0,64 = -0,259); el texto enviado decía por error que solo había una en XLM.

### Detalles del código que ya se aplicaban (escritos el 30/12/2026 a petición de la revisión externa)

| Punto | Cómo lo hace el código (`trader-cripto/cripto.py` y `backtests/algoritmos-pro-2026-12-25/estudio.py`) |
|---|---|
| Costes por moneda | Iguales para BTC, ETH, SOL, DOGE y XLM: diferencial 0,08 % del precio de entrada, cobrado una vez por operación (se resta 0,08 % x entrada / R); deslizamiento 0,02 % en la entrada y 0,02 % en la salida por stop o cierre forzoso; sin comisión ni financiación. La salida por objetivo no lleva deslizamiento. |
| Zona de entrada | R de la señal = distancia entre el cierre de la vela de señal y el stop. Compra: de nivel roto a nivel + 0,5 R. Venta: de nivel - 0,5 R a nivel roto. |
| Stop saltado | Si la vela abre más allá del stop, la salida es la apertura (peor que el stop) con el 0,02 % de deslizamiento. |
| Plazo máximo | Una operación que no toca stop ni objetivo en 720 velas (30 días) se cierra al cierre de esa vela, con deslizamiento. |

### Cómo se lee el resultado de 2027
- Calma frente a regla: mejora del cociente ganancia/caída **y** ganancia neta positiva. Se publica por
  separado cuánto cambia la ganancia y cuánto la caída.
- Mitad y mitad: las cuatro diferencias (Sharpe y cociente frente a cada pata) positivas.
- Etiquetas: «evidencia favorable en 2027» (cumple y los intervalos quedan por encima de cero);
  «favorable, no concluyente» (cumple, pero algún intervalo incluye el cero); «no cumple el
  criterio de 2027»; «no evaluable» (faltan datos o la métrica no está definida).
- 2027 se publica entero. Si sale no concluyente, se añade otro tramo con el mismo protocolo.

### Vigilancia durante el año (no cambia las reglas)
Cada ejecución apunta: señales que quitó la calma y su R, R latente de las abiertas, correlación
diaria de cada pata con BTC y resultado en los 5 peores días de BTC. Las incidencias de datos se
anotan aparte sin tocar lo apuntado.

### Fuera de 2027
La prueba paralela de TSMOM en futuros (oro, bonos, índices) no entra: sus datos de Yahoo no están
ajustados por cambio de contrato. Se hará aparte cuando haya datos ajustados.

## Qué se compara al final de 2027
1. Regla sin filtro, calma 1 % y mezcla hasta 2 %: ganancia y caída con interés compuesto, y el
   cociente.
2. Intervalo del 95 % de la diferencia calma - regla, con bloques de 14 días.
3. Por moneda y por lado.
La calma se confirma si mejora el cociente de la regla en 2027. Si no, se declara no concluyente.

## Pendiente fuera de este registro
Universo por volumen con monedas retiradas, coste real de los cortos con el instrumento del bróker y
réplica en otro mercado.
