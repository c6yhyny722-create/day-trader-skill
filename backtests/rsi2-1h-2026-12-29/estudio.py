"""RSI(2) de Connors en velas de 1h con stop de 2 ATR (ver APUESTA.md).

Uso: python3 estudio.py CARPETA_VELAS (MON-1h.json)
"""
import importlib.util
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "algoritmos-pro-2026-12-25"))
import estudio as pro  # noqa: E402
_s = importlib.util.spec_from_file_location("ex", os.path.join(AQUI, "..", "expertos-2026-12-29", "estudio.py"))
ex = importlib.util.module_from_spec(_s); _s.loader.exec_module(ex)
cripto = pro.cripto
CORTE = int(datetime(2023, 12, 3, tzinfo=timezone.utc).timestamp())


def media(x, n):
    c = np.cumsum(np.insert(x, 0, 0.0))
    out = np.full(len(x), np.nan)
    out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def simular(v1, co, ventas):
    t = np.array([b["t"] for b in v1]); o, h, l, c = (np.array([b[k] for b in v1]) for k in "ohlc")
    ch = np.diff(c, prepend=c[0])
    up, dn = ex.rma(np.maximum(ch, 0), 2), ex.rma(np.maximum(-ch, 0), 2)
    rsi = 100 - 100 / (1 + up / np.where(dn == 0, 1e-12, dn))
    m200, m5 = media(c, 200), media(c, 5)
    tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1))))
    atr = ex.rma(tr, 14)
    d, sp = co["desliz"], co["spread"] / 100.0
    res, i, N = [], 201, len(v1)
    while i < N - 1:
        sg = 0
        if c[i] > m200[i] and rsi[i] < 10:
            sg = 1
        elif ventas and c[i] < m200[i] and rsi[i] > 90:
            sg = -1
        if not sg or np.isnan(atr[i]) or atr[i] <= 0:   # velas planas (datos viejos): sin riesgo medible
            i += 1; continue
        e = o[i + 1] * (1 + sg * d); R = 2 * atr[i]; st = e - sg * R
        k, sal = i + 1, None
        while k < N:
            if sg > 0 and l[k] <= st:
                sal = min(o[k], st) * (1 - d); break
            if sg < 0 and h[k] >= st:
                sal = max(o[k], st) * (1 + d); break
            if ((c[k] > m5[k]) if sg > 0 else (c[k] < m5[k])) and k + 1 < N:
                sal = o[k + 1] * (1 - sg * d); k += 1; break
            k += 1
        if sal is None:
            break
        res.append({"t": int(t[i]), "R": sg * (sal - e) / R - sp * e / R, "horas": k - i})
        i = k
    return res


def resumen(fs):
    if not fs:
        return {"n": 0}
    R = np.array([f["R"] for f in fs])
    m = pro.RNG.choice(R, (2000, len(R))).mean(axis=1)
    return {"n": len(R), "media": float(R.mean()), "total": float(R.sum()), "ganadas": float((R > 0).mean()),
            "margen": [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))],
            "horas": float(np.mean([f["horas"] for f in fs]))}


def main(cv):
    grupos = {"5 monedas": (pro.MON, 1.0), "coste doble": (pro.MON, 2.0), "9 nuevas": (pro.NUEVAS, 1.0)}
    todo = {}
    for ventas in (False, True):
        nom = "compras y ventas" if ventas else "solo compras"
        todo[nom] = {}
        for g, (mon, mu) in grupos.items():
            fs = []
            for m in mon:
                co = dict(cripto.fugas_de(m)); co = {"spread": co["spread"] * mu, "desliz": co["desliz"] / 100.0 * mu}
                fs += simular(json.load(open(os.path.join(cv, m + "-1h.json"))), co, ventas)
            todo[nom][g] = {"2020-2023": resumen([f for f in fs if f["t"] < CORTE]),
                            "2023-2026": resumen([f for f in fs if f["t"] >= CORTE])}
    json.dump(todo, open(os.path.join(AQUI, "resultado.json"), "w"), indent=1, ensure_ascii=False)
    for nom, d in todo.items():
        print("\n##", nom)
        for g, x in d.items():
            for tr, y in x.items():
                print("%-12s %s n=%5d media=%+.3f [%+.3f,%+.3f] ganadas=%.0f%% horas=%.1f total=%+.0f" % (
                    g, tr, y["n"], y["media"], y["margen"][0], y["margen"][1], 100 * y["ganadas"], y["horas"], y["total"]))


if __name__ == "__main__":
    main(sys.argv[1])
