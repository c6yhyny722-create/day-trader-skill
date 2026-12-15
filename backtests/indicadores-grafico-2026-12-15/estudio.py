"""Prueba de los indicadores de señales del gráfico de TradingView (15/12/2026).

Solo simulación. Nada aquí envía órdenes ni toca alertas o scripts.

Indicadores (código público leído con get-pine-script-source y pasado a Python):
1. «Pro Scalper v9.0 [MTF Dashboard | Premium]» (PUB;0f1c71faf2d94d9481d4dba679820aaa, estrategia).
   Puntuación 0-7 (EMAs 9/21/50/200, tendencia 1h, ADX, RSI, MACD, vela, squeeze), retroceso a la
   EMA 21, sesiones de Londres y Nueva York, stop en el mínimo/máximo de 8 velas, salidas 50 % en 1R,
   25 % en 2R y 25 % en 3R, stop que sigue al precio tras 1R.
2. «Volumatic VIDYA [BigBeluga]» (PUB;04a9de6fcdeb4a34b6c82bf53358fdae). Línea VIDYA ± 2 ATR(200);
   cambia a COMPRA cuando el cierre cruza la banda de arriba y a VENTA cuando cruza la de abajo.
   Se prueba sola (siempre dentro, gira en cada cambio) y como filtro de nuestra regla.
3. «Bull Market Support Band» (media simple de 20 semanas y exponencial de 21 semanas). No da
   entradas: se prueba como FILTRO de nuestra regla (ruptura 20 + contexto 4h).
4. «ProScalper» (PUB;065f094d782744648e1449ea70ea07da): 3.234 líneas, hecho para velas de 1 minuto,
   no dibuja sus entradas (solo avisos internos). NO EVALUABLE: no se prueba.

Método (como backtests/escaner-4h-2026-12-14/estudio.py): velas de Bitstamp, entrada en la apertura
de la vela siguiente, costes 0,06 % por lado (y al doble), media con margen de error (bootstrap),
3 periodos (dic-2023/nov-2024, dic-2024/nov-2025, dic-2025/hoy), ajustes vecinos y comparación con
entrar al azar. Los filtros, además, con el examen en las 9 monedas nuevas.

Uso: python3 estudio.py CARPETA_DATOS   (baja de Bitstamp lo que falte; escribe resultado.json)
"""
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
FAB = os.path.join(AQUI, "..", "fabrica-estrategias-2026-12-02")
sys.path.insert(0, os.path.join(AQUI, "..", "..", "trader-cripto"))
sys.path.insert(0, FAB)
import cripto  # noqa: E402
import datos_nuevos  # noqa: E402

MON = ["BTC", "ETH", "SOL", "DOGE", "XLM"]
NUEVAS = datos_nuevos.NUEVAS
A1 = int(datetime(2024, 12, 1, tzinfo=timezone.utc).timestamp())
A2 = int(datetime(2025, 12, 1, tzinfo=timezone.utc).timestamp())
COSTE = 0.0006          # por lado
RNG = np.random.default_rng(7)


# ------------------------------------------------------------------ utilidades

def ema(x, n):
    """EMA como Pine: arranca en la primera media simple de n valores válidos."""
    x = np.asarray(x, float)
    out = np.full(len(x), np.nan)
    ok = np.where(~np.isnan(x))[0]
    if len(ok) < n:
        return out
    a = ok[0]
    k = 2.0 / (n + 1)
    e = np.mean(x[a:a + n])
    out[a + n - 1] = e
    for i in range(a + n, len(x)):
        v = x[i]
        if not np.isnan(v):
            e = v * k + e * (1 - k)
        out[i] = e
    return out


def rma(x, n):
    x = np.asarray(x, float)
    out = np.full(len(x), np.nan)
    e = np.mean(x[:n])
    out[n - 1] = e
    for i in range(n, len(x)):
        e = (e * (n - 1) + x[i]) / n
        out[i] = e
    return out


