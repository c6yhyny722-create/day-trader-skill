# Reglas para gastar pocos tokens

Respuestas en español, cortas y claras. Sin repetir lo ya dicho.

## Antes de hacer nada
- Si una skill `trader-*` cubre la tarea, usarla: su script hace el trabajo y solo devuelve el resultado.
- No volver a leer archivos ya leídos en esta sesión. No releer un archivo tras editarlo.

## Leer poco
- Buscar con `grep -n` y leer solo el trozo (`sed -n 'A,Bp'`), no archivos enteros.
- No abrir `tests/fixtures/` (datos grandes) salvo para depurar un test concreto.
- Resultados grandes (datos, listas, JSON): guardarlos en archivo y mostrar solo un resumen.

## Probar poco y bien
- Tras un cambio: `.claude/check.sh <archivo_de_test>` (solo ese test). Todo junto: `.claude/check.sh`.
- El script ya filtra la salida: solo líneas de fallo y el total.

## Trabajar en bucle, no a base de mensajes
- Lo repetitivo (revisar varias monedas, varios tests, varios archivos) va en un script con un bucle que imprime una tabla corta, no en muchas llamadas sueltas.
- Varias llamadas independientes: en el mismo turno, a la vez.
- No lanzar subagentes salvo que se pida.

## Al responder
- Tabla o pasos numerados; nada de explicar lo que no se pregunta.
- Si la tarea es simple, hacerla sin plan previo.

## Registro de 2027 (congelado)
- `backtests/cuaderno-2027/` (con `congelado/`), `backtests/bot-2027/` y `backtests/bot-otra-ia-2027/` siguen las reglas de `REGISTRO-2027.md`: no cambiar señales, stops, costes ni tamaño hasta 2028.
- Las mejoras que no cambian señales sí se pueden instalar. Las que cambian señales van como candidatas (ver `backtests/bot-2027/MEJORAS.md`).
- Tras tocar algo de eso: `python3 backtests/bot-otra-ia-2027/comparar.py` debe decir COINCIDEN.
