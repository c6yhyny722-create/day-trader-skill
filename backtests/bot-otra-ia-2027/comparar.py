"""Compara el bot independiente de la revisión externa (bot.py de esta carpeta) con nuestro cuaderno
(backtests/cuaderno-2027/cuaderno.json). Ejecutar DESPUÉS de backtests/cuaderno-2027/apuntar.py.

    python3 backtests/bot-otra-ia-2027/comparar.py

Lanza su bot en una carpeta temporal (no guarda su base de datos en el repositorio), toma el
patrimonio del último día común de cada versión y lo compara con el resumen del cuaderno.
Solo simulación: los dos programas solo leen velas públicas de Bitstamp.
"""
import csv
import glob
import json
import os
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
CUADERNO = os.path.join(AQUI, "..", "cuaderno-2027", "cuaderno.json")
PAR = {"base": "regla sin filtro (1 %)", "calma": "regla con calma (1 %)", "mezcla": "mezcla hasta 2 %",
       "tsmom": "TSMOM solo (mismo riesgo)", "mitad": "mitad y mitad"}
TOLERANCIA = 0.01   # puntos porcentuales


def main():
    if not os.path.exists(CUADERNO):
        print("No hay cuaderno.json todavía: nada que comparar."); return 0
    nuestro = json.load(open(CUADERNO, encoding="utf-8"))["resumen"]
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([sys.executable, "-I", os.path.join(AQUI, "bot.py"), "--salida", tmp],
                           cwd=AQUI, capture_output=True, text=True, timeout=1800)
        if r.returncode != 0:
            print("Su bot falló:\n" + r.stderr[-1500:]); return 1
        ficheros = sorted(glob.glob(os.path.join(tmp, "*-diario.csv")))
        if not ficheros:
            print("Su bot no produjo datos todavía (antes del 01/01/2027 es normal)."); return 0
        filas = list(csv.DictReader(open(ficheros[-1], encoding="utf-8")))
    print("| Versión | Su bot | Nuestro cuaderno | Diferencia |")
    print("|---|---|---|---|")
    mal = 0
    for v, k in PAR.items():
        f = [x for x in filas if x["version"] == v and x.get("equity") not in (None, "", "no evaluable")]
        suyo = round((float(f[-1]["equity"]) - 1) * 100, 2) if f else None
        mio = nuestro.get(k, {}).get("ganancia_%")
        dif = None if suyo is None or mio is None else round(suyo - mio, 2)
        if dif is None or abs(dif) > TOLERANCIA:
            mal += 1
        print("| %s | %s | %s | %s |" % (k, suyo, mio, dif))
    print("\nCOINCIDEN" if not mal else "\nDIFERENCIAS en %d versiones: revisar antes de dar por buenas las cifras." % mal)
    return 0


if __name__ == "__main__":
    sys.exit(main())
