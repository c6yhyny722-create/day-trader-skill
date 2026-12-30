#!/usr/bin/env python3
"""Simulación 2027 con datos públicos de Bitstamp. Python 3.10+."""
import argparse
import calendar
import csv
import json
import math
import os
import random
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, astuple, replace
from datetime import datetime, timezone
from pathlib import Path
from statistics import median, pstdev, variance
from tempfile import NamedTemporaryFile
from urllib.parse import urlencode
from urllib.request import urlopen
from zoneinfo import ZoneInfo

UTC = timezone.utc
HOUR, DAY = 3600, 86400
ASSETS = ("btc", "eth", "sol", "doge", "xlm")
VERSIONS = {
    "base": "Regla sin filtro 1 %",
    "calma": "Regla con calma 1 %",
    "mezcla": "Mezcla hasta 2 %",
    "tsmom": "TSMOM solo",
    "mitad": "Mitad y mitad",
}
NA = "no evaluable"
MAX_HOURS = 720  # pro.simular, versión base del cuaderno original.


def stamp(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError("La fecha requiere zona horaria. Usa Z para UTC.")
    return int(dt.timestamp())


def iso(value):
    return datetime.fromtimestamp(value, UTC).isoformat()


START, END = stamp("2027-01-01T00:00Z"), stamp("2028-01-01T00:00Z")
HISTORY = stamp("2020-01-01T00:00Z")


@dataclass(frozen=True)
class Candle:
    open: float
    high: float
    low: float
    close: float


def get_page(symbol, step, end, size):
    params = urlencode(dict(step=step, end=end, limit=size, exclude_current_candle="true"))
    url = f"https://www.bitstamp.net/api/v2/ohlc/{symbol}usd/?{params}"
    for attempt in range(3):
        try:
            with urlopen(url, timeout=30) as response:
                return json.load(response)["data"]["ohlc"]
        except (OSError, ValueError, KeyError) as error:
            if attempt == 2:
                raise RuntimeError(f"Bitstamp {symbol.upper()} {step}s hasta {iso(end)}") from error
            time.sleep(2 ** attempt)


def download(symbol, step, begin, end):
    """Descarga ventanas fijas. Una respuesta vacía queda registrada como hueco."""
    candles = {}
    bound = end // step * step
    while bound > begin:
        count = min(999, (bound - begin) // step)
        lower = bound - count * step
        for row in get_page(symbol, step, bound - step, count + 1):
            t = int(row["timestamp"])
            if t % step:
                raise ValueError(f"Marca de tiempo irregular de Bitstamp: {symbol}, {t}")
            if lower <= t < bound:
                candle = Candle(*(float(row[k]) for k in ("open", "high", "low", "close")))
                if not all(math.isfinite(x) and x > 0 for x in astuple(candle)):
                    raise ValueError(f"Precio inválido de Bitstamp: {symbol}, {iso(t)}")
                if not candle.low <= min(candle.open, candle.close) <= max(candle.open, candle.close) <= candle.high:
                    raise ValueError(f"OHLC inválido de Bitstamp: {symbol}, {iso(t)}")
                if t in candles and candles[t] != candle:
                    raise ValueError(f"Velas en conflicto de Bitstamp: {symbol}, {iso(t)}")
                candles[t] = candle
        bound = lower
    return candles


def returns(candles, end, count):
    """Serie consecutiva de rendimientos con el último cierre en end."""
    try:
        closes = [candles[t].close for t in range(end - (count + 1) * DAY, end, DAY)]
    except KeyError:
        return None
    return [b / a - 1 for a, b in zip(closes, closes[1:])]


def percentile(values, p):
    ordered = sorted(values)
    index = (len(values) - 1) * p
    left, right = math.floor(index), math.ceil(index)
    return ordered[left] + (ordered[right] - ordered[left]) * (index - left)


def regime(candles, end):
    series = returns(candles, end, 375)
    if series is None:
        return None
    series = [math.log1p(r) for r in series]
    vol = pstdev(series[-10:])
    reference = [pstdev(series[i:i + 10]) for i in range(365)]
    if vol > percentile(reference, 0.70):
        return False, 0.0
    return True, min(0.02, max(0.005, 0.01 * round(median(reference) / vol, 4))) if vol else 0.01


def tsmom_weight(candles, end):
    series = returns(candles, end, 365)
    if series is None:
        return None
    trend = candles[end - DAY].close / candles[end - 366 * DAY].close - 1
    vol = pstdev(series[-60:]) * math.sqrt(365)
    if vol == 0:
        return None
    return ((trend > 0) - (trend < 0)) * min(0.10 / vol, 4) * 3.6469 / len(ASSETS)


def beta(asset, daily, end):
    if asset == "btc":
        return 1.0
    x = returns(daily["btc"], end, 90)
    y = returns(daily[asset], end, 90)
    if x is None or y is None or not variance(x):
        return None
    mx, my = sum(x) / 90, sum(y) / 90
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (89 * variance(x))


def ema_context(hourly):
    result, ema, seed = {}, None, []
    for start in range(min(hourly, default=START) // (4 * HOUR) * (4 * HOUR),
                       max(hourly, default=START) + 1, 4 * HOUR):
        if any(t not in hourly for t in range(start, start + 4 * HOUR, HOUR)):
            ema, seed = None, []
            continue
        close = hourly[start + 3 * HOUR].close
        if ema is None:
            seed.append(close)
            if len(seed) < 50:
                continue
            ema = sum(seed) / len(seed)
        else:
            ema = close * (2 / 51) + ema * (1 - 2 / 51)
        result[start + 4 * HOUR] = (close, ema)
    return result


@dataclass(frozen=True)
class Entry:
    asset: str
    time: int
    direction: int
    entry: float
    stop: float
    target: float
    risk: float
    fee_r: float
    calm: bool | None
    dynamic_risk: float | None
    slippage: float


def entry_for(asset, at, hourly, daily, contexts, costs):
    context = contexts.get((at - HOUR) // (4 * HOUR) * (4 * HOUR))
    if context is None or any(t not in hourly for t in range(at - 21 * HOUR, at + HOUR, HOUR)):
        return None
    previous = [hourly[t] for t in range(at - 21 * HOUR, at - HOUR, HOUR)]
    last = previous[-9:] + [hourly[at - HOUR]]
    close = last[-1].close
    high, low = max(c.high for c in previous), min(c.low for c in previous)
    if context[0] > context[1] and close > high:
        direction, level, stop = 1, high, min(c.low for c in last)
    elif context[0] < context[1] and close < low:
        direction, level, stop = -1, low, max(c.high for c in last)
    else:
        return None
    opening = hourly[at].open
    width = 0.5 * abs(close - stop)
    if not (0 <= direction * (close - level) <= width
            and 0 <= direction * (opening - level) <= width
            and direction * (opening - stop) > 0):
        return None
    state = regime(daily, at // DAY * DAY)
    entry = opening * (1 + direction * costs["deslizamiento"])
    distance = direction * (entry - stop)
    if distance <= 0:
        return None
    return Entry(asset, at, direction, entry, stop, entry + direction * 2 * distance,
                 0.01, costs["diferencial"] * entry / distance, state[0] if state else None,
                 state[1] if state else None, costs["deslizamiento"])



@dataclass
class Trade:
    signal: Entry
    cash_risk: float
    r: float

    def advance(self, candle, at):
        e = self.signal
        stop = candle.low <= e.stop if e.direction == 1 else candle.high >= e.stop
        target = candle.high >= e.target if e.direction == 1 else candle.low <= e.target
        timed = at + HOUR - e.time >= MAX_HOURS * HOUR
        mark = candle.close
        if stop:
            mark = e.stop
            if e.direction * (candle.open - e.stop) < 0:
                mark = candle.open
            mark *= 1 - e.direction * e.slippage
        elif target:
            mark = e.target
        elif timed:
            mark *= 1 - e.direction * e.slippage
        new_r = e.direction * (mark - e.entry) / abs(e.entry - e.stop) - e.fee_r
        change = (new_r - self.r) * self.cash_risk
        self.r = new_r
        return change, stop or target or timed, stop and new_r < 0


def equivalent(weights, betas):
    if any(w and betas[asset] is None for asset, w in weights.items()):
        return None
    return sum(w * betas[asset] for asset, w in weights.items() if w)


def run_version(version, hours, daily, cutoff, setup, contexts, known, cursor):
    use_hours = version != "tsmom"
    scale = {"tsmom": 1.0, "mitad": 0.5}.get(version, 0)
    active, days, added, last_exit = [], {}, [], {}
    equity, last_weights = 1.0, dict.fromkeys(ASSETS, 0.0)
    op_end = min(cutoff // HOUR * HOUR, END)
    end_day = op_end // DAY * DAY
    prior_valid = True
    for day in range(START, op_end, DAY):
        complete = day + DAY <= end_day
        missing_daily = [a.upper() for a in ASSETS if day not in daily[a]]
        missing_hours = [a.upper() for a in ASSETS if any(
            t not in hours[a] for t in range(day, min(day + DAY, op_end), HOUR))]
        daily_ok = not missing_daily
        rule_cash, trend_cash, stops = 0.0, 0.0, 0
        hour_ok = True
        if use_hours:
            for at in range(day, min(day + DAY, op_end), HOUR):
                for asset in ASSETS:
                    candle = hours[asset].get(at)
                    entry = known.get((asset, at))
                    has_trade = any(t.signal.asset == asset for t in active)
                    if (version == "base" and candle is not None and entry is None and not has_trade
                            and at >= max(START + HOUR, cursor) and last_exit.get(asset) != at - HOUR):
                        entry = entry_for(asset, at, hours[asset], daily[asset], contexts[asset],
                                          setup["costes_1h"][asset])
                        if entry is not None:
                            added.append(entry)
                    if entry is not None:
                        if has_trade:
                            hour_ok = False  # Una corrección ha creado un solapamiento.
                        active.append(Trade(entry, equity * entry.risk, 0.0))
                    if candle is None:
                        hour_ok = False
                        continue
                    for trade in list(active):
                        if trade.signal.asset == asset:
                            change, closed, stopped = trade.advance(candle, at)
                            rule_cash += change
                            stops += stopped
                            if closed:
                                active.remove(trade)
                                last_exit[asset] = at
        if not complete:
            break
        next_weights = {a: scale * w if w is not None else None
                        for a in ASSETS for w in [tsmom_weight(daily[a], day + DAY)]} if scale else {}
        weights = {a: scale * w if w is not None else None
                   for a in ASSETS for w in [tsmom_weight(daily[a], day)]} if scale else {}
        trend_ok = not scale or (daily_ok and all(w is not None for w in weights.values()))
        if scale and trend_ok:
            for a, w in weights.items():
                day_return = daily[a][day].close / daily[a][day - DAY].close - 1
                trend_cash += equity * (w * day_return - 0.001 * abs(w - last_weights[a]))
            last_weights = weights
        base = equity
        equity += rule_cash + trend_cash
        betas = {a: beta(a, daily, day + DAY) for a in ASSETS}
        positions = dict.fromkeys(ASSETS, 0.0)
        if equity > 0:
            for trade in active:
                entry = trade.signal
                positions[entry.asset] += entry.direction * entry.risk * entry.entry / abs(entry.entry - entry.stop)
        rule_eq = equivalent(positions, betas) if use_hours and hour_ok and equity > 0 else None
        trend_eq = equivalent(next_weights, betas) if scale and all(
            w is not None for w in next_weights.values()) else None
        parts = ([rule_eq] if use_hours else []) + ([trend_eq] if scale else [])
        valid = daily_ok and hour_ok and trend_ok and base > 0 and equity > 0
        if use_hours and hour_ok:
            for asset in ASSETS:
                if any(contexts[asset].get((t - HOUR) // (4 * HOUR) * (4 * HOUR)) is None
                       for t in range(day, day + DAY, HOUR)):
                    valid = False
                if any(t not in hours[asset] for t in range(day - 21 * HOUR, day, HOUR)):
                    valid = False
                if version != "base" and regime(daily[asset], day) is None:
                    valid = False
        btc = daily["btc"]
        btc_return = btc[day].close / btc[day - DAY].close - 1 if day in btc and day - DAY in btc else None
        btc_high = max((hours["btc"][t].high for t in range(day, day + DAY, HOUR)
                        if t in hours["btc"]), default=None)
        if not all(t in hours["btc"] for t in range(day, day + DAY, HOUR)):
            btc_high = None
        upswing = btc_high / hours["btc"][day].open - 1 if btc_high is not None else None
        day_valid = valid
        valid = valid and prior_valid
        prior_valid = valid
        ret = (rule_cash + trend_cash) / base if valid else None
        prev = days.get(day - DAY, {})
        estimate = prev["eq_total"] * btc_return if prev.get("eq_total") is not None and btc_return is not None else None
        days[day] = dict(valid=valid, dia_completo=day_valid, sin_1h=' '.join(missing_hours), sin_diaria=' '.join(missing_daily),
                         equity=equity, rule_cash=rule_cash, trend_cash=trend_cash,
                         residual=equity - base - (rule_cash + trend_cash), ret=ret,
                         eq_rule=rule_eq if valid else None, eq_tsmom=trend_eq if valid else None,
                         eq_total=sum(parts) if valid and all(x is not None for x in parts) else None,
                         btc_return=btc_return, estimate=estimate, upswing=upswing, stops=stops if valid else None)
    return days, added


def load_setup(path):
    setup = json.loads(path.read_text())
    costs = setup.get("costes_1h", {})
    valid_costs = all(isinstance(costs.get(a), dict) and all(
        type(costs[a].get(key)) in (int, float) and 0 <= costs[a][key] < 1
        for key in ("diferencial", "deslizamiento")) for a in ASSETS)
    missing = []
    if not valid_costs:
        missing.append("diferencial y deslizamiento por moneda")
    return setup, missing


def open_db(path):
    db = sqlite3.connect(path, timeout=30)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY, at TEXT NOT NULL, cutoff INTEGER NOT NULL,
            cutoff_1h INTEGER, setup TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS candles (
            asset TEXT, step INTEGER, t INTEGER, value TEXT NOT NULL,
            PRIMARY KEY (asset, step, t)
        );
        CREATE TABLE IF NOT EXISTS revisions (
            run_id INTEGER, asset TEXT, step INTEGER, t INTEGER, before TEXT, after TEXT
        );
        CREATE TABLE IF NOT EXISTS entries (
            version TEXT, asset TEXT, t INTEGER, value TEXT NOT NULL, run_id INTEGER NOT NULL,
            PRIMARY KEY (version, asset, t)
        );
        CREATE TABLE IF NOT EXISTS comparisons (
            run_id INTEGER, version TEXT, asset TEXT, t INTEGER, official TEXT, replay TEXT
        );
    """)
    return db


def archive_candles(db, run_id, asset, step, candles):
    old = dict(db.execute("SELECT t,value FROM candles WHERE asset=? AND step=?", (asset, step)))
    new = {t: json.dumps(astuple(c)) for t, c in candles.items()}
    for t in sorted(old.keys() | new.keys()):
        previous, current = old.get(t), new.get(t)
        if previous == current:
            continue
        if run_id > 1:
            db.execute("INSERT INTO revisions VALUES (?,?,?,?,?,?)",
                       (run_id, asset, step, t, previous, current))
        if current is None:
            db.execute("DELETE FROM candles WHERE asset=? AND step=? AND t=?", (asset, step, t))
        else:
            db.execute("INSERT OR REPLACE INTO candles VALUES (?,?,?,?)", (asset, step, t, current))


def variant_entries(entries, version):
    if version == "base":
        return entries
    if version == "tsmom":
        return {}
    return {key: replace(e, risk=e.dynamic_risk if version == "mezcla" else
                         (0.005 if version == "mitad" else 0.01))
            for key, e in entries.items() if e.calm}


def run_study(db, prices, cutoff, setup, pending):
    hours, daily = ({a: prices[a, step] for a in ASSETS} for step in (HOUR, DAY))
    contexts = {a: ema_context(hours[a]) for a in ASSETS} if not pending else {}
    db.execute("BEGIN IMMEDIATE")
    latest = db.execute("SELECT MAX(cutoff) FROM runs").fetchone()[0]
    lock = db.execute("SELECT setup FROM runs WHERE cutoff_1h IS NOT NULL ORDER BY id LIMIT 1").fetchone()
    cutoff_1h = db.execute("SELECT MAX(cutoff_1h) FROM runs").fetchone()[0]
    setup_text = json.dumps(setup, sort_keys=True)
    if latest is not None and cutoff < latest:
        raise ValueError("El corte es anterior al último registrado. Usa otra carpeta para pruebas.")
    if lock is not None and lock[0] != setup_text:
        raise ValueError("La configuración difiere de la ya registrada para 1h.")
    # El instante de corte es el de la captura. La hora de anotación se conserva aparte.
    at = datetime.now(UTC).isoformat()
    first_unseen = max(START + HOUR, cutoff_1h or START + HOUR)
    new_cutoff_1h = min(cutoff // HOUR * HOUR, END) if not pending and cutoff >= START + 2 * HOUR else None
    run_id = db.execute("INSERT INTO runs (at,cutoff,cutoff_1h,setup) VALUES (?,?,?,?)",
                        (at, cutoff, new_cutoff_1h, setup_text)).lastrowid
    for (asset, step), values in prices.items():
        archive_candles(db, run_id, asset, step, values)
    results, difference_counts = {}, {}
    base_entries = {}
    replay_entries = {}
    for version in VERSIONS:
        if version != "tsmom" and pending:
            results[version] = {}
            continue
        if version == "base":
            base_entries = {(asset, t): Entry(**json.loads(value)) for asset, t, value in db.execute(
                "SELECT asset,t,value FROM entries WHERE version='base'")}
            results[version], added = run_version(version, hours, daily, cutoff, setup, contexts,
                                                  base_entries, first_unseen)
            for entry in added:
                db.execute("INSERT INTO entries VALUES (?,?,?,?,?)",
                           (version, entry.asset, entry.time, json.dumps(entry.__dict__), run_id))
                base_entries[entry.asset, entry.time] = entry
            _, replay = run_version(version, hours, daily, cutoff, setup, contexts, {}, START + HOUR)
            replay_entries = {(e.asset, e.time): e for e in replay}
        else:
            derived = variant_entries(base_entries, version)
            results[version], _ = run_version(version, hours, daily, cutoff, setup, contexts, derived, END)
        if version == "tsmom":
            continue
        official = variant_entries(base_entries, version)
        reconstructed = variant_entries(replay_entries, version)
        difference_counts[version] = 0
        for key in sorted(official.keys() | reconstructed.keys()):
            old, new = official.get(key), reconstructed.get(key)
            if old != new:
                db.execute("INSERT INTO comparisons VALUES (?,?,?,?,?,?)", (
                    run_id, version, *key, json.dumps(old.__dict__) if old else None,
                    json.dumps(new.__dict__) if new else None))
                difference_counts[version] += 1
    db.commit()
    return results, difference_counts, run_id


def value(x, percent=False):
    return NA if x is None else (f"{x:+.2%}" if percent else f"{x:+.6f}")


def metrics(series, start, end, rate):
    selected = [series.get(t) for t in range(start, end, DAY)]
    if not selected or any(not row or not row["valid"] for row in selected):
        return None, None, None
    if any(not series.get(t, {}).get("valid") for t in range(START, start, DAY)):
        return None, None, None
    peak = base = series[start - DAY]["equity"] if start > START else 1.0
    drawdown = 0.0
    returns_ = []
    for row in selected:
        peak = max(peak, row["equity"])
        drawdown = max(drawdown, 1 - row["equity"] / peak)
        returns_.append(row["ret"])
    sigma = pstdev(returns_) if len(returns_) >= 2 else 0
    sharpe = (sum(returns_) / len(returns_) - rate) / sigma * math.sqrt(365) if sigma else None
    return selected[-1]["equity"] / base - 1, drawdown, sharpe


def metrics_from_returns(series):
    equity = peak = 1.0
    drawdown = 0.0
    for daily_return in series:
        equity *= 1 + daily_return
        peak = max(peak, equity)
        drawdown = max(drawdown, 1 - equity / peak)
    vol = pstdev(series)
    return ((equity - 1) / drawdown if drawdown else None,
            sum(series) / len(series) * math.sqrt(365) / vol if vol else None)


def annual_result(results):
    """Intervalos por bloques emparejados. Solo se llama tras el cierre anual."""
    days = range(START, END, DAY)
    required = ("base", "calma", "tsmom", "mitad")
    if any(not results[v].get(t, {}).get("valid") for v in required for t in days):
        return ["", "## Resultado del protocolo anual", "", NA]
    series = {v: [results[v][t]["ret"] for t in days] for v in required}
    estimates = {v: metrics_from_returns(s) for v, s in series.items()}
    comparisons = [("Calma frente a regla · ganancia/caída", "calma", "base", 0),
                   ("Mitad frente a calma · ganancia/caída", "mitad", "calma", 0),
                   ("Mitad frente a calma · Sharpe", "mitad", "calma", 1),
                   ("Mitad frente a TSMOM · ganancia/caída", "mitad", "tsmom", 0),
                   ("Mitad frente a TSMOM · Sharpe", "mitad", "tsmom", 1)]
    diffs = [estimates[a][i] - estimates[b][i] if estimates[a][i] is not None
             and estimates[b][i] is not None else None for _, a, b, i in comparisons]
    intervals = {}
    n = len(days)
    for block in (14, 7, 28):
        rng = random.Random(7)
        distributions = [[] for _ in comparisons]
        for _ in range(2000):
            indices = [(start + i) % n for start in
                       (rng.randrange(n) for _ in range(math.ceil(n / block)))
                       for i in range(block)][:n]
            drawn = {v: metrics_from_returns([s[i] for i in indices]) for v, s in series.items()}
            for i, (_, a, b, metric) in enumerate(comparisons):
                left, right = drawn[a][metric], drawn[b][metric]
                if left is not None and right is not None:
                    distributions[i].append(left - right)
        intervals[block] = [(percentile(d, 0.025), percentile(d, 0.975)) if len(d) == 2000
                            else None for d in distributions]

    def status(positions, condition=True):
        if any(diffs[i] is None for i in positions):
            return NA
        if not condition or any(diffs[i] <= 0 for i in positions):
            return "no cumple el criterio de 2027"
        primary = [intervals[14][i] for i in positions]
        if any(x is None for x in primary):
            return NA
        return ("evidencia favorable en 2027" if all(x[0] > 0 for x in primary)
                else "favorable, no concluyente")

    calm_gain = results["calma"][END - DAY]["equity"] - 1
    lines = ["", "## Resultado del protocolo anual", "",
             f"- Calma frente a regla: {status([0], calm_gain > 0)}.",
             f"- Mitad y mitad: {status(range(1, 5))}.", "",
             "| Comparación | Diferencia | IC 95 % · 14 días | 7 días | 28 días |",
             "|---|---:|---:|---:|---:|"]
    for i, (label, _, _, _) in enumerate(comparisons):
        cells = [f"[{value(x[0])}, {value(x[1])}]" if x is not None else NA
                 for x in (intervals[b][i] for b in (14, 7, 28))]
        lines.append("| " + " | ".join([label, value(diffs[i]), *cells]) + " |")
    return lines


def report(results, cutoff, month, pending, differences, run_id, setup):
    first = stamp(f"2027-{month:02d}-01T00:00Z")
    last = first + calendar.monthrange(2027, month)[1] * DAY
    observed = min(last, cutoff // DAY * DAY)
    complete = observed == last
    title = f"# Simulación Bitstamp · 2027-{month:02d}"
    status = "Cierre mensual" if complete else "Mes en curso o todavía sin datos de 2027"
    lines = [title, "", f"{status}. Corte de captura UTC {iso(cutoff)}. Ejecución {run_id}.", "",
             "| Versión | Datos del mes | Ret. mes | Ret. año | Caída mes | Caída año | Sharpe año |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for version, label in VERSIONS.items():
        series = results[version]
        days = range(first, observed, DAY)
        count = sum(not series.get(t, {}).get("dia_completo") for t in days)
        missing = count if series else NA
        m, md, _ = metrics(series, first, last, setup["tipo_libre_riesgo_diario"])
        y, yd, sh = metrics(series, START, last, setup["tipo_libre_riesgo_diario"])
        data_status = f"{missing} días incompletos" if isinstance(missing, int) else missing
        lines.append(f"| {label} | {data_status} | {value(m, True)} | {value(y, True)} | "
                     f"{value(md, True)} | {value(yd, True)} | {value(sh)} |")
    mix = results["mitad"]
    rows = [mix.get(t) for t in range(first, last, DAY)]
    ok = bool(rows) and all(row and row["valid"] for row in rows) and all(
        mix.get(t, {}).get("valid") for t in range(START, first, DAY))
    reconciled = [value(sum(row[field] for row in rows)) if ok else NA
                  for field in ("rule_cash", "trend_cash", "residual")]
    lines += ["", "| Conciliación mitad y mitad | Regla | TSMOM | Diferencia |",
              "|---|---:|---:|---:|",
              f"| Aportaciones del mes | {reconciled[0]} | {reconciled[1]} | {reconciled[2]} |",
              "", "| Eq. BTC al cierre | Regla | TSMOM | Total |",
              "|---|---:|---:|---:|"]
    close = mix.get(last - DAY, {}) if ok else {}
    lines.append(f"| Mitad y mitad | {value(close.get('eq_rule'))} | {value(close.get('eq_tsmom'))} | "
                 f"{value(close.get('eq_total'))} |")
    exceptions = [(t, r) for t, r in mix.items() if first <= t < last and
                  r["estimate"] is not None and r["ret"] is not None and r["ret"] < r["estimate"]]
    lines += ["", "| Mayor pérdida frente a la estimación | Eq. BTC previo | BTC día | Estimado | "
              "Observado | Máx. subida BTC | Stops perdedores |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    if exceptions and ok:
        t, row = min(exceptions, key=lambda x: x[1]["ret"] - x[1]["estimate"])
        prior = mix.get(t - DAY, {}).get("eq_total")
        lines.append(f"| {iso(t)[:10]} | {value(prior)} | {value(row['btc_return'], True)} | "
                     f"{value(row['estimate'], True)} | {value(row['ret'], True)} | "
                     f"{value(row['upswing'], True)} | {row['stops']} |")
    else:
        status = "Sin días por debajo de la estimación" if ok and any(
            row["estimate"] is not None for row in rows) else NA
        lines.append("| " + " | ".join([status] + [NA] * 6) + " |")
    if month == 12 and complete:
        lines += annual_result(results)
    if pending:
        lines += ["", "Pendiente para las versiones con regla 1h: " + ", ".join(pending) + "."]
    if differences:
        lines += ["", "Entradas que difieren del recálculo: " + ", ".join(
            f"{VERSIONS[k]} {v}" for k, v in differences.items()) + "."]
    return "\n".join(lines) + "\n"


def atomic_write(path, write):
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=path.parent, delete=False) as t:
        temp = Path(t.name)
        try:
            write(t)
            t.flush()
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def save_outputs(path, results, db, cutoff, month, pending, differences, run_id, setup):
    body = report(results, cutoff, month, pending, differences, run_id, setup)
    atomic_write(path / f"{run_id:04d}-informe-2027-{month:02d}.md", lambda f: f.write(body))

    def daily_csv(file):
        fields = ["valid", "dia_completo", "sin_1h", "sin_diaria", "equity", "rule_cash", "trend_cash", "residual", "ret",
                  "eq_rule", "eq_tsmom", "eq_total", "btc_return", "estimate", "upswing", "stops"]
        writer = csv.writer(file)
        writer.writerow(["version", "dia_utc", *fields])
        for version, series in results.items():
            for day, row in series.items():
                values = [row[field] if row[field] is not None and (row["valid"] or field in {"valid", "dia_completo", "sin_1h", "sin_diaria"}) else NA
                          for field in fields]
                writer.writerow([version, iso(day)[:10], *values])

    def entries_csv(file):
        writer = csv.writer(file)
        writer.writerow(["version", "moneda", "inicio_vela_senal_utc", "cierre_senal_y_entrada_simulada_utc", "apuntada_utc", "lado", "precio_entrada",
                         "stop", "objetivo", "riesgo_fraccion", "coste_r", "calma"])
        for version, asset, t, at, payload in db.execute(
            "SELECT e.version,e.asset,e.t,r.at,e.value FROM entries e JOIN runs r ON r.id=e.run_id "
            "WHERE r.id<=? ORDER BY e.t,e.version,e.asset", (run_id,)):
            entry = Entry(**json.loads(payload))
            writer.writerow([version, asset.upper(), iso(t - HOUR), iso(t), at, "compra" if entry.direction == 1 else "venta",
                             entry.entry, entry.stop, entry.target, entry.risk, entry.fee_r,
                             entry.calm if entry.calm is not None else NA])

    atomic_write(path / f"{run_id:04d}-diario.csv", daily_csv)
    atomic_write(path / f"{run_id:04d}-entradas.csv", entries_csv)
    print(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path(__file__).with_name("config.json"))
    parser.add_argument("--salida", type=Path, default=Path("resultados"))
    parser.add_argument("--mes", type=int, choices=range(1, 13))
    parser.add_argument("--verificar-fuente", action="store_true", help="Prueba la descarga de los cinco mercados.")
    args = parser.parse_args()
    cutoff = min(int(datetime.now(UTC).timestamp()), END)
    jobs = [(a, step) for a in ASSETS for step in (HOUR, DAY)]
    if args.verificar_fuente:
        for a, step in jobs:
            begin = cutoff // step * step - 3 * step
            read = download(a, step, begin, cutoff)
            if len(read) != 3:
                raise RuntimeError(f"{a.upper()} {step}s: Bitstamp devolvió {len(read)} de 3 velas cerradas.")
            print(f"{a.upper()} {step}s: {len(read)} velas cerradas, última apertura {iso(max(read))}")
        return
    setup, pending = load_setup(args.config)
    if type(setup.get("tipo_libre_riesgo_diario")) not in (int, float) or not math.isfinite(setup["tipo_libre_riesgo_diario"]):
        raise ValueError("Especifica tipo_libre_riesgo_diario en config.json.")
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = {job: pool.submit(download, *job, HISTORY, cutoff) for job in jobs}
        prices = {job: future.result() for job, future in futures.items()}
    args.salida.mkdir(parents=True, exist_ok=True)
    with open_db(args.salida / "registro.sqlite3") as db:
        results, differences, run_id = run_study(db, prices, cutoff, setup, pending)
        yesterday = datetime.fromtimestamp(cutoff // DAY * DAY - DAY, UTC)
        local_now = datetime.fromtimestamp(cutoff, ZoneInfo("Europe/Madrid"))
        month = args.mes or (yesterday.month if local_now.year == 2027 and local_now.day == 1
                             and yesterday.year == 2027 else
                             max(1, min(12, local_now.month)) if local_now.year == 2027 else
                             (12 if cutoff == END else 1))
        save_outputs(args.salida, results, db, cutoff, month, pending, differences, run_id, setup)


if __name__ == "__main__":
    main()
