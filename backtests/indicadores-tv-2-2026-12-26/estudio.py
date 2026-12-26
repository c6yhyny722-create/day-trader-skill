"""Segunda tanda de indicadores de TradingView sobre la regla «ruptura 20 + contexto 4h».

Mismas señales, costes y simulador que backtests/algoritmos-pro-2026-12-25. Filtros con datos de
la vela de la señal (cerrada):
  - VWAP del día (anclado a las 00:00 UTC, como el VWAP de sesión de TradingView en cripto): cierre
    por encima para comprar, por debajo para vender.
  - Squeeze Momentum (LazyBear: BB 20/2, KC 20/1,5, momento = regresión lineal 20): momento a favor;
    y variante «salida del squeeze» (estaba en squeeze en las 6 velas anteriores).
  - Elder Ray (EMA 13): para comprar, fuerza compradora > 0 y fuerza vendedora subiendo; al revés
    para vender.
  - Klinger (34, 55, señal 13): KVO por encima de su señal para comprar, por debajo para vender.
  - Hull MA 55: pendiente a favor (HMA de la vela mayor que la de la anterior para comprar).
  - Williams %R 14 no agotado (< -20 para comprar, > -80 para vender).
Uso: python3 estudio.py CARPETA_DATOS [comprobar]
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "indicadores-tv-2026-12-26"))
sys.path.insert(0, os.path.join(AQUI, "..", "algoritmos-pro-2026-12-25"))
import estudio as pro  # noqa: E402  (algoritmos-pro: va primero en sys.path tras el insert)
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("tv1", os.path.join(AQUI, "..", "indicadores-tv-2026-12-26", "estudio.py"))
tv1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tv1)
cripto = pro.cripto
ema, rma, sma, rolling = tv1.ema, tv1.rma, tv1.sma, tv1.rolling


def wma(x, n):
    w = np.arange(1, n + 1, dtype=float)
    o = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        o[i] = (x[i - n + 1:i + 1] * w).sum() / w.sum()
    return o


def linreg_last(y, n):
    o = np.full(len(y), np.nan)
    xs = np.arange(n, dtype=float)
    for i in range(n - 1, len(y)):
        seg = y[i - n + 1:i + 1]
        if np.isnan(seg).any():
            continue
        b, a = np.polyfit(xs, seg, 1)
        o[i] = a + b * (n - 1)
    return o


def indicadores(v1):
    t = np.array([b["t"] for b in v1])
    h = np.array([b["h"] for b in v1]); l = np.array([b["l"] for b in v1])
    c = np.array([b["c"] for b in v1]); v = np.array([b.get("v", 0.0) for b in v1], float)
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    out = {}
    # VWAP diario
    tp, dia = (h + l + c) / 3, t // 86400
    vw, spv, sv, d0 = np.empty(len(c)), 0.0, 0.0, None
    for i in range(len(c)):
        if dia[i] != d0:
            spv, sv, d0 = 0.0, 0.0, dia[i]
        spv += tp[i] * v[i]; sv += v[i]
        vw[i] = spv / sv if sv > 0 else c[i]
    out["vwap"] = vw
    # Squeeze Momentum (LazyBear)
    basis, dev = sma(c, 20), 2.0 * rolling(c, 20, np.std)
    ma, rngma = sma(c, 20), sma(tr, 20)
    sq_on = ((basis - dev) > (ma - 1.5 * rngma)) & ((basis + dev) < (ma + 1.5 * rngma))
    hh, ll = rolling(h, 20, np.max), rolling(l, 20, np.min)
    out["sqz_mom"] = linreg_last(c - ((hh + ll) / 2 + ma) / 2, 20)
    out["sqz_on"] = sq_on
    # Elder Ray
    e13 = ema(c, 13)
    out["bull"], out["bear"] = h - e13, l - e13
    # Klinger 34/55/13 (versión de TradingView)
    hlc = h + l + c
    phlc = np.r_[hlc[0], hlc[:-1]]
    sv_ = np.where(hlc - phlc >= 0, v, -v)
    kvo = ema(sv_, 34) - ema(sv_, 55)
    out["kvo"], out["kvo_sig"] = kvo, ema(kvo, 13)
    # Hull 55
    out["hma"] = wma(2 * wma(c, 27) - wma(c, 55), 7)
    # Williams %R 14
    out["wr"] = 100 * (c - rolling(h, 14, np.max)) / (rolling(h, 14, np.max) - rolling(l, 14, np.min))
    return out


def correr(carpeta, monedas, coste_mult=1.0):
    base = []
    for m in monedas:
        v1 = json.load(open(os.path.join(carpeta, m + "-1h.json")))
        v4 = cripto.agrupar_4h(v1)
        sen = cripto.senales(v1, v4)
        at = pro.atr(v1, 22)
        cst = dict(cripto.fugas_de(m))
        cst = {"spread": cst["spread"] * coste_mult, "desliz": cst["desliz"] / 100.0 * coste_mult}
        I = indicadores(v1)
        for f in pro.operar(v1, sen, at, "base", cst):
            j = f["s"]["j"]
            sg = 1 if f["s"]["lado"] == "COMPRA" else -1
            nn = lambda x: None if np.isnan(x) else x
            mom = nn(I["sqz_mom"][j]); hm, hm1 = I["hma"][j], I["hma"][j - 1]; wr = nn(I["wr"][j])
            f.update(
                vwap=bool(sg * (v1[j]["c"] - I["vwap"][j]) > 0),
                sqz=None if mom is None else bool(sg * mom > 0),
                sqz_salida=None if mom is None else bool(sg * mom > 0 and I["sqz_on"][j - 6:j].any()),
                elder=bool(I["bull"][j] > 0 and I["bear"][j] > I["bear"][j - 1]) if sg > 0
                else bool(I["bear"][j] < 0 and I["bull"][j] < I["bull"][j - 1]),
                klinger=bool(sg * (I["kvo"][j] - I["kvo_sig"][j]) > 0),
                hull=None if np.isnan(hm) or np.isnan(hm1) else bool(sg * (hm - hm1) > 0),
                wr=None if wr is None else (bool(wr < -20) if sg > 0 else bool(wr > -80)))
            base.append(f)
    out = {"base": pro.resumen(base)}
    for k in ("vwap", "sqz", "sqz_salida", "elder", "klinger", "hull", "wr"):
        out[k] = pro.resumen([f for f in base if f[k] is True])
        out[k + "_quitadas"] = pro.resumen([f for f in base if f[k] is False])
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
                print("%-18s sin ops" % k); continue
            an = "/".join("%+.3f" % a if a is not None else "  -  " for a in x["anios"])
            print("%-18s n=%4d media=%+.3f total=%+7.1f caida=%5.1f años %s" % (
                k, x["n"], x["media"], x["total"], x["caida"], an))


if __name__ == "__main__":
    if len(sys.argv) > 2:
        v = json.load(open(os.path.join(sys.argv[1], "BTC-1h.json")))
        I = indicadores(v)
        for k in range(-3, 0):
            print(v[k]["t"], {n: round(float(I[n][k]), 3) for n in ("vwap", "hma", "wr", "kvo", "kvo_sig", "sqz_mom")})
    else:
        main(sys.argv[1])
