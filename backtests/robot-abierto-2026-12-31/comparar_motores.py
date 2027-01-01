"""Compara operación por operación nuestro motor congelado con la prueba de Freqtrade (solo compras).

    python3 comparar_motores.py [CARPETA]   (CARPETA contiene ud/data/bitstamp y ud/backtest_results;
                                             por defecto, la carpeta prueba/ de al lado)

Escribe RESULTADO.md (salidas exactas y con tolerancia de 1 hora, por separado) y HUELLAS.txt
(SHA-256 de las velas y del ZIP usados). No cambia señales, stops, costes ni tamaño.
"""
import glob
import hashlib
import json
import os
import sys
import zipfile

import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "cuaderno-2027", "congelado"))
import cripto  # noqa: E402
import pro  # noqa: E402

S = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "prueba")
MONEDAS = ["BTC", "ETH", "SOL", "DOGE", "XLM"]
INI = pd.Timestamp("2023-06-01", tz="UTC").timestamp()
FIN = pd.Timestamp("2026-12-31", tz="UTC").timestamp()
# Motivo de salida de Freqtrade -> nuestro nombre
MOTIVO_FT = {"roi": "objetivo", "stop_loss": "stop", "trailing_stop_loss": "stop", "720_velas": "tiempo"}


def motivo_nuestro(v1, s, e, k):
    """Motivo de salida de nuestro motor en la vela k (el stop manda si toca los dos)."""
    R = e - s["stop"]
    b = v1[k]
    if b["l"] <= s["stop"]:
        return "stop"
    if b["h"] >= e + cripto.OBJETIVO_R * R:
        return "objetivo"
    return "tiempo"


def main():
    zp = sorted(glob.glob(os.path.join(S, "ud", "backtest_results", "*.zip")))[-1]
    z = zipfile.ZipFile(zp)
    res = json.loads(z.read([n for n in z.namelist() if n.endswith(".json") and "config" not in n][0]))
    ft = res["strategy"]["Ruptura20"]["trades"]
    filas, tot = [], [0] * 5
    for m in MONEDAS:
        df = pd.read_feather(os.path.join(S, "ud", "data", "bitstamp", m + "_USD-1h.feather"))
        v1 = [{"t": int(r.date.timestamp()), "o": r.open, "h": r.high, "l": r.low, "c": r.close, "v": r.volume}
              for r in df.itertuples()]
        at = pro.atr(v1)
        co = dict(cripto.fugas_de(m))
        co = {"spread": co["spread"], "desliz": co["desliz"] / 100.0}
        nuestras, libre = {}, 0
        for s in cripto.senales(v1, cripto.agrupar_4h(v1), lado="COMPRA"):
            j = s["j"]
            if j + 1 >= len(v1) or not (INI <= v1[j + 1]["t"] < FIN) or j + 1 < libre:
                continue
            e0 = v1[j + 1]["o"]
            if not (s["zona"][0] <= e0 <= s["zona"][1]) or e0 <= s["stop"]:
                continue
            r = pro.simular(v1, s, at, "base", co)
            if r is None:
                continue
            e = e0 * (1 + co["desliz"])
            nuestras[v1[j + 1]["t"]] = (v1[r[1]]["t"], motivo_nuestro(v1, s, e, r[1]))
            libre = r[1] + 1   # una operación a la vez por moneda, como Freqtrade
        suyas = {}
        for t in ft:
            if t["pair"] == m + "/USD":
                # Freqtrade fecha la salida en la apertura de la vela en que sale; nosotros también
                suyas[int(pd.Timestamp(t["open_date"]).timestamp())] = (
                    int(pd.Timestamp(t["close_date"]).timestamp()), MOTIVO_FT.get(t["exit_reason"], t["exit_reason"]))
        comunes = set(nuestras) & set(suyas)
        exacta = sum(1 for t in comunes if nuestras[t] == suyas[t])
        tolerancia = sum(1 for t in comunes if abs(nuestras[t][0] - suyas[t][0]) <= 3600)
        f = [len(nuestras), len(suyas), len(comunes), exacta, tolerancia]
        tot = [a + b for a, b in zip(tot, f)]
        filas.append([m] + f)
    filas.append(["Total"] + tot)
    L = ["# Resultado de la comparación (generado por comparar_motores.py)", "",
         "Solo compras, de junio de 2023 a diciembre de 2026, una operación a la vez por moneda.",
         "«Salida exacta»: misma hora de salida y mismo motivo (objetivo, stop o tiempo).",
         "«Salida ±1 h»: hora de salida con hasta una hora de diferencia, sin mirar el motivo.", "",
         "| Moneda | Nuestro motor | Freqtrade | Misma entrada | Salida exacta | Salida ±1 h |",
         "|---|---|---|---|---|---|"]
    L += ["| %s | %d | %d | %d | %d | %d |" % tuple(f) for f in filas]
    n, _, c, ex, tol = tot
    L += ["", "Entradas iguales: %d de %d (%.1f %%). Salidas exactas: %d de %d (%.1f %%). Salidas ±1 h: %d de %d (%.1f %%)."
          % (c, n, 100 * c / n, ex, c, 100 * ex / c, tol, c, 100 * tol / c)]
    open(os.path.join(AQUI, "RESULTADO.md"), "w").write("\n".join(L) + "\n")
    h = []
    for p in sorted(glob.glob(os.path.join(S, "ud", "data", "bitstamp", "*.feather"))) + [zp]:
        h.append("%s  %s" % (hashlib.sha256(open(p, "rb").read()).hexdigest(), os.path.relpath(p, S)))
    open(os.path.join(AQUI, "HUELLAS.txt"), "w").write("\n".join(h) + "\n")
    print("\n".join(L[-9:]))


if __name__ == "__main__":
    main()
