"""BTC manda, sin noche, stop a la entrada tras +1R y límite de cartera (ver APUESTA.md).

Uso: python3 estudio.py CARPETA_VELAS (MON-1h.json largas y MON-1d.json)
"""
import bisect
import importlib.util
import json
import os
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "algoritmos-pro-2026-12-25"))
import estudio as pro  # noqa: E402
_s = importlib.util.spec_from_file_location("ex", os.path.join(AQUI, "..", "expertos-2026-12-29", "estudio.py"))
ex = importlib.util.module_from_spec(_s); _s.loader.exec_module(ex)
cripto = pro.cripto
CORTE = int(datetime(2023, 12, 3, tzinfo=timezone.utc).timestamp())
MAD = ZoneInfo("Europe/Madrid")
TRAMOS = ("2020-2023", "2023-2026")


def ema(x, n):
    a, out = 2 / (n + 1), np.empty(len(x))
    out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = a * x[i] + (1 - a) * out[i - 1]
    return out


def tramo(t):
    return TRAMOS[0] if t < CORTE else TRAMOS[1]


def correr(cv, monedas, mult=1.0):
    b1 = json.load(open(os.path.join(cv, "BTC-1h.json")))
    b4 = cripto.agrupar_4h(b1)
    bt4 = [b["t"] for b in b4]
    bc4 = np.array([b["c"] for b in b4]); be4 = ema(bc4, 50)
    base, emp = [], []
    for m in monedas:
        v1 = json.load(open(os.path.join(cv, m + "-1h.json")))
        vd = ex.vol_diaria(json.load(open(os.path.join(cv, m + "-1d.json"))))
        v4 = cripto.agrupar_4h(v1)
        sen, at = cripto.senales(v1, v4), pro.atr(v1)
        co = dict(cripto.fugas_de(m)); co = {"spread": co["spread"] * mult, "desliz": co["desliz"] / 100.0 * mult}
        for modo, dest in (("base", base), ("empate", emp)):
            for f in pro.operar(v1, sen, at, modo, co):
                j = f["s"]["j"]; cierre = v1[j]["t"] + 3600
                sg = 1 if f["s"]["lado"] == "COMPRA" else -1
                k4 = bisect.bisect_right(bt4, cierre - 4 * 3600) - 1
                vv = vd.get(cierre // 86400 - 1)
                lider = None
                if m != "BTC" and k4 >= 50:
                    lider = bool(sg * (bc4[k4] - be4[k4]) > 0)
                dest.append({"m": m, "t": f["t"], "fin": v1[min(f["k"], len(v1) - 1)]["t"], "R": f["R"],
                             "senal": j, "tramo": tramo(f["t"]),
                             "btc_manda": lider,
                             "sin_noche": not (0 <= datetime.fromtimestamp(cierre, MAD).hour < 8),
                             "calma": None if vv is None else vv[2],
                             "peso": None if vv is None or vv[1] is None else float(np.clip(vv[1] / vv[0], 0.5, 2.0))})
    return base, emp


def cuenta(ops, riesgo, limite=None):
    """Ganancia y caída (en % de la cuenta) con las operaciones en orden de tiempo."""
    abiertas, g = [], []
    for o in sorted(ops, key=lambda o: o["t"]):
        w = riesgo(o)
        if not w:
            continue
        abiertas = [x for x in abiertas if x > o["t"]]
        if limite and len(abiertas) >= limite:
            continue
        abiertas.append(o["fin"]); g.append(o["R"] * w)
    g = np.array(g); acum = np.cumsum(g)
    caida = float((np.maximum.accumulate(np.concatenate([[0], acum]))[1:] - acum).max()) if len(g) else 0.0
    return {"ops": len(g), "total": float(g.sum()), "caida": caida, "cociente": float(g.sum() / caida) if caida else None}


def mezcla(o):
    return (o["peso"] or 0.0) if o["calma"] else 0.0


def evaluar(base, emp):
    out = {}
    for tr in TRAMOS:
        fs = [f for f in base if f["tramo"] == tr]
        for k in ("btc_manda", "sin_noche"):
            val = [f for f in fs if f[k] is not None]
            R = np.array([f["R"] for f in val]); ok = np.array([f[k] for f in val])
            cal = [f for f in val if f["calma"]]
            cR = np.array([f["R"] for f in cal]); cok = np.array([f[k] for f in cal])
            out[k + "|" + tr] = {"n": len(R), "base": float(R.mean()), "filtro": float(R[ok].mean()), "deja": int(ok.sum()),
                                 "calma": float(cR.mean()), "calma_y_filtro": float(cR[cok].mean())}
        es = [f for f in emp if f["tramo"] == tr]
        out["empate|" + tr] = {"n_base": len(fs), "base": float(np.mean([f["R"] for f in fs])),
                               "n": len(es), "empate": float(np.mean([f["R"] for f in es]))}
        fsv = [f for f in fs if f["peso"] is not None]
        out["limite|" + tr] = {"fijo": cuenta(fsv, lambda o: 1.0), "fijo_lim3": cuenta(fsv, lambda o: 1.0, 3),
                               "mezcla": cuenta(fsv, mezcla), "mezcla_lim3": cuenta(fsv, mezcla, 3)}
    return out


def main(cv):
    grupos = {"5 monedas": (pro.MON, 1.0), "coste doble": (pro.MON, 2.0), "9 nuevas": (pro.NUEVAS, 1.0)}
    todo = {g: evaluar(*correr(cv, mon, mu)) for g, (mon, mu) in grupos.items()}
    json.dump(todo, open(os.path.join(AQUI, "resultado.json"), "w"), indent=1, ensure_ascii=False)
    cols = [(g, tr) for g in grupos for tr in TRAMOS]
    print("columnas:", " | ".join("%s %s" % c for c in cols))
    for k in ("btc_manda", "sin_noche"):
        a = [todo[g][k + "|" + tr] for g, tr in cols]
        print("%-10s solo   %s  deja %s" % (k, " ".join("%+.3f" % (x["filtro"] - x["base"]) for x in a),
                                            "/".join("%d%%" % (100 * x["deja"] / x["n"]) for x in a)))
        print("%-10s +calma %s" % (k, " ".join("%+.3f" % (x["calma_y_filtro"] - x["calma"]) for x in a)))
    a = [todo[g]["empate|" + tr] for g, tr in cols]
    print("empate     R      %s" % " ".join("%+.3f" % (x["empate"] - x["base"]) for x in a))
    for clave in ("fijo", "mezcla"):
        a = [todo[g]["limite|" + tr] for g, tr in cols]
        print("límite 3 %-6s cociente %s" % (clave, " ".join("%.2f→%.2f" % (x[clave]["cociente"], x[clave + "_lim3"]["cociente"]) for x in a)))
        print("              total/caída %s" % " ".join("%+.0f/%.0f→%+.0f/%.0f" % (x[clave]["total"], x[clave]["caida"],
              x[clave + "_lim3"]["total"], x[clave + "_lim3"]["caida"]) for x in a))


if __name__ == "__main__":
    main(sys.argv[1])
