import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import bot


def bars(end, step, count):
    return {end - (count - i) * step: bot.Candle(p, p, p, p)
            for i in range(count) for p in [100 * math.exp(i * 0.001 + 0.01 * math.sin(i))]}


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.setup, pending = bot.load_setup(Path(bot.__file__).with_name("config.json"))
        self.assertEqual(pending, [])

    def test_pagination_excludes_in_progress_and_deduplicates(self):
        end = bot.START + 2 * bot.HOUR

        def page(asset, step, at, size):
            return [dict(timestamp=t, open=1, high=1, low=1, close=1)
                    for t in (at + step, at, at)]

        with patch.object(bot, "get_page", side_effect=page):
            actual = bot.download("btc", bot.HOUR, bot.START, end + 37)
        self.assertEqual(list(actual), [end - bot.HOUR])

    def test_signal_uses_prior_four_hours_and_checks_opening(self):
        t = bot.START + 4 * bot.HOUR
        hourly = {x: bot.Candle(100, 103, 99, 100)
                  for x in range(t - 21 * bot.HOUR, t + bot.HOUR, bot.HOUR)}
        hourly[t - bot.HOUR] = bot.Candle(103, 105, 101, 104)
        hourly[t] = bot.Candle(103.3, 104, 100, 101)
        costs = self.setup["costes_1h"]["btc"]
        context = {bot.START: (105, 100), t: (90, 100)}
        signal = bot.entry_for("btc", t, hourly, {}, context, costs)
        self.assertEqual(signal.stop, 99)
        self.assertAlmostEqual(signal.target, signal.entry + 2 * (signal.entry - signal.stop))
        hourly[t] = bot.Candle(106, 106, 100, 101)
        self.assertIsNone(bot.entry_for("btc", t, hourly, {}, context, costs))

    def test_stop_first_and_adverse_gap_use_original_slippage(self):
        e = bot.Entry("btc", bot.START, 1, 100, 95, 110, 0.01, 0.016, True, 0.02, 0.0002)
        trade = bot.Trade(e, 0.01, 0)
        change, closed, stopped = trade.advance(bot.Candle(92, 111, 90, 108), bot.START)
        self.assertTrue(closed and stopped)
        self.assertAlmostEqual(change, ((92 * 0.9998 - 100) / 5 - 0.016) * 0.01)

    def test_first_signal_and_frozen_fields_across_recovery(self):
        end = bot.START + bot.DAY
        prices = {(a, step): bars(end, step, 390 if step == bot.DAY else 300)
                  for a in bot.ASSETS for step in (bot.HOUR, bot.DAY)}
        first = bot.START + bot.HOUR
        e = bot.Entry("btc", first, 1, 126, 124, 130, 0.01, 0.01, True, 0.02, 0.0002)
        calls = []

        def entries(asset, at, hourly, daily, context, costs):
            calls.append(at)
            if asset == "btc" and at == first:
                return e
            return None

        with tempfile.TemporaryDirectory() as directory:
            with bot.open_db(Path(directory) / "journal.db") as db:
                with patch.object(bot, "entry_for", side_effect=entries):
                    results, counts, _ = bot.run_study(db, prices, end, self.setup, [])
                self.assertEqual(min(calls), first)
                self.assertEqual(counts["base"], 0)
                official = db.execute("SELECT value,run_id FROM entries").fetchall()
                self.assertEqual(len(official), 1)
                row = results["mitad"][bot.START]
                self.assertAlmostEqual(row["rule_cash"] + row["trend_cash"], row["equity"] - 1)
                with patch.object(bot, "entry_for", return_value=None):
                    _, counts, _ = bot.run_study(db, prices, end, self.setup, [])
                self.assertEqual(counts["mitad"], 1)
                self.assertEqual(db.execute("SELECT value,run_id FROM entries").fetchall(), official)

    def test_tsmom_first_day_cost_and_missing_daily_marks_result(self):
        end = bot.START + 2 * bot.DAY
        hours = {a: bars(end, bot.HOUR, 300) for a in bot.ASSETS}
        daily = {a: bars(end, bot.DAY, 390) for a in bot.ASSETS}
        rows, _ = bot.run_version("tsmom", hours, daily, end, self.setup, {}, {}, bot.END)
        weight = bot.tsmom_weight(daily["btc"], bot.START)
        ret = daily["btc"][bot.START].close / daily["btc"][bot.START - bot.DAY].close - 1
        self.assertAlmostEqual(rows[bot.START]["ret"], 5 * (weight * ret - abs(weight) * 0.001))
        del daily["xlm"][bot.START]
        broken, _ = bot.run_version("tsmom", hours, daily, end, self.setup, {}, {}, bot.END)
        self.assertIsNone(broken[bot.START]["ret"])
        self.assertIsNone(broken[bot.START + bot.DAY]["ret"])

    def test_missing_month_is_no_evaluable(self):
        setup = json.loads(Path(bot.__file__).with_name("config.json").read_text())
        output = bot.report({v: {} for v in bot.VERSIONS}, bot.START, 1, [], {}, 1, setup)
        self.assertIn("no evaluable", output)
        self.assertNotIn("+0.00%", output)


if __name__ == "__main__":
    unittest.main()
