"""Técnicas de los profesionales aplicadas a la regla «ruptura 20 + contexto 4h» (simulación).

Se prueban, sobre las MISMAS señales y con los mismos costes:
  1. Stop de tiempo: si tras N velas de 1h no ha llegado a +1R, salir a mercado
     (Kaminski y Lo 2014; gestión de los CTA).
  2. Entrada en el retesteo: orden limitada en el nivel roto durante 6 velas, en vez de entrar
     a mercado tras el cierre (mejor precio, pero se pierden las que no vuelven).
  3. Dejar correr al ganador: al llegar a 2R no se cierra todo; el stop pasa a 1R y sigue con
     un stop «chandelier» (máximo desde la entrada menos 3 ATR 22), como las tortugas y los CTA.
  4. Metaetiquetado (López de Prado 2018): un modelo logístico, entrenado solo con operaciones
     PASADAS (se reentrena cada trimestre), decide si tomar cada señal. Datos: volatilidad,
     distancia a la EMA 50 4h, tamaño de la vela de ruptura, hora y lado.
  5. Ratio de Sharpe deflactado (Bailey y López de Prado 2014): ¿sigue siendo real la ventaja
     de la regla después de haber probado unas 45 ideas?

Costes: diferencial 0,08 %, deslizamiento 0,02 % por lado (FUGAS_CRIPTO); al doble como prueba.
Periodos: dic-2023/nov-2024, dic-2024/nov-2025, dic-2025/hoy. Examen en las 9 monedas nuevas.
Uso: python3 estudio.py CARPETA_DATOS   (escribe resultado.json)
"""
import json
import math
import os
import sys
from datetime import datetime, timezone

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "trader-cripto"))
import cripto  # noqa: E402

MON = ["BTC", "ETH", "SOL", "DOGE", "XLM"]
NUEVAS = ["LINK", "XRP", "ADA", "LTC", "BCH", "AVAX", "DOT", "UNI", "AAVE"]
A1 = int(datetime(2024, 12, 1, tzinfo=timezone.utc).timestamp())
A2 = int(datetime(2025, 12, 1, tzinfo=timezone.utc).timestamp())
RNG = np.random.default_rng(11)
H = 720   # velas máximas abiertas


def atr(v, n=22):
    out, a = [], None
    for i, b in enumerate(v):
        tr = b["h"] - b["l"] if i == 0 else max(b["h"] - b["l"], abs(b["h"] - v[i - 1]["c"]), abs(b["l"] - v[i - 1]["c"]))
        a = tr if a is None else a + (tr - a) / n
        out.append(a)
    return out


def simular(v1, s, at, modo, coste, p=None):
    """Una operación desde la señal s. Devuelve (R, índice de salida, hora de entrada) o None."""
    p = p or {}
    largo, stop, j = s["lado"] == "COMPRA", s["stop"], s["j"]
    d = coste["desliz"]
    if j + 1 >= len(v1):
        return None
    if modo == "retesteo":
        nivel = s["nivel"]
        e0, desde = None, None
        for k in range(j + 1, min(j + 1 + p.get("espera", 6), len(v1))):
            b = v1[k]
            if (b["l"] <= stop) if largo else (b["h"] >= stop):
                return None
            mg = p.get("margen", 0.0)   # el precio debe pasar el nivel este tanto por uno para llenar
            if (b["l"] <= nivel * (1 - mg)) if largo else (b["h"] >= nivel * (1 + mg)):
                e0, desde = (min(b["o"], nivel) if largo else max(b["o"], nivel)), k
                break
        if e0 is None:
            return None
        e = e0   # orden limitada: sin deslizamiento
        mismo = True
    else:
        e0, desde = v1[j + 1]["o"], j + 1
        lo, hi = s["zona"]
        if not (lo <= e0 <= hi) or ((e0 <= stop) if largo else (e0 >= stop)):
            return None
        e = e0 * (1 + d) if largo else e0 * (1 - d)
        mismo = False
    R = (e - stop) if largo else (stop - e)
    if R <= 0:
        return None
    obj = e + 2 * R if largo else e - 2 * R
    st, mejor, corriendo = stop, e, False
    tramo = v1[desde:desde + H]
    salida, k = None, desde + len(tramo) - 1
    for n, b in enumerate(tramo):
        idx = desde + n
        if mismo and n == 0:
            # en la vela de entrada solo cuenta el stop (no sabemos el orden)
            if (b["l"] <= st) if largo else (b["h"] >= st):
                salida, k = st, idx
                break
            continue
        if (b["l"] <= st) if largo else (b["h"] >= st):
            g = st
            if largo and b["o"] < st:
                g = b["o"]
            if not largo and b["o"] > st:
                g = b["o"]
            salida, k = g * (1 - d) if largo else g * (1 + d), idx
            break
        if not corriendo and ((b["h"] >= obj) if largo else (b["l"] <= obj)):
            if modo == "correr":
                corriendo = True
                st = e + R if largo else e - R
            else:
                salida, k = obj, idx
                break
        mejor = max(mejor, b["h"]) if largo else min(mejor, b["l"])
        if modo == "empate" and ((mejor - e) if largo else (e - mejor)) >= R:
            st = max(st, e) if largo else min(st, e)   # tras +1R, stop a la entrada (desde la vela siguiente)
        if corriendo:
            ch = mejor - 3 * at[idx] if largo else mejor + 3 * at[idx]
            st = max(st, ch) if largo else min(st, ch)
        if modo == "tiempo" and n + 1 >= p["n"] and not corriendo:
            alcanzo = (mejor - e) / R if largo else (e - mejor) / R
            if alcanzo < 1:
                c = b["c"]
                salida, k = c * (1 - d) if largo else c * (1 + d), idx
                break
    if salida is None:
        if len(tramo) < H:
            return None   # aún abierta
        c = tramo[-1]["c"]
        salida = c * (1 - d) if largo else c * (1 + d)
    res = ((salida - e) if largo else (e - salida)) / R
    res -= coste["spread"] / 100.0 * e / R
    return res, k, v1[desde]["t"]


