"""La mezcla en oro, plata, Nasdaq y acciones (ver APUESTA.md).

Uso: python3 estudio.py CARPETA (NOMBRE-1h.json y NOMBRE-1d.json bajados de Yahoo)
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
_s = importlib.util.spec_from_file_location("cr", os.path.join(AQUI, "..", "calma-vs-riesgo-2026-12-29", "estudio.py"))
cr = importlib.util.module_from_spec(_s); _s.loader.exec_module(cr)
ex = cr.ex
cripto = pro.cripto
CORTE = int(datetime(2025, 7, 1, tzinfo=timezone.utc).timestamp())
GRUPOS = {"metales y Nasdaq": ["GC", "SI", "NQ"], "acciones": ["NVDA", "AAPL", "MSFT", "AMZN", "META", "TSLA", "GOOGL"]}
COSTE = {"GC": (0.03, 0.01), "SI": (0.03, 0.01), "NQ": (0.02, 0.01)}


def operaciones(cv, monedas, mult):
    ops = []
    for m in monedas:
        v1 = json.load(open(os.path.join(cv, m + "-1h.json")))
        vd = ex.vol_diaria(json.load(open(os.path.join(cv, m + "-1d.json"))))
        sp, de = COSTE.get(m, (0.02, 0.02))
        co = {"spread": sp * mult, "desliz": de / 100.0 * mult}
        for f in pro.operar(v1, cripto.senales(v1, cripto.agrupar_4h(v1)), pro.atr(v1), "base", co):
            vv = vd.get((v1[f["s"]["j"]]["t"] + 3600) // 86400 - 1)
            if vv is None:   # día sin vela diaria (festivo o fin de semana en futuros): el último anterior
                d = (v1[f["s"]["j"]]["t"] + 3600) // 86400 - 1
                for k in range(1, 6):
                    vv = vd.get(d - k)
                    if vv is not None:
                        break
            if vv is None or vv[1] is None:
                continue
            w = float(np.clip(vv[1] / vv[0], 0.5, 2.0))
            ops.append({"m": m, "t": f["t"], "R": f["R"], "riesgo": {"actual": 1.0, "calma": 1.0 if vv[2] else 0.0,
                                                                   "volatilidad": w, "mezcla": w if vv[2] else 0.0}})
    return sorted(ops, key=lambda o: o["t"])


def main(cv):
    todo = {}
    for mult, nom in ((1.0, "normal"), (2.0, "coste doble")):
        for g, mon in GRUPOS.items():
            ops = operaciones(cv, mon, mult)
            for mitad, fs in (("hasta jun-2025", [o for o in ops if o["t"] < CORTE]), ("desde jul-2025", [o for o in ops if o["t"] >= CORTE])):
                todo["%s | %s | %s" % (g, mitad, nom)] = cr.medir(fs)
            todo["%s | por activo | %s" % (g, nom)] = {m: {"n": len([o for o in ops if o["m"] == m]),
                                                          "R_medio": float(np.mean([o["R"] for o in ops if o["m"] == m] or [0]))} for m in mon}
    json.dump(todo, open(os.path.join(AQUI, "resultado.json"), "w"), indent=1, ensure_ascii=False)
    for k, x in todo.items():
        if "por activo" in k:
            print(k, {m: "%d ops %+.3f" % (v["n"], v["R_medio"]) for m, v in x.items()}); continue
        print("%-50s %s" % (k, " | ".join("%s %d ops %+.0f%%/%.0f%% c=%s" % (fo, x[fo]["ops"], x[fo]["total"], x[fo]["caida"],
              "%.2f" % x[fo]["cociente"] if x[fo]["cociente"] is not None else "-") for fo in cr.FORMAS)))


if __name__ == "__main__":
    main(sys.argv[1])
