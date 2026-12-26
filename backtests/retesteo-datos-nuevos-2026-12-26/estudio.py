"""Entrada en el retesteo con datos que NUNCA se usaron para crearla.

La idea se encontró el 25/12/2026 con velas 1h del 03/12/2023 al 15/12/2026. Aquí se prueba en:
  - ANTES: velas de Bitstamp anteriores al 03/12/2023 (desde 2020, según la moneda);
  - DESPUÉS: velas posteriores al 15/12/2026 (muy pocas: solo informativo).
Variantes: orden limitada en el nivel roto válida 6 y 12 velas; y versión realista, que solo se
llena si el precio pasa el nivel un 0,05 % o un 0,1 % (en la realidad tocar no siempre llena).
Mismos costes y simulador que backtests/algoritmos-pro-2026-12-25.
Uso: python3 estudio.py CARPETA_DATOS_LARGOS
"""
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "algoritmos-pro-2026-12-25"))
import estudio as pro  # noqa: E402
cripto = pro.cripto

CORTE_INI = int(datetime(2023, 12, 3, tzinfo=timezone.utc).timestamp())
CORTE_FIN = int(datetime(2026, 12, 16, tzinfo=timezone.utc).timestamp())
VARIANTES = {"base": ("base", None),
             "retesteo_6": ("retesteo", {"espera": 6}),
             "retesteo_12": ("retesteo", {"espera": 12}),
             "retesteo_6_m005": ("retesteo", {"espera": 6, "margen": 0.0005}),
             "retesteo_12_m005": ("retesteo", {"espera": 12, "margen": 0.0005}),
             "retesteo_12_m010": ("retesteo", {"espera": 12, "margen": 0.001})}


def resumen(fs):
    if not fs:
        return {"n": 0}
    R = np.array([f["R"] for f in fs])
    t = np.array([f["t"] for f in fs])
    m = pro.RNG.choice(R, (3000, len(R))).mean(axis=1)
    años = {}
    for f in fs:
        a = datetime.fromtimestamp(f["t"], timezone.utc).year
        años.setdefault(a, []).append(f["R"])
    return {"n": len(R), "media": float(R.mean()), "total": float(R.sum()),
            "margen": [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))],
            "por_año": {a: [len(v), float(np.mean(v))] for a, v in sorted(años.items())}}


def correr(carpeta, monedas, coste_mult=1.0):
    res = {k: {"antes": [], "despues": [], "estudio": []} for k in VARIANTES}
    for m in monedas:
        v1 = json.load(open(os.path.join(carpeta, m + "-1h.json")))
        v4 = cripto.agrupar_4h(v1)
        sen = cripto.senales(v1, v4)
        at = pro.atr(v1)
        c = dict(cripto.fugas_de(m))
        c = {"spread": c["spread"] * coste_mult, "desliz": c["desliz"] / 100.0 * coste_mult}
        for k, (modo, p) in VARIANTES.items():
            for f in pro.operar(v1, sen, at, modo, c, p):
                f["m"] = m
                tramo = "antes" if f["t"] < CORTE_INI else ("despues" if f["t"] >= CORTE_FIN else "estudio")
                res[k][tramo].append(f)
    out = {}
    for k, d in res.items():
        out[k] = {tr: resumen(v) for tr, v in d.items()}
        out[k]["antes_por_moneda"] = {m: resumen([f for f in d["antes"] if f["m"] == m]) for m in monedas}
    return out


def main(carpeta):
    todo = {"operables": correr(carpeta, pro.MON), "operables_coste_doble": correr(carpeta, pro.MON, 2.0),
            "nuevas": correr(carpeta, pro.NUEVAS)}
    with open(os.path.join(AQUI, "resultado.json"), "w") as fh:
        json.dump(todo, fh, indent=1)
    for g, r in todo.items():
        print("\n==", g)
        for k, x in r.items():
            for tr in ("antes", "estudio", "despues"):
                y = x[tr]
                if not y["n"]:
                    print("%-17s %-8s sin ops" % (k, tr)); continue
                pa = " ".join("%d:%+.3f(%d)" % (int(a), v[1], v[0]) for a, v in y["por_año"].items()) if tr == "antes" else ""
                print("%-17s %-8s n=%4d media=%+.3f [%+.3f,%+.3f] total=%+7.1f %s" % (
                    k, tr, y["n"], y["media"], y["margen"][0], y["margen"][1], y["total"], pa))
        if g == "operables":
            for k in ("base", "retesteo_12", "retesteo_12_m005"):
                print(k, "antes por moneda:", {m: (v["n"], round(v["media"], 3)) for m, v in r[k]["antes_por_moneda"].items() if v["n"]})


if __name__ == "__main__":
    main(sys.argv[1])
