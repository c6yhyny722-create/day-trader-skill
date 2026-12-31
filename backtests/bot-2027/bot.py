"""Bot de señales de 2027, SOLO SIMULACIÓN (modo «dry-run»): no tiene código de bróker, no envía
órdenes ni toca alertas. Calcula, con las reglas congeladas de
backtests/otra-ia-3-2026-12-30/REGISTRO-2027.md, qué haría ahora una cuenta de papel «mitad y mitad»
y lo escribe como fichas para que la persona decida.

Uso (cada hora, unos minutos después de la hora en punto):
    python3 backtests/bot-2027/bot.py [--capital 10000] [--desde AAAA-MM-DD]

Qué avisa en cada ejecución:
  1. Señal nueva de la regla de 1h (vela recién cerrada): ficha con zona de entrada, stop, objetivo
     aproximado y cantidad para el riesgo de la versión (0,5 % del patrimonio en mitad y mitad).
  2. Operaciones de papel cerradas en las últimas 2 horas (stop u objetivo) y su R.
  3. Tras el cierre diario (00:00-02:00 UTC): posición objetivo del TSMOM por moneda en dólares y
     cuánto cambia respecto al día anterior.
  4. Avisos de seguridad (inspirados en las «protections» de Freqtrade), que NO cambian las reglas
     del estudio: datos viejos o incompletos, 4 o más stops en 24 h, caída de la cuenta de papel de
     20 % o más, y el interruptor de parada (si existe backtests/bot-2027/PARAR, no da fichas).
"""
import argparse
import importlib.util
import os
import sys
import time
from datetime import datetime, timezone

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("ap", os.path.join(AQUI, "..", "cuaderno-2027", "apuntar.py"))
ap = importlib.util.module_from_spec(_s); _s.loader.exec_module(ap)

VENTANA = 2 * 3600          # lo ocurrido en las 2 últimas horas se considera «nuevo»
RIESGO_REGLA = 0.005        # mitad y mitad: regla con calma al 0,5 %
PESO_TSMOM = 0.5


def emoji(lado):
    return "🟢 COMPRA" if lado == "COMPRA" else "🔴 VENTA"


