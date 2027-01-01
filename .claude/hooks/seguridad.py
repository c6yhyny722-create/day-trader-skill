#!/usr/bin/env python3
"""PreToolUse hook de seguridad.

Reglas del usuario: solo análisis y simulación; nada de órdenes ni cambios en sus
alertas, scripts o listas de TradingView salvo que él lo pida; el registro de 2027
está congelado hasta 2028.

- Órdenes (bróker real o cuenta de papel) y cambios en TradingView: "ask" (decide él).
- Escribir en backtests/cuaderno-2027/congelado/: "deny".
"""
import json
import re
import sys

# Bróker (Alpaca, IBKR...) y papel de TradingView: place/submit/replace/modify/cancel/close ... order/position
ORDEN = re.compile(r"(place|submit|replace|modify|cancel|close|exercise)[-_a-z]*(order|position)", re.I)
# TradingView: alertas, cuentas de papel, scripts Pine y listas
TV = re.compile(
    r"^mcp__TradingView__mcp-("
    r"tv-(create|update|delete)-alert|tv-(restart|stop)-alerts|"
    r"tv-(create|initiate)-paper-account|tv-update-paper-position-brackets|"
    r"tv-(create|update)-pine-script|"
    r"watchlist-(create|update|delete)-watchlist|watchlist-(add-to|remove-from)-watchlist)$"
)
CONGELADO = "cuaderno-2027/congelado"
# Órdenes de shell que escriben, mueven o borran
ESCRIBE = re.compile(r"(>|\btee\b|\bsed\s+-i|\bperl\s+-[a-z]*i|\bmv\b|\bcp\b|\brm\b|\btruncate\b|"
                     r"\bchmod\b|\bln\b|\bpatch\b|git\s+(checkout|restore|apply|am|rm|mv)\b|open\([^)]*['\"][wa])")


def salida(decision, motivo):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": motivo,
    }}, ensure_ascii=False))
    return 0


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    name = data.get("tool_name") or ""
    inp = data.get("tool_input") or {}

    if name.startswith("mcp__") and ORDEN.search(name):
        return salida("ask", "ORDEN AL BRÓKER O DE PAPEL: solo análisis y simulación salvo que tú la pidas. Confírmala tú.")
    if TV.match(name):
        return salida("ask", "CAMBIO EN TU TRADINGVIEW (alertas, scripts, listas o papel): no se toca salvo que tú lo pidas. Confírmalo tú.")

    if name in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        ruta = inp.get("file_path") or inp.get("notebook_path") or ""
        if CONGELADO in ruta.replace("\\", "/"):
            return salida("deny", "REGISTRO 2027 CONGELADO: no se escribe en cuaderno-2027/congelado/ hasta 2028 (REGISTRO-2027.md).")
    if name == "Bash":
        cmd = inp.get("command") or ""
        if CONGELADO in cmd and ESCRIBE.search(cmd):
            return salida("deny", "REGISTRO 2027 CONGELADO: esta orden podría cambiar cuaderno-2027/congelado/. Solo se permite leer.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
