"""Vídeo «K's Reversal Indicator + MACD + Supertrend» (Juego de Traders).
Piezas medibles en nuestra regla (ruptura 20 + contexto 4h), mundo real, 5 monedas:
  A. Salida en dos partes: mitad en 1R, stop a la entrada (break even) y la otra mitad a 2R.
  B. Filtro Supertrend (ATR 10, multiplicador 3) a favor en 1h.
Misma entrada que ops_reales: apertura de la vela siguiente, dentro de la zona, deslizamiento y
diferencial según la hora. Tope 720 h.

Solo simulación. Uso: python3 estudio_parcial.py CARPETA_DATOS
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "trader-cripto"))
import cripto  # noqa: E402
import fabrica  # noqa: E402
from estudio_curso import linea, MON  # noqa: E402

TOPE = 720


def simular(d, s, f, moneda, parcial):
    j = s["j"]
    e = j + 1
    if e >= d.n:
        return None
    largo = s["lado"] == "COMPRA"
    lo, hi = s["zona"]
    o = d.o[e]
    stop = s["stop"]
    if not (lo <= o <= hi) or ((o <= stop) if largo else (o >= stop)):
        return None
    des = f["desliz"] / 100
    ent = o * (1 + des) if largo else o * (1 - des)
    riesgo = (ent - stop) if largo else (stop - ent)
    if riesgo <= 0:
        return None
    sg = 1 if largo else -1
    obj1, obj2 = ent + sg * riesgo, ent + sg * 2 * riesgo
    st = stop
    mitad = False
    cobrado = 0.0
    fin = min(d.n - 1, e + TOPE - 1)
    for b in range(e, fin + 1):
        toca_st = (d.l[b] <= st) if largo else (d.h[b] >= st)
        if toca_st:
            px = st * ((1 - des) if largo else (1 + des))
            r = sg * (px - ent) / riesgo
            res = cobrado + (0.5 if mitad else 1.0) * r if parcial else r
            return res - coste(d, e, b, f, moneda, ent, riesgo), b
        if parcial and not mitad and ((d.h[b] >= obj1) if largo else (d.l[b] <= obj1)):
            mitad, cobrado, st = True, 0.5, ent
        if (d.h[b] >= obj2) if largo else (d.l[b] <= obj2):
            res = cobrado + (0.5 if mitad else 1.0) * 2.0 if parcial else 2.0
            return res - coste(d, e, b, f, moneda, ent, riesgo), b
    if fin - e + 1 < TOPE:
        return None
    px = d.c[fin] * ((1 - des) if largo else (1 + des))
    r = sg * (px - ent) / riesgo
    res = cobrado + (0.5 if mitad else 1.0) * r if parcial else r
    return res - coste(d, e, fin, f, moneda, ent, riesgo), fin


def coste(d, e, b, f, moneda, ent, riesgo):
    t_in, t_out = int(d.t[e]), int(d.t[b]) + 3600
    sp = f["spread"] * (cripto.factor_spread(t_in, moneda) + cripto.factor_spread(t_out, moneda)) / 2
    return (sp + 2 * f["comision"]) / 100 * ent / riesgo


def supertrend(d, n=10, mult=3.0):
    atr = fabrica.rma(d.tr, n)
    med = (d.h + d.l) / 2
    up, dn = med - mult * atr, med + mult * atr
    dirc = np.ones(d.n)
    fu, fd = up.copy(), dn.copy()
    for i in range(1, d.n):
        if np.isnan(atr[i]):
            continue
        fu[i] = max(up[i], fu[i - 1]) if d.c[i - 1] > fu[i - 1] else up[i]
        fd[i] = min(dn[i], fd[i - 1]) if d.c[i - 1] < fd[i - 1] else dn[i]
        if d.c[i] > fd[i - 1]:
            dirc[i] = 1
        elif d.c[i] < fu[i - 1]:
            dirc[i] = -1
        else:
            dirc[i] = dirc[i - 1]
    return dirc


def main(carpeta):
    res = {"Nuestra regla (comprobación)": [], "A. mitad en 1R + break even + 2R": [],
           "B. Supertrend a favor": [], "B. Supertrend en contra": []}
    for m in MON:
        with open(os.path.join(carpeta, "%s-1h.json" % m)) as fh:
            v1 = json.load(fh)
        v4 = cripto.agrupar_4h(v1)
        d = fabrica.Datos(v1)
        f = cripto.fugas_de(m)
        st = supertrend(d)
        lista = cripto.senales(v1, v4)
        for parcial, clave in ((False, "Nuestra regla (comprobación)"), (True, "A. mitad en 1R + break even + 2R")):
            libre = -1
            for s in lista:
                if s["j"] <= libre:
                    continue
                r = simular(d, s, f, m, parcial)
                if r is None:
                    continue
                res[clave].append((int(d.t[s["j"] + 1]), r[0]))
                if clave.startswith("Nuestra"):
                    favor = st[s["j"]] == (1 if s["lado"] == "COMPRA" else -1)
                    res["B. Supertrend a favor" if favor else "B. Supertrend en contra"].append((int(d.t[s["j"] + 1]), r[0]))
                libre = r[1]
    for nom, x in res.items():
        t = np.array([a for a, _ in x])
        R = np.array([b for _, b in x])
        print(linea(nom, t, R))


if __name__ == "__main__":
    main(sys.argv[1])
