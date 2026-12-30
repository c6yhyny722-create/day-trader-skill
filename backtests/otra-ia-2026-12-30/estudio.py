"""Propuestas de la revisión externa (ver APUESTA.md).

Uso: python3 estudio.py CARPETA_VELAS (MON-1h.json largas y MON-1d.json)
"""
import bisect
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
H4 = 4 * 3600
CORTE = int(datetime(2023, 12, 3, tzinfo=timezone.utc).timestamp())
TR = ("2020-2023", "2023-2026")
IDEAS = ("base", "dos_cierres", "ema_avanza", "stop_giro", "stop_minimo")


def tramo(t):
    return TR[0] if t < CORTE else TR[1]


def zona(nivel, R, largo):
    return (nivel, nivel + cripto.ZONA_R * R) if largo else (nivel - cripto.ZONA_R * R, nivel)


def con_stop(s, stop, c):
    largo = s["lado"] == "COMPRA"
    R = (c - stop) if largo else (stop - c)
    if R <= 0:
        return None
    z = zona(s["nivel"], R, largo)
    if not (z[0] <= c <= z[1]):
        return None
    s2 = dict(s); s2.update(stop=stop, R=R, zona=z, entrada=c); return s2


def dos_cierres(v1, v4, mapa, sen):
    out, usadas = [], set()
    for s in sen:
        j = s["j"] + 1
        if j >= len(v1) or j in usadas:
            continue
        largo, b = s["lado"] == "COMPRA", v1[j]
        if not ((b["c"] > s["nivel"]) if largo else (b["c"] < s["nivel"])):
            continue
        c4, e4 = cripto.contexto(v4, b["t"], mapa)
        if c4 is None or not ((c4 > e4) if largo else (c4 < e4)):
            continue
        st = min(x["l"] for x in v1[j - 9:j + 1]) if largo else max(x["h"] for x in v1[j - 9:j + 1])
        s2 = con_stop(s, st, b["c"])
        if s2:
            s2["j"] = j; out.append(s2); usadas.add(j)
    return out


