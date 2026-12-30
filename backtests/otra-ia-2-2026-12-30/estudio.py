"""Segunda respuesta de la revisión externa (ver APUESTA.md).

Uso: python3 estudio.py CARPETA_VELAS CARPETA_FUNDING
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
CORTE = int(datetime(2023, 12, 3, tzinfo=timezone.utc).timestamp())
TR = ("2020-2023", "2023-2026")
IDEAS = ("base", "cierre_extremo", "canal_pendiente", "frente_btc")


def tramo(t):
    return TR[0] if t < CORTE else TR[1]


def cierre_extremo(v1, s):
    b = v1[s["j"]]; rg = b["h"] - b["l"]
    if rg <= 0:
        return False
    x = (b["c"] - b["l"]) / rg
    return x >= 0.8 if s["lado"] == "COMPRA" else x <= 0.2


def canal_pendiente(v1, s):
    j = s["j"]
    if j < 40:
        return False
    a, b = v1[j - 20:j], v1[j - 40:j - 20]
    ha, la, hb, lb = max(x["h"] for x in a), min(x["l"] for x in a), max(x["h"] for x in b), min(x["l"] for x in b)
    return (ha > hb and la > lb) if s["lado"] == "COMPRA" else (ha < hb and la < lb)


def frente_btc(v1, s, btc):
    j = s["j"]
    if j < 20:
        return False
    r = []
    for b in v1[j - 20:j + 1]:
        cb = btc.get(b["t"])
        if cb is None:
            return False
        r.append(b["c"] / cb)
    return r[-1] > max(r[:-1]) if s["lado"] == "COMPRA" else r[-1] < min(r[:-1])


def correr(cv, cf, monedas, mult):
    btc = {b["t"]: b["c"] for b in json.load(open(os.path.join(cv, "BTC-1h.json")))}
    out = {k: [] for k in IDEAS}
    for m in monedas:
        v1 = json.load(open(os.path.join(cv, m + "-1h.json")))
        vd = ex.vol_diaria(json.load(open(os.path.join(cv, m + "-1d.json"))))
        fu = json.load(open(os.path.join(cf, m + ".json"))); ft = [x[0] for x in fu]; fr = np.cumsum([0.0] + [x[1] for x in fu])
        f0 = dict(cripto.fugas_de(m))
        co = {"spread": f0["spread"] * mult, "desliz": f0["desliz"] / 100.0 * mult}
        sen = cripto.senales(v1, cripto.agrupar_4h(v1)); at = pro.atr(v1)
        grupos = {"base": sen, "cierre_extremo": [s for s in sen if cierre_extremo(v1, s)],
                  "canal_pendiente": [s for s in sen if canal_pendiente(v1, s)],
                  "frente_btc": sen if m == "BTC" else [s for s in sen if frente_btc(v1, s, btc)]}
        for k, ss in grupos.items():
            br = {f["t"]: f["R"] for f in pro.operar(v1, ss, at, "base", {"spread": 0.0, "desliz": 0.0})} if k != "base" or True else {}
            for f in pro.operar(v1, ss, at, "base", co):
                s = f["s"]; e = v1[s["j"] + 1]["o"]; Rp = abs(e - s["stop"]); sal = v1[f["k"]]["t"] + 3600
                i0, i1 = bisect.bisect_left(ft, f["t"]), bisect.bisect_left(ft, sal)
                tasa = fr[i1] - fr[i0]
                fin = (tasa if s["lado"] == "VENTA" else -tasa) * e / Rp
                vv = vd.get((v1[s["j"]]["t"] + 3600) // 86400 - 1)
                out[k].append({"m": m, "t": f["t"], "fin_t": sal, "R": f["R"], "bruto": br.get(f["t"]), "lado": s["lado"],
                               "financ": float(fin), "calma": None if vv is None or vv[1] is None else bool(vv[2]),
                               "w": None if vv is None or vv[1] is None else float(vv[1] / vv[0])})
    return out


def cuenta(fs, riesgo, tope=None, minimo=0.25):
    """Cuenta real con interés compuesto. riesgo(f) -> % deseado. tope: % de riesgo abierto máximo."""
    ev = []
    for n, f in enumerate(fs):
        ev.append((f["t"], 1, n)); ev.append((f["fin_t"], 0, n))
    ev.sort()
    cap, pico, caida, abiertas, dinero = 100.0, 100.0, 0.0, {}, {}
    for t, tipo, n in ev:
        f = fs[n]
        if tipo == 1:
            r = riesgo(f)
            if r is None or r <= 0:
                continue
            if tope is not None:
                libre = tope - sum(abiertas.values())
                r = min(r, libre)
                if r < minimo:
                    continue
            abiertas[n] = r; dinero[n] = cap * r / 100.0
        elif n in dinero:
            cap += dinero.pop(n) * f["R"]; abiertas.pop(n, None)
            pico = max(pico, cap); caida = max(caida, (pico - cap) / pico * 100)
    gan = cap - 100.0
    return {"ganancia": gan, "caida": caida, "cociente": gan / caida if caida else None}


def media(fs, k="R"):
    v = [f[k] for f in fs if f[k] is not None]
    return float(np.mean(v)) if v else None


R_FIJO = lambda f: 1.0  # noqa: E731
R_CALMA = lambda f: None if f["calma"] is None else (1.0 if f["calma"] else 0.0)  # noqa: E731
R_MEZ2 = lambda f: None if f["calma"] is None else (float(np.clip(f["w"], 0.5, 2.0)) if f["calma"] else 0.0)  # noqa: E731
R_MEZ125 = lambda f: None if f["calma"] is None else (float(np.clip(f["w"], 0.5, 1.25)) if f["calma"] else 0.0)  # noqa: E731


def main(cv, cf):
    grupos = {"5 monedas": (pro.MON, 1.0), "coste doble": (pro.MON, 2.0), "9 nuevas": (pro.NUEVAS, 1.0)}
    todo = {}
    for g, (mon, mu) in grupos.items():
        o = correr(cv, cf, mon, mu); todo[g] = {}
        for tr in TR:
            x = {k: [f for f in o[k] if tramo(f["t"]) == tr] for k in IDEAS}
            b = x["base"]
            todo[g][tr] = {
                "ideas": {k: {"n": len(x[k]), "media": media(x[k]), "bruto": media(x[k], "bruto")} for k in IDEAS},
                "compuesto_sin_tope": {"regla 1 %": cuenta(b, R_FIJO), "calma 1 %": cuenta(b, R_CALMA), "mezcla 0,5-2 %": cuenta(b, R_MEZ2)},
                "con_tope_2": {"calma 1 %": cuenta(b, R_CALMA, 2.0), "calma 0,5-1,25 %": cuenta(b, R_MEZ125, 2.0)},
                "financiacion": {l: {"n": len([f for f in b if f["lado"] == l]), "sin": media([f for f in b if f["lado"] == l]),
                                     "financ": media([f for f in b if f["lado"] == l], "financ")} for l in ("COMPRA", "VENTA")}}
    json.dump(todo, open(os.path.join(AQUI, "resultado.json"), "w"), indent=1, ensure_ascii=False)
    for g in grupos:
        for tr in TR:
            x = todo[g][tr]; b = x["ideas"]["base"]
            print("%-11s %s base %+.3f (%d, bruto %+.3f) | " % (g, tr, b["media"], b["n"], b["bruto"]) + " | ".join(
                "%s %+.3f (%d, bruto %+.3f)" % (k, x["ideas"][k]["media"] - b["media"], x["ideas"][k]["n"], x["ideas"][k]["bruto"]) for k in IDEAS[1:]))
            print("   compuesto: " + " | ".join("%s %+.0f%%/%.0f%% c=%.2f" % (k, v["ganancia"], v["caida"], v["cociente"] or 0) for k, v in x["compuesto_sin_tope"].items()))
            print("   tope 2 %%: " + " | ".join("%s %+.0f%%/%.0f%% c=%.2f" % (k, v["ganancia"], v["caida"], v["cociente"] or 0) for k, v in x["con_tope_2"].items()))
            print("   financiación: " + " | ".join("%s %d ops %+.3f -> %+.3f" % (l, v["n"], v["sin"], v["financ"]) for l, v in x["financiacion"].items()))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