def sma(x, n):
    x = np.asarray(x, float)
    c = np.cumsum(np.insert(np.nan_to_num(x), 0, 0.0))
    out = np.full(len(x), np.nan)
    out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def stdev(x, n):
    m = sma(x, n)
    m2 = sma(np.asarray(x) ** 2, n)
    return np.sqrt(np.maximum(m2 - m * m, 0))


def lag(x, k=1):
    out = np.full(len(x), np.nan)
    out[k:] = x[:-k]
    return out


def margen(R, n=3000):
    if len(R) < 2:
        return (float("nan"), float("nan"))
    m = RNG.choice(R, (n, len(R)), replace=True).mean(axis=1)
    return (float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5)))


def anios(t, R):
    t, R = np.asarray(t), np.asarray(R)
    return [float(R[k].mean()) if k.any() else float("nan")
            for k in (t < A1, (t >= A1) & (t < A2), t >= A2)]


def resumen(t, R):
    R = np.asarray(R, float)
    if len(R) == 0:
        return {"n": 0}
    lo, hi = margen(R)
    return {"n": int(len(R)), "media": float(R.mean()), "margen": [lo, hi], "anios": anios(t, R),
            "aciertos": float((R > 0).mean()), "total": float(R.sum())}


def cargar(carpeta, m, suf):
    with open(os.path.join(carpeta, "%s-%s.json" % (m, suf))) as fh:
        return json.load(fh)


def asegurar(carpeta):
    datos_nuevos.asegurar_datos(carpeta)                # 9 nuevas + BTC
    for m in MON:
        for paso, cuantas, suf in ((3600, 26400, "1h"), (86400, 2500, "1d")):
            ruta = os.path.join(carpeta, "%s-%s.json" % (m, suf))
            if not os.path.exists(ruta):
                with open(ruta, "w") as fh:
                    json.dump(cripto.bajar_velas(m, paso, cuantas), fh)


class Velas:
    def __init__(self, v):
        self.t = np.array([b["t"] for b in v], np.int64)
        self.o = np.array([b["o"] for b in v], float)
        self.h = np.array([b["h"] for b in v], float)
        self.l = np.array([b["l"] for b in v], float)
        self.c = np.array([b["c"] for b in v], float)
        self.v = np.array([b["v"] for b in v], float)
        self.n = len(self.t)
        pc = lag(self.c)
        tr = np.maximum(self.h - self.l, np.maximum(abs(self.h - pc), abs(self.l - pc)))
        tr[0] = self.h[0] - self.l[0]
        self.tr = tr


# ------------------------------------------------------------------ 1. Pro Scalper v9.0

