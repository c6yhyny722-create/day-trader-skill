"""Prueba del «Escáner Tendencia 4h - 17 cripto» (script de TradingView USER;7a95f11da4094266be69cdc20272f581 v2.0)
con el mismo rigor que la regla «ruptura 20 + contexto 4h».

Regla del script, sin cambios:
- COMPRAR al cierre de la vela de 4h en que la EMA 20 cruza por encima de la EMA 50, con ADX(14) > 20
  y BTC (4h) por encima de su EMA 200.
- VENDER (cerrar la compra) al cierre de la vela de 4h en que la EMA 20 cruza por debajo de la EMA 50.
- Solo compras. Sin stop ni objetivo. Tamaño: 10 % del capital por operación.

Mundo real: entra y sale en la apertura de la vela siguiente (el aviso llega al cierre) y paga
0,06 % por lado (diferencial 0,08 % / 2 + deslizamiento 0,02 %), como `cripto.py fugas`.

Datos: velas de 4h de Bitstamp (3 años) y, para las monedas que Bitstamp no tiene o tiene a medias,
velas de 1h de Yahoo agrupadas en 4h (2 años). El script de TradingView usa Binance.

Solo simulación. Uso: python3 estudio.py CARPETA_DATOS   (si faltan velas, las baja)
"""
import json
import os
import random
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "trader-cripto"))
import cripto  # noqa: E402

H4 = 4 * 3600
BITSTAMP = ["BTC", "SOL", "XRP", "ADA", "DOGE", "LINK", "LTC", "BCH", "HBAR", "XLM"]
YAHOO = {"ATOM": "ATOM-USD", "THETA": "THETA-USD", "RUNE": "RUNE-USD", "ETC": "ETC-USD",
         "ZEC": "ZEC-USD", "RENDER": "RENDER-USD", "ARB": "ARB11841-USD"}
MONEDAS = BITSTAMP + list(YAHOO)
OPERABLES = ["BTC", "ETH", "SOL", "DOGE", "XLM"]
COSTE_LADO = 0.0006


def asegurar(carpeta):
    os.makedirs(carpeta, exist_ok=True)
    for m in BITSTAMP:
        ruta = os.path.join(carpeta, m + ".json")
        if not os.path.exists(ruta):
            with open(ruta, "w") as fh:
                json.dump(cripto.bajar_velas(m, H4, 6800), fh)
    for m, y in YAHOO.items():
        ruta = os.path.join(carpeta, m + ".json")
        if not os.path.exists(ruta):
            with open(ruta, "w") as fh:
                json.dump(cripto.agrupar_4h(cripto.bajar_yahoo(y, 24 * 730)), fh)


def cargar(carpeta, m, ahora):
    with open(os.path.join(carpeta, m + ".json")) as fh:
        v = json.load(fh)
    return [b for b in v if b["t"] + H4 <= ahora]


def ema(xs, n):
    """Como ta.ema de Pine: empieza con la media simple de las n primeras."""
    out = [None] * len(xs)
    if len(xs) < n:
        return out
    a = 2.0 / (n + 1)
    e = sum(xs[:n]) / n
    out[n - 1] = e
    for i in range(n, len(xs)):
        e = a * xs[i] + (1 - a) * e
        out[i] = e
    return out


def rma(xs, n):
    out = [None] * len(xs)
    vals = [(i, x) for i, x in enumerate(xs) if x is not None]
    if len(vals) < n:
        return out
    i0 = vals[n - 1][0]
    r = sum(x for _, x in vals[:n]) / n
    out[i0] = r
    for i in range(i0 + 1, len(xs)):
        r = (r * (n - 1) + xs[i]) / n
        out[i] = r
    return out


def adx(v, n=14):
    """ta.dmi(14, 14) de Pine: ADX con medias de Wilder."""
    tr, pdm, mdm = [None], [None], [None]
    for i in range(1, len(v)):
        h, l, pc = v[i]["h"], v[i]["l"], v[i - 1]["c"]
        up, dn = h - v[i - 1]["h"], v[i - 1]["l"] - l
        tr.append(max(h - l, abs(h - pc), abs(l - pc)))
        pdm.append(up if up > dn and up > 0 else 0.0)
        mdm.append(dn if dn > up and dn > 0 else 0.0)
    atr_, p, mm = rma(tr, n), rma(pdm, n), rma(mdm, n)
    dx = [None] * len(v)
    for i in range(len(v)):
        if atr_[i]:
            dp, dm = 100 * p[i] / atr_[i], 100 * mm[i] / atr_[i]
            dx[i] = 0.0 if dp + dm == 0 else 100 * abs(dp - dm) / (dp + dm)
    return rma(dx, n)


def filtro_btc(btc):
    e = ema([b["c"] for b in btc], 200)
    return {b["t"]: (e[i] is not None and b["c"] > e[i]) for i, b in enumerate(btc)}


