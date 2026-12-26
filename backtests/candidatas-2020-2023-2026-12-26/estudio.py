"""Candidatas vivas probadas en años nunca usados (velas anteriores al 03/12/2023).

- Squeeze Momentum a favor (LazyBear) y Hull MA 55 con pendiente a favor (indicadores-tv-2).
- Filtro de calma: no operar si la volatilidad de 10 días está en su 30 % más alto del último año
  (día anterior cerrado), con la volatilidad de cada moneda y con la de BTC (cola 02/12/2026).
Mismas señales, costes y simulador que backtests/algoritmos-pro-2026-12-25.
Uso: python3 estudio.py CARPETA (velas 1h largas y diarias *-1d.json)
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
cripto = pro.cripto
_s = importlib.util.spec_from_file_location("tv2", os.path.join(AQUI, "..", "indicadores-tv-2-2026-12-26", "estudio.py"))
tv2 = importlib.util.module_from_spec(_s); _s.loader.exec_module(tv2)
sys.path.insert(0, os.path.join(AQUI, "..", "fabrica-estrategias-2026-12-02"))
_s = importlib.util.spec_from_file_location("dn", os.path.join(AQUI, "..", "fabrica-estrategias-2026-12-02", "datos_nuevos.py"))
dn = importlib.util.module_from_spec(_s); _s.loader.exec_module(dn)

CORTE = int(datetime(2023, 12, 3, tzinfo=timezone.utc).timestamp())
FILTROS = ("sqz", "hull", "calma_propia", "calma_btc")


def resumen(fs):
    if not fs:
        return {"n": 0}
    R = np.array([f["R"] for f in fs])
    m = pro.RNG.choice(R, (3000, len(R))).mean(axis=1)
    años = {}
    for f in fs:
        años.setdefault(datetime.fromtimestamp(f["t"], timezone.utc).year, []).append(f["R"])
    return {"n": len(R), "media": float(R.mean()), "total": float(R.sum()),
            "margen": [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))],
            "por_año": {a: [len(v), float(np.mean(v))] for a, v in sorted(años.items())}}


def correr(carpeta, monedas, coste_mult=1.0):
    btc = dn.calma(carpeta, "BTC")
    todas = []
    for m in monedas:
        v1 = json.load(open(os.path.join(carpeta, m + "-1h.json")))
        v4 = cripto.agrupar_4h(v1)
        sen = cripto.senales(v1, v4)
        at = pro.atr(v1)
        c = dict(cripto.fugas_de(m))
        c = {"spread": c["spread"] * coste_mult, "desliz": c["desliz"] / 100.0 * coste_mult}
        I = tv2.indicadores(v1)
        propia = dn.calma(carpeta, m)
        for f in pro.operar(v1, sen, at, "base", c):
            j = f["s"]["j"]
            sg = 1 if f["s"]["lado"] == "COMPRA" else -1
            mom, hm, hm1 = I["sqz_mom"][j], I["hma"][j], I["hma"][j - 1]
            dia = int(f["t"]) // 86400 - 1
            f.update(m=m, tramo="antes" if f["t"] < CORTE else "estudio",
                     sqz=None if np.isnan(mom) else bool(sg * mom > 0),
                     hull=None if np.isnan(hm) or np.isnan(hm1) else bool(sg * (hm - hm1) > 0),
                     calma_propia=propia.get(dia), calma_btc=btc.get(dia))
            todas.append(f)
    out = {}
    for tr in ("antes", "estudio"):
        fs = [f for f in todas if f["tramo"] == tr]
        out[tr] = {"base": resumen(fs)}
        for k in FILTROS:
            # se compara solo donde el filtro se puede calcular (la calma necesita un año previo)
            val = [f for f in fs if f[k] is not None]
            out[tr][k + "_misma_base"] = resumen(val)
            out[tr][k] = resumen([f for f in val if f[k]])
            out[tr][k + "_quitadas"] = resumen([f for f in val if not f[k]])
    return out


def main(carpeta):
    todo = {"operables": correr(carpeta, pro.MON), "operables_coste_doble": correr(carpeta, pro.MON, 2.0),
            "nuevas": correr(carpeta, pro.NUEVAS)}
    with open(os.path.join(AQUI, "resultado.json"), "w") as fh:
        json.dump(todo, fh, indent=1)
    for g, r in todo.items():
        for tr, x in r.items():
            print("\n==", g, tr)
            for k, y in x.items():
                if not y["n"]:
                    print("%-22s sin ops" % k); continue
                pa = " ".join("%d:%+.3f(%d)" % (int(a), v[1], v[0]) for a, v in y["por_año"].items()) if tr == "antes" else ""
                print("%-22s n=%4d media=%+.3f [%+.3f,%+.3f] total=%+7.1f %s" % (
                    k, y["n"], y["media"], y["margen"][0], y["margen"][1], y["total"], pa))


if __name__ == "__main__":
    main(sys.argv[1])
