"""Examen en «datos nuevos» (idea del vídeo del equipo de agentes): las candidatas de la cola se
encontraron con BTC, ETH, SOL, DOGE y XLM. Aquí se prueban, sin tocar nada, en 9 monedas que no se
usaron: LINK, XRP, ADA, LTC, BCH, AVAX, DOT, UNI y AAVE (Bitstamp, 3 años, mundo real con fugas).
Apuesta escrita antes de mirar: si las candidatas son reales, mejoran el R medio también aquí.

Solo simulación. Uso: python3 datos_nuevos.py CARPETA_DATOS (si faltan velas, las baja de Bitstamp)
"""
import json
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "trader-cripto"))
import cripto  # noqa: E402
import fabrica  # noqa: E402
from estudio_curso import linea  # noqa: E402

NUEVAS = ["LINK", "XRP", "ADA", "LTC", "BCH", "AVAX", "DOT", "UNI", "AAVE"]
MADRID = ZoneInfo("Europe/Madrid")


def calma(carpeta, m, vw=10, pc=70):
    with open(os.path.join(carpeta, "%s-1d.json" % m)) as fh:
        dd = json.load(fh)
    c = np.array([b["c"] for b in dd])
    tt = np.array([b["t"] for b in dd])
    r = np.diff(np.log(c))
    tt = tt[1:]
    vol = np.array([r[max(0, i - vw + 1):i + 1].std() for i in range(len(r))])
    return {int(tt[k]) // 86400: bool(vol[k] <= np.percentile(vol[k - 365:k], pc)) for k in range(365, len(tt))}


def asegurar_datos(carpeta):
    """Baja de Bitstamp lo que falte (3 años de velas de 1h y 2.500 diarias) a la carpeta."""
    os.makedirs(carpeta, exist_ok=True)
    for m in NUEVAS + ["BTC"]:
        for paso, cuantas, suf in ((3600, 26400, "1h"), (86400, 2500, "1d")):
            ruta = os.path.join(carpeta, "%s-%s.json" % (m, suf))
            if not os.path.exists(ruta):
                with open(ruta, "w") as fh:
                    json.dump(cripto.bajar_velas(m, paso, cuantas), fh)


def main(carpeta):
    asegurar_datos(carpeta)
    btc = calma(carpeta, "BTC")
    filas = []
    for m in NUEVAS:
        with open(os.path.join(carpeta, "%s-1h.json" % m)) as fh:
            v1 = json.load(fh)
        v4 = cripto.agrupar_4h(v1)
        d = fabrica.Datos(v1)
        propia = calma(carpeta, m)
        pos = {int(t): j for j, t in enumerate(d.t)}
        f = dict(cripto.FUGAS_CRIPTO)
        for o in cripto.ops_reales(v1, v4, m, f=f):
            i = pos[int(o["ts"]) - 3600]
            dia = int(o["entrada_ts"]) // 86400 - 1
            filas.append({
                "m": m, "t": o["entrada_ts"], "R": o["R"],
                "calma_btc": btc.get(dia, True),
                "calma_propia": propia.get(dia, True),
                "noche": datetime.fromtimestamp(int(o["ts"]), MADRID).hour < 8,
                "grande": (d.h[i] - d.l[i]) >= 1.5 * d.atr[i - 1],
            })
    t = np.array([x["t"] for x in filas])
    R = np.array([x["R"] for x in filas])
    M = np.array([x["m"] for x in filas])
    print(linea("Nuestra regla (9 monedas nuevas)", t, R))
    for nom, k in (("Calma (BTC)", [x["calma_btc"] for x in filas]),
                   ("Calma (cada moneda)", [x["calma_propia"] for x in filas]),
                   ("Sin señales de 00:00 a 08:00", [not x["noche"] for x in filas]),
                   ("Vela de señal >= 1,5 ATR", [x["grande"] for x in filas])):
        k = np.array(k)
        print(linea(nom, t[k], R[k]), "| quitadas %+.3f R (%d)" % (R[~k].mean(), (~k).sum()))
        mejora = sum(1 for m in NUEVAS if (M == m).any() and R[(M == m) & k].mean() > R[M == m].mean())
        print("   mejora en %d de %d monedas" % (mejora, len(NUEVAS)))


if __name__ == "__main__":
    main(sys.argv[1])