def operaciones(v, btc_up, rapida=20, lenta=50, adx_min=20.0, usar_btc=True, real=True, coste=COSTE_LADO):
    c = [b["c"] for b in v]
    e1, e2, ax = ema(c, rapida), ema(c, lenta), adx(v)
    ops, dentro, ent, t_ent, i_ent = [], False, None, None, None
    for i in range(1, len(v)):
        if None in (e1[i], e2[i], e1[i - 1], e2[i - 1]):
            continue
        cu = e1[i] > e2[i] and e1[i - 1] <= e2[i - 1]
        cd = e1[i] < e2[i] and e1[i - 1] >= e2[i - 1]
        if dentro and cd:
            if real:
                if i + 1 >= len(v):
                    break
                sal = v[i + 1]["o"] * (1 - coste)
            else:
                sal = c[i]
            ops.append({"t": t_ent, "ts": v[i]["t"], "r": sal / ent - 1, "velas": i - i_ent, "i": i_ent,
                        "abierta": False})
            dentro = False
        elif not dentro and cu and ax[i] is not None and ax[i] > adx_min and (not usar_btc or btc_up.get(v[i]["t"])):
            if real:
                if i + 1 >= len(v):
                    break
                ent, i_ent = v[i + 1]["o"] * (1 + coste), i + 1
            else:
                ent, i_ent = c[i], i
            dentro, t_ent = True, v[i]["t"]
    if dentro:
        ops.append({"t": t_ent, "ts": v[-1]["t"], "r": c[-1] * (1 - coste) / ent - 1,
                    "velas": len(v) - 1 - i_ent, "i": i_ent, "abierta": True})
    return ops


def media(xs):
    return sum(xs) / len(xs) if xs else 0.0


def mediana(xs):
    s = sorted(xs)
    n = len(s)
    if not n:
        return 0.0
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def compuesto(rs):
    p = 1.0
    for r in rs:
        p *= 1 + r
    return p - 1


def margen(rs, vueltas=2000, semilla=7):
    rnd = random.Random(semilla)
    ms = sorted(media([rnd.choice(rs) for _ in rs]) for _ in range(vueltas))
    return ms[int(0.025 * vueltas)], ms[int(0.975 * vueltas)]


def azar(datos, por_moneda, vueltas=300, semilla=11):
    """Por cada operación, una compra en una vela al azar de la misma moneda, con la misma duración y
    los mismos costes. Devuelve el % de pruebas al azar que la regla supera."""
    rnd = random.Random(semilla)
    regla = media([o["r"] for m in por_moneda for o in por_moneda[m]])
    mejores = 0
    for _ in range(vueltas):
        rs = []
        for m, ops in por_moneda.items():
            v = datos[m]
            for o in ops:
                k = o["velas"]
                if len(v) - k - 2 < 300:
                    continue
                j = rnd.randrange(300, len(v) - k - 1)
                rs.append(v[j + k]["o"] * (1 - COSTE_LADO) / (v[j]["o"] * (1 + COSTE_LADO)) - 1)
        if regla > media(rs):
            mejores += 1
    return 100.0 * mejores / vueltas


def cartera(todas, tam=0.10):
    """Cada compra pone el 10 % del capital inicial; suma de resultados en el orden en que cierran."""
    eq, pico, caida, abiertas, max_abiertas = 0.0, 0.0, 0.0, [], 0
    for o in sorted(todas, key=lambda o: o["ts"]):
        eq += tam * o["r"]
        pico = max(pico, eq)
        caida = min(caida, eq - pico)
    eventos = sorted([(o["t"], 1) for o in todas] + [(o["ts"], -1) for o in todas])
    n = 0
    for _, d in eventos:
        n += d
        max_abiertas = max(max_abiertas, n)
    return eq, caida, max_abiertas


def pct(x, d=1):
    return ("%+." + str(d) + "f %%") % (100 * x)


