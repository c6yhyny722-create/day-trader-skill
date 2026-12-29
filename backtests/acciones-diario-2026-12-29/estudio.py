"""Reglas diarias para acciones: ruptura de 50 días y RSI(2) de Connors (ver APUESTA.md).

Uso: python3 estudio.py CARPETA (SIMBOLO-1d.json, velas diarias ajustadas de Yahoo)
"""
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
CONOCIDAS = ["NVDA", "AAPL", "MSFT", "AMZN", "META", "TSLA", "GOOGL"]
NUEVAS = ["JPM", "V", "MA", "UNH", "HD", "PG", "KO", "PEP", "XOM", "CVX", "COST", "WMT", "LLY", "AVGO",
          "ADBE", "CRM", "NFLX", "AMD", "INTC", "ORCL"]
CORTE = int(datetime(2022, 1, 1, tzinfo=timezone.utc).timestamp())
TR = ("2017-2021", "2022-2026")


def rma(x, n):
    out = np.full(len(x), np.nan)
    if len(x) <= n:
        return out
    out[n] = np.mean(x[1:n + 1])
    for i in range(n + 1, len(x)):
        out[i] = (out[i - 1] * (n - 1) + x[i]) / n
    return out


def media(x, n):
    c = np.cumsum(np.insert(x, 0, 0.0)); out = np.full(len(x), np.nan)
    out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def datos(dd):
    t = np.array([b["t"] for b in dd]); o, h, l, c = (np.array([b[k] for b in dd]) for k in "ohlc")
    tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1)))); tr[0] = h[0] - l[0]
    return t, o, h, l, c, tr


def ruptura(dd, sp, d):
    t, o, h, l, c, tr = datos(dd); a20 = rma(tr, 20); m200 = media(c, 200)
    res, i, N = [], 200, len(dd)
    while i < N - 1:
        if not (c[i] > h[i - 50:i].max() and c[i] > m200[i]) or np.isnan(a20[i]):
            i += 1; continue
        e = o[i + 1] * (1 + d); R = 2 * a20[i]; st, obj = e - R, e + 2 * R
        k, sal = i + 1, None
        while k < N:
            if l[k] <= st:
                sal = min(o[k], st) * (1 - d); break
            if h[k] >= obj:
                sal = max(o[k], obj) if o[k] > obj else obj; break
            k += 1
        if sal is None:
            break
        res.append({"t": int(t[i]), "fin": int(t[k]), "R": (sal - e) / R - sp * e / R, "dias": k - i}); i = k + 1
    return res


def rsi2(dd, sp, d):
    t, o, h, l, c, tr = datos(dd); a14 = rma(tr, 14); m200, m5 = media(c, 200), media(c, 5)
    ch = np.diff(c, prepend=c[0]); up, dn = rma(np.maximum(ch, 0), 2), rma(np.maximum(-ch, 0), 2)
    rsi = 100 - 100 / (1 + up / np.where(dn == 0, 1e-12, dn))
    res, i, N = [], 200, len(dd)
    while i < N - 1:
        if not (c[i] > m200[i] and rsi[i] < 10) or np.isnan(a14[i]):
            i += 1; continue
        e = o[i + 1] * (1 + d); R = 3 * a14[i]; st = e - R
        k, sal = i + 1, None
        while k < N:
            if l[k] <= st:
                sal = min(o[k], st) * (1 - d); break
            if c[k] > m5[k] and k + 1 < N:
                sal = o[k + 1] * (1 - d); k += 1; break
            k += 1
        if sal is None:
            break
        res.append({"t": int(t[i]), "fin": int(t[k]), "R": (sal - e) / R - sp * e / R, "dias": k - i}); i = k + 1
    return res


def cuenta(fs):
    fs = sorted(fs, key=lambda f: f["t"]); g = np.array([f["R"] for f in fs])
    if not len(g):
        return {"n": 0}
    acum = np.cumsum(g); caida = float((np.maximum.accumulate(np.concatenate([[0], acum]))[1:] - acum).max())
    m = np.random.default_rng(5).choice(g, (2000, len(g))).mean(axis=1)
    return {"n": len(g), "media": float(g.mean()), "margen": [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))],
            "ganadas": float((g > 0).mean()), "total": float(g.sum()), "caida": caida,
            "dias": float(np.mean([f["dias"] for f in fs]))}


def main(cv):
    todo = {}
    for nom, fn in (("ruptura 50 días", ruptura), ("RSI(2) Connors", rsi2)):
        todo[nom] = {}
        for g, mon, mult in (("conocidas", CONOCIDAS, 1), ("coste doble", CONOCIDAS, 2), ("nuevas", NUEVAS, 1)):
            fs, por = [], {}
            for s in mon:
                r = fn(json.load(open(os.path.join(cv, s + "-1d.json"))), 0.02 * mult / 100, 0.02 * mult / 100)
                por[s] = round(float(np.mean([f["R"] for f in r])), 3) if r else None
                fs += r
            todo[nom][g] = {tr: cuenta([f for f in fs if (f["t"] < CORTE) == (tr == TR[0])]) for tr in TR}
            todo[nom][g]["por_accion"] = por
    json.dump(todo, open(os.path.join(AQUI, "resultado.json"), "w"), indent=1, ensure_ascii=False)
    for nom, x in todo.items():
        print("\n##", nom)
        for g, y in x.items():
            for tr in TR:
                z = y[tr]
                print("%-11s %s n=%4d media=%+.3f [%+.3f,%+.3f] ganadas=%.0f%% días=%.0f total=%+.0f%% caída=%.0f%%" % (
                    g, tr, z["n"], z["media"], z["margen"][0], z["margen"][1], 100 * z["ganadas"], z["dias"], z["total"], z["caida"]))
            print("   por acción:", y["por_accion"])


if __name__ == "__main__":
    main(sys.argv[1])
