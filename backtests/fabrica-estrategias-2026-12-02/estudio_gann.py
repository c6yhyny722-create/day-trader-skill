"""Vídeo «los dos mejores indicadores sencillos»: canal de Donchian 20 (sin la vela actual) +
Gann High Low Activator 20. Entrada: ruptura del máximo de 20 velas que llega tras un descanso
(cierre por debajo del Gann HiLo). Stop: mínimo del canal de 20. Sin objetivo: cuando el Gann HiLo
pasa del precio de entrada, el stop lo sigue (trailing).

Qué se prueba en nuestra regla (ruptura 20 + contexto 4h), mundo real con fugas, 5 monedas:
  A. Exigir el descanso previo (filtro de entrada).
  B. Su salida (sin objetivo, trailing con Gann HiLo) en lugar de nuestro objetivo 2R.
  C. Su estrategia completa, solo compras, en nuestras 5 monedas.

Solo simulación. Uso: python3 estudio_gann.py CARPETA_DATOS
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


def gann(d, n=20):
    """Gann HiLo Activator: estado (+1 alcista, -1 bajista) y línea (media de mínimos si alcista,
    de máximos si bajista). Se calcula con datos hasta la vela cerrada."""
    sh, sl = fabrica.sma(d.h, n), fabrica.sma(d.l, n)
    est = np.zeros(d.n)
    for i in range(1, d.n):
        if np.isnan(sh[i - 1]):
            continue
        if d.c[i] > sh[i - 1]:
            est[i] = 1
        elif d.c[i] < sl[i - 1]:
            est[i] = -1
        else:
            est[i] = est[i - 1]
    linea_g = np.where(est >= 0, sl, sh)
    return est, linea_g


def salida_trailing(d, j, largo, stop, ent_mercado, gl, f, moneda):
    """Entra en la apertura de j+1; stop fijo hasta que la línea Gann pasa la entrada; luego el stop
    sigue a la línea (solo a favor). Sin objetivo. Tope 720 h. Devuelve R neto o None."""
    e = j + 1
    if e >= d.n:
        return None
    des = f["desliz"] / 100
    o = d.o[e]
    if (o <= stop) if largo else (o >= stop):
        return None
    ent = o * (1 + des) if largo else o * (1 - des)
    riesgo = (ent - stop) if largo else (stop - ent)
    if riesgo <= 0:
        return None
    st = stop
    fin = min(d.n - 1, e + TOPE - 1)
    sal = None
    for b in range(e, fin + 1):
        if (d.l[b] <= st) if largo else (d.h[b] >= st):
            px = min(st, d.o[b]) if largo else max(st, d.o[b])
            sal = px * (1 - des) if largo else px * (1 + des)
            break
        g = gl[b]
        if largo and g > ent and g > st:
            st = g
        if (not largo) and g < ent and g < st:
            st = g
    if sal is None:
        if fin - e + 1 < TOPE:
            return None   # sin terminar
        sal = d.c[fin] * ((1 - des) if largo else (1 + des))
    t_in, t_out = int(d.t[e]), int(d.t[b if sal is not None else fin]) + 3600
    sp = f["spread"] * (cripto.factor_spread(t_in, moneda) + cripto.factor_spread(t_out, moneda)) / 2
    r = ((sal - ent) if largo else (ent - sal)) / riesgo
    return r - (sp + 2 * f["comision"]) / 100 * ent / riesgo, b


def main(carpeta):
    base, A, B, C = [], [], [], []
    for m in MON:
        with open(os.path.join(carpeta, "%s-1h.json" % m)) as fh:
            v1 = json.load(fh)
        v4 = cripto.agrupar_4h(v1)
        d = fabrica.Datos(v1)
        est, gl = gann(d)
        f = cripto.fugas_de(m)
        pos = {int(t): j for j, t in enumerate(d.t)}
        for o in cripto.ops_reales(v1, v4, m):
            i = pos[int(o["ts"]) - 3600]
            base.append((o["entrada_ts"], o["R"]))
            largo = o["lado"] == "COMPRA"
            descanso = (est[i - 20:i] == (-1 if largo else 1)).any()
            if descanso:
                A.append((o["entrada_ts"], o["R"]))
        # B: nuestras señales con su salida
        libre = -1
        for s in cripto.senales(v1, v4):
            j = s["j"]
            if j <= libre:
                continue
            lo, hi = s["zona"]
            if j + 1 >= d.n or not (lo <= d.o[j + 1] <= hi):
                continue
            r = salida_trailing(d, j, s["lado"] == "COMPRA", s["stop"], None, gl, f, m)
            if r is None:
                continue
            B.append((int(d.t[j + 1]), r[0]))
            libre = r[1]
        # C: su estrategia completa, solo compras
        hh = fabrica.prev(fabrica.rolling_max(d.h, 20))
        ll = fabrica.prev(fabrica.rolling_min(d.l, 20))
        libre = -1
        for j in range(300, d.n - 1):
            if j <= libre or not (d.c[j] > hh[j]) or not (est[j - 20:j] == -1).any():
                continue
            r = salida_trailing(d, j, True, ll[j], None, gl, f, m)
            if r is None:
                continue
            C.append((int(d.t[j + 1]), r[0]))
            libre = r[1]
    for nom, x in (("Nuestra regla", base), ("A. + descanso previo (Gann)", A),
                   ("B. nuestras señales, salida Gann sin objetivo", B),
                   ("C. su estrategia completa (solo compras)", C)):
        t = np.array([a for a, _ in x])
        R = np.array([b for _, b in x])
        print(linea(nom, t, R))


if __name__ == "__main__":
    main(sys.argv[1])