def peso_previo(pesos, ayer, desde):
    """Peso que ya tenía la cuenta. El primer día es 0: el registro empieza sin posiciones (igual que
    apuntar.pata2), así que el cambio es la entrada entera."""
    return 0.0 if ayer is None or ayer < desde // 86400 - 1 else pesos[ayer]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--capital", type=float, default=10000.0, help="capital de la cuenta de papel en dólares (los precios de Bitstamp son en USD)")
    a.add_argument("--desde", default=ap.INICIO)
    a.add_argument("--ahora", help="solo para probar: 'AAAA-MM-DD HH:MM' UTC; repite el bot en ese momento")
    a = a.parse_args()
    ahora = time.time() if not a.ahora else datetime.strptime(a.ahora, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()
    if os.path.exists(os.path.join(AQUI, "PARAR")):
        print("⏸️ ESPERAR\nInterruptor de parada activado (backtests/bot-2027/PARAR): no se generan fichas.")
        return
    desde = int(datetime.strptime(a.desde, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    # La ficha TSMOM se puede publicar a medianoche, antes del primer cierre horario.
    if ahora < desde:
        print("⏸️ ESPERAR\nEl bot empieza el %s." % a.desde)
        return
    horas = int((ahora - desde) / 3600) + 24 * 40
    sen, series, avisos, ult = [], {}, [], {}
    for m in ap.MONEDAS:
        v1 = ap.bajar(m, 3600, max(horas, 1000)); time.sleep(2)
        dd = ap.bajar(m, 86400, int((ahora - desde) / 86400) + 460); time.sleep(2)
        v1 = sorted({b["t"]: b for b in v1 if b["t"] + 3600 <= ahora}.values(), key=lambda b: b["t"])
        dd = sorted({b["t"]: b for b in dd if b["t"] + 86400 <= ahora}.values(), key=lambda b: b["t"])
        if not v1 or ahora - (v1[-1]["t"] + 3600) > 2 * 3600:
            avisos.append("%s: datos viejos (última vela cerrada hace más de 2 h); sin fichas para esta moneda." % m)
        ult[m] = v1[-1]["c"] if v1 else None
        sen += [f for f in ap.pata1(m, v1, dd, desde) if not avisos or not avisos[-1].startswith(m)]
        series[m] = {b["t"] // 86400: b["c"] for b in dd if b["c"] > 0}
    sen.sort(key=lambda f: f["t"])
    dias, g2, hoy, wdia = ap.pata2(series, desde)
    g2 = np.array(g2) * ap.ESCALA
    con_calma = lambda f: 1.0 if f.get("calma") else 0.0
    rend, _ = ap.curva(sen, dias, g2, con_calma, RIESGO_REGLA, PESO_TSMOM) if dias else (np.array([]), [])
    eq = a.capital * np.cumprod(1 + rend) if len(rend) else np.array([a.capital])
    patrimonio = float(eq[-1]); pico = float(np.max(np.concatenate([[a.capital], eq])))
    caida = (pico - patrimonio) / pico

    lineas, nuevas = [], []
    # 1) señales recién cerradas (la entrada es la apertura de la vela que empieza ahora)
    for f in sen:
        if f.get("estado") != "pendiente de la vela siguiente":
            continue
        if not f.get("calma"):
            lineas.append("⏸️ %s %s: señal de las %s (Madrid) bloqueada por la calma (día agitado)." % (
                f["moneda"], f["lado"], f["vela_cierre_madrid"]))
            continue
        z0, z1 = f["zona"]; p = ult[f["moneda"]]; R = abs(p - f["stop"])
        largo = f["lado"] == "COMPRA"
        riesgo = RIESGO_REGLA * patrimonio
        cant = riesgo / R if R > 0 else 0
        dentro = z0 <= p <= z1 and ((p > f["stop"]) if largo else (p < f["stop"]))
        nuevas.append(f)
        lineas += ["%s %s (señal de la vela cerrada a las %s, Madrid)" % (emoji(f["lado"]), f["moneda"], f["vela_cierre_madrid"]),
                   "| Dato | Valor |", "|---|---|",
                   "| Entrar solo si el precio está entre | %.6g y %.6g |" % (z0, z1),
                   "| Último cierre | %.6g (%s) |" % (p, "dentro de la zona" if dentro else "FUERA de la zona: no hay entrada"),
                   "| Stop | %.6g |" % f["stop"],
                   "| Objetivo aproximado (2R desde el último cierre) | %.6g |" % (p + 2 * R if largo else p - 2 * R),
                   "| Riesgo (0,5 %% del patrimonio de papel) | %.2f $ |" % riesgo,
                   "| Cantidad aproximada | %.6g %s (≈ %.0f $) |" % (cant, f["moneda"], cant * p), ""]
    # 2) operaciones cerradas en la ventana
    for f in sen:
        if f.get("estado") == "cerrada" and f.get("cierre_t") and ahora - f["cierre_t"] <= VENTANA and f.get("calma"):
            lineas.append("Cerrada %s %s: %+.2f R (%s, Madrid)." % (f["moneda"], f["lado"], f["R"], f["cierre_madrid"]))
    # 3) TSMOM tras el cierre diario
    if (ahora % 86400) < VENTANA and hoy:
        nm = max(len(hoy), 1)
        lineas += ["", "TSMOM (cierre diario de las 00:00 UTC): posición objetivo de papel", "| Moneda | Posición | Dólares | Cambio (+ comprar, - vender) |", "|---|---|---|---|"]
        for m, v in hoy.items():
            ayer = sorted(wdia[m])[-2] if len(wdia[m]) > 1 else None
            obj = v["w"] / nm * ap.ESCALA * PESO_TSMOM * patrimonio
            prev = peso_previo(wdia[m], ayer, desde) / nm * ap.ESCALA * PESO_TSMOM * patrimonio
            lineas.append("| %s | %s | %.0f $ | %+.0f $ |" % (m, emoji(v["posicion"]), abs(obj), obj - prev))
    # 4) avisos de seguridad (no cambian las reglas)
    stops24 = sum(1 for f in sen if f.get("estado") == "cerrada" and f.get("calma") and f.get("R", 0) < 0
                  and f.get("cierre_t") and ahora - f["cierre_t"] <= 86400)
    if stops24 >= 4:
        avisos.append("%d stops en las últimas 24 h (aviso tipo StoplossGuard)." % stops24)
    if caida >= 0.20:
        avisos.append("La cuenta de papel está un %.1f %% por debajo de su máximo (aviso tipo MaxDrawdown)." % (caida * 100))
    cab = (emoji(nuevas[-1]["lado"]) if nuevas else "⏸️ ESPERAR")
    salida = [cab, "", "Bot de papel «mitad y mitad» · %s (Madrid) · patrimonio de papel %.2f $ (caída desde el máximo %.1f %%)." % (
        ap.madrid(ahora), patrimonio, caida * 100), ""]
    salida += lineas if lineas else ["Sin señales nuevas en la última hora."]
    if avisos:
        salida += ["", "Avisos:"] + ["- " + x for x in avisos]
    salida += ["", "Análisis y simulación. No se han enviado órdenes ni modificado alertas."]
    txt = "\n".join(salida)
    print(txt)
    if not a.ahora:
        open(os.path.join(AQUI, "ultimo.md"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
