"""Lo que usan los mejores traders, probado sobre la regla «ruptura 20 + contexto 4h» (simulación).

Mismas señales, salidas y costes que backtests/algoritmos-pro-2026-12-25 (entrada a mercado en la
apertura siguiente, stop en el extremo de 10 velas, objetivo 2R). Cada idea se prueba como filtro
(qué pasa con las operaciones que quedan y con las que quita), con vecinos, 3 periodos, costes al
doble y examen en las 9 monedas nuevas.

  1. Compresión antes de la ruptura (Minervini «VCP», Qullamaggie, TTM Squeeze): rango de las 20
     velas anteriores medido en ATR, en su tercio más estrecho del último mes.
  2. Fuerza relativa (O'Neil, Minervini; factor momento de Liu, Tsyvinski y Wu): comprar solo las
     monedas que más han subido en N días entre las 5 y vender solo las que menos.
  3. Cierre fuerte (Raschke, Williams): la vela de ruptura cierra en su cuarto (o tercio, mitad)
     más alto para comprar, más bajo para vender.
  4. Tendencia diaria a favor (Elder «triple pantalla», Weinstein «etapa 2»): cierre diario anterior
     sobre la media de 50 días para comprar, bajo ella para vender.
  5. Piramidar (tortugas, Livermore): al llegar a +1R se añade una segunda unidad igual, el stop de
     la primera pasa a la entrada; objetivo 2R o 3R de la primera.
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

MON, NUEVAS = pro.MON, pro.NUEVAS


def piramide(v1, s, coste, add_r=1.0, obj_r=2.0):
    """Segunda unidad al tocar +add_r R (orden de stop, con deslizamiento); stop de la 1.ª a la
    entrada; las dos salen juntas en el objetivo (obj_r R de la 1.ª) o en el stop común."""
    largo, stop, j = s["lado"] == "COMPRA", s["stop"], s["j"]
    d = coste["desliz"]
    if j + 1 >= len(v1):
        return None
    e0 = v1[j + 1]["o"]
    lo, hi = s["zona"]
    if not (lo <= e0 <= hi) or ((e0 <= stop) if largo else (e0 >= stop)):
        return None
    e = e0 * (1 + d) if largo else e0 * (1 - d)
    R = (e - stop) if largo else (stop - e)
    if R <= 0:
        return None
    sg = 1 if largo else -1
    obj = e + sg * obj_r * R
    nivel_add = e + sg * add_r * R
    st, e2 = stop, None
    tramo = v1[j + 1:j + 1 + pro.H]
    for n, b in enumerate(tramo):
        k = j + 1 + n
        if (b["l"] <= st) if largo else (b["h"] >= st):
            g = st
            if (largo and b["o"] < st) or (not largo and b["o"] > st):
                g = b["o"]
            sal = g * (1 - d) if largo else g * (1 + d)
            break
        if e2 is None and ((b["h"] >= nivel_add) if largo else (b["l"] <= nivel_add)):
            e2 = nivel_add * (1 + d) if largo else nivel_add * (1 - d)
            st = e                       # la 1.ª a la entrada; la 2.ª arriesga hasta ahí
            if (b["h"] >= obj) if largo else (b["l"] <= obj):
                sal = obj
                break
            continue
        if (b["h"] >= obj) if largo else (b["l"] <= obj):
            sal = obj
            break
    else:
        if len(tramo) < pro.H:
            return None
        c = tramo[-1]["c"]
        sal = c * (1 - d) if largo else c * (1 + d)
        k = j + len(tramo)
    res = sg * (sal - e) / R - coste["spread"] / 100.0 * e / R
    if e2 is not None:
        r2 = abs(e2 - e)          # riesgo de la 2.ª unidad (de su entrada al stop común)
        res += (sg * (sal - e2) / r2 - coste["spread"] / 100.0 * e2 / r2) if r2 > 0 else 0.0
    return res, k, v1[j + 1]["t"]


def operar_pir(v1, sen, coste, add_r, obj_r):
    out, libre = [], -1
    for s in sen:
        if s["j"] <= libre:
            continue
        r = piramide(v1, s, coste, add_r, obj_r)
        if r is None:
            continue
        out.append({"t": r[2], "R": r[0], "s": s})
        libre = r[1]
    return out


def sma(x, n):
    x = np.asarray(x, float)
    c = np.cumsum(np.r_[0, x])
    o = np.full(len(x), np.nan)
    o[n - 1:] = (c[n:] - c[:-n]) / n
    return o


def correr(carpeta, monedas, coste_mult=1.0):
    datos, base, pir = {}, [], {}
    for m in monedas:
        v1 = json.load(open(os.path.join(carpeta, m + "-1h.json")))
        v4 = cripto.agrupar_4h(v1)
        sen = cripto.senales(v1, v4)
        at = pro.atr(v1, 22)
        c = dict(cripto.fugas_de(m))
        c = {"spread": c["spread"] * coste_mult, "desliz": c["desliz"] / 100.0 * coste_mult}
        cl = np.array([b["c"] for b in v1])
        hi = np.array([b["h"] for b in v1])
        lo = np.array([b["l"] for b in v1])
        rng = np.array([hi[max(0, i - 20):i].max() - lo[max(0, i - 20):i].min() if i >= 20 else np.nan
                        for i in range(len(v1))]) / np.array(at)
        # diario: cierre de cada día UTC y su SMA50; para la vela i se usa el día anterior cerrado
        dia = np.array([b["t"] // 86400 for b in v1])
        ult = {}
        for i, dd in enumerate(dia):
            ult[dd] = cl[i]
        dias = sorted(ult)
        s50 = dict(zip(dias, sma([ult[x] for x in dias], 50)))
        cdia = dict(zip(dias, [ult[x] for x in dias]))
        datos[m] = {"t": np.array([b["t"] for b in v1]), "cl": cl}
        for f in pro.operar(v1, sen, at, "base", c):
            s, j = f["s"], f["s"]["j"]
            b = v1[j]
            sg = 1 if s["lado"] == "COMPRA" else -1
            pos = (b["c"] - b["l"]) / (b["h"] - b["l"]) if b["h"] > b["l"] else 0.5
            ventana = rng[max(0, j - 720):j + 1]
            ventana = ventana[~np.isnan(ventana)]
            pct = float((ventana < rng[j]).mean()) if len(ventana) > 50 and not np.isnan(rng[j]) else np.nan
            dprev = dia[j] - 1
            tend = bool(sg * (cdia[dprev] - s50[dprev]) > 0) if dprev in s50 and not np.isnan(s50[dprev]) else None
            f.update(m=m, sg=sg, j=j, pos=pos if sg > 0 else 1 - pos, comp=pct, tend=tend, tbar=b["t"])
            base.append(f)
        for a, o in ((0.5, 2.0), (1.0, 2.0), (1.0, 3.0)):
            pir.setdefault("pir_%.1f_%dR" % (a, o), []).extend(operar_pir(v1, sen, c, a, o))
    # fuerza relativa entre las monedas del grupo, con datos hasta la vela de la señal
    for f in base:
        for dias_fr in (3, 7, 14, 30):
            h = dias_fr * 24
            rets = {}
            for m, d in datos.items():
                k = np.searchsorted(d["t"], f["tbar"], side="right") - 1
                if k - h >= 0 and d["t"][k] == f["tbar"]:
                    rets[m] = d["cl"][k] / d["cl"][k - h] - 1
            if f["m"] in rets and len(rets) >= 3:
                orden = sorted(rets, key=rets.get, reverse=True)
                puesto = orden.index(f["m"]) / (len(orden) - 1)     # 0 = la más fuerte
                f["fr%d" % dias_fr] = (puesto <= 0.5) if f["sg"] > 0 else (puesto >= 0.5)
            else:
                f["fr%d" % dias_fr] = None
    out = {"base": pro.resumen(base)}

    def filtro(nombre, cond):
        si = [f for f in base if cond(f) is True]
        no = [f for f in base if cond(f) is False]
        out[nombre] = pro.resumen(si)
        out[nombre + "_quitadas"] = pro.resumen(no)

    for q in (0.33, 0.5):
        filtro("compresion_%d" % int(q * 100), lambda f, q=q: None if np.isnan(f["comp"]) else bool(f["comp"] <= q))
    filtro("expansion_67", lambda f: None if np.isnan(f["comp"]) else bool(f["comp"] >= 0.67))
    for dd in (3, 7, 14, 30):
        filtro("fuerza_%dd" % dd, lambda f, dd=dd: f["fr%d" % dd])
    for p in (0.5, 0.67, 0.75):
        filtro("cierre_fuerte_%d" % int(p * 100), lambda f, p=p: bool(f["pos"] >= p))
    filtro("tendencia_diaria", lambda f: f["tend"])
    for k, v in pir.items():
        out[k] = pro.resumen(v)
    return out


def main(carpeta):
    todo = {"operables": correr(carpeta, MON), "operables_coste_doble": correr(carpeta, MON, 2.0),
            "nuevas": correr(carpeta, NUEVAS)}
    with open(os.path.join(AQUI, "resultado.json"), "w") as fh:
        json.dump(todo, fh, indent=1)
    for g, r in todo.items():
        print("\n==", g)
        for k, x in r.items():
            if not x.get("n"):
                print("%-26s sin ops" % k)
                continue
            an = "/".join("%+.3f" % a if a is not None else "  -  " for a in x["anios"])
            print("%-26s n=%4d media=%+.3f [%+.3f,%+.3f] total=%+7.1f caida=%5.1f años %s" % (
                k, x["n"], x["media"], x["margen"][0], x["margen"][1], x["total"], x["caida"], an))


if __name__ == "__main__":
    main(sys.argv[1])