def operar(v1, sen, at, modo, coste, p=None):
    filas, libre = [], -1
    for s in sen:
        if s["j"] <= libre:
            continue
        r = simular(v1, s, at, modo, coste, p)
        if r is None:
            continue
        filas.append({"t": r[2], "R": r[0], "s": s, "k": r[1]})
        libre = r[1]
    return filas


def resumen(filas):
    if not filas:
        return {"n": 0}
    R = np.array([f["R"] for f in filas])
    t = np.array([f["t"] for f in filas])
    m = RNG.choice(R, (3000, len(R))).mean(axis=1)
    acum = np.cumsum(R)
    caida = float((np.maximum.accumulate(acum) - acum).max())
    an = [float(R[k].mean()) if k.any() else None for k in (t < A1, (t >= A1) & (t < A2), t >= A2)]
    return {"n": len(R), "media": float(R.mean()), "total": float(R.sum()),
            "margen": [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))],
            "anios": an, "caida": caida}


def rasgos(v1, at, s, ctx_ema):
    j, b = s["j"], v1[s["j"]]
    a = at[j]
    signo = 1 if s["lado"] == "COMPRA" else -1
    vol = a / b["c"] * 100
    cuerpo = abs(b["c"] - b["o"]) / a
    dist = signo * (b["c"] - s["contexto"][1]) / a if s.get("contexto") else 0.0
    riesgo = s["R"] / a
    hora = datetime.fromtimestamp(b["t"], timezone.utc).hour
    return [vol, cuerpo, dist, riesgo, math.sin(2 * math.pi * hora / 24), math.cos(2 * math.pi * hora / 24), signo]


def logistica(X, y, l2=1.0, it=300):
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = np.c_[np.ones(len(X)), (X - mu) / sd]
    w = np.zeros(Z.shape[1])
    for _ in range(it):
        pr = 1 / (1 + np.exp(-Z @ w))
        g = Z.T @ (pr - y) / len(y) + l2 * np.r_[0, w[1:]] / len(y)
        Hs = (Z * (pr * (1 - pr))[:, None]).T @ Z / len(y) + l2 * np.eye(len(w)) / len(y)
        w -= np.linalg.solve(Hs, g)
    return lambda Xn: 1 / (1 + np.exp(-np.c_[np.ones(len(Xn)), (Xn - mu) / sd] @ w))


