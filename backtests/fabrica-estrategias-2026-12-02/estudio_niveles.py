"""Vídeo «indicador de soportes, resistencias y líneas de tendencia con su fuerza» (Claude + Pine).
El vídeo no da reglas ni backtest. Idea medible para nuestra regla: ¿hay un nivel donde el precio ya
se frenó (pivote confirmado) entre la entrada y el objetivo 2R? Si lo hay, el objetivo tiene «techo».

Pivote alto: máximo con P velas más bajas a cada lado (confirmado P velas después, sin futuro).
Se miran los pivotes de las últimas 500 velas de 1h. Para una COMPRA, el «techo» es el pivote alto
más cercano por encima de la entrada; para una VENTA, el pivote bajo más cercano por debajo.
Se mide en R la distancia de la entrada a ese nivel. «Fuerza» = cuántos pivotes caen a menos de
0,25 ATR de ese nivel.

Solo simulación. Uso: python3 estudio_niveles.py CARPETA_DATOS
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

VENTANA = 500


def pivotes(d, P):
    alto, bajo = [], []
    for i in range(P, d.n - P):
        if d.h[i] == d.h[i - P:i + P + 1].max():
            alto.append(i)
        if d.l[i] == d.l[i - P:i + P + 1].min():
            bajo.append(i)
    return np.array(alto), np.array(bajo)


def main(carpeta):
    for P in (3, 5, 10):
        filas = []
        for m in MON:
            with open(os.path.join(carpeta, "%s-1h.json" % m)) as fh:
                v1 = json.load(fh)
            v4 = cripto.agrupar_4h(v1)
            d = fabrica.Datos(v1)
            pa, pb = pivotes(d, P)
            pos = {int(t): j for j, t in enumerate(d.t)}
            for o in cripto.ops_reales(v1, v4, m):
                i = pos[int(o["ts"]) - 3600]
                largo = o["lado"] == "COMPRA"
                ent = d.c[i]
                riesgo = abs(ent - o_stop(o, v1, v4, m, i))
                if riesgo <= 0:
                    continue
                piv = pa if largo else pb
                vis = piv[(piv + P <= i) & (piv >= i - VENTANA)]   # ya confirmados
                niv = d.h[vis] if largo else d.l[vis]
                cand = niv[niv > ent] if largo else niv[niv < ent]
                if len(cand) == 0:
                    dist, fuerza = 99.0, 0
                else:
                    techo = cand.min() if largo else cand.max()
                    dist = abs(techo - ent) / riesgo
                    fuerza = int((abs(niv - techo) <= 0.25 * d.atr[i]).sum())
                filas.append((o["entrada_ts"], o["R"], dist, fuerza))
        t = np.array([f[0] for f in filas])
        R = np.array([f[1] for f in filas])
        dist = np.array([f[2] for f in filas])
        fu = np.array([f[3] for f in filas])
        print("Pivotes de %d velas" % P)
        print(linea("  todas", t, R))
        print(linea("  techo antes de 1R", t[dist < 1], R[dist < 1]))
        print(linea("  techo entre 1R y 2R", t[(dist >= 1) & (dist < 2)], R[(dist >= 1) & (dist < 2)]))
        print(linea("  camino libre hasta 2R", t[dist >= 2], R[dist >= 2]))
        k = (dist < 2) & (fu >= 2)
        print(linea("  techo < 2R y fuerte (2+ toques)", t[k], R[k]))
        print(linea("  sin techo fuerte antes de 2R", t[~k], R[~k]))


_cache = {}


def o_stop(o, v1, v4, m, i):
    """Stop de la señal (el de la regla): se recupera de la lista de señales de la moneda."""
    if m not in _cache:
        _cache[m] = {s["j"]: s["stop"] for s in cripto.senales(v1, v4)}
    return _cache[m][i]


if __name__ == "__main__":
    main(sys.argv[1])
