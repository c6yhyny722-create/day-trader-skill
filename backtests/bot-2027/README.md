# Bot de señales 2027 (solo simulación)

Cuenta de papel «mitad y mitad» con las reglas congeladas de
`backtests/otra-ia-3-2026-12-30/REGISTRO-2027.md`. **No tiene código de bróker: nunca envía órdenes.**
Da fichas; la persona decide.

```
python3 backtests/bot-2027/bot.py --capital 10000
```

Mejor cada hora, unos minutos después de la hora en punto. El cuaderno diario
(`backtests/cuaderno-2027/apuntar.py`) sigue siendo el registro oficial; el bot solo avisa a tiempo.

| Avisa de | Detalle |
|---|---|
| Señal nueva de la regla de 1h | Zona de entrada, stop, objetivo aproximado, riesgo (0,5 % del patrimonio de papel) y cantidad |
| Señal bloqueada por la calma | Se dice, sin ficha |
| Operaciones cerradas en las 2 últimas horas | Su R |
| TSMOM tras el cierre diario (00:00-02:00 UTC) | Posición objetivo por moneda en dólares y cambio |
| Avisos de seguridad (no cambian las reglas) | Datos viejos, 4 o más stops en 24 h, caída de la cuenta de papel de 20 % o más |

Seguridad, tomada de bots publicados (Freqtrade: modo «dry-run» y «protections»):
- Sin conexión a ningún bróker y sin claves.
- Interruptor de parada: si existe `backtests/bot-2027/PARAR`, no da fichas.
- Los avisos de seguridad solo informan: cambiar una regla espera a la revisión de 2028.

Prueba: `--desde 2026-12-01 --ahora "2026-12-29 16:03"` repite el bot en ese momento
(dio la venta de XLM de las 17:00 de Madrid del 29/12/2026).

Revisión semanal: `python3 backtests/bot-2027/revisar.py` comprueba que el código congelado no ha
cambiado y resume la semana del cuaderno (no baja datos).
