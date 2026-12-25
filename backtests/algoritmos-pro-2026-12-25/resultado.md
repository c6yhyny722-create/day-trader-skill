# Técnicas de profesionales sobre la regla «ruptura 20 + contexto 4h» (25/12/2026)

Simulación con velas 1h de Bitstamp hasta el 15/12/2026, mismas señales y costes (diferencial 0,08 %,
deslizamiento 0,02 % por lado). Años: dic-23/nov-24, dic-24/nov-25, dic-25/hoy. `estudio.py`, `resultado.json`.

| Técnica (fuente) | 5 operables | Coste doble | 9 monedas nuevas | Veredicto |
|---|---|---|---|---|
| Regla actual | +0,121 R, 1.184 ops, +144 R, caída 18,8 | +0,081 R, +95 R | -0,027 R, -63 R | referencia |
| **Entrada en el retesteo**: orden limitada en el nivel roto, válida 6 velas (vecinos 3 y 12) | 6: +0,121 R, +157 R, caída 19,1; 12: +0,127 R, +165 R; 3: +0,104 R | 6: +0,083; 12: +0,089 | 6: +0,022 R, +59 R; 12: +0,027 R, +72 R | ⭐ candidata (revisión del domingo) |
| Stop de tiempo: salir si en 12/24/48/72 h no llega a +1R (Kaminski y Lo, 2014) | -0,004 a +0,064 R | todos peor | peor o igual | ❌ |
| Dejar correr: al llegar a 2R stop a 1R y chandelier 3 ATR 22 (tortugas, CTA) | +0,085 R, +104 R | +0,045 | -0,033 | ❌ (el objetivo fijo 2R sigue mejor) |
| Metaetiquetado: modelo logístico reentrenado cada trimestre con el pasado (López de Prado, 2018) | +0,119/+0,125 R; las quitadas ganan igual | sin mejora | sin mejora | ❌ (no distingue las buenas) |

## Sharpe deflactado (Bailey y López de Prado, 2014)

Probabilidad de que la ventaja de la regla sea real después de haber probado muchas ideas:

| Ideas probadas | Costes normales | Costes al doble |
|---|---|---|
| 10 | 91 % | 64 % |
| 45 (lo que llevamos, aprox.) | 74 % | 37 % |
| 100 | 64 % | 27 % |

Lectura: la regla es probablemente buena, pero no está demostrada con seguridad (el listón habitual
es 95 %). Por eso cada idea nueva debe pasar el examen en datos nuevos y no solo en las 5 monedas.

## Notas de la entrada en el retesteo

- Entra con orden limitada en el nivel roto (el máximo o mínimo de 20 velas) si el precio vuelve en
  las 6 velas siguientes; si antes toca el stop, se cancela. Sin deslizamiento (orden limitada).
- En la vela de entrada solo se cuenta el stop (prudente: no sabemos el orden de los precios).
- Supone que la orden se llena al tocar el nivel; en la realidad a veces hay que pasarlo. Falta medirlo
  con un tick de margen y comprobar en el cuaderno en directo.
- Hace más operaciones (1.295 frente a 1.184) porque no descarta las que abren fuera de la zona.