def pro_scalper(d, min_score=5, swing=8, trail=1.2, sesiones=True, coste=COSTE):
    c, o, h, l, v, t = d.c, d.o, d.h, d.l, d.v, d.t
    n = d.n
    atr14 = rma(d.tr, 14)
    atr_ma = sma(atr14, 50)
    e9, e21, e50, e200 = ema(c, 9), ema(c, 21), ema(c, 50), ema(c, 200)
    up = lag(h) - lag(h, 2)
    dn = lag(l, 2) - lag(l)
    pdm = np.where((up > dn) & (up > 0), up, 0.0)
    mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    pdi = 100 * ema(pdm, 14) / atr14
    mdi = 100 * ema(mdm, 14) / atr14
    dx = np.where(pdi + mdi > 0, abs(pdi - mdi) / (pdi + mdi) * 100, 0.0)
    adx = ema(dx, 14)
    dif = np.diff(c, prepend=c[0])
    g, p = rma(np.maximum(dif, 0), 14), rma(np.maximum(-dif, 0), 14)
    with np.errstate(divide="ignore", invalid="ignore"):
        rsi = np.where(p == 0, 100.0, 100 - 100 / (1 + g / p))
    macd = ema(c, 12) - ema(c, 26)
    sig = ema(macd, 9)
    hist = macd - sig
    bb_b, bb_d = sma(c, 20), stdev(c, 20)
    kc_b, kc_r = ema(c, 20), rma(d.tr, 20)
    sq_off = (bb_b + 2 * bb_d > kc_b + 1.5 * kc_r) & (bb_b - 2 * bb_d < kc_b - 1.5 * kc_r)
    vol_sma = sma(v, 20)
    hora = (t // 3600) % 24
    dia = t // 86400

    ops = []
    ultimo = -10 ** 9
    dia_act, en_dia = None, 0
    i = 210
    while i < n - 2:
        if dia[i] != dia_act:
            dia_act, en_dia = dia[i], 0
        s = i - 1                                  # el script lo mira todo en la vela anterior [1]
        a = atr14[s]
        if np.isnan(a) or np.isnan(atr_ma[s]) or np.isnan(adx[s]) or np.isnan(e200[s]):
            i += 1
            continue
        rng_ = h[s] - l[s]
        cuerpo = abs(c[s] - o[s])
        mecha_sup = h[s] - max(c[s], o[s])
        mecha_inf = min(c[s], o[s]) - l[s]
        pct = cuerpo / rng_ if rng_ > 0 else 0.0
        bh, bl = max(c[s - 1], o[s - 1]), min(c[s - 1], o[s - 1])
        bull_pa = ((c[s] > o[s] and pct > 0.5 and c[s] > l[s] + rng_ * 0.6)
                   or (mecha_inf >= cuerpo * 2 and mecha_sup <= cuerpo * 0.5 and rng_ > a * 0.4)
                   or (c[s] > o[s] and c[s] > bh and o[s] < bl))
        bear_pa = ((c[s] < o[s] and pct > 0.5 and c[s] < h[s] - rng_ * 0.6)
                   or (mecha_sup >= cuerpo * 2 and mecha_inf <= cuerpo * 0.5 and rng_ > a * 0.4)
                   or (c[s] < o[s] and c[s] < bl and o[s] > bh))
        vol_ok = v[s] > vol_sma[s] * 0.9
        sq = bool(sq_off[s]) and vol_ok
        trend_ok = adx[s] >= 20
        sl_ = [e9[s] > e21[s] > e50[s] > e200[s],
               c[s] > e50[s] > e200[s],
               trend_ok and pdi[s] > mdi[s],
               45 <= rsi[s] <= 65 and rsi[s] > rsi[s - 1],
               macd[s] > sig[s] and hist[s] > 0 and hist[s] > hist[s - 1],
               bull_pa, sq]
        ss_ = [e9[s] < e21[s] < e50[s] < e200[s],
               c[s] < e50[s] < e200[s],
               trend_ok and mdi[s] > pdi[s],
               35 <= rsi[s] <= 55 and rsi[s] < rsi[s - 1],
               macd[s] < sig[s] and hist[s] < 0 and hist[s] < hist[s - 1],
               bear_pa, sq]
        cerca = abs(c[s] - e21[s]) < a * 1.2
        largo = (sum(sl_) >= min_score and c[s] > e200[s] and c[s] > e21[s]
                 and ((l[s] <= e21[s] * 1.002 and c[s] > e21[s]) or cerca))
        corto = (sum(ss_) >= min_score and c[s] < e200[s] and c[s] < e21[s]
                 and ((h[s] >= e21[s] * 0.998 and c[s] < e21[s]) or cerca))
        hs = hora[s]
        ses = (7 <= hs < 12) or (13 <= hs < 17) or not sesiones
        filtros = ses and a > atr_ma[s] * 0.5 and a < atr_ma[s] * 3.5 and i - ultimo > 8 and en_dia < 3
        if not (filtros and (largo or corto)):
            i += 1
            continue
        lado = 1 if largo else -1
        if lado == 1:
            raw = np.min(l[i - swing:i]) - a * 0.2
            sl = max(c[i] - a * 2.5, min(c[i] - a * 0.5, raw))
        else:
            raw = np.max(h[i - swing:i]) + a * 0.2
            sl = min(c[i] + a * 2.5, max(c[i] + a * 0.5, raw))
        dist0 = abs(c[i] - sl)
        tps = [c[i] + lado * dist0 * k for k in (1.0, 2.0, 3.0)]
        pesos = [0.5, 0.25, 0.25]
        e = o[i + 1]
        riesgo = (e - sl) * lado
        ultimo = i
        en_dia += 1
        if riesgo <= 0:                     # abre ya pasado el stop: sale en la misma vela
            i += 1
            continue
        abierto = [True, True, True]
        res = 0.0
        stop = sl
        tp1 = False
        j = i + 1
        while j < n and any(abierto):
            # apertura más allá del stop: sale a la apertura
            if (o[j] - stop) * lado <= 0 and j > i + 1:
                for k in range(3):
                    if abierto[k]:
                        res += pesos[k] * (o[j] - e) * lado
                        abierto[k] = False
                break
            toca_stop = (l[j] <= stop) if lado == 1 else (h[j] >= stop)
            if toca_stop:                    # prudente: si toca stop y objetivo en la misma vela, stop
                for k in range(3):
                    if abierto[k]:
                        res += pesos[k] * (stop - e) * lado
                        abierto[k] = False
                break
            for k in range(3):
                if abierto[k] and ((h[j] >= tps[k]) if lado == 1 else (l[j] <= tps[k])):
                    res += pesos[k] * (tps[k] - e) * lado
                    abierto[k] = False
                    if k == 0:
                        tp1 = True
            if tp1 and trail:
                nuevo = c[j] - lado * atr14[j - 1] * trail
                if (nuevo - stop) * lado > 0:
                    stop = nuevo
            j += 1
        if any(abierto):                     # fin de los datos: cierra al último cierre
            for k in range(3):
                if abierto[k]:
                    res += pesos[k] * (c[-1] - e) * lado
        costes = 2 * coste * e
        ops.append({"t": int(t[i + 1]), "lado": lado, "R": (res - costes) / riesgo,
                    "dist_atr": riesgo / a, "sal": int(t[min(j, n - 1)])})
        i = max(i + 1, j)                    # una operación a la vez
    return ops


def azar_scalper(d, ops, reps=200, coste=COSTE):
    """Entradas al azar con el mismo lado, la misma distancia de stop en ATR y las mismas salidas."""
    if not ops:
        return []
    atr14 = rma(d.tr, 14)
    medias = []
    for _ in range(reps):
        Rs = []
        for op in ops:
            i = int(RNG.integers(220, d.n - 50))
            lado, a = op["lado"], atr14[i - 1]
            sl = d.c[i] - lado * op["dist_atr"] * a
            dist0 = abs(d.c[i] - sl)
            tps = [d.c[i] + lado * dist0 * k for k in (1.0, 2.0, 3.0)]
            pesos = [0.5, 0.25, 0.25]
            e = d.o[i + 1]
            riesgo = (e - sl) * lado
            if riesgo <= 0:
                continue
            abierto, res, stop, tp1 = [True] * 3, 0.0, sl, False
            j = i + 1
            while j < d.n and any(abierto):
                if (d.l[j] <= stop) if lado == 1 else (d.h[j] >= stop):
                    for k in range(3):
                        if abierto[k]:
                            res += pesos[k] * (stop - e) * lado
                            abierto[k] = False
                    break
                for k in range(3):
                    if abierto[k] and ((d.h[j] >= tps[k]) if lado == 1 else (d.l[j] <= tps[k])):
                        res += pesos[k] * (tps[k] - e) * lado
                        abierto[k] = False
                        tp1 = tp1 or k == 0
                if tp1:
                    nuevo = d.c[j] - lado * atr14[j - 1] * 1.2
                    if (nuevo - stop) * lado > 0:
                        stop = nuevo
                j += 1
            for k in range(3):
                if abierto[k]:
                    res += pesos[k] * (d.c[min(j, d.n - 1)] - e) * lado
            Rs.append((res - 2 * coste * e) / riesgo)
        medias.append(Rs)
    return medias


# ------------------------------------------------------------------ 2. Volumatic VIDYA

def vidya_tendencia(d, largo=10, momento=20, banda=2.0):
    c = d.c
    mom = np.diff(c, prepend=np.nan)
    pos = np.where(mom >= 0, mom, 0.0)
    neg = np.where(mom >= 0, 0.0, -mom)
    sp, sn = sma(pos, momento) * momento, sma(neg, momento) * momento
    with np.errstate(divide="ignore", invalid="ignore"):
        cmo = np.abs(100 * (sp - sn) / (sp + sn))
    alfa = 2 / (largo + 1)
    vid = np.zeros(d.n)
    for i in range(1, d.n):
        k = alfa * (cmo[i] if not np.isnan(cmo[i]) else 0.0) / 100
        vid[i] = k * c[i] + (1 - k) * vid[i - 1]
    vid = sma(vid, 15)
    atr200 = rma(d.tr, 200)
    arriba, abajo = vid + atr200 * banda, vid - atr200 * banda
    estado = np.zeros(d.n, int)          # 1 COMPRA, -1 VENTA, 0 aún sin estado
    e = 0
    for i in range(1, d.n):
        if c[i] > arriba[i] and c[i - 1] <= arriba[i - 1]:
            e = 1
        elif c[i] < abajo[i] and c[i - 1] >= abajo[i - 1]:
            e = -1
        estado[i] = e
    return estado


def vidya_ops(d, estado, coste=COSTE, solo_compras=False):
    ops = []
    ini = None
    for i in range(1, d.n - 1):
        if estado[i] != estado[i - 1] and estado[i] != 0:
            if ini is not None:
                j0, lado = ini
                if not (solo_compras and lado == -1):
                    e, s = d.o[j0 + 1], d.o[i + 1]
                    ops.append({"t": int(d.t[j0 + 1]), "lado": lado, "dur": i - j0,
                                "pct": ((s - e) / e * lado - 2 * coste) * 100})
            ini = (i, estado[i])
    return ops


def azar_vidya(d, ops, reps=500, coste=COSTE):
    medias = []
    for _ in range(reps):
        r = []
        for op in ops:
            j = int(RNG.integers(250, d.n - op["dur"] - 2))
            e, s = d.o[j + 1], d.o[j + 1 + op["dur"]]
            r.append(((s - e) / e * op["lado"] - 2 * coste) * 100)
        medias.append(np.mean(r))
    return medias


# ------------------------------------------------------------------ 3. Bull Market Support Band

def banda_semanal(diario, ns=20, ne=21):
    """Por semana (lunes UTC): cierre, SMA ns y EMA ne de los cierres semanales. Clave: lunes de la semana."""
    t = np.array([b["t"] for b in diario], np.int64)
    c = np.array([b["c"] for b in diario], float)
    lunes = (t // 86400 - 4) // 7          # 01/01/1970 fue jueves
    semanas, fin = np.unique(lunes, return_index=False), None
    cierre = np.array([c[lunes == s][-1] for s in semanas])
    s_ = sma(cierre, ns)
    e_ = ema(cierre, ne)
    return {int(k): (cierre[x], s_[x], e_[x]) for x, k in enumerate(semanas)}


def filtro_banda(banda, ts, lado, precio, modo):
    """Usa la última semana CERRADA antes de ts. modo: estricto | suave | precio."""
    sem = (int(ts) // 86400 - 4) // 7 - 1
    if sem not in banda:
        return None
    cw, s_, e_ = banda[sem]
    if np.isnan(s_) or np.isnan(e_):
        return None
    alto, bajo = max(s_, e_), min(s_, e_)
    ref = precio if modo == "precio" else cw
    if modo == "suave":
        return ref > bajo if lado == "COMPRA" else ref < alto
    return ref > alto if lado == "COMPRA" else ref < bajo


# ------------------------------------------------------------------ nuestra regla

def ops_regla(carpeta, monedas, doble=False):
    filas = []
    for m in monedas:
        v1 = cargar(carpeta, m, "1h")
        v4 = cripto.agrupar_4h(v1)
        f = dict(cripto.fugas_de(m))
        if doble:
            for k in ("spread", "desliz", "comision"):
                f[k] = f[k] * 2
        tpos = {int(b["t"]): j for j, b in enumerate(v1)}
        for o in cripto.ops_reales(v1, v4, m, f=f):
            filas.append({"m": m, "t": int(o["entrada_ts"]), "ts": int(o["ts"]), "R": float(o["R"]),
                          "lado": o["lado"], "i": tpos.get(int(o["ts"]) - 3600)})
    filas.sort(key=lambda x: x["t"])
    return filas


def azar_subconjunto(R, k, reps=3000):
    if k == 0 or k >= len(R):
        return float("nan")
    m = np.array([RNG.choice(R, k, replace=False).mean() for _ in range(reps)])
    return m


def probar_filtros(carpeta, monedas, doble=False):
    filas = ops_regla(carpeta, monedas, doble)
    t = np.array([f["t"] for f in filas])
    R = np.array([f["R"] for f in filas])
    M = np.array([f["m"] for f in filas])
    salida = {"base": resumen(t, R), "filtros": {}}
    bandas = {}
    for m in monedas:
        dia = cargar(carpeta, m, "1d")
        for ns, ne in ((15, 16), (20, 21), (25, 26)):
            bandas[(m, ns)] = banda_semanal(dia, ns, ne)
    velas = {m: Velas(cargar(carpeta, m, "1h")) for m in monedas}
    vid = {}
    for m in monedas:
        for cfg in ((10, 20, 2.0), (8, 20, 2.0), (12, 20, 2.0), (10, 15, 2.0), (10, 25, 2.0),
                    (10, 20, 1.5), (10, 20, 2.5)):
            vid[(m, cfg)] = vidya_tendencia(velas[m], *cfg)
    pruebas = {}
    for modo in ("estricto", "suave", "precio"):
        for ns in (15, 20, 25):
            pruebas["BMSB %s %d/%d" % (modo, ns, ns + 1)] = [
                filtro_banda(bandas[(f["m"], ns)], f["ts"], f["lado"],
                             velas[f["m"]].c[f["i"]] if f["i"] is not None else np.nan, modo) for f in filas]
    for cfg in ((10, 20, 2.0), (8, 20, 2.0), (12, 20, 2.0), (10, 15, 2.0), (10, 25, 2.0),
                (10, 20, 1.5), (10, 20, 2.5)):
        k = []
        for f in filas:
            if f["i"] is None:
                k.append(None)
                continue
            e = vid[(f["m"], cfg)][f["i"]]
            k.append(None if e == 0 else (e == 1) == (f["lado"] == "COMPRA"))
        pruebas["VIDYA a favor %d/%d/%.1f" % cfg] = k
    for nom, k in pruebas.items():
        k = np.array([bool(x) if x is not None else True for x in k])    # sin dato: no filtra
        r = resumen(t[k], R[k])
        r["quitadas"] = resumen(t[~k], R[~k])
        az = azar_subconjunto(R, int(k.sum()))
        r["supera_azar"] = float((az < R[k].mean()).mean()) if not np.isscalar(az) else float("nan")
        r["monedas_mejor"] = int(sum(1 for m in monedas if (M == m).any() and (k & (M == m)).any()
                                     and R[k & (M == m)].mean() > R[M == m].mean()))
        salida["filtros"][nom] = r
    return salida


# ------------------------------------------------------------------ principal

def main(carpeta):
    asegurar(carpeta)
    out = {"pro_scalper": {}, "vidya_sola": {}, "filtros": {}, "filtros_doble": {}, "filtros_nuevas": {}}
    velas = {m: Velas(cargar(carpeta, m, "1h")) for m in MON}

    # 1. Pro Scalper v9.0
    vecinos = [("base", {}), ("score 4", {"min_score": 4}), ("score 6", {"min_score": 6}),
               ("swing 6", {"swing": 6}), ("swing 10", {"swing": 10}), ("trail 1,0", {"trail": 1.0}),
               ("trail 1,5", {"trail": 1.5}), ("sin sesiones", {"sesiones": False}),
               ("costes al doble", {"coste": COSTE * 2})]
    base_ops = {}
    for nom, kw in vecinos:
        tt, RR, por = [], [], {}
        for m in MON:
            ops = pro_scalper(velas[m], **kw)
            if nom == "base":
                base_ops[m] = ops
            tt += [o["t"] for o in ops]
            RR += [o["R"] for o in ops]
            por[m] = float(np.mean([o["R"] for o in ops])) if ops else float("nan")
        r = resumen(tt, RR)
        r["por_moneda"] = por
        out["pro_scalper"][nom] = r
        print("Pro Scalper", nom, r.get("n"), "%+.3f" % r.get("media", np.nan))
    # azar
    sims = None
    for m in MON:
        med = azar_scalper(velas[m], base_ops[m], reps=100)
        if sims is None:
            sims = [list(x) for x in med]
        else:
            for k in range(len(med)):
                sims[k] += med[k]
    real = out["pro_scalper"]["base"]["media"]
    az = np.array([np.mean(s) for s in sims])
    out["pro_scalper"]["azar"] = {"media": float(az.mean()), "supera_azar": float((az < real).mean())}
    print("Pro Scalper azar", out["pro_scalper"]["azar"])

    # 2. VIDYA sola
    for nom, cfg, solo in (("base", (10, 20, 2.0), False), ("solo compras", (10, 20, 2.0), True),
                           ("largo 8", (8, 20, 2.0), False), ("largo 12", (12, 20, 2.0), False),
                           ("momento 15", (10, 15, 2.0), False), ("momento 25", (10, 25, 2.0), False),
                           ("banda 1,5", (10, 20, 1.5), False), ("banda 2,5", (10, 20, 2.5), False)):
        for coste, suf in ((COSTE, ""), (COSTE * 2, " costes al doble")):
            if suf and nom != "base":
                continue
            tt, PP, sims = [], [], []
            por = {}
            for m in MON:
                ops = vidya_ops(velas[m], vidya_tendencia(velas[m], *cfg), coste, solo)
                tt += [o["t"] for o in ops]
                PP += [o["pct"] for o in ops]
                por[m] = float(np.mean([o["pct"] for o in ops])) if ops else float("nan")
                if nom == "base" and not suf:
                    sims.append(azar_vidya(velas[m], ops, reps=300, coste=coste))
            r = resumen(tt, PP)
            r["por_moneda"] = por
            if nom == "base" and not suf:
                az = np.mean(np.array(sims), axis=0)
                r["azar_media"] = float(az.mean())
                r["supera_azar"] = float((az < r["media"]).mean())
                bh = [float((velas[m].c[-1] / velas[m].c[250] - 1) * 100) for m in MON]
                r["comprar_y_mantener"] = dict(zip(MON, bh))
            out["vidya_sola"][nom + suf] = r
            print("VIDYA", nom + suf, r["n"], "%+.2f %%" % r["media"])

    # 3 y 2b. Filtros sobre nuestra regla
    out["filtros"] = probar_filtros(carpeta, MON)
    out["filtros_doble"] = probar_filtros(carpeta, MON, doble=True)
    out["filtros_nuevas"] = probar_filtros(carpeta, NUEVAS)
    with open(os.path.join(AQUI, "resultado.json"), "w") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False, default=float)
    for clave in ("filtros", "filtros_doble", "filtros_nuevas"):
        b = out[clave]["base"]
        print("\n%s · base %+.3f R (%d)" % (clave, b["media"], b["n"]))
        for nom, r in out[clave]["filtros"].items():
            print("  %-28s %+.3f R (%4d) años %s · quitadas %+.3f · azar %.0f %% · monedas %d" % (
                nom, r["media"], r["n"], " ".join("%+.3f" % x for x in r["anios"]),
                r["quitadas"].get("media", float("nan")), r["supera_azar"] * 100, r["monedas_mejor"]))


if __name__ == "__main__":
    main(sys.argv[1])