def ema_avanza(v1, mapa, s):
    i = bisect.bisect_left(mapa.orden, v1[s["j"]]["t"] // H4 * H4) - 1
    if i < 3:
        return False
    e = [mapa[mapa.orden[i - k]][1] for k in (3, 2, 1, 0)]
    if None in e:
        return False
    d = np.diff(e)
    return bool((d > 0).all()) if s["lado"] == "COMPRA" else bool((d < 0).all())


def stop_giro(v1, s):
    j, largo = s["j"], s["lado"] == "COMPRA"
    for p in range(j - 2, j - 8, -1):        # el giro más reciente con 2 velas a cada lado dentro de las 10
        x = v1[p]["l"] if largo else v1[p]["h"]
        vec = [v1[q]["l"] if largo else v1[q]["h"] for q in (p - 2, p - 1, p + 1, p + 2)]
        if (all(x < y for y in vec) if largo else all(x > y for y in vec)):
            return con_stop(s, x, v1[j]["c"])
    return s


def correr(cv, monedas, mult):
    out = {k: [] for k in IDEAS}; diag = []
    for m in monedas:
        v1 = json.load(open(os.path.join(cv, m + "-1h.json")))
        vd = ex.vol_diaria(json.load(open(os.path.join(cv, m + "-1d.json"))))
        f0 = dict(cripto.fugas_de(m))
        co = {"spread": f0["spread"] * mult, "desliz": f0["desliz"] / 100.0 * mult}
        bruto = {"spread": 0.0, "desliz": 0.0}
        v4 = cripto.agrupar_4h(v1); mapa = cripto.mapa_contexto(v4)
        sen = cripto.senales(v1, v4); at = pro.atr(v1)

        def calma(f):
            vv = vd.get((v1[f["s"]["j"]]["t"] + 3600) // 86400 - 1)
            return None if vv is None or vv[1] is None else (vv[2], float(vv[1] / vv[0]))

        def guardar(k, filas):
            for f in filas:
                cv_ = calma(f)
                out[k].append({"m": m, "t": f["t"], "R": f["R"], "calma": None if cv_ is None else cv_[0],
                               "w": None if cv_ is None else cv_[1]})
        base = pro.operar(v1, sen, at, "base", co)
        guardar("base", base)
        guardar("dos_cierres", pro.operar(v1, dos_cierres(v1, v4, mapa, sen), at, "base", co))
        guardar("ema_avanza", pro.operar(v1, [s for s in sen if ema_avanza(v1, mapa, s)], at, "base", co))
        guardar("stop_giro", pro.operar(v1, [x for x in (stop_giro(v1, s) for s in sen) if x], at, "base", co))
        lejos = [s for s in sen if s["j"] + 1 < len(v1) and
                 abs(v1[s["j"] + 1]["o"] - s["stop"]) >= 10 * f0["spread"] / 100.0 * v1[s["j"] + 1]["o"]]
        guardar("stop_minimo", pro.operar(v1, lejos, at, "base", co))
        if mult == 1.0:
            br = {f["t"]: f["R"] for f in pro.operar(v1, sen, at, "base", bruto)}
            for f in base:
                diag.append({"m": m, "tramo": tramo(f["t"]), "lado": f["s"]["lado"], "neto": f["R"], "bruto": br.get(f["t"])})
    return out, diag


def media(fs):
    return float(np.mean([f["R"] for f in fs])) if fs else None


def cuenta(fs, forma):
    fs = sorted(fs, key=lambda f: f["t"]); g = []
    for f in fs:
        if f["calma"] is None:
            continue
        r = {"actual": 1.0, "calma": 1.0 if f["calma"] else 0.0,
             "mezcla_1": float(np.clip(f["w"], 0.5, 1.0)) if f["calma"] else 0.0,
             "mezcla_2": float(np.clip(f["w"], 0.5, 2.0)) if f["calma"] else 0.0}[forma]
        g.append(f["R"] * r)
    g = np.array(g); acum = np.cumsum(g)
    caida = float((np.maximum.accumulate(np.concatenate([[0], acum]))[1:] - acum).max())
    return {"total": float(g.sum()), "caida": caida, "cociente": float(g.sum() / caida) if caida else None}


def main(cv):
    grupos = {"5 monedas": (pro.MON, 1.0), "coste doble": (pro.MON, 2.0), "9 nuevas": (pro.NUEVAS, 1.0)}
    todo, diagnos = {}, []
    for g, (mon, mu) in grupos.items():
        o, dg = correr(cv, mon, mu); diagnos += dg; todo[g] = {}
        for tr in TR:
            x = {k: [f for f in o[k] if tramo(f["t"]) == tr] for k in IDEAS}
            todo[g][tr] = {"ideas": {k: {"n": len(x[k]), "media": media(x[k]), "total": float(sum(f["R"] for f in x[k])),
                                         "media_calma": media([f for f in x[k] if f["calma"]])} for k in IDEAS},
                           "tamano": {fo: cuenta(x["base"], fo) for fo in ("actual", "calma", "mezcla_1", "mezcla_2")}}
    # diagnóstico por moneda, tramo y lado (costes normales)
    tabla = {}
    for d in diagnos:
        k = "%s|%s|%s" % (d["m"], d["tramo"], d["lado"])
        t = tabla.setdefault(k, {"n": 0, "bruto": 0.0, "neto": 0.0})
        t["n"] += 1; t["neto"] += d["neto"]; t["bruto"] += d["bruto"] if d["bruto"] is not None else d["neto"]
    todo["diagnostico"] = {k: {"n": v["n"], "bruto": v["bruto"] / v["n"], "neto": v["neto"] / v["n"],
                               "coste": (v["bruto"] - v["neto"]) / v["n"]} for k, v in sorted(tabla.items())}
    json.dump(todo, open(os.path.join(AQUI, "resultado.json"), "w"), indent=1, ensure_ascii=False)
    for g in grupos:
        for tr in TR:
            x = todo[g][tr]; b = x["ideas"]["base"]
            print("%-11s %s base %+.3f (%d) | " % (g, tr, b["media"], b["n"]) + " | ".join(
                "%s %+.3f (%d) calma%+.3f" % (k, x["ideas"][k]["media"] - b["media"], x["ideas"][k]["n"],
                                              (x["ideas"][k]["media_calma"] or 0) - (b["media_calma"] or 0)) for k in IDEAS[1:]))
            print("            tamaño: " + " | ".join("%s %+.0f/%.0f c=%.2f" % (fo, v["total"], v["caida"], v["cociente"] or 0)
                                                    for fo, v in x["tamano"].items()))


if __name__ == "__main__":
    main(sys.argv[1])
