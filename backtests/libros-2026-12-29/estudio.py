"""Ideas de libros: sopa de tortuga, eficiencia de Kaufman, ruptura de Larry Williams y anchura del
stop (ver APUESTA.md).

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
TR = ("2020-2023", "2023-2026")
ANCHOS = (0.75, 1.25, 1.5)


def tramo(t):
    return TR[0] if t < CORTE else TR[1]


def ema(x, n):
    a, out = 2 / (n + 1), np.empty(len(x)); out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = a * x[i] + (1 - a) * out[i - 1]
    return out


def sopa(v1, co):
    """Falsa ruptura de 20 velas a favor del contexto 4h; stop en el extremo de la vela; 2R."""
    t = np.array([b["t"] for b in v1]); o, h, l, c = (np.array([b[k] for b in v1]) for k in "ohlc")
    v4 = cripto.agrupar_4h(v1); t4 = np.array([b["t"] for b in v4]); c4 = np.array([b["c"] for b in v4]); e4 = ema(c4, 50)
    d, sp = co["desliz"], co["spread"] / 100.0
    res, i, N = [], 25, len(v1)
    while i < N - 1:
        k4 = np.searchsorted(t4, t[i] + 3600 - 4 * 3600, side="right") - 1
        sg = 0
        if k4 >= 50:
            mn, mx = l[i - 20:i].min(), h[i - 20:i].max()
            if c4[k4] > e4[k4] and l[i] < mn and c[i] > mn:
                sg, st = 1, l[i]
            elif c4[k4] < e4[k4] and h[i] > mx and c[i] < mx:
                sg, st = -1, h[i]
        if not sg:
            i += 1; continue
        e = o[i + 1] * (1 + sg * d); R = sg * (e - st)
        if R <= 0:
            i += 1; continue
        obj, k, sal = e + sg * 2 * R, i + 1, None
        while k < min(N, i + 721):
            if (l[k] <= st) if sg > 0 else (h[k] >= st):
                g = min(o[k], st) if sg > 0 else max(o[k], st); sal = g * (1 - sg * d); break
            if (h[k] >= obj) if sg > 0 else (l[k] <= obj):
                sal = obj; break
            k += 1
        if sal is None:
            break
        res.append({"t": int(t[i]), "R": sg * (sal - e) / R - sp * e / R}); i = k + 1
    return res


def williams(v1, co):
    """Ruptura de volatilidad de L. Williams, con velas de 1h para saber el orden dentro del día.
    Día UTC; niveles desde la apertura del día y el rango de ayer; stop en la apertura; salida al
    cierre del día (= apertura del siguiente). Si la vela que entra también toca el stop: stop."""
    d, sp = co["desliz"], co["spread"] / 100.0
    dias = {}
    for b in v1:
        dias.setdefault(b["t"] // 86400, []).append(b)
    claves = sorted(dias)
    res = []
    for a, k in zip(claves, claves[1:]):
        if k != a + 1 or len(dias[a]) < 20 or len(dias[k]) < 20:
            continue
        ayer, hoy = dias[a], dias[k]
        rg = max(b["h"] for b in ayer) - min(b["l"] for b in ayer)
        ap = hoy[0]["o"]
        if rg <= 0:
            continue
        up, dn = ap + 0.6 * rg, ap - 0.6 * rg
        sg = e = None
        for n, b in enumerate(hoy):
            if sg is None:
                su, sd = b["h"] >= up, b["l"] <= dn
                if su and sd:
                    break                      # las dos en la misma hora: orden desconocido, fuera
                if su or sd:
                    sg = 1 if su else -1
                    e0 = max(b["o"], up) if su else min(b["o"], dn)
                    e = e0 * (1 + sg * d); st = ap; R = sg * (e - st)
                    if (b["l"] <= st) if sg > 0 else (b["h"] >= st):
                        sal = st * (1 - sg * d); break
                    continue
            else:
                if (b["l"] <= st) if sg > 0 else (b["h"] >= st):
                    g = min(b["o"], st) if sg > 0 else max(b["o"], st); sal = g * (1 - sg * d); break
        else:
            if sg is not None:
                sal = hoy[-1]["c"] * (1 - sg * d)
        if sg is None or R <= 0:
            continue
        res.append({"t": hoy[0]["t"], "R": sg * (sal - e) / R - sp * e / R})
    return res


def kaufman(c, j, n=20):
    if j < n:
        return None
    ch = abs(c[j] - c[j - n]); vol = np.abs(np.diff(c[j - n:j + 1])).sum()
    return None if vol == 0 else bool(ch / vol >= 0.3)


def correr(cv, monedas, mult):
    out = {"base": [], "sopa": [], "williams": []}
    for a in ANCHOS:
        out["ancho_%s" % a] = []
    for m in monedas:
        v1 = json.load(open(os.path.join(cv, m + "-1h.json"))); dd = json.load(open(os.path.join(cv, m + "-1d.json")))
        vd = ex.vol_diaria(dd)
        co = dict(cripto.fugas_de(m)); co = {"spread": co["spread"] * mult, "desliz": co["desliz"] / 100.0 * mult}
        v4 = cripto.agrupar_4h(v1); sen = cripto.senales(v1, v4); at = pro.atr(v1)
        c = np.array([b["c"] for b in v1]); l = np.array([b["l"] for b in v1]); h = np.array([b["h"] for b in v1])
        for f in pro.operar(v1, sen, at, "base", co):
            j = f["s"]["j"]; sg = 1 if f["s"]["lado"] == "COMPRA" else -1
            e = v1[j + 1]["o"]
            # MAE en R de las ganadoras: cuánto fue en contra antes de llegar al objetivo
            mae = None
            if f["R"] > 0:
                k = f["k"]; tramo_ = slice(j + 1, k + 1)
                peor = l[tramo_].min() if sg > 0 else h[tramo_].max()
                mae = float(sg * (e - peor) / abs(e - f["s"]["stop"]))
            vv = vd.get((v1[j]["t"] + 3600) // 86400 - 1)
            out["base"].append({"t": f["t"], "R": f["R"], "er": kaufman(c, j), "mae": mae,
                                "calma": None if vv is None else vv[2]})
        for a in ANCHOS:
            sen2 = []
            for s in sen:
                s2 = dict(s); s2["stop"] = s["entrada"] - a * (s["entrada"] - s["stop"]); sen2.append(s2)
            out["ancho_%s" % a] += [{"t": f["t"], "R": f["R"]} for f in pro.operar(v1, sen2, at, "base", co)]
        out["sopa"] += sopa(v1, co)
        out["williams"] += williams(v1, co)
    return out


def media(fs):
    return float(np.mean([f["R"] for f in fs])) if fs else None


def main(cv):
    grupos = {"5 monedas": (pro.MON, 1.0), "coste doble": (pro.MON, 2.0), "9 nuevas": (pro.NUEVAS, 1.0)}
    todo = {}
    for g, (mon, mu) in grupos.items():
        o = correr(cv, mon, mu); todo[g] = {}
        for tr in TR:
            b = [f for f in o["base"] if tramo(f["t"]) == tr]
            er = [f for f in b if f["er"] is not None]
            cal = [f for f in er if f["calma"]]
            maes = np.array([f["mae"] for f in b if f["mae"] is not None])
            todo[g][tr] = {
                "base": {"n": len(b), "media": media(b)},
                "kaufman": {"misma_base": media(er), "filtro": media([f for f in er if f["er"]]),
                            "deja": sum(f["er"] for f in er), "n": len(er),
                            "calma": media(cal), "calma_y_filtro": media([f for f in cal if f["er"]])},
                "mae_ganadoras": {"n": len(maes), "p50": float(np.percentile(maes, 50)), "p80": float(np.percentile(maes, 80)),
                                  "p95": float(np.percentile(maes, 95))},
                **{k: {"n": len([f for f in o[k] if tramo(f["t"]) == tr]), "media": media([f for f in o[k] if tramo(f["t"]) == tr])}
                   for k in ["sopa", "williams"] + ["ancho_%s" % a for a in ANCHOS]}}
    json.dump(todo, open(os.path.join(AQUI, "resultado.json"), "w"), indent=1, ensure_ascii=False)
    for g, d in todo.items():
        for tr, x in d.items():
            k = x["kaufman"]
            print("%-11s %s base %+.3f (%d) | sopa %+.3f (%d) | williams %+.3f (%d) | kaufman %+.3f deja %d%% +calma %+.3f | anchos %s | MAE ganadoras p50 %.2f p80 %.2f p95 %.2f" % (
                g, tr, x["base"]["media"], x["base"]["n"], x["sopa"]["media"], x["sopa"]["n"], x["williams"]["media"], x["williams"]["n"],
                k["filtro"] - k["misma_base"], 100 * k["deja"] / k["n"], k["calma_y_filtro"] - k["calma"],
                " ".join("%s:%+.3f" % (a, x["ancho_%s" % a]["media"] - x["base"]["media"]) for a in ANCHOS),
                x["mae_ganadoras"]["p50"], x["mae_ganadoras"]["p80"], x["mae_ganadoras"]["p95"]))


if __name__ == "__main__":
    main(sys.argv[1])
