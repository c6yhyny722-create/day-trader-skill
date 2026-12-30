"""Cuaderno de 2027: apunta las señales de las reglas congeladas en
backtests/otra-ia-3-2026-12-30/REGISTRO-2027.md. Solo simulación: no envía órdenes.

Uso (un comando, cuando se quiera; mejor una vez al día):
    python3 backtests/cuaderno-2027/apuntar.py
Opciones: --desde AAAA-MM-DD (solo para probar), --salida CARPETA.

Pata 1: regla de 1h con calma (riesgo 0,5 %; se informa también al 1 %).
Pata 2: TSMOM diario (signo del rendimiento de 365 días, volatilidad objetivo 10 %, tope 4,
escala congelada ESCALA para que pese la mitad del riesgo).
Las señales ya apuntadas no se cambian nunca: solo se actualiza su estado.
"""
import argparse
import importlib.util
import json
import os
import sys
import time
from datetime import datetime, timezone

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "algoritmos-pro-2026-12-25"))
import estudio as pro  # noqa: E402
_s = importlib.util.spec_from_file_location("ex", os.path.join(AQUI, "..", "expertos-2026-12-29", "estudio.py"))
ex = importlib.util.module_from_spec(_s); _s.loader.exec_module(ex)
cripto = pro.cripto

MONEDAS = ["BTC", "ETH", "SOL", "DOGE", "XLM"]
INICIO = "2027-01-01"
ESCALA = 3.6469   # desviación diaria pata 1 (1 %) / pata 2 en dic 2023-dic 2026, fijada el 30/12/2026
COSTE_TSMOM = 0.001
MADRID = None


def madrid(t):
    try:
        from zoneinfo import ZoneInfo
        return datetime.fromtimestamp(t, ZoneInfo("Europe/Madrid")).strftime("%d/%m/%Y %H:%M")
    except Exception:
        return datetime.fromtimestamp(t, timezone.utc).strftime("%d/%m/%Y %H:%M UTC")


def bajar(m, paso, n):
    for intento in range(5):
        try:
            return cripto.bajar_velas(m, paso, n)
        except Exception as e:   # Bitstamp a veces corta por exceso de peticiones
            err = e; time.sleep(5 * (intento + 1))
    raise err


