"""Ideas medibles del curso «trading con Claude» (5 h) aplicadas a nuestra regla
(ruptura 20 + contexto 4h), mundo real con las fugas de cripto.py, 5 monedas.

A. Filtro de volatilidad activa: ATR(14) de 1h por encima de su media de 20 velas.
B. Bajar el riesgo a la mitad tras 2 pérdidas seguidas (consejo de fondeo del curso).
C. Swap (coste por noche): el curso avisa de backtests que lo olvidan.
D. Regímenes con un modelo oculto de Markov (HMM) sobre BTC diario, sin mirar el futuro:
   se reentrena cada mes con lo anterior y el estado de cada día se calcula solo con datos
   hasta ese día. El curso aconseja usarlo para decidir CUÁNDO operar, no para reajustar.
E. Rachas: lo malo que es normal en nuestra regla (para no abandonarla en una mala racha).

Solo simulación. Uso: python3 estudio_curso.py CARPETA_DATOS
"""
import json
import os
import sys
import warnings
from datetime import datetime, timezone

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "trader-cripto"))
import cripto  # noqa: E402
import fabrica  # noqa: E402

MON = fabrica.MONEDAS
A1 = int(datetime(2024, 12, 1, tzinfo=timezone.utc).timestamp())
A2 = fabrica.CORTE


def anios(t, R):
    return [R[t < A1].mean(), R[(t >= A1) & (t < A2)].mean(), R[t >= A2].mean()]


def linea(nom, t, R):
    o = np.argsort(t, kind="stable")
    t, R = t[o], R[o]
    p = anios(t, R)
    return "%-40s %+.3f R (%4d) años %s · caída %5.1f R · total %+5.0f R" % (
        nom, R.mean(), len(R), " ".join("%+.3f" % x for x in p), fabrica.caida_max(R), R.sum())


def ops_todas(carpeta, fugas_extra=None):
    filas = []
    datos = {}
    for m in MON:
        with open(os.path.join(carpeta, "%s-1h.json" % m)) as fh:
            v1 = json.load(fh)
        v4 = cripto.agrupar_4h(v1)
        d = fabrica.Datos(v1)
        datos[m] = (v1, v4, d)
        f = cripto.fugas_de(m)
        if fugas_extra:
            f.update(fugas_extra)
        pos = {int(t): j for j, t in enumerate(d.t)}
        for o in cripto.ops_reales(v1, v4, m, f=f):
            filas.append({"m": m, "t": o["entrada_ts"], "sal": o["salida_ts"], "R": o["R"],
                          "i": pos[int(o["ts"]) - 3600], "lado": o["lado"]})
    filas.sort(key=lambda x: x["t"])
    return filas, datos


