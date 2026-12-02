"""Nuestra regla (ruptura 20 + contexto 4h) frente a la finalista del viernes, con las fugas
del mundo real de cripto.py, y lo del vídeo aplicado como filtro a nuestra regla.

Solo simulación. Uso: python3 comparar.py CARPETA_DATOS
"""
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "trader-cripto"))
import cripto  # noqa: E402
import fabrica  # noqa: E402

CORTE = fabrica.CORTE
MONEDAS = fabrica.MONEDAS


def resumen(rs):
    rs = np.array(rs, float)
    if len(rs) == 0:
        return "—"
    return "%+.3f R · %d ops · total %+.1f R · caída %.1f R" % (rs.mean(), len(rs), rs.sum(), fabrica.caida_max(rs))


def viernes_real(d, moneda, lado="L", dia=4, k=2.0, r=3.0, filtro=True):
    """Regla del viernes con las fugas de cripto.py (diferencial según la hora, deslizamiento)."""
    f = cripto.fugas_de(moneda)
    des = f["desliz"] / 100
    e200 = d.ema(200)
    filas = []
    libre = -1
    for i in range(fabrica.CALENTAMIENTO, d.n - fabrica.TOPE - 1):
        if not (d.dia_sem[i] == dia and d.hora_md[i] == 0) or i <= libre:
            continue
        if filtro and not d.c[i] > e200[i]:
            continue
        e = i + 1
        ent = d.o[e] * (1 + des)
        D = k * d.atr[i]
        stop, obj = d.o[e] - D, d.o[e] + r * D
        riesgo = ent - stop
        sal, x = None, None
        for m in range(fabrica.TOPE):
            b = e + m
            if d.l[b] <= stop:
                sal, x = stop * (1 - des), b
                break
            if d.h[b] >= obj:
                sal, x = obj, b
                break
        if sal is None:
            x = e + fabrica.TOPE - 1
            sal = d.c[x] * (1 - des)
        t_in, t_out = int(d.t[e]), int(d.t[x]) + 3600
        sp = f["spread"] * (cripto.factor_spread(t_in, moneda) + cripto.factor_spread(t_out, moneda)) / 2
        res = (sal - ent) / riesgo - sp / 100 * ent / riesgo
        filas.append((t_in, res))
        libre = x
    return filas


def main(carpeta):
    datos = {}
    for m in MONEDAS:
        with open(os.path.join(carpeta, "%s-1h.json" % m)) as fh:
            v1 = json.load(fh)
        datos[m] = (v1, cripto.agrupar_4h(v1), fabrica.Datos(v1))

    print("== 1. Nuestra regla frente al viernes (mundo real, 5 monedas) ==")
    nuestra, viernes = {}, {}
    for m in MONEDAS:
        v1, v4, d = datos[m]
        ops = cripto.ops_reales(v1, v4, m)
        nuestra[m] = [(o["entrada_ts"], o["R"], o) for o in ops]
        viernes[m] = viernes_real(d, m)
    for nombre, tabla in (("Nuestra regla", nuestra), ("Viernes", viernes)):
        todas = sorted(x[:2] for m in MONEDAS for x in tabla[m])
        b = [r for t, r in todas if t < CORTE]
        x = [r for t, r in todas if t >= CORTE]
        print("%-14s 2 primeros años: %s" % (nombre, resumen(b)))
        print("%-14s último año:      %s" % ("", resumen(x)))
        print("%-14s por moneda (último año): %s" % ("", {m: round(float(np.mean([r for t, r, *_ in tabla[m] if t >= CORTE] or [0])), 3) for m in MONEDAS}))

    print("\n== 2. Lo del vídeo como filtro de nuestra regla ==")
    filtros = {
        "sin filtro": lambda d, i, lado: True,
        "EMA 200 1h a favor": lambda d, i, lado: (d.c[i] > d.ema(200)[i]) if lado == "COMPRA" else (d.c[i] < d.ema(200)[i]),
        "vela de señal >= 1,5 ATR": lambda d, i, lado: (d.h[i] - d.l[i]) >= 1.5 * d.atr[i - 1],
        "sin martes": lambda d, i, lado: d.dia_sem[i] != 1,
        "solo jueves a domingo": lambda d, i, lado: d.dia_sem[i] >= 3,
    }
    for nf, fn in filtros.items():
        b, x = [], []
        for m in MONEDAS:
            v1, v4, d = datos[m]
            pos = {int(t): j for j, t in enumerate(d.t)}
            for t, r, o in nuestra[m]:
                i = pos[int(o["ts"]) - 3600]
                if fn(d, i, o["lado"]):
                    (b if t < CORTE else x).append((t, r))
        b, x = [r for _, r in sorted(b)], [r for _, r in sorted(x)]
        print("%-26s antes: %s | último año: %s" % (nf, resumen(b), resumen(x)))

    print("\n== 3. Objetivo 3R en vez de 2R (el vídeo usa 3R en casi todas) ==")
    for obj in (2.0, 3.0):
        b, x = [], []
        for m in MONEDAS:
            v1, v4, d = datos[m]
            lista = cripto.senales(v1, v4)
            for s in lista:
                s["objetivo"] = s["entrada"] + obj * s["R"] if s["lado"] == "COMPRA" else s["entrada"] - obj * s["R"]
            ops = cripto.operaciones_reales(v1, lista, 720, cripto.fugas_de(m), siguiente=True, moneda=m,
                                            spread_variable=True)
            for o in ops:
                (b if o["entrada_ts"] < CORTE else x).append(o["R"])
        print("objetivo %gR  antes: %s | último año: %s" % (obj, resumen(b), resumen(x)))

    print("\n== 4. Las dos juntas: ¿se pisan? ==")
    for m in MONEDAS:
        v1, v4, d = datos[m]
        abiertas = [(o["entrada_ts"], o["salida_ts"]) for _, _, o in nuestra[m]]
        coinc = sum(1 for t, _ in viernes[m] if any(a <= t < b for a, b in abiertas))
        print("%s: viernes %d ops, %d con nuestra regla ya abierta" % (m, len(viernes[m]), coinc))


if __name__ == "__main__":
    main(sys.argv[1])
