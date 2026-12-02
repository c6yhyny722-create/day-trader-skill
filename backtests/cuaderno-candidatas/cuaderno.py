"""Cuaderno de candidatas en vivo (solo simulación).

Desde el 02/12/2026, cada señal de la regla (ruptura 20 + contexto 4h) en las monedas operables se
apunta con lo que habría hecho cada candidata de backtests/ideas/cola.md, y con su resultado en el
mundo real (fugas de cripto.py, entrada en la vela siguiente). Son datos que no se usaron para
encontrar las ideas: el examen definitivo. No envía órdenes ni toca alertas.

Candidatas (marca True = la candidata DEJA operar la señal):
  calma_btc     volatilidad de BTC de 10 días <= percentil 70 de su último año (día anterior cerrado)
  calma_propia  lo mismo con la volatilidad de la propia moneda
  sin_noche     la vela de señal no cierra entre las 00:00 y las 08:00 de Madrid
  vela_grande   rango de la vela de señal >= 1,5 ATR(14) de la vela anterior
  sin_techo     no hay pivote confirmado (5 velas, últimas 500 h) entre 1R y 2R de la entrada

Uso:
  python3 backtests/cuaderno-candidatas/cuaderno.py              # baja velas de Bitstamp y escribe el cuaderno
  python3 backtests/cuaderno-candidatas/cuaderno.py --desde 2026-12-02 --monedas BTC ETH SOL DOGE XLM
Escribe backtests/cuaderno-candidatas/cuaderno.json y cuaderno.md (informe en español).
"""
import argparse
import json
import math
import os
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "trader-cripto"))
import cripto  # noqa: E402

MADRID = ZoneInfo("Europe/Madrid")
H1, DIA = 3600, 86400
CANDIDATAS = ["calma_btc", "calma_propia", "sin_noche", "vela_grande", "sin_techo"]
NOMBRES = {
    "calma_btc": "Calma (BTC)",
    "calma_propia": "Calma (cada moneda)",
    "sin_noche": "Sin señales de 00:00 a 08:00",
    "vela_grande": "Vela de señal >= 1,5 ATR",
    "sin_techo": "Sin techo entre 1R y 2R",
}


