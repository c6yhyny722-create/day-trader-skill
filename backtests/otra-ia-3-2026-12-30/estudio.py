"""Tercera respuesta de la revisión externa (ver APUESTA.md).

Uso: python3 estudio.py CARPETA_VELAS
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
TR = ("2020-2023", "2023-2026")


def tramo(t):
    return TR[0] if t < CORTE else TR[1]


def simular_inval(v1, s, co):
    """Como pro.simular modo base, más la salida por ruptura invalidada (2 cierres al otro lado)."""
    largo, stop, j, d = s["lado"] == "COMPRA", s["stop"], s["j"], co["desliz"]
    if j + 1 >= len(v1):
        return None
    e0, desde = v1[j + 1]["o"], j + 1
    lo, hi = s["zona"]
    if not (lo <= e0 <= hi) or ((e0 <= stop) if largo else (e0 >= stop)):
        return None
    e = e0 * (1 + d) if largo else e0 * (1 - d)
    R = (e - stop) if largo else (stop - e)
    if R <= 0:
        return None
    obj, niv = (e + 2 * R if largo else e - 2 * R), s["nivel"]
    tramo_ = v1[desde:desde + pro.H]
    malas, salir, salida, k, motivo = 0, False, None, None, None
    for n, b in enumerate(tramo_):
        idx = desde + n
        if salir:
            salida = b["o"] * (1 - d) if largo else b["o"] * (1 + d); k = idx; motivo = "invalidada"; break
        if (b["l"] <= stop) if largo else (b["h"] >= stop):
            g = min(b["o"], stop) if largo else max(b["o"], stop)
            salida = g * (1 - d) if largo else g * (1 + d); k = idx; motivo = "stop"; break
        if (b["h"] >= obj) if largo else (b["l"] <= obj):
            salida, k, motivo = obj, idx, "objetivo"; break
        malas = malas + 1 if ((b["c"] < niv) if largo else (b["c"] > niv)) else 0
        if malas >= 2:
            salir = True
    if salida is None:
        if len(tramo_) < pro.H:
            return None
        c = tramo_[-1]["c"]; salida = c * (1 - d) if largo else c * (1 + d); k = desde + len(tramo_) - 1; motivo = "tiempo"
    r = ((salida - e) if largo else (e - salida)) / R - co["spread"] / 100.0 * e / R
    return r, k, v1[desde]["t"], motivo


def operar_inval(v1, sen, co):
    filas, libre = [], -1
    for s in sen:
        if s["j"] <= libre:
            continue
        r = simular_inval(v1, s, co)
        if r is None:
            continue
        filas.append({"t": r[2], "R": r[0], "s": s, "k": r[1], "motivo": r[3]}); libre = r[1]
    return filas


def extremo(v1, s):
    b = v1[s["j"]]; rg = b["h"] - b["l"]
    if rg <= 0:
        return False
    x = (b["c"] - b["l"]) / rg
    return x >= 0.8 if s["lado"] == "COMPRA" else x <= 0.2


def correr(cv, monedas, mult):
    out = {"base": [], "extremo": [], "inval": [], "base_bruto": [], "extremo_bruto": []}
    for m in monedas:
        v1 = json.load(open(os.path.join(cv, m + "-1h.json")))
        vd = ex.vol_diaria(json.load(open(os.path.join(cv, m + "-1d.json"))))
        f0 = dict(cripto.fugas_de(m)); co = {"spread": f0["spread"] * mult, "desliz": f0["desliz"] / 100.0 * mult}
        cero = {"spread": 0.0, "desliz": 0.0}
        sen = cripto.senales(v1, cripto.agrupar_4h(v1)); at = pro.atr(v1)
        ext = [s for s in sen if extremo(v1, s)]

        def poner(k, filas):
            for f in filas:
                vv = vd.get((v1[f["s"]["j"]]["t"] + 3600) // 86400 - 1)
                if vv is None or vv[1] is None:
                    continue
                out[k].append({"m": m, "t": f["t"], "fin": v1[f["k"]]["t"] + 3600, "R": f["R"], "calma": bool(vv[2]),
                               "motivo": f.get("motivo"), "j": f["s"]["j"]})
        poner("base", pro.operar(v1, sen, at, "base", co))
        poner("extremo", pro.operar(v1, ext, at, "base", co))
        poner("base_bruto", pro.operar(v1, sen, at, "base", cero))
        poner("extremo_bruto", pro.operar(v1, ext, at, "base", cero))
        poner("inval", operar_inval(v1, sen, co))
    return out


def cuenta(fs):
    ev = sorted([(f["t"], 1, n) for n, f in enumerate(fs)] + [(f["fin"], 0, n) for n, f in enumerate(fs)])
    cap, pico, caida, din = 100.0, 100.0, 0.0, {}
    for t, tipo, n in ev:
        if tipo == 1:
            din[n] = cap * 0.01
        else:
            cap += din.pop(n) * fs[n]["R"]; pico = max(pico, cap); caida = max(caida, (pico - cap) / pico * 100)
    return {"ganancia": cap - 100, "caida": caida}


def diarios(fs, dias):
    r = np.zeros(len(dias)); pos = {d: i for i, d in enumerate(dias)}
    for f in fs:
        i = pos.get(f["fin"] // 86400)
        if i is not None:
            r[i] += f["R"]
    return r


def bootstrap(dif, bloque, n=2000, sem=7):
    rng = np.random.default_rng(sem); L = len(dif); nb = int(np.ceil(L / bloque)); ms = []
    for _ in range(n):
        ini = rng.integers(0, L - bloque + 1, nb)
        ms.append(np.concatenate([dif[i:i + bloque] for i in ini])[:L].sum())
    return [float(np.percentile(ms, 1.25)), float(np.percentile(ms, 98.75))]


def main(cv):
    grupos = {"5 monedas": (pro.MON, 1.0), "coste doble": (pro.MON, 2.0), "9 nuevas": (pro.NUEVAS, 1.0)}
    todo = {}
    for g, (mon, mu) in grupos.items():
        o = correr(cv, mon, mu); todo[g] = {}
        for tr in TR:
            x = {k: [f for f in v if tramo(f["t"]) == tr] for k, v in o.items()}
            cal = {k: [f for f in v if f["calma"]] for k, v in x.items()}
            gan = [f for f in cal["base"] if f["R"] > 0]; per = [f for f in cal["base"] if f["R"] <= 0]
            ib = {(f["m"], f["j"]): f for f in cal["inval"]}
            ahorro = [ib[(f["m"], f["j"])]["R"] - f["R"] for f in per if (f["m"], f["j"]) in ib]
            recorte = [ib[(f["m"], f["j"])]["R"] - f["R"] for f in gan if (f["m"], f["j"]) in ib]
            dias = list(range(min(f["t"] for f in x["base"]) // 86400, max(f["fin"] for f in x["base"]) // 86400 + 1))
            dif = diarios(cal["base"], dias) - diarios(x["base"], dias)
            todo[g][tr] = {
                "calma": {"n": len(cal["base"]), "R_total": sum(f["R"] for f in cal["base"]),
                          "bruto_total": sum(f["R"] for f in cal["base_bruto"]), **cuenta(cal["base"])},
                "regla": {"n": len(x["base"]), "R_total": sum(f["R"] for f in x["base"]), **cuenta(x["base"])},
                "extremo": {"n": len(cal["extremo"]), "R_total": sum(f["R"] for f in cal["extremo"]),
                            "bruto_total": sum(f["R"] for f in cal["extremo_bruto"]), **cuenta(cal["extremo"])},
                "inval": {"n": len(cal["inval"]), "R_total": sum(f["R"] for f in cal["inval"]), **cuenta(cal["inval"]),
                          "salidas_invalidadas": sum(f["motivo"] == "invalidada" for f in cal["inval"]),
                          "ahorro_perdedoras": float(np.sum(ahorro)), "recorte_ganadoras": float(np.sum(recorte))},
                "calma_menos_regla": {"R": float(dif.sum()), **{"bloque_%d" % b: bootstrap(dif, b) for b in (7, 14, 28)},
                                      "quitando": {m: float(sum(f["R"] for f in cal["base"] if f["m"] != m) -
                                                        sum(f["R"] for f in x["base"] if f["m"] != m)) for m in mon}}}
    json.dump(todo, open(os.path.join(AQUI, "resultado.json"), "w"), indent=1, ensure_ascii=False)
    for g in grupos:
        for tr in TR:
            x = todo[g][tr]; c, e, i, r = x["calma"], x["extremo"], x["inval"], x["calma_menos_regla"]
            print("%-11s %s | regla %+.0fR %+.0f%%/%.0f%% | calma %+.0fR (bruto %+.0f) %+.0f%%/%.0f%% | extremo %+.0fR (bruto %+.0f) %+.0f%%/%.0f%% | inval %+.0fR %+.0f%%/%.0f%% (%d inval, ahorra %+.0f, recorta %+.0f)" % (
                g, tr, x["regla"]["R_total"], x["regla"]["ganancia"], x["regla"]["caida"], c["R_total"], c["bruto_total"], c["ganancia"], c["caida"],
                e["R_total"], e["bruto_total"], e["ganancia"], e["caida"], i["R_total"], i["ganancia"], i["caida"], i["salidas_invalidadas"],
                i["ahorro_perdedoras"], i["recorte_ganadoras"]))
            print("     calma-regla %+.0fR  IC 7d [%+.0f,%+.0f] 14d [%+.0f,%+.0f] 28d [%+.0f,%+.0f] | quitando: %s" % (
                r["R"], *r["bloque_7"], *r["bloque_14"], *r["bloque_28"], " ".join("%s:%+.0f" % kv for kv in r["quitando"].items())))


if __name__ == "__main__":
    main(sys.argv[1])
