"""Calma, riesgo según volatilidad y mezcla, con riesgo máximo del 2 % (ver APUESTA.md).

Uso: python3 estudio.py CARPETA_VELAS (MON-1h.json largas y MON-1d.json)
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
FORMAS = ("actual", "calma", "volatilidad", "mezcla")


def operaciones(cv, monedas, mult=1.0):
    ops = []
    for m in monedas:
        v1 = json.load(open(os.path.join(cv, m + "-1h.json")))
        vd = ex.vol_diaria(json.load(open(os.path.join(cv, m + "-1d.json"))))
        co = dict(cripto.fugas_de(m)); co = {"spread": co["spread"] * mult, "desliz": co["desliz"] / 100.0 * mult}
        for f in pro.operar(v1, cripto.senales(v1, cripto.agrupar_4h(v1)), pro.atr(v1), "base", co):
            vv = vd.get((v1[f["s"]["j"]]["t"] + 3600) // 86400 - 1)
            if vv is None or vv[1] is None:
                continue          # sin un año de historia no se puede medir
            w = float(np.clip(vv[1] / vv[0], 0.5, 2.0))
            ops.append({"t": f["t"], "R": f["R"], "riesgo": {"actual": 1.0, "calma": 1.0 if vv[2] else 0.0,
                                                           "volatilidad": w, "mezcla": w if vv[2] else 0.0}})
    return sorted(ops, key=lambda o: o["t"])


def medir(ops):
    out = {}
    for fo in FORMAS:
        g = np.array([o["R"] * o["riesgo"][fo] for o in ops])       # % de la cuenta por operación
        acum = np.cumsum(g)
        caida = float((np.maximum.accumulate(np.concatenate([[0], acum]))[1:] - acum).max())
        usados = [o["riesgo"][fo] for o in ops if o["riesgo"][fo] > 0]
        out[fo] = {"total": float(g.sum()), "caida": caida, "cociente": float(g.sum() / caida) if caida else None,
                   "ops": len(usados), "riesgo_medio": float(np.mean(usados)) if usados else 0.0,
                   "peor_racha": float(g.min())}
    return out


def main(cv):
    grupos = {"5 monedas": (pro.MON, 1.0), "coste doble": (pro.MON, 2.0), "9 nuevas": (pro.NUEVAS, 1.0)}
    todo = {}
    for g, (mon, mu) in grupos.items():
        ops = operaciones(cv, mon, mu)
        todo[g] = {"2020-2023": medir([o for o in ops if o["t"] < CORTE]),
                   "2023-2026": medir([o for o in ops if o["t"] >= CORTE])}
    json.dump(todo, open(os.path.join(AQUI, "resultado.json"), "w"), indent=1, ensure_ascii=False)
    for g, d in todo.items():
        for tr, x in d.items():
            print("\n== %s, %s" % (g, tr))
            for fo in FORMAS:
                y = x[fo]
                print("%-12s ops=%4d riesgo medio=%.2f%% total=%+7.1f%% caída=%5.1f%% cociente=%s" % (
                    fo, y["ops"], y["riesgo_medio"], y["total"], y["caida"],
                    "%.2f" % y["cociente"] if y["cociente"] is not None else "-"))


if __name__ == "__main__":
    main(sys.argv[1])