def meta(filas, corte=0.5, min_train=300):
    """Reentreno cada trimestre con todo lo anterior; toma la señal si p >= cuantil `corte` del
    entrenamiento. Las primeras operaciones (sin pasado suficiente) se toman todas."""
    filas = sorted(filas, key=lambda f: f["t"])
    X = np.array([f["x"] for f in filas])
    y = np.array([1.0 if f["R"] > 0 else 0.0 for f in filas])
    t = np.array([f["t"] for f in filas])
    q = ((t - t[0]) // (91 * 86400)).astype(int)
    tomar = np.ones(len(filas), bool)
    for qq in range(q.max() + 1):
        tr, te = q < qq, q == qq
        if tr.sum() < min_train or not te.any():
            continue
        f = logistica(X[tr], y[tr])
        umbral = np.quantile(f(X[tr]), corte)
        tomar[te] = f(X[te]) >= umbral
    ini = t >= t[q >= 0][0]
    ok = [f for f, k in zip(filas, tomar) if k]
    fuera = [f for f, k in zip(filas, tomar) if not k]
    return ok, fuera


def sharpe_deflactado(R, ensayos, var_sr=None):
    """Probabilidad de que el Sharpe (por operación) sea real tras `ensayos` pruebas."""
    R = np.asarray(R)
    n = len(R)
    sr = R.mean() / R.std(ddof=1)
    g3 = ((R - R.mean()) ** 3).mean() / R.std() ** 3
    g4 = ((R - R.mean()) ** 4).mean() / R.std() ** 4
    var_sr = var_sr if var_sr is not None else 1.0 / n
    emc = 0.5772156649
    from statistics import NormalDist
    N = NormalDist()
    sr0 = math.sqrt(var_sr) * ((1 - emc) * N.inv_cdf(1 - 1 / ensayos) + emc * N.inv_cdf(1 - 1 / (ensayos * math.e)))
    z = (sr - sr0) * math.sqrt(n - 1) / math.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2)
    return {"sr_por_op": float(sr), "sr0": float(sr0), "prob": float(N.cdf(z))}


def correr(carpeta, monedas, coste_mult=1.0):
    variantes = {"base": ("base", None)}
    for n in (12, 24, 48, 72):
        variantes["tiempo_%d" % n] = ("tiempo", {"n": n})
    for e in (3, 6, 12):
        variantes["retesteo_%d" % e] = ("retesteo", {"espera": e})
    variantes["correr"] = ("correr", None)
    res = {k: [] for k in variantes}
    base_todas = []
    for m in monedas:
        v1 = json.load(open(os.path.join(carpeta, m + "-1h.json")))
        v4 = cripto.agrupar_4h(v1)
        sen = cripto.senales(v1, v4)
        at = atr(v1)
        c = dict(cripto.fugas_de(m))
        c = {"spread": c["spread"] * coste_mult, "desliz": c["desliz"] / 100.0 * coste_mult}
        for k, (modo, p) in variantes.items():
            fs = operar(v1, sen, at, modo, c, p)
            for f in fs:
                f["m"] = m
                if k == "base":
                    f["x"] = rasgos(v1, at, f["s"], None)
            res[k] += fs
    out = {k: resumen(v) for k, v in res.items()}
    out["por_moneda_base"] = {m: resumen([f for f in res["base"] if f["m"] == m]) for m in monedas}
    out["por_moneda_correr"] = {m: resumen([f for f in res["correr"] if f["m"] == m]) for m in monedas}
    for corte in (0.3, 0.5):
        ok, fuera = meta(res["base"], corte)
        out["meta_%d" % int(corte * 100)] = resumen(ok)
        out["meta_%d_quitadas" % int(corte * 100)] = resumen(fuera)
    out["sharpe_deflactado"] = {n: sharpe_deflactado([f["R"] for f in res["base"]], n) for n in (10, 45, 100)}
    return out


def main(carpeta):
    todo = {"operables": correr(carpeta, MON), "operables_coste_doble": correr(carpeta, MON, 2.0),
            "nuevas": correr(carpeta, NUEVAS)}
    with open(os.path.join(AQUI, "resultado.json"), "w") as fh:
        json.dump(todo, fh, indent=1)
    claves = ["base", "tiempo_12", "tiempo_24", "tiempo_48", "tiempo_72", "retesteo_3", "retesteo_6",
              "retesteo_12", "correr", "meta_30", "meta_30_quitadas", "meta_50", "meta_50_quitadas"]
    for g, r in todo.items():
        print("\n==", g)
        for k in claves:
            x = r[k]
            if not x["n"]:
                print("%-18s sin ops" % k)
                continue
            an = "/".join("%+.3f" % a if a is not None else "  -  " for a in x["anios"])
            print("%-18s n=%4d media=%+.3f [%+.3f,%+.3f] total=%+7.1f caida=%5.1f años %s" % (
                k, x["n"], x["media"], x["margen"][0], x["margen"][1], x["total"], x["caida"], an))
        print("Sharpe deflactado:", {k: round(v["prob"], 3) for k, v in r["sharpe_deflactado"].items()})


if __name__ == "__main__":
    main(sys.argv[1])
