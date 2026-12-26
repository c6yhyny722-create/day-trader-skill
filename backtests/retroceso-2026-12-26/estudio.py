"""Ruptura tras un retroceso corto (ver APUESTA.md, escrita antes de mirar).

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
RNG = np.random.default_rng(23)
NS = (2, 3, 5, 7)


def correr(carpeta, monedas, coste_mult=1.0):
    datos, base = {}, []
    for m in monedas:
        v1 = json.load(open(os.path.join(carpeta, m + "-1h.json")))
        v4 = cripto.agrupar_4h(v1)
        sen = cripto.senales(v1, v4)
        at = pro.atr(v1, 22)
        c = dict(cripto.fugas_de(m))
        c = {"spread": c["spread"] * coste_mult, "desliz": c["desliz"] / 100.0 * coste_mult}
        datos[m] = (np.array([b["t"] for b in v1]), np.array([b["c"] for b in v1]))
        for f in pro.operar(v1, sen, at, "base", c):
            f.update(m=m, sg=1 if f["s"]["lado"] == "COMPRA" else -1, tbar=v1[f["s"]["j"]]["t"])
            base.append(f)
    for f in base:
        for n in NS:
            h = n * 24
            rets = {}
            for m, (t, cl) in datos.items():
                k = np.searchsorted(t, f["tbar"], side="right") - 1
                if k - h >= 0 and t[k] == f["tbar"]:
                    rets[m] = cl[k] / cl[k - h] - 1
            r = rets.get(f["m"])
            f["propia%d" % n] = None if r is None else bool(f["sg"] * r < 0)
            if r is not None and len(rets) >= 3:
                orden = sorted(rets, key=rets.get)          # 0 = la más débil
                puesto = orden.index(f["m"]) / (len(orden) - 1)
                f["grupo%d" % n] = bool(puesto <= 0.5) if f["sg"] > 0 else bool(puesto >= 0.5)
            else:
                f["grupo%d" % n] = None
    R = np.array([f["R"] for f in base])
    out = {"base": pro.resumen(base)}
    for n in NS:
        for v in ("grupo", "propia"):
            k = "%s%d" % (v, n)
            si = [f for f in base if f[k] is True]
            no = [f for f in base if f[k] is False]
            out[k] = pro.resumen(si)
            out[k + "_quitadas"] = pro.resumen(no)
            if si:
                azar = np.array([RNG.choice(R, len(si), replace=False).mean() for _ in range(2000)])
                out[k]["gana_al_azar"] = float((azar < out[k]["media"]).mean())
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
            az = (" azar %3.0f%%" % (100 * x["gana_al_azar"])) if "gana_al_azar" in x else ""
            print("%-18s n=%4d media=%+.3f total=%+7.1f caida=%5.1f años %s%s" % (
                k, x["n"], x["media"], x["total"], x["caida"], an, az))


if __name__ == "__main__":
    main(sys.argv[1])