def main(carpeta):
    asegurar(carpeta)
    ahora = int(time.time())
    datos = {m: cargar(carpeta, m, ahora) for m in MONEDAS}
    btc_up = filtro_btc(datos["BTC"])
    # Para las monedas de Yahoo el filtro BTC usa las velas de Bitstamp (mismas horas UTC)
    lineas = []
    w = lineas.append

    def bloque(titulo, **kw):
        por = {m: operaciones(datos[m], btc_up, **kw) for m in MONEDAS}
        todas = [o for m in MONEDAS for o in por[m]]
        return por, todas

    por, todas = bloque("base")
    ideal = {m: operaciones(datos[m], btc_up, real=False) for m in MONEDAS}

    w("# Escáner Tendencia 4h · prueba del 14/12/2026")
    w("")
    w("Solo simulación. Mundo real: entrada y salida en la apertura de la vela siguiente, 0,06 % por lado.")
    w("")
    w("| Moneda | Datos desde | Operaciones | Aciertos | Media por operación | Total compuesto | Comprar y mantener |")
    w("|---|---|---|---|---|---|---|")
    totales, bh = [], []
    for m in MONEDAS:
        v, ops = datos[m], por[m]
        rs = [o["r"] for o in ops]
        inicio = 250
        b = v[-1]["c"] / v[inicio]["c"] - 1 if len(v) > inicio else 0.0
        totales.append(compuesto(rs))
        bh.append(b)
        w("| %s | %s | %d | %s | %s | %s | %s |" % (
            m, cripto.a_madrid(v[inicio]["t"]).strftime("%d/%m/%Y"), len(ops),
            ("%.0f %%" % (100.0 * sum(1 for r in rs if r > 0) / len(rs))) if rs else "-",
            pct(media(rs), 2), pct(compuesto(rs)), pct(b)))
    rs = [o["r"] for o in todas]
    lo, hi = margen(rs)
    eq, caida, max_ab = cartera(todas)
    w("")
    w("## Resumen")
    w("")
    w("- Operaciones: %d (abiertas ahora: %d). Aciertos: %.0f %%." % (
        len(rs), sum(1 for o in todas if o["abierta"]), 100.0 * sum(1 for r in rs if r > 0) / len(rs)))
    w("- Media por operación: %s (margen 95 %%: %s a %s). Mediana: %s." % (
        pct(media(rs), 2), pct(lo, 2), pct(hi, 2), pct(mediana(rs), 2)))
    w("- Total compuesto por moneda: media %s, mediana %s. Comprar y mantener: media %s, mediana %s." % (
        pct(media(totales)), pct(mediana(totales)), pct(media(bh)), pct(mediana(bh))))
    w("- Cartera con 10 %% por compra: %s del capital; caída máxima %s; hasta %d compras abiertas a la vez (%d %% del capital)." % (
        pct(eq), pct(caida), max_ab, 10 * max_ab))
    ri = [o["r"] for m in MONEDAS for o in ideal[m]]
    w("- Ideal (al cierre, sin costes, como lo calcula el script): media %s por operación." % pct(media(ri), 2))
    x2 = [o["r"] for m in MONEDAS for o in operaciones(datos[m], btc_up, coste=2 * COSTE_LADO)]
    w("- Costes al doble: media %s por operación." % pct(media(x2), 2))
    w("- Contra entrar al azar (misma moneda, misma duración, mismos costes): supera al %.0f %% de las pruebas." % azar(datos, por))
    w("")
    w("## Por años (fecha de la señal)")
    w("")
    cortes = [(1699315200, 1732579200, "07/11/2023 a 26/11/2024"), (1732579200, 1764115200, "26/11/2024 a 26/11/2025"),
              (1764115200, 1900000000, "26/11/2025 a hoy")]
    for a, b, nombre in cortes:
        sub = [o["r"] for o in todas if a <= o["t"] < b]
        w("- %s: %d operaciones, media %s, aciertos %.0f %%." % (
            nombre, len(sub), pct(media(sub), 2), 100.0 * sum(1 for r in sub if r > 0) / max(1, len(sub))))
    ult = [o["r"] for o in todas if o["t"] >= cortes[1][0]]
    lo2, hi2 = margen(ult)
    eq2, caida2, _ = cartera([o for o in todas if o["t"] >= cortes[1][0]])
    w("- Últimos dos años juntos: %d operaciones, media %s (margen 95 %%: %s a %s); cartera %s, caída máxima %s." % (
        len(ult), pct(media(ult), 2), pct(lo2, 2), pct(hi2, 2), pct(eq2), pct(caida2)))
    w("")
    w("## Dependencia de unas pocas operaciones")
    w("")
    orden = sorted(rs, reverse=True)
    w("- Las 5 mejores: %s. Sin ellas, la media baja a %s; sin las 10 mejores, a %s." % (
        ", ".join(pct(x, 0) for x in orden[:5]), pct(media(orden[5:]), 2), pct(media(orden[10:]), 2)))
    w("")
    w("## Solo las 5 monedas operables que están en el escáner (BTC, SOL, DOGE, XLM)")
    w("")
    sub = [o["r"] for m in OPERABLES if m in por for o in por[m]]
    w("- %d operaciones, media %s, aciertos %.0f %%." % (
        len(sub), pct(media(sub), 2), 100.0 * sum(1 for r in sub if r > 0) / max(1, len(sub))))
    w("")
    w("## Ajustes vecinos (EMA rápida 15/20/25 × lenta 40/50/60 × ADX 15/20/25)")
    w("")
    gan, filas = 0, []
    for f in (15, 20, 25):
        for s in (40, 50, 60):
            for a in (15, 20, 25):
                r2 = [o["r"] for m in MONEDAS for o in operaciones(datos[m], btc_up, rapida=f, lenta=s, adx_min=a)]
                filas.append((f, s, a, len(r2), media(r2)))
                gan += media(r2) > 0
    w("- Ganan %d de %d ajustes. Peor %s, mejor %s." % (
        gan, len(filas), pct(min(x[4] for x in filas), 2), pct(max(x[4] for x in filas), 2)))
    w("")
    w("## Sin el filtro de BTC")
    w("")
    r3 = [o["r"] for m in MONEDAS for o in operaciones(datos[m], btc_up, usar_btc=False)]
    w("- %d operaciones, media %s." % (len(r3), pct(media(r3), 2)))
    w("")
    w("Análisis y simulación. No se han enviado órdenes ni modificado alertas.")
    texto = "\n".join(lineas) + "\n"
    print(texto)
    with open(os.path.join(AQUI, "resultado.md"), "w", encoding="utf-8") as fh:
        fh.write(texto)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "datos"))
