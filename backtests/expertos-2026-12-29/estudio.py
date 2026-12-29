"""Ideas de expertos reconocidos sobre nuestra regla, con años nunca usados (ver APUESTA.md).

Uso: python3 estudio.py CARPETA_VELAS CARPETA_FUNDING
  CARPETA_VELAS: MON-1h.json (60.000 velas) y MON-1d.json; CARPETA_FUNDING: MON.json [[ts, tasa], ...]
"""
import bisect
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "algoritmos-pro-2026-12-25"))
import estudio as pro  # noqa: E402
cripto = pro.cripto
CORTE = int(datetime(2023, 12, 3, tzinfo=timezone.utc).timestamp())
DIA = 86400
FILTROS = ("adx1h", "adx4h", "volumen", "finde", "tsmom", "funding")


def rma(x, n):
    out = np.full(len(x), np.nan)
    if len(x) <= n:
        return out
    out[n] = np.nanmean(x[1:n + 1])
    for i in range(n + 1, len(x)):
        out[i] = (out[i - 1] * (n - 1) + x[i]) / n
    return out


def adx(h, l, c, n=14):
    up, dn = np.diff(h, prepend=h[0]), -np.diff(l, prepend=l[0])
    pdm = np.where((up > dn) & (up > 0), up, 0.0)
    mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1))))
    tr[0] = h[0] - l[0]
    atr = rma(tr, n)
    pdi, mdi = 100 * rma(pdm, n) / atr, 100 * rma(mdm, n) / atr
    dx = 100 * abs(pdi - mdi) / (pdi + mdi)
    return rma(np.nan_to_num(dx), n)


def vol_diaria(dd, n=10):
    c = np.array([b["c"] for b in dd])
    r = np.diff(np.log(c))
    vol = np.array([r[max(0, i - n + 1):i + 1].std() for i in range(len(r))])
    return {int(dd[i + 1]["t"]) // DIA: (vol[i], float(np.median(vol[max(0, i - 365):i])) if i >= 365 else None,
                                         bool(vol[i] <= np.percentile(vol[i - 365:i], 70)) if i >= 365 else None)
            for i in range(len(r))}


def correr(cv, cf, monedas, mult=1.0):
    ops = []
    for m in monedas:
        v1 = json.load(open(os.path.join(cv, m + "-1h.json")))
        dd = json.load(open(os.path.join(cv, m + "-1d.json")))
        fu = json.load(open(os.path.join(cf, m + ".json"))) if os.path.exists(os.path.join(cf, m + ".json")) else []
        fts, frt = [x[0] for x in fu], [x[1] for x in fu]
        v4 = cripto.agrupar_4h(v1)
        h, l, c, v = (np.array([b[k] for b in v1]) for k in "hlcv")
        a1 = adx(h, l, c)
        t4 = [b["t"] for b in v4]
        a4 = adx(*(np.array([b[k] for b in v4]) for k in "hlc"))
        dts, dcl = [b["t"] for b in dd], [b["c"] for b in dd]
        vd = vol_diaria(dd)
        co = dict(cripto.fugas_de(m))
        co = {"spread": co["spread"] * mult, "desliz": co["desliz"] / 100.0 * mult}
        for f in pro.operar(v1, cripto.senales(v1, v4), pro.atr(v1), "base", co):
            j = f["s"]["j"]
            sg = 1 if f["s"]["lado"] == "COMPRA" else -1
            cierre = v1[j]["t"] + 3600
            k4 = bisect.bisect_right(t4, cierre - 4 * 3600) - 1          # última 4h cerrada
            dia = cierre // DIA - 1                                       # día anterior cerrado
            kd = bisect.bisect_right(dts, dia * DIA) - 1
            kf = bisect.bisect_right(fts, cierre) - 1                     # funding ya liquidado
            fund = None
            if kf >= 270 and cierre - fts[kf] < 9 * 3600:
                win = frt[kf - 270:kf]
                fund = (frt[kf] <= np.percentile(win, 80)) if sg > 0 else (frt[kf] >= np.percentile(win, 20))
            vv = vd.get(dia)   # vela diaria de ayer, ya cerrada
            ops.append({
                "R": f["R"], "tramo": "antes" if f["t"] < CORTE else "estudio",
                "adx1h": None if np.isnan(a1[j]) else bool(a1[j] > 20),
                "adx4h": None if k4 < 30 or np.isnan(a4[k4]) else bool(a4[k4] > 20),
                "volumen": bool(v[j] > 1.5 * v[j - 20:j].mean()) if v[j - 20:j].mean() > 0 else None,
                "finde": datetime.fromtimestamp(v1[j]["t"], timezone.utc).weekday() < 5,
                "tsmom": None if kd < 30 else bool(sg * (dcl[kd] / dcl[kd - 30] - 1) > 0),
                "funding": None if fund is None else bool(fund),
                "calma": None if vv is None else vv[2],
                "peso": None if vv is None or vv[1] is None else float(np.clip(vv[1] / vv[0], 0.5, 2.0)),
            })
    return ops


def caida(R):
    acum = np.cumsum(R)
    return float((np.maximum.accumulate(np.concatenate([[0], acum]))[1:] - acum).max()) if len(R) else 0.0


