#!/usr/bin/env bash
# Corre los tests y muestra solo lo importante (fallos + total).
# Uso: .claude/check.sh                -> todos
#      .claude/check.sh tests/test_x.py -> solo ese archivo
cd "$(dirname "$0")/.." || exit 1
python -m pytest -q -p no:cacheprovider --tb=line --no-header "${@:-tests}" 2>&1 \
  | grep -E "^(FAILED|ERROR)|passed|failed|error|^/.*:[0-9]+: " | tail -25
