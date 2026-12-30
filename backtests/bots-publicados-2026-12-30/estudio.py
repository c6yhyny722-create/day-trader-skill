"""Bots publicados: tendencia diversificada (TSMOM y EMA 16/64) y carry de financiación.

Uso: python3 estudio.py CARPETA_FUTUROS CARPETA_CRIPTO CARPETA_FUNDING
"""
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
FUT = ["GC=F", "SI=F", "CL=F", "HG=F", "NG=F", "NQ=F", "ES=F", "ZN=F", "ZB=F", "6E=F", "6J=F", "ZC=F", "ZS=F"]
MON = ["BTC", "ETH", "SOL", "DOGE", "XLM"]
NUEVAS = ["LINK", "XRP", "ADA", "LTC", "BCH", "AVAX", "DOT", "UNI", "AAVE"]


def ts(y, m, d):
    return int(datetime(y, m, d, tzinfo=timezone.utc).timestamp())


def ema(x, n):
    a, out = 2 / (n + 1), np.empty(len(x)); out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = a * x[i] + (1 - a) * out[i - 1]
    return out


def serie(ruta):
    dd = [b for b in json.load(open(ruta)) if b["c"] and b["c"] > 0]
    return {b["t"] // 86400: b["c"] for b in dd}


def posiciones(c, regla, anio):
    """Posición (−1/+1 por volatilidad objetivo) decidida al cierre de cada día."""
    r = np.diff(c) / c[:-1]; r = np.concatenate([[0.0], r])
    vol = np.full(len(c), np.nan)
    for i in range(60, len(c)):
        vol[i] = r[i - 59:i + 1].std() * np.sqrt(anio)
    if regla == "tsmom":
        sg = np.full(len(c), np.nan); sg[anio:] = np.sign(c[anio:] / c[:-anio] - 1)
    else:
        sg = np.sign(ema(c, 16) - ema(c, 64)); sg[:64] = np.nan
    w = sg * np.minimum(0.10 / vol, 4.0)
    return r, w


def cartera(series, regla, anio, coste, desde, hasta):
    dias = sorted(set().union(*[set(s) for s in series.values()]))
    dias = [d for d in dias if desde // 86400 <= d < hasta // 86400]
    tot, n_act, bh = np.zeros(len(dias)), np.zeros(len(dias)), np.zeros(len(dias))
    pos = {d: i for i, d in enumerate(dias)}
    for s in series.values():
        k = sorted(s); c = np.array([s[d] for d in k])
        r, w = posiciones(c, regla, anio)
        for i in range(1, len(k)):
            j = pos.get(k[i])
            if j is None or np.isnan(w[i - 1]):
                continue
            prev = w[i - 2] if i >= 2 and not np.isnan(w[i - 2]) else 0.0
            tot[j] += w[i - 1] * r[i] - abs(w[i - 1] - prev) * coste
            bh[j] += r[i]; n_act[j] += 1
    ok = n_act > 0
    g = tot[ok] / n_act[ok]; b = bh[ok] / n_act[ok]
    return medir(g, anio), medir(b, anio)


def medir(g, anio):
    eq = np.cumprod(1 + g); pico = np.maximum.accumulate(eq)
    return {"dias": int(len(g)), "anual_%": float((eq[-1] ** (anio / len(g)) - 1) * 100),
            "vol_%": float(g.std() * np.sqrt(anio) * 100),
            "sharpe": float(g.mean() / g.std() * np.sqrt(anio)) if g.std() else None,
            "caida_%": float(((pico - eq) / pico).max() * 100)}


def carry(cf):
    out = {}
    for m in ("BTC", "ETH"):
        fu = json.load(open(os.path.join(cf, m + ".json")))
        por = {}
        for t, r in fu:
            y = datetime.fromtimestamp(t, timezone.utc).year
            por[y] = por.get(y, 0.0) + r
        out[m] = {y: round(v * 100 - 0.4, 2) for y, v in sorted(por.items())}
    return out


def main(cfut, ccr, cf):
    grupos = {
        "13 futuros": ({s: serie(os.path.join(cfut, s + "-1d.json")) for s in FUT}, 252, 0.0003,
                       [("2018-2021", ts(2018, 1, 1), ts(2022, 1, 1)), ("2022-2026", ts(2022, 1, 1), ts(2027, 1, 1))]),
        "5 monedas": ({m: serie(os.path.join(ccr, m + "-1d.json")) for m in MON}, 365, 0.001,
                      [("2020-2023", ts(2020, 11, 20), ts(2023, 12, 3)), ("2023-2026", ts(2023, 12, 3), ts(2027, 1, 1))]),
        "9 nuevas": ({m: serie(os.path.join(ccr, m + "-1d.json")) for m in NUEVAS}, 365, 0.001,
                     [("2020-2023", ts(2020, 11, 20), ts(2023, 12, 3)), ("2023-2026", ts(2023, 12, 3), ts(2027, 1, 1))]),
    }
    todo = {"tendencia": {}, "carry_financiacion_%_anual": carry(cf)}
    for g, (ser, anio, co, tramos) in grupos.items():
        for nom, a, b in tramos:
            for regla in ("tsmom", "ema16_64"):
                res, bh = cartera(ser, regla, anio, co, a, b)
                todo["tendencia"]["%s | %s | %s" % (g, nom, regla)] = {"neto": res, "comprar_y_mantener": bh}
                print("%-10s %s %-8s Sharpe %+.2f anual %+.1f%% caída %.0f%% | comprar y mantener Sharpe %+.2f caída %.0f%%" % (
                    g, nom, regla, res["sharpe"], res["anual_%"], res["caida_%"], bh["sharpe"], bh["caida_%"]))
    print("carry:", todo["carry_financiacion_%_anual"])
    json.dump(todo, open(os.path.join(AQUI, "resultado.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main(*sys.argv[1:4])
