"""Indicadores estándar de TradingView aún no probados, sobre la regla «ruptura 20 + contexto 4h».

Mismas señales, costes y simulador que backtests/algoritmos-pro-2026-12-25. Fórmulas como las
integradas de TradingView (se comprueba Choppiness contra TradingView en BTC 1h).
Filtros de ENTRADA (vela de la señal, solo datos cerrados):
  - Choppiness Index 14 < 61,8 (mercado con tendencia, no picado); vecinos 50 y 38,2.
  - Chaikin Money Flow 20 a favor (> 0 para comprar, < 0 para vender).
  - OBV sobre su media de 20 a favor.
  - Ichimoku en 4h: precio fuera de la nube a favor (vela 4h anterior cerrada).
  - Keltner (EMA 20 ± 2 ATR 10): el cierre de ruptura queda fuera del canal a favor.
  - MFI 14 no agotado (< 80 para comprar, > 20 para vender).
STOPS alternativos (objetivo siempre 2R desde la entrada):
  - Parabolic SAR (0,02/0,02/0,2) de la vela de la señal, si está del lado correcto.
  - Supertrend (10, 3) de la vela de la señal, si está del lado correcto.
Uso: python3 estudio.py CARPETA_DATOS
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "algoritmos-pro-2026-12-25"))
import estudio as pro  # noqa: E402
cripto = pro.cripto


def ema(x, n):
    o, a = np.empty(len(x)), None
    for i, v in enumerate(x):
        a = v if a is None else a + 2.0 / (n + 1) * (v - a)
        o[i] = a
    return o


def rma(x, n):
    o, a = np.empty(len(x)), None
    for i, v in enumerate(x):
        a = v if a is None else a + (v - a) / n
        o[i] = a
    return o


def sma(x, n):
    c = np.cumsum(np.r_[0, x])
    o = np.full(len(x), np.nan)
    o[n - 1:] = (c[n:] - c[:-n]) / n
    return o


def rolling(x, n, f):
    o = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        o[i] = f(x[i - n + 1:i + 1])
    return o


def indicadores(v1):
    h = np.array([b["h"] for b in v1]); l = np.array([b["l"] for b in v1])
    c = np.array([b["c"] for b in v1]); v = np.array([b.get("v", 0.0) for b in v1], float)
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    out = {}
    # Choppiness 14
    s_tr = rolling(tr, 14, np.sum)
    rng = rolling(h, 14, np.max) - rolling(l, 14, np.min)
    out["chop"] = 100 * np.log10(s_tr / rng) / np.log10(14)
    # CMF 20
    mfm = np.where(h > l, ((c - l) - (h - c)) / (h - l), 0.0)
    out["cmf"] = rolling(mfm * v, 20, np.sum) / rolling(v, 20, np.sum)
    # OBV y su media 20
    obv = np.cumsum(np.sign(c - pc) * v)
    out["obv_d"] = obv - sma(obv, 20)
    # Keltner (EMA 20, ATR 10, x2)
    e20, a10 = ema(c, 20), rma(tr, 10)
    out["kc_up"], out["kc_dn"] = e20 + 2 * a10, e20 - 2 * a10
    # MFI 14
    tp = (h + l + c) / 3
    ptp = np.r_[tp[0], tp[:-1]]
    pos = rolling(np.where(tp > ptp, tp * v, 0.0), 14, np.sum)
    neg = rolling(np.where(tp < ptp, tp * v, 0.0), 14, np.sum)
    out["mfi"] = 100 - 100 / (1 + pos / np.where(neg == 0, np.nan, neg))
    # Parabolic SAR
    sar = np.empty(len(c)); up, af, ep, s = True, 0.02, h[0], l[0]
    for i in range(len(c)):
        if i > 0:
            s = s + af * (ep - s)
            if up:
                s = min(s, l[i - 1], l[i - 2] if i > 1 else l[i - 1])
                if l[i] < s:
                    up, s, ep, af = False, ep, l[i], 0.02
                elif h[i] > ep:
                    ep, af = h[i], min(af + 0.02, 0.2)
            else:
                s = max(s, h[i - 1], h[i - 2] if i > 1 else h[i - 1])
                if h[i] > s:
                    up, s, ep, af = True, ep, h[i], 0.02
                elif l[i] < ep:
                    ep, af = l[i], min(af + 0.02, 0.2)
        sar[i] = s
    out["sar"] = sar
    # Supertrend 10, 3
    a = rma(tr, 10); hl2 = (h + l) / 2
    ub, lb, st = hl2 + 3 * a, hl2 - 3 * a, np.empty(len(c))
    fu, fl, d = ub[0], lb[0], 1
    for i in range(len(c)):
        if i > 0:
            fu = ub[i] if (ub[i] < fu or c[i - 1] > fu) else fu
            fl = lb[i] if (lb[i] > fl or c[i - 1] < fl) else fl
            if d == 1 and c[i] < fl:
                d = -1
            elif d == -1 and c[i] > fu:
                d = 1
        else:
            fu, fl = ub[0], lb[0]
        st[i] = fl if d == 1 else fu
    out["st"] = st
    return out


def ichimoku_4h(v4):
    h = np.array([b["h"] for b in v4]); l = np.array([b["l"] for b in v4]); c = np.array([b["c"] for b in v4])
    mid = lambda n: (rolling(h, n, np.max) + rolling(l, n, np.min)) / 2
    sa, sb = (mid(9) + mid(26)) / 2, mid(52)
    # la nube que se ve en la vela i se calculó 26 velas antes
    sa, sb = np.r_[np.full(26, np.nan), sa[:-26]], np.r_[np.full(26, np.nan), sb[:-26]]
    return {int(b["t"]): (c[i], np.nanmax([sa[i], sb[i]]) if not (np.isnan(sa[i]) or np.isnan(sb[i])) else np.nan,
                          np.nanmin([sa[i], sb[i]]) if not (np.isnan(sa[i]) or np.isnan(sb[i])) else np.nan)
            for i, b in enumerate(v4)}


def correr(carpeta, monedas, coste_mult=1.0):
    base, stops = [], {"stop_sar": [], "stop_supertrend": []}
    for m in monedas:
        v1 = json.load(open(os.path.join(carpeta, m + "-1h.json")))
        v4 = cripto.agrupar_4h(v1)
        sen = cripto.senales(v1, v4)
        at = pro.atr(v1, 22)
        c = dict(cripto.fugas_de(m))
        c = {"spread": c["spread"] * coste_mult, "desliz": c["desliz"] / 100.0 * coste_mult}
        ind = indicadores(v1)
        ich = ichimoku_4h(v4)
        t4 = np.array(sorted(ich))
        for f in pro.operar(v1, sen, at, "base", c):
            s, j = f["s"], f["s"]["j"]
            sg = 1 if s["lado"] == "COMPRA" else -1
            k4 = np.searchsorted(t4, v1[j]["t"] + 3600 - 4 * 3600, side="right") - 1   # 4h ya cerrada
            cc, top, bot = ich[int(t4[k4])] if k4 >= 0 else (np.nan, np.nan, np.nan)
            g = lambda k: ind[k][j]
            f.update(m=m,
                     chop=g("chop"),
                     cmf=None if np.isnan(g("cmf")) else bool(sg * g("cmf") > 0),
                     obv=bool(sg * g("obv_d") > 0),
                     kc=bool(v1[j]["c"] > g("kc_up")) if sg > 0 else bool(v1[j]["c"] < g("kc_dn")),
                     mfi=None if np.isnan(g("mfi")) else (bool(g("mfi") < 80) if sg > 0 else bool(g("mfi") > 20)),
                     ich=None if np.isnan(top) else (bool(cc > top) if sg > 0 else bool(cc < bot)))
            base.append(f)
        for nombre, clave in (("stop_sar", "sar"), ("stop_supertrend", "st")):
            sen2 = []
            for s in sen:
                st = ind[clave][s["j"]]
                largo = s["lado"] == "COMPRA"
                if (largo and st < s["entrada"]) or (not largo and st > s["entrada"]):
                    s2 = dict(s); s2["stop"] = float(st)
                    sen2.append(s2)
            stops[nombre] += pro.operar(v1, sen2, at, "base", c)
    out = {"base": pro.resumen(base)}

    def filtro(nombre, cond):
        out[nombre] = pro.resumen([f for f in base if cond(f) is True])
        out[nombre + "_quitadas"] = pro.resumen([f for f in base if cond(f) is False])

    for u in (61.8, 50.0, 38.2):
        filtro("chop<%.1f" % u, lambda f, u=u: None if np.isnan(f["chop"]) else bool(f["chop"] < u))
    for k in ("cmf", "obv", "kc", "mfi", "ich"):
        filtro(k, lambda f, k=k: f[k])
    for k, v in stops.items():
        out[k] = pro.resumen(v)
    return out


def main(carpeta):
    todo = {"operables": correr(carpeta, pro.MON), "operables_coste_doble": correr(carpeta, pro.MON, 2.0),
            "nuevas": correr(carpeta, pro.NUEVAS)}
    with open(os.path.join(AQUI, "resultado.json"), "w") as fh:
        json.dump(todo, fh, indent=1)
    for g, r in todo.items():
        print("\n==", g)
        for k, x in r.items():
            if not x.get("n"):
                print("%-20s sin ops" % k); continue
            an = "/".join("%+.3f" % a if a is not None else "  -  " for a in x["anios"])
            print("%-20s n=%4d media=%+.3f total=%+7.1f caida=%5.1f años %s" % (
                k, x["n"], x["media"], x["total"], x["caida"], an))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "chop":
        v = json.load(open(os.path.join(sys.argv[1], "BTC-1h.json")))
        i = indicadores(v)
        print([(v[k]["t"], round(i["chop"][k], 2), round(i["sar"][k], 1), round(i["st"][k], 1)) for k in range(-3, 0)])
    else:
        main(sys.argv[1])