def calma_por_dia(diarias, ventana=10, percentil=70):
    """{día UTC (número): True si la volatilidad de `ventana` días está en o bajo el percentil
    de los 365 días anteriores}. Calculado solo con días cerrados."""
    cs = [b["c"] for b in diarias]
    ts = [b["t"] for b in diarias]
    r = [math.log(cs[i] / cs[i - 1]) for i in range(1, len(cs))]
    ts = ts[1:]
    vol = []
    for i in range(len(r)):
        w = r[max(0, i - ventana + 1):i + 1]
        m = sum(w) / len(w)
        vol.append(math.sqrt(sum((x - m) ** 2 for x in w) / len(w)))
    out = {}
    for k in range(365, len(r)):
        hist = sorted(vol[k - 365:k])
        pos = (percentil / 100.0) * (len(hist) - 1)
        lo, hi = int(math.floor(pos)), int(math.ceil(pos))
        corte = hist[lo] + (hist[hi] - hist[lo]) * (pos - lo)
        out[int(ts[k]) // DIA] = vol[k] <= corte
    return out


def atr_lista(v1, n=14):
    trs = []
    for i, b in enumerate(v1):
        pc = v1[i - 1]["c"] if i else b["c"]
        trs.append(max(b["h"] - b["l"], abs(b["h"] - pc), abs(b["l"] - pc)))
    out, e = [None] * len(v1), None
    for i in range(1, len(v1)):
        if i < n:
            continue
        e = sum(trs[1:n + 1]) / n if e is None else (e * (n - 1) + trs[i]) / n
        out[i] = e
    return out


def techo_entre(v1, j, largo, entrada, riesgo, P=5, ventana=500):
    """True si hay un pivote confirmado entre 1R y 2R de la entrada (en contra del objetivo)."""
    for i in range(max(P, j - ventana), j - P + 1):
        if largo:
            h = v1[i]["h"]
            if all(h >= v1[k]["h"] for k in range(i - P, i + P + 1)) and entrada + riesgo <= h < entrada + 2 * riesgo:
                return True
        else:
            l = v1[i]["l"]
            if all(l <= v1[k]["l"] for k in range(i - P, i + P + 1)) and entrada - 2 * riesgo < l <= entrada - riesgo:
                return True
    return False


def marcas(senal, v1, j, atrs, calma_btc, calma_propia):
    largo = senal["lado"] == "COMPRA"
    dia = int(senal["t"]) // DIA - 1   # día anterior ya cerrado
    hora = datetime.fromtimestamp(int(senal["cierre_ts"]), MADRID).hour
    a = atrs[j - 1]
    rango = v1[j]["h"] - v1[j]["l"]
    return {
        "calma_btc": calma_btc.get(dia),
        "calma_propia": calma_propia.get(dia),
        "sin_noche": not (0 <= hora < 8),
        "vela_grande": (rango >= 1.5 * a) if a else None,
        "sin_techo": not techo_entre(v1, j, largo, senal["entrada"], senal["R"]),
    }


def construir(monedas, desde_ts, velas=None):
    """velas: {moneda: (v1, diarias)} para pruebas; si falta, se bajan de Bitstamp."""
    def datos(m):
        if velas and m in velas:
            return velas[m]
        horas = int((datetime.now(timezone.utc).timestamp() - desde_ts) // H1) + 1200
        return cripto.bajar_velas(m, H1, horas), cripto.bajar_velas(m, DIA, 500)
    _, btc_d = datos("BTC")
    calma_btc = calma_por_dia(btc_d)
    filas = []
    for m in monedas:
        v1, dd = datos(m)
        v4 = cripto.agrupar_4h(v1)
        calma_propia = calma_por_dia(dd)
        atrs = atr_lista(v1)
        senales = [s for s in cripto.senales(v1, v4) if s["t"] >= desde_ts]
        reales = {o["ts"]: o for o in cripto.operaciones_reales(
            v1, senales, 720, cripto.fugas_de(m), siguiente=True, moneda=m, spread_variable=True)}
        ult = max((o["salida_ts"] for o in reales.values()), default=0)
        for s in senales:
            o = reales.get(s["cierre_ts"])
            if o is None and s["cierre_ts"] < ult:
                continue    # vela con señal dentro de una operación ya abierta, o que no entró
            filas.append({
                "moneda": m, "lado": s["lado"],
                "vela_cierre_madrid": datetime.fromtimestamp(int(s["cierre_ts"]), MADRID).strftime("%Y-%m-%d %H:%M"),
                "entrada": s["entrada"], "stop": s["stop"], "objetivo": s["objetivo"],
                "estado": ("cerrada" if o else "pendiente"),
                "R": round(o["R"], 4) if o else None,
                **marcas(s, v1, s["j"], atrs, calma_btc, calma_propia),
            })
    return filas


def informe(filas, desde):
    cerradas = [f for f in filas if f["R"] is not None]
    lineas = ["# Cuaderno de candidatas en vivo", "",
              "Solo simulación. Señales de la regla desde el %s (hora de Madrid), monedas operables." % desde,
              "Generado: %s." % datetime.now(MADRID).strftime("%d/%m/%Y %H:%M"), "",
              "Operaciones cerradas: %d · señales recientes pendientes: %d." % (len(cerradas), len(filas) - len(cerradas)), ""]
    if not cerradas:
        lineas.append("Todavía no hay operaciones cerradas. Hacen falta unas 100 para sacar conclusiones.")
        return "\n".join(lineas) + "\n"
    base = sum(f["R"] for f in cerradas) / len(cerradas)
    lineas += ["| Candidata | Deja | R medio de las que deja | Quita | R medio de las que quita |",
               "|---|---|---|---|---|",
               "| Regla sin filtro | %d | %+.3f | - | - |" % (len(cerradas), base)]
    for c in CANDIDATAS:
        deja = [f["R"] for f in cerradas if f[c] is not False]
        quita = [f["R"] for f in cerradas if f[c] is False]
        md = "%+.3f" % (sum(deja) / len(deja)) if deja else "-"
        mq = "%+.3f" % (sum(quita) / len(quita)) if quita else "-"
        lineas.append("| %s | %d | %s | %d | %s |" % (NOMBRES[c], len(deja), md, len(quita), mq))
    lineas += ["", "Una candidata funciona en vivo si las que QUITA pierden de media y las que DEJA ganan más que la regla.",
               "Con menos de 100 operaciones cerradas, es solo una pista."]
    return "\n".join(lineas) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--desde", default="2026-12-02")
    p.add_argument("--monedas", nargs="+", default=["BTC", "ETH", "SOL", "DOGE", "XLM"])
    p.add_argument("--salida", default=AQUI)
    a = p.parse_args(argv)
    desde_ts = int(datetime.strptime(a.desde, "%Y-%m-%d").replace(tzinfo=MADRID).timestamp())
    filas = construir(a.monedas, desde_ts)
    with open(os.path.join(a.salida, "cuaderno.json"), "w", encoding="utf-8") as fh:
        json.dump({"desde": a.desde, "filas": filas}, fh, indent=1, ensure_ascii=False)
    texto = informe(filas, a.desde)
    with open(os.path.join(a.salida, "cuaderno.md"), "w", encoding="utf-8") as fh:
        fh.write(texto)
    print(texto)


if __name__ == "__main__":
    main()