def hmm_btc(carpeta_cache):
    """Estado HMM de BTC por día (filtrado, sin futuro). Velas diarias de Bitstamp desde 2016."""
    from hmmlearn.hmm import GaussianHMM
    ruta = os.path.join(carpeta_cache, "BTC-1d.json")
    if os.path.exists(ruta):
        with open(ruta) as fh:
            dd = json.load(fh)
    else:
        dd = cripto.bajar_velas("BTC", 86400, 3800)
        with open(ruta, "w") as fh:
            json.dump(dd, fh)
    t = np.array([b["t"] for b in dd])
    c = np.array([b["c"] for b in dd])
    r = np.diff(np.log(c))
    t = t[1:]
    vol = np.array([r[max(0, i - 9):i + 1].std() for i in range(len(r))])
    X = np.column_stack([r * 100, vol * 100])
    estado = {}
    inicio = np.searchsorted(t, A1 - 400 * 86400)
    meses = sorted({datetime.fromtimestamp(int(x), timezone.utc).strftime("%Y-%m") for x in t[inicio:]})
    modelo, etiquetas = None, None
    for mes in meses:
        y, mo = map(int, mes.split("-"))
        t0 = int(datetime(y, mo, 1, tzinfo=timezone.utc).timestamp())
        k0 = np.searchsorted(t, t0)
        if k0 < 730:
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            modelo = GaussianHMM(n_components=3, covariance_type="full", n_iter=200, random_state=7)
            modelo.fit(X[:k0])
        # etiquetar estados por volatilidad media: tranquilo < normal < tenso
        orden = np.argsort(modelo.means_[:, 1])
        etiquetas = {orden[0]: "TRANQUILO", orden[1]: "NORMAL", orden[2]: "TENSO"}
        y2, mo2 = (y + (mo == 12), mo % 12 + 1)
        k1 = np.searchsorted(t, int(datetime(y2, mo2, 1, tzinfo=timezone.utc).timestamp()))
        for k in range(k0, min(k1, len(t))):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                p = modelo.predict_proba(X[max(0, k - 400):k + 1])[-1]   # filtrado hasta el día k
            estado[int(t[k]) // 86400] = etiquetas[int(np.argmax(p))]
    return estado


def main(carpeta):
    filas, datos = ops_todas(carpeta)
    t = np.array([f["t"] for f in filas])
    R = np.array([f["R"] for f in filas])
    print(linea("Nuestra regla", t, R))

    print("\nA. Volatilidad activa (ATR14 1h > su media de 20)")
    for nom, umbral in (("ATR > media", 1.0), ("ATR > 1,1 × media", 1.1), ("ATR > 0,9 × media", 0.9)):
        k = []
        for f in filas:
            d = datos[f["m"]][2]
            a = d.atr
            media = np.nanmean(a[f["i"] - 19:f["i"] + 1])
            k.append(a[f["i"]] > umbral * media)
        k = np.array(k)
        print(linea(nom, t[k], R[k]))

    print("\nB. Mitad de riesgo tras 2 pérdidas seguidas (cartera, por orden de cierre)")
    orden = sorted(range(len(filas)), key=lambda i: filas[i]["sal"])
    peso = np.ones(len(filas))
    seguidas = 0
    abiertas_peso = {}
    # el peso se decide al ABRIR con las pérdidas ya cerradas antes de esa hora
    cerradas = sorted(((filas[i]["sal"], filas[i]["R"]) for i in range(len(filas))))
    ci = 0
    for i in sorted(range(len(filas)), key=lambda i: filas[i]["t"]):
        while ci < len(cerradas) and cerradas[ci][0] <= filas[i]["t"]:
            seguidas = seguidas + 1 if cerradas[ci][1] < 0 else 0
            ci += 1
        peso[i] = 0.5 if seguidas >= 2 else 1.0
    print(linea("Riesgo normal", t, R))
    print(linea("Mitad tras 2 pérdidas", t, R * peso))
    print("   operaciones con medio riesgo: %d de %d" % ((peso < 1).sum(), len(peso)))

    print("\nC. Swap (coste por noche abierta, % del valor)")
    for sw in (0.01, 0.03, 0.05):
        f2, _ = ops_todas(carpeta, {"swap": sw})
        print(linea("swap %.2f %% por noche" % sw, np.array([f["t"] for f in f2]), np.array([f["R"] for f in f2])))
    noches = np.array([cripto.noches(f["t"], f["sal"]) for f in filas])
    print("   noches por operación: media %.1f, mediana %d, máximo %d" % (noches.mean(), np.median(noches), noches.max()))

    print("\nD. Regímenes HMM de BTC (3 estados, reentrenado cada mes, sin futuro)")
    try:
        est = hmm_btc(carpeta)
        reg = np.array([est.get(int(x) // 86400 - 1, "?") for x in t])   # estado del día anterior cerrado
        for e in ("TRANQUILO", "NORMAL", "TENSO"):
            k = reg == e
            if k.sum():
                print(linea("estado %s" % e, t[k], R[k]))
        print("   sin estado (antes de tener 2 años de historia): %d" % (reg == "?").sum())
    except Exception as e:  # noqa: BLE001
        print("   NO EVALUABLE:", e)

    print("\nE. Rachas normales de nuestra regla (5 monedas juntas)")
    racha, peor = 0, 0
    for x in R:
        racha = racha + 1 if x < 0 else 0
        peor = max(peor, racha)
    meses = {}
    for f in filas:
        meses.setdefault(datetime.fromtimestamp(int(f["t"]), timezone.utc).strftime("%Y-%m"), []).append(f["R"])
    tot = {m: sum(v) for m, v in meses.items()}
    malos = sum(1 for v in tot.values() if v < 0)
    print("   peor racha de pérdidas seguidas: %d · meses en negativo: %d de %d · peor mes %+.1f R (%s) · mejor mes %+.1f R" % (
        peor, malos, len(tot), min(tot.values()), min(tot, key=tot.get), max(tot.values())))


if __name__ == "__main__":
    main(sys.argv[1])
