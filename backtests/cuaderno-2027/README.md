# Cuaderno de 2027 (solo simulación)

Apunta las señales de las reglas congeladas en `backtests/otra-ia-3-2026-12-30/REGISTRO-2027.md`,
desde el 01/01/2027, con velas públicas de Bitstamp. No envía órdenes.

## Uso

```
python3 backtests/cuaderno-2027/apuntar.py
```

Mejor una vez al día. Crea o actualiza aquí:
- `cuaderno.md`: resumen de las cuatro versiones (regla sin filtro, con calma, TSMOM solo y mitad y
  mitad), la posición de hoy del TSMOM y la tabla de señales de la regla.
- `cuaderno.json`: lo mismo en datos. Cada señal guarda cuándo se apuntó; su entrada, stop y objetivo
  no se cambian nunca, solo su estado (abierta o cerrada y su R).

## Detalles fijados
- Escala del TSMOM: 3,6469 (desviación diaria de la regla con calma al 1 % / la del TSMOM en
  dic 2023-dic 2026), calculada el 30/12/2026 para que cada pata pese la mitad.
- `--desde AAAA-MM-DD` y `--salida CARPETA` solo sirven para probarlo con fechas anteriores.
