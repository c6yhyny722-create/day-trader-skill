# Regla «ruptura 20 + contexto 4h», solo compras (spot), escrita para Freqtrade para comparar motores.
from datetime import datetime
import pandas as pd
from freqtrade.strategy import IStrategy, informative, stoploss_from_absolute
import talib.abstract as ta

class Ruptura20(IStrategy):
    timeframe = "1h"
    can_short = False
    minimal_roi = {"0": 100}
    stoploss = -0.99
    use_custom_stoploss = True
    use_custom_roi = True
    process_only_new_candles = True
    startup_candle_count = 400

    @informative("4h")
    def populate_indicators_4h(self, df, metadata):
        df["ema50"] = ta.EMA(df, timeperiod=50)
        return df

    def populate_indicators(self, df, metadata):
        df["nivel"] = df["high"].rolling(20).max().shift(1)
        df["stop"] = df["low"].rolling(10).min()
        df["R0"] = df["close"] - df["stop"]
        # Igual que nuestro motor: en la última hora del bloque de 4h se usa la vela de 4h anterior
        ult = df["date"].dt.hour % 4 == 3
        for k in ("close_4h", "ema50_4h"):
            df[k] = df[k].where(~ult, df[k].shift(1))
        return df

    def populate_entry_trend(self, df, metadata):
        c = (df["close"] > df["nivel"]) & (df["close_4h"] > df["ema50_4h"]) & (df["R0"] > 0)
        # zona: la señal solo vale si el cierre está dentro de nivel..nivel+0,5R
        c &= df["close"] <= df["nivel"] + 0.5 * df["R0"]
        df.loc[c, "enter_long"] = 1
        df.loc[c, "enter_tag"] = df["stop"].astype(str) + "|" + df["nivel"].astype(str) + "|" + df["R0"].astype(str)
        return df

    def populate_exit_trend(self, df, metadata):
        return df

    def confirm_trade_entry(self, pair, order_type, amount, rate, time_in_force, current_time, entry_tag, side, **kw):
        stop, nivel, R0 = map(float, entry_tag.split("|"))
        return rate > stop and nivel <= rate <= nivel + 0.5 * R0

    def custom_stoploss(self, pair, trade, current_time, current_rate, current_profit, after_fill, **kw):
        stop = float(trade.enter_tag.split("|")[0])
        return stoploss_from_absolute(stop, current_rate, is_short=False, leverage=trade.leverage)

    def custom_roi(self, pair, trade, current_time, trade_duration, entry_tag, side, **kw):
        stop = float(entry_tag.split("|")[0])
        return 2 * (trade.open_rate - stop) / trade.open_rate

    def custom_exit(self, pair, trade, current_time, current_rate, current_profit, **kw):
        if (current_time - trade.open_date_utc).total_seconds() >= 720 * 3600:
            return "720_velas"