def evaluar(ops):
    out = {}
    for tr in ("antes", "estudio"):
        fs = [f for f in ops if f["tramo"] == tr]
        for k in FILTROS:
            val = [f for f in fs if f[k] is not None]
            sola = np.array([f["R"] for f in val]); ok = np.array([f[k] for f in val])
            cal = [f for f in val if f["calma"] is not None]
            cR = np.array([f["R"] for f in cal if f["calma"]]); cok = np.array([f[k] for f in cal if f["calma"]])
            out[k + "|" + tr] = {"n": len(sola), "base": float(sola.mean()), "filtro": float(sola[ok].mean()),
                                 "deja": int(ok.sum()),
                                 "n_calma": len(cR), "calma": float(cR.mean()) if len(cR) else None,
                                 "calma_y_filtro": float(cR[cok].mean()) if cok.any() else None}
        pv = [f for f in fs if f["peso"] is not None]
        R = np.array([f["R"] for f in pv]); w = np.array([f["peso"] for f in pv]); w = w / w.mean()
        out["peso|" + tr] = {"n": len(R), "total_base": float(R.sum()), "total_peso": float((R * w).sum()),
                             "caida_base": caida(R), "caida_peso": caida(R * w)}
    return out


# ---------- sistemas diarios ----------
def tortugas(dd, co):
    o, h, l, c = (np.array([b[k] for b in dd]) for k in "ohlc")
    tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1))))
    n20 = rma(tr, 20)
    res, i, d = [], 56, co["desliz"]
    while i < len(dd) - 1:
        sg = 1 if c[i] > h[i - 55:i].max() else (-1 if c[i] < l[i - 55:i].min() else 0)
        if not sg or np.isnan(n20[i]):
            i += 1; continue
        e = o[i + 1] * (1 + sg * d); R = 2 * n20[i]; st = e - sg * R
        k, sal = i + 1, None
        while k < len(dd) - 1:
            if (l[k] <= st) if sg > 0 else (h[k] >= st):
                sal = st * (1 - sg * d); break
            if (c[k] < l[k - 20:k].min()) if sg > 0 else (c[k] > h[k - 20:k].max()):
                sal = o[k + 1] * (1 - sg * d); k += 1; break
            k += 1
        if sal is None:
            break
        res.append((dd[i]["t"], sg * (sal - e) / R - co["spread"] / 100 * e / R))
        i = k
    return res


def rsi2(dd, co):
    o, c = (np.array([b[k] for b in dd]) for k in "oc")
    ch = np.diff(c, prepend=c[0])
    up, dn = rma(np.maximum(ch, 0), 2), rma(np.maximum(-ch, 0), 2)
    rsi = 100 - 100 / (1 + up / np.where(dn == 0, 1e-12, dn))
    res, i, d = [], 201, co["desliz"]
    while i < len(dd) - 1:
        if c[i] > c[i - 199:i + 1].mean() and rsi[i] < 10:
            e = o[i + 1] * (1 + d); k = i + 1
            while k < len(dd) - 1 and not c[k] > c[k - 4:k + 1].mean():
                k += 1
            if k >= len(dd) - 1:
                break
            sal = o[k + 1] * (1 - d)
            res.append((dd[i]["t"], 100 * (sal / e - 1) - co["spread"]))   # en % por operación
            i = k + 1
        else:
            i += 1
    return res


def sistemas(cv, monedas, mult=1.0):
    out = {"tortugas": {"antes": [], "estudio": []}, "rsi2": {"antes": [], "estudio": []}}
    for m in monedas:
        dd = json.load(open(os.path.join(cv, m + "-1d.json")))
        co = dict(cripto.fugas_de(m)); co = {"spread": co["spread"] * mult, "desliz": co["desliz"] / 100.0 * mult}
        for nom, fn in (("tortugas", tortugas), ("rsi2", rsi2)):
            for t, r in fn(dd, co):
                out[nom]["antes" if t < CORTE else "estudio"].append(r)
    return {k: {tr: {"n": len(v), "media": float(np.mean(v)) if v else None, "total": float(np.sum(v)),
                     "ganadas": float(np.mean(np.array(v) > 0)) if v else None} for tr, v in d.items()}
            for k, d in out.items()}


def main(cv, cf):
    grupos = {"operables": (pro.MON, 1.0), "coste_doble": (pro.MON, 2.0), "nuevas": (pro.NUEVAS, 1.0)}
    todo = {g: {"filtros": evaluar(correr(cv, cf, mon, mu)), "sistemas": sistemas(cv, mon, mu)}
            for g, (mon, mu) in grupos.items()}
    json.dump(todo, open(os.path.join(AQUI, "resultado.json"), "w"), indent=1)
    cols = [(g, tr) for g in grupos for tr in ("antes", "estudio")]
    print("columnas:", " | ".join("%s-%s" % (g[:6], tr[:3]) for g, tr in cols))
    for k in FILTROS:
        a = [todo[g]["filtros"]["%s|%s" % (k, tr)] for g, tr in cols]
        print("%-8s solo     %s" % (k, " ".join("%+.3f" % (x["filtro"] - x["base"]) for x in a)),
              " deja %s" % "/".join("%d%%" % (100 * x["deja"] / x["n"]) for x in a[:2]))
        print("%-8s +calma   %s" % (k, " ".join("%+.3f" % (x["calma_y_filtro"] - x["calma"]) if x["calma_y_filtro"] is not None else "  -   " for x in a)))
    a = [todo[g]["filtros"]["peso|%s" % tr] for g, tr in cols]
    print("peso total  %s" % " ".join("%+.1f" % (x["total_peso"] - x["total_base"]) for x in a))
    print("peso caída  %s" % " ".join("%+.1f" % (x["caida_peso"] - x["caida_base"]) for x in a))
    for s in ("tortugas", "rsi2"):
        print("%-9s %s" % (s, " ".join("%s n=%d m=%+.3f gan=%.0f%%" % ("%s-%s" % (g[:3], tr[:3]), todo[g]["sistemas"][s][tr]["n"],
              todo[g]["sistemas"][s][tr]["media"] or 0, 100 * (todo[g]["sistemas"][s][tr]["ganadas"] or 0)) for g, tr in cols)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