def pata1(m, v1, dd, desde):
    vd = ex.vol_diaria(dd)
    f0 = dict(cripto.fugas_de(m)); co = {"spread": f0["spread"], "desliz": f0["desliz"] / 100.0}
    sen = [s for s in cripto.senales(v1, cripto.agrupar_4h(v1)) if v1[s["j"]]["t"] >= desde]
    at = pro.atr(v1); filas, libre = [], -1
    for s in sen:
        if s["j"] <= libre:
            continue
        largo = s["lado"] == "COMPRA"
        vv = vd.get((v1[s["j"]]["t"] + 3600) // 86400 - 1)
        fila = {"moneda": m, "lado": s["lado"], "vela_cierre_madrid": madrid(v1[s["j"]]["t"] + 3600),
                "t": v1[s["j"]]["t"], "nivel": s["nivel"], "stop": s["stop"],
                "calma": None if vv is None else bool(vv[2])}
        if s["j"] + 1 >= len(v1):
            fila.update(estado="pendiente de la vela siguiente"); filas.append(fila); break
        e0 = v1[s["j"] + 1]["o"]
        if not (s["zona"][0] <= e0 <= s["zona"][1]) or ((e0 <= s["stop"]) if largo else (e0 >= s["stop"])):
            continue   # la apertura salió de la zona: no hay entrada
        e = e0 * (1 + co["desliz"]) if largo else e0 * (1 - co["desliz"]); R = abs(e - s["stop"])
        fila.update(entrada=round(e, 8), objetivo=round(e + 2 * R if largo else e - 2 * R, 8))
        r = pro.simular(v1, s, at, "base", co)
        if r is None:
            fila.update(estado="abierta"); libre = len(v1)
        else:
            fila.update(estado="cerrada", R=round(r[0], 4), cierre_madrid=madrid(v1[r[1]]["t"] + 3600)); libre = r[1]
        filas.append(fila)
    return filas


def pata2(series, desde):
    """Rendimiento diario de la cartera TSMOM (sin escalar) y posiciones de hoy."""
    dias = sorted(set().union(*[set(s) for s in series.values()]))
    dias = [d for d in dias if d >= desde // 86400]
    tot, n = {d: 0.0 for d in dias}, {d: 0 for d in dias}
    hoy = {}
    for m, s in series.items():
        k = sorted(s); c = np.array([s[d] for d in k])
        r = np.concatenate([[0.0], np.diff(c) / c[:-1]])
        w = np.full(len(c), np.nan)
        for i in range(365, len(c)):
            vol = r[i - 59:i + 1].std() * np.sqrt(365)
            w[i] = np.sign(c[i] / c[i - 365] - 1) * min(0.10 / vol, 4.0) if vol > 0 else np.nan
        for i in range(2, len(k)):
            if k[i] in tot and not np.isnan(w[i - 1]):
                prev = 0.0 if np.isnan(w[i - 2]) else w[i - 2]
                tot[k[i]] += w[i - 1] * r[i] - abs(w[i - 1] - prev) * COSTE_TSMOM; n[k[i]] += 1
        if not np.isnan(w[-1]):
            hoy[m] = {"posicion": "COMPRA" if w[-1] > 0 else "VENTA", "peso": round(float(abs(w[-1])), 3),
                      "cierre_dia": madrid((k[-1] + 1) * 86400)}
    g = [tot[d] / n[d] for d in dias if n[d]]
    return [d for d in dias if n[d]], g, hoy


def medir(g, anio=365):
    g = np.array(g)
    if len(g) < 2:
        return {"dias": int(len(g))}
    eq = np.cumprod(1 + g); pico = np.maximum.accumulate(eq)
    return {"dias": int(len(g)), "ganancia_%": round(float((eq[-1] - 1) * 100), 2),
            "caida_%": round(float(((pico - eq) / pico).max() * 100), 2),
            "sharpe": round(float(g.mean() / g.std() * np.sqrt(anio)), 2) if g.std() else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", default=INICIO); ap.add_argument("--salida", default=AQUI)
    a = ap.parse_args()
    desde = int(datetime.strptime(a.desde, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    horas = int((time.time() - desde) / 3600) + 24 * 40     # margen para la EMA 50 de 4h
    os.makedirs(a.salida, exist_ok=True)
    ruta = os.path.join(a.salida, "cuaderno.json")
    viejo = json.load(open(ruta)) if os.path.exists(ruta) else {"senales": {}}
    p1, series = [], {}
    for m in MONEDAS:
        v1 = bajar(m, 3600, max(horas, 1000)); time.sleep(2)
        dd = bajar(m, 86400, int((time.time() - desde) / 86400) + 460); time.sleep(2)
        v1 = [b for b in v1 if b["t"] + 3600 <= time.time()]          # solo velas cerradas
        dd = [b for b in dd if b["t"] + 86400 <= time.time()]
        p1 += pata1(m, v1, dd, desde)
        series[m] = {b["t"] // 86400: b["c"] for b in dd if b["c"] > 0}
    ahora = madrid(time.time())
    for f in p1:                                   # lo apuntado no se cambia: solo el estado
        clave = "%s|%s|%d" % (f["moneda"], f["lado"], f["t"])
        previa = viejo["senales"].get(clave)
        if previa:
            for k in ("entrada", "stop", "objetivo", "nivel", "calma"):
                if k in previa:
                    f[k] = previa[k]
            f["apuntada"] = previa.get("apuntada", ahora)
        else:
            f["apuntada"] = ahora
        viejo["senales"][clave] = f
    sen = sorted(viejo["senales"].values(), key=lambda f: f["t"])
    dias, g2, hoy = pata2(series, desde)
    pos = {d: i for i, d in enumerate(dias)}
    r1 = {"sin": np.zeros(len(dias)), "calma": np.zeros(len(dias))}
    for f in sen:
        if f.get("estado") == "cerrada" and f.get("cierre_madrid"):
            fin = datetime.strptime(f["cierre_madrid"][:16], "%d/%m/%Y %H:%M").date()
            d = int(datetime(fin.year, fin.month, fin.day, tzinfo=timezone.utc).timestamp()) // 86400
            if d in pos:
                r1["sin"][pos[d]] += f["R"] * 0.01
                if f.get("calma"):
                    r1["calma"][pos[d]] += f["R"] * 0.01
    g2 = np.array(g2) * ESCALA
    res = {"regla sin filtro (1 %)": medir(r1["sin"]), "regla con calma (1 %)": medir(r1["calma"]),
           "TSMOM solo (mismo riesgo)": medir(g2), "mitad y mitad": medir(0.5 * r1["calma"] + 0.5 * g2)}
    json.dump({"actualizado": ahora, "desde": a.desde, "senales": viejo["senales"], "tsmom_hoy": hoy, "resumen": res},
              open(ruta, "w"), indent=1, ensure_ascii=False)
    L = ["# Cuaderno 2027 (solo simulación)", "", "Actualizado: %s (hora de Madrid). Desde %s. Reglas: "
         "`backtests/otra-ia-3-2026-12-30/REGISTRO-2027.md`." % (ahora, a.desde), "",
         "## Resumen", "", "| Versión | Días | Ganancia | Caída | Sharpe |", "|---|---|---|---|---|"]
    for k, v in res.items():
        L.append("| %s | %s | %s | %s | %s |" % (k, v.get("dias"), v.get("ganancia_%", "-"), v.get("caida_%", "-"), v.get("sharpe", "-")))
    L += ["", "## Pata 2: TSMOM, posición para hoy", "", "| Moneda | Posición | Peso | Según el cierre de |", "|---|---|---|---|"]
    for m, v in hoy.items():
        L.append("| %s | %s %s | %s | %s |" % (m, "🟢" if v["posicion"] == "COMPRA" else "🔴", v["posicion"], v["peso"], v["cierre_dia"]))
    L += ["", "## Pata 1: señales de la regla", "",
          "| Moneda | Lado | Vela (Madrid) | Calma | Entrada | Stop | Objetivo | Estado | R | Apuntada |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for f in sen:
        L.append("| %s | %s %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            f["moneda"], "🟢" if f["lado"] == "COMPRA" else "🔴", f["lado"], f["vela_cierre_madrid"],
            {True: "sí", False: "no (0 %)", None: "?"}[f.get("calma")], f.get("entrada", "-"), f["stop"],
            f.get("objetivo", "-"), f.get("estado", "-"), f.get("R", "-"), f["apuntada"]))
    L += ["", "Análisis y simulación. No se han enviado órdenes ni modificado alertas."]
    open(os.path.join(a.salida, "cuaderno.md"), "w").write("\n".join(L) + "\n")
    print("Señales: %d | abiertas: %d | cerradas: %d" % (len(sen), sum(f.get("estado") == "abierta" for f in sen),
                                                        sum(f.get("estado") == "cerrada" for f in sen)))
    for k, v in res.items():
        print("%-26s %s" % (k, v))
    print("TSMOM hoy:", {m: v["posicion"] for m, v in hoy.items()})


if __name__ == "__main__":
    main()
