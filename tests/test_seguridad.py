import json, os, subprocess, sys

H = os.path.join(os.path.dirname(__file__), "..", ".claude", "hooks", "seguridad.py")
C = "backtests/cuaderno-2027/" + "congelado"


def decide(tool, inp=None):
    r = subprocess.run([sys.executable, H], input=json.dumps({"tool_name": tool, "tool_input": inp or {}}),
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] if r.stdout.strip() else "pasa"


CASOS = [
    ("mcp__TradingView__mcp-tv-create-alert", {}, "ask"),
    ("mcp__TradingView__mcp-tv-delete-alert", {}, "ask"),
    ("mcp__TradingView__mcp-tv-stop-alerts", {}, "ask"),
    ("mcp__TradingView__mcp-tv-place-paper-order", {}, "ask"),
    ("mcp__TradingView__mcp-tv-cancel-paper-orders", {}, "ask"),
    ("mcp__TradingView__mcp-tv-close-paper-positions", {}, "ask"),
    ("mcp__TradingView__mcp-tv-update-paper-position-brackets", {}, "ask"),
    ("mcp__TradingView__mcp-tv-create-paper-account", {}, "ask"),
    ("mcp__TradingView__mcp-tv-update-pine-script", {}, "ask"),
    ("mcp__TradingView__mcp-watchlist-add-to-watchlist", {}, "ask"),
    ("mcp__alpaca__place_stock_order", {}, "ask"),
    ("mcp__alpaca__close_all_positions", {}, "ask"),
    ("mcp__TradingView__mcp-tv-get-ohlcv", {}, "pasa"),
    ("mcp__TradingView__mcp-tv-list-alerts", {}, "pasa"),
    ("mcp__TradingView__mcp-tv-list-paper-orders", {}, "pasa"),
    ("mcp__TradingView__mcp-tv-validate-pine-script", {}, "pasa"),
    ("Edit", {"file_path": "/r/" + C + "/cripto.py"}, "deny"),
    ("Write", {"file_path": C + "/nuevo.py"}, "deny"),
    ("Edit", {"file_path": "/r/backtests/cuaderno-2027/apuntar.py"}, "pasa"),
    ("Bash", {"command": "sed -i 's/a/b/' " + C + "/pro.py"}, "deny"),
    ("Bash", {"command": "echo x > " + C + "/pro.py"}, "deny"),
    ("Bash", {"command": "rm -rf " + C}, "deny"),
    ("Bash", {"command": "sed -n '1,20p' " + C + "/pro.py"}, "pasa"),
    ("Bash", {"command": "sha256sum " + C + "/*.py"}, "pasa"),
    ("Bash", {"command": "ls"}, "pasa"),
]


def test_gancho_seguridad():
    malos = [(t, i, e, d) for t, i, e in CASOS if (d := decide(t, i)) != e]
    assert not malos, malos
