"""Variantes del filtro de calma de cada moneda (ver APUESTA.md).

Uso: python3 estudio.py CARPETA (velas 1h largas y diarias *-1d.json)
"""
import itertools
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "algoritmos-pro-2026-12-25"))
import estudio as pro  # noqa: E402
cripto = pro.cripto

CORTE = int(datetime(2023, 12, 3, tzinfo=timezone.utc).timestamp())
NS, PS, LS = (5, 10, 20), (60, 70, 80), (180, 365)
ACTUAL = (10, 70, 365)


def calma(carpeta, m, n, p, l):
    dd = json.load(open(os.path.join(carpeta, "%s-1d.json" % m)))
    c = np.array([b["c"] for b in dd])
    tt = np.array([b["t"] for b in dd])[1:]
    r = np.diff(np.log(c))
    vol = np.array([r[max(0, i - n + 1):i + 1].std() for i in range(len(r))])
    return {int(tt[k]) // 86400: bool(vol[k] <= np.percentile(vol[k - l:k], p)) for k in range(365, len(tt))}


def correr(carpeta, monedas, coste_mult=1.0):
    ops = []
    for m in monedas:
        v1 = json.load(open(os.path.join(carpeta, m + "-1h.json")))
        v4 = cripto.agrupar_4h(v1)
        c = dict(cripto.fugas_de(m))
        c = {"spread": c["spread"] * coste_mult, "desliz": c["desliz"] / 100.0 * coste_mult}
        cal = {k: calma(carpeta, m, *k) for k in itertools.product(NS, PS, LS)}
        for f in pro.operar(v1, cripto.senales(v1, v4), pro.atr(v1), "base", c):
            dia = int(f["t"]) // 86400 - 1
            f2 = {"R": f["R"], "tramo": "antes" if f["t"] < CORTE else "estudio"}
            f2.update({k: v.get(dia) for k, v in cal.items()})
            ops.append(f2)
    out = {}
    for k in itertools.product(NS, PS, LS):
        for tr in ("antes", "estudio"):
            val = [f for f in ops if f["tramo"] == tr and f[k] is not None]
            R = np.array([f["R"] for f in val])
            ok = np.array([f[k] for f in val])
            out["%d-%d-%d|%s" % (k + (tr,))] = {
                "n": len(R), "base": float(R.mean()), "saltar": float(R[ok].mean()), "n_saltar": int(ok.sum()),
                "medio": float(np.where(ok, R, 0.5 * R).mean()) * len(R) / (ok.sum() + 0.5 * (~ok).sum())}
    return out


def main(carpeta):
    todo = {"operables": correr(carpeta, pro.MON), "coste_doble": correr(carpeta, pro.MON, 2.0),
            "nuevas": correr(carpeta, pro.NUEVAS)}
    json.dump(todo, open(os.path.join(AQUI, "resultado.json"), "w"), indent=1)
    print("ajuste       | " + " | ".join("%s %s" % (g[:6], tr[:3]) for g in todo for tr in ("antes", "estudio")))
    for modo in ("saltar", "medio"):
        print("\n## mejora frente a la regla (R medio), modo", modo)
        for k in itertools.product(NS, PS, LS):
            cel = []
            for g in todo:
                for tr in ("antes", "estudio"):
                    x = todo[g]["%d-%d-%d|%s" % (k + (tr,))]
                    cel.append("%+.3f" % (x[modo] - x["base"]))
            marca = " <= actual" if k == ACTUAL else ""
            print("%2d %2d %3d     | %s%s" % (k + (" | ".join("%7s" % s for s in cel), marca)))


if __name__ == "__main__":
    main(sys.argv[1])
