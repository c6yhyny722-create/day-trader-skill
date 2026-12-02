"""Fábrica de estrategias (idea del vídeo de Hobbiecode «Claude creó 12.000 estrategias»).

Solo simulación. Nada aquí envía órdenes.

Lo que hace el vídeo, adaptado a BTC, ETH, SOL, DOGE y XLM en velas de 1h:
  Paso 1. Miles de estrategias: ~170 ideas de 11 familias x compra/venta x 3 filtros x 12 salidas.
  Paso 2. Monte Carlo (10.000 vueltas con reposición, 95 % ganadoras) y permutación de
          parámetros (±20 %). 10 finalistas por R ganado por cada R de caída, una por idea.
  Paso 3 (nuevo, no está en el vídeo). Prueba fuera de muestra: el último año no se mira
          hasta el final. Así se ve si la «mejor» era suerte de la búsqueda.

Reglas comunes: señal al cierre de la vela 1h, entrada en la apertura de la siguiente, stop a
k ATR(14), objetivo a r R, cierre forzoso a las 48 h, stop primero si stop y objetivo caen en la
misma vela, coste 0,1 % ida y vuelta. Resultado en R (riesgo fijo del 1 %: 1 R = 1 % de la cuenta).

Uso: python3 fabrica.py CARPETA_DATOS CARPETA_SALIDA
     (CARPETA_DATOS con BTC-1h.json ... XLM-1h.json: listas de {t,o,h,l,c,v}, t en segundos UTC)
"""
import itertools
import json
import os
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import numpy as np

MONEDAS = ["BTC", "ETH", "SOL", "DOGE", "XLM"]
H1, H4, DIA = 3600, 14400, 86400
CORTE = int(datetime(2025, 12, 1, tzinfo=timezone.utc).timestamp())   # antes: búsqueda; después: examen
CALENTAMIENTO = 300
TOPE = 48            # horas máximas por operación
COSTE = 0.1          # % ida y vuelta
STOPS = [1.0, 1.5, 2.0, 3.0]
OBJETIVOS = [1.0, 2.0, 3.0]
FILTROS = ["ninguno", "contexto4h", "ema200"]
MADRID = ZoneInfo("Europe/Madrid")
rng_global = np.random.default_rng(2026)


# ------------------------------------------------------------------ indicadores (numpy)

def ema(x, n):
    out = np.full(len(x), np.nan)
    k = 2.0 / (n + 1)
    if len(x) < n:
        return out
    e = np.mean(x[:n])
    out[n - 1] = e
    for i in range(n, len(x)):
        e = x[i] * k + e * (1 - k)
        out[i] = e
    return out


def rma(x, n):
    out = np.full(len(x), np.nan)
    x = np.nan_to_num(x)
    e = np.mean(x[1:n + 1])
    out[n] = e
    for i in range(n + 1, len(x)):
        e = (e * (n - 1) + x[i]) / n
        out[i] = e
    return out


def sma(x, n):
    c = np.cumsum(np.insert(x, 0, 0.0))
    out = np.full(len(x), np.nan)
    out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def rolling_std(x, n):
    m = sma(x, n)
    m2 = sma(x * x, n)
    return np.sqrt(np.maximum(m2 - m * m, 0))


def rolling_max(x, n):
    from numpy.lib.stride_tricks import sliding_window_view
    out = np.full(len(x), np.nan)
    out[n - 1:] = sliding_window_view(x, n).max(axis=1)
    return out


def rolling_min(x, n):
    from numpy.lib.stride_tricks import sliding_window_view
    out = np.full(len(x), np.nan)
    out[n - 1:] = sliding_window_view(x, n).min(axis=1)
    return out


def prev(x, k=1):
    out = np.full(len(x), np.nan)
    out[k:] = x[:-k]
    return out


def cruza_arriba(a, b):
    return (a > b) & (prev(a) <= prev(b))


def cruza_abajo(a, b):
    return (a < b) & (prev(a) >= prev(b))


class Datos:
    def __init__(self, velas):
        self.t = np.array([b["t"] for b in velas], dtype=np.int64)
        self.o = np.array([b["o"] for b in velas], float)
        self.h = np.array([b["h"] for b in velas], float)
        self.l = np.array([b["l"] for b in velas], float)
        self.c = np.array([b["c"] for b in velas], float)
        self.v = np.array([b["v"] for b in velas], float)
        self.n = len(self.t)
        tr = np.maximum(self.h - self.l, np.maximum(abs(self.h - prev(self.c)), abs(self.l - prev(self.c))))
        tr[0] = self.h[0] - self.l[0]
        self.tr = tr
        self.atr = rma(tr, 14)
        self._cache = {}
        self.hora_md = np.array([datetime.fromtimestamp(int(t), MADRID).hour for t in self.t])
        self.dia_sem = np.array([datetime.fromtimestamp(int(t), MADRID).weekday() for t in self.t])
        self.hora_utc = (self.t % DIA) // H1
        self.dia = self.t // DIA
        self._diario()
        self._contexto()

    def ema(self, n):
        k = ("ema", n)
        if k not in self._cache:
            self._cache[k] = ema(self.c, n)
        return self._cache[k]

    def rsi(self, n):
        k = ("rsi", n)
        if k not in self._cache:
            d = np.diff(self.c, prepend=self.c[0])
            g = rma(np.maximum(d, 0), n)
            p = rma(np.maximum(-d, 0), n)
            with np.errstate(divide="ignore", invalid="ignore"):
                self._cache[k] = np.where(p == 0, 100.0, 100 - 100 / (1 + g / p))
        return self._cache[k]

    def _diario(self):
        """Máximo, mínimo, cierre y apertura del día UTC anterior (completo) y apertura del día."""
        dias = self.dia
        unicos, ini = np.unique(dias, return_index=True)
        fin = np.append(ini[1:], self.n)
        dh = np.array([self.h[a:b].max() for a, b in zip(ini, fin)])
        dl = np.array([self.l[a:b].min() for a, b in zip(ini, fin)])
        dc = np.array([self.c[b - 1] for b in fin])
        do = np.array([self.o[a] for a in ini])
        pos = np.searchsorted(unicos, dias)
        self.d_open = do[pos]
        self.pd_h = np.where(pos > 0, dh[np.maximum(pos - 1, 0)], np.nan)
        self.pd_l = np.where(pos > 0, dl[np.maximum(pos - 1, 0)], np.nan)
        self.pd_c = np.where(pos > 0, dc[np.maximum(pos - 1, 0)], np.nan)

    def _contexto(self):
        """Como el script: cierre de la vela 4h ANTERIOR a la que contiene la vela 1h, frente a su EMA 50."""
        b4 = self.t // H4
        unicos, ini = np.unique(b4, return_index=True)
        fin = np.append(ini[1:], self.n)
        c4 = np.array([self.c[b - 1] for b in fin])
        e4 = ema(c4, 50)
        pos = np.searchsorted(unicos, b4) - 1
        ok = pos >= 0
        self.ctx_alcista = np.zeros(self.n, bool)
        self.ctx_bajista = np.zeros(self.n, bool)
        p = np.maximum(pos, 0)
        self.ctx_alcista = ok & (c4[p] > e4[p])
        self.ctx_bajista = ok & (c4[p] < e4[p])


# ------------------------------------------------------------------ ideas (familias)
# Cada idea devuelve (señal_compra, señal_venta) como arrays booleanos al cierre de la vela.

def _sym(cond_l, cond_s):
    return np.nan_to_num(cond_l).astype(bool), np.nan_to_num(cond_s).astype(bool)


def i_cruce_ema(d, f, s):
    a, b = d.ema(f), d.ema(s)
    return _sym(cruza_arriba(a, b), cruza_abajo(a, b))


def i_precio_ema(d, n):
    e = d.ema(n)
    return _sym(cruza_arriba(d.c, e), cruza_abajo(d.c, e))


def i_macd(d, f, s, g=9):
    m = ema(d.c, f) - ema(d.c, s)
    m = np.nan_to_num(m)
    sg = ema(m, g)
    hst = m - sg
    z = np.zeros(d.n)
    return _sym(cruza_arriba(hst, z), cruza_abajo(hst, z))


def _dmi(d, n):
    up = d.h - prev(d.h)
    dn = prev(d.l) - d.l
    pdm = np.where((up > dn) & (up > 0), up, 0.0)
    mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    atr = rma(d.tr, n)
    pdi = 100 * rma(pdm, n) / atr
    mdi = 100 * rma(mdm, n) / atr
    dx = 100 * abs(pdi - mdi) / np.maximum(pdi + mdi, 1e-12)
    adx = rma(np.nan_to_num(dx), n)
    return pdi, mdi, adx


def i_adx(d, n, u):
    pdi, mdi, adx = _dmi(d, n)
    return _sym(cruza_arriba(pdi, mdi) & (adx > u), cruza_abajo(pdi, mdi) & (adx > u))


def i_rsi50(d, n):
    r = d.rsi(n)
    z = np.full(d.n, 50.0)
    return _sym(cruza_arriba(r, z), cruza_abajo(r, z))


def i_roc(d, n, u):
    roc = (d.c / prev(d.c, n) - 1) * 100
    return _sym(cruza_arriba(roc, np.full(d.n, u)), cruza_abajo(roc, np.full(d.n, -u)))


def _estoc(d, n):
    hh, ll = rolling_max(d.h, n), rolling_min(d.l, n)
    k = 100 * (d.c - ll) / np.maximum(hh - ll, 1e-12)
    return sma(np.nan_to_num(k, nan=50), 3)


def i_estoc50(d, n):
    k = _estoc(d, n)
    z = np.full(d.n, 50.0)
    return _sym(cruza_arriba(k, z), cruza_abajo(k, z))


def i_rsi_extremo(d, n, lv):
    r = d.rsi(n)
    return _sym(cruza_arriba(r, np.full(d.n, lv)), cruza_abajo(r, np.full(d.n, 100 - lv)))


def i_bb_rebote(d, n, k):
    m, s = sma(d.c, n), rolling_std(d.c, n)
    return _sym(cruza_arriba(d.c, m - k * s), cruza_abajo(d.c, m + k * s))


def i_williams(d, n, lv):
    hh, ll = rolling_max(d.h, n), rolling_min(d.l, n)
    w = -100 * (hh - d.c) / np.maximum(hh - ll, 1e-12)
    return _sym(cruza_arriba(w, np.full(d.n, lv)), cruza_abajo(w, np.full(d.n, -100 - lv)))


def i_cci(d, n, lv):
    tp = (d.h + d.l + d.c) / 3
    m = sma(tp, n)
    from numpy.lib.stride_tricks import sliding_window_view
    md = np.full(d.n, np.nan)
    w = sliding_window_view(tp, n)
    md[n - 1:] = np.abs(w - w.mean(axis=1, keepdims=True)).mean(axis=1)
    cci = (tp - m) / np.maximum(0.015 * md, 1e-12)
    return _sym(cruza_arriba(cci, np.full(d.n, -lv)), cruza_abajo(cci, np.full(d.n, lv)))


def i_zscore(d, n, k):
    z = (d.c - sma(d.c, n)) / np.maximum(rolling_std(d.c, n), 1e-12)
    return _sym(cruza_arriba(z, np.full(d.n, -k)), cruza_abajo(z, np.full(d.n, k)))


def i_donchian(d, n):
    hh, ll = prev(rolling_max(d.h, n)), prev(rolling_min(d.l, n))
    return _sym(d.c > hh, d.c < ll)


def i_dia_anterior(d, colchon):
    b = colchon * d.atr
    return _sym(cruza_arriba(d.c, d.pd_h + b), cruza_abajo(d.c, d.pd_l - b))


def i_keltner(d, n, k):
    e = d.ema(n)
    return _sym(cruza_arriba(d.c, e + k * d.atr), cruza_abajo(d.c, e - k * d.atr))


def i_squeeze(d, n, pctl):
    m, s = sma(d.c, n), rolling_std(d.c, n)
    ancho = 4 * s / m
    bajo = prev(ancho) <= prev(rolling_min(ancho, 100) * (1 + pctl))
    return _sym(bajo & (d.c > m + 2 * s), bajo & (d.c < m - 2 * s))


def i_expansion(d, mult):
    rango = d.h - d.l
    grande = rango > mult * prev(d.atr)
    pos = (d.c - d.l) / np.maximum(rango, 1e-12)
    return _sym(grande & (pos > 0.75), grande & (pos < 0.25))


def i_volumen(d, n, m):
    vm = prev(sma(d.v, n))
    pico = d.v > m * vm
    return _sym(pico & (d.c > d.o), pico & (d.c < d.o))


def i_obv(d, n):
    obv = np.cumsum(np.sign(np.diff(d.c, prepend=d.c[0])) * d.v)
    e = ema(obv, n)
    return _sym(cruza_arriba(obv, e), cruza_abajo(obv, e))


def i_elder(d, n):
    e = d.ema(n)
    sube = e > prev(e)
    bull, bear = d.h - e, d.l - e
    z = np.zeros(d.n)
    return _sym(sube & cruza_arriba(bear, z), (~sube) & cruza_abajo(bull, z))


def i_envolvente(d, cuerpo):
    po, pc = prev(d.o), prev(d.c)
    body = abs(d.c - d.o)
    gr = body >= cuerpo * d.atr
    l = (pc < po) & (d.c > d.o) & (d.c >= po) & (d.o <= pc) & gr
    s = (pc > po) & (d.c < d.o) & (d.c <= po) & (d.o >= pc) & gr
    return _sym(l, s)


def i_martillo(d, m):
    body = np.maximum(abs(d.c - d.o), 1e-12)
    inf = np.minimum(d.o, d.c) - d.l
    sup = d.h - np.maximum(d.o, d.c)
    return _sym((inf > m * body) & (sup < body), (sup > m * body) & (inf < body))


def i_interior(d, _x=0):
    madre_h, madre_l = prev(d.h, 2), prev(d.l, 2)
    dentro = (prev(d.h) <= madre_h) & (prev(d.l) >= madre_l)
    return _sym(dentro & (d.c > madre_h), dentro & (d.c < madre_l))


def i_tres_dentro(d, _x=0):
    o1, c1, o2, c2 = prev(d.o, 2), prev(d.c, 2), prev(d.o), prev(d.c)
    harami_l = (c1 < o1) & (c2 > o2) & (c2 < o1) & (o2 > c1)
    harami_s = (c1 > o1) & (c2 < o2) & (c2 > o1) & (o2 < c1)
    return _sym(harami_l & (d.c > o1), harami_s & (d.c < o1))


def i_rachas(d, k):
    sube = (d.c > prev(d.c)).astype(int)
    baja = (d.c < prev(d.c)).astype(int)
    def racha(x):
        r = np.zeros(d.n)
        for j in range(1, d.n):
            r[j] = r[j - 1] + 1 if x[j] else 0
        return r
    return _sym(racha(baja) == k, racha(sube) == k)   # reversión tras k velas seguidas


def i_asia(d, fin):
    """Rango 00-07 UTC (sesión asiática); ruptura entre las 08 UTC y la hora `fin` UTC."""
    asia = (d.hora_utc < 8)
    ah = np.full(d.n, np.nan)
    al = np.full(d.n, np.nan)
    cur_h = cur_l = np.nan
    for j in range(d.n):
        if d.hora_utc[j] == 0:
            cur_h, cur_l = d.h[j], d.l[j]
        elif asia[j]:
            cur_h, cur_l = max(cur_h, d.h[j]), min(cur_l, d.l[j])
        ah[j], al[j] = cur_h, cur_l
    ventana = (d.hora_utc >= 8) & (d.hora_utc < fin)
    return _sym(ventana & cruza_arriba(d.c, ah), ventana & cruza_abajo(d.c, al))


def i_apertura_dia(d, hora):
    """A la hora UTC dada, seguir el sentido del día: por encima de la apertura, compra."""
    en = d.hora_utc == hora
    return _sym(en & (d.c > d.d_open), en & (d.c < d.d_open))


def _pivotes(d):
    p = (d.pd_h + d.pd_l + d.pd_c) / 3
    return p, 2 * p - d.pd_h, 2 * p - d.pd_l, p - (d.pd_h - d.pd_l), p + (d.pd_h - d.pd_l)


def i_pivote_rebote(d, nivel):
    p, s1, r1, s2, r2 = _pivotes(d)
    s, r = (s1, r1) if nivel == 1 else (s2, r2)
    return _sym((d.l <= s) & (d.c > s), (d.h >= r) & (d.c < r))


def i_pivote_ruptura(d, nivel):
    p, s1, r1, s2, r2 = _pivotes(d)
    s, r = (s1, r1) if nivel == 1 else (s2, r2)
    return _sym(cruza_arriba(d.c, r), cruza_abajo(d.c, s))


def i_hora(d, h):
    """Calendario: entrar a la hora h de Madrid (al cierre de la vela que acaba a esa hora)."""
    en = d.hora_md == (h - 1) % 24
    return _sym(en, en)


def i_dia_semana(d, w):
    en = (d.dia_sem == w) & (d.hora_md == 0)
    return _sym(en, en)


IDEAS = [
    # (familia, nombre, función, rejilla de parámetros)
    ("Tendencia", "cruce_ema", i_cruce_ema, [(f, s) for f in (5, 9, 12, 20) for s in (21, 50, 100, 200) if f < s]),
    ("Tendencia", "precio_ema", i_precio_ema, [(n,) for n in (20, 50, 100, 200)]),
    ("Tendencia", "macd", i_macd, [(f, s) for f in (8, 12, 16) for s in (21, 26, 34)]),
    ("Tendencia", "adx_di", i_adx, [(n, u) for n in (10, 14, 20) for u in (20, 25)]),
    ("Momentum", "rsi_50", i_rsi50, [(n,) for n in (7, 14, 21)]),
    ("Momentum", "roc", i_roc, [(n, u) for n in (6, 12, 24) for u in (1.0, 2.0, 3.0)]),
    ("Momentum", "estocastico_50", i_estoc50, [(n,) for n in (9, 14, 21)]),
    ("Sobrecompra/sobreventa", "rsi_extremo", i_rsi_extremo, [(n, lv) for n in (2, 7, 14) for lv in (10, 20, 30)]),
    ("Sobrecompra/sobreventa", "bollinger_rebote", i_bb_rebote, [(n, k) for n in (20, 30, 50) for k in (2.0, 2.5, 3.0)]),
    ("Sobrecompra/sobreventa", "williams_r", i_williams, [(n, lv) for n in (14, 28) for lv in (-80, -90)]),
    ("Sobrecompra/sobreventa", "cci", i_cci, [(n, lv) for n in (14, 20, 40) for lv in (100, 150, 200)]),
    ("Rupturas", "donchian", i_donchian, [(n,) for n in (10, 20, 30, 40, 55)]),
    ("Rupturas", "dia_anterior", i_dia_anterior, [(b,) for b in (0.0, 0.25, 0.5)]),
    ("Volatilidad y canales", "keltner", i_keltner, [(n, k) for n in (20, 50) for k in (1.5, 2.0, 2.5)]),
    ("Volatilidad y canales", "squeeze", i_squeeze, [(n, p) for n in (20, 40) for p in (0.1, 0.25)]),
    ("Volatilidad y canales", "vela_expansion", i_expansion, [(m,) for m in (1.5, 2.0, 2.5)]),
    ("Volumen", "pico_volumen", i_volumen, [(n, m) for n in (20, 50) for m in (2.0, 3.0)]),
    ("Volumen", "obv", i_obv, [(n,) for n in (20, 50)]),
    ("Fuerza", "elder_bull_bear", i_elder, [(n,) for n in (13, 21, 34)]),
    ("Patrones de velas", "envolvente", i_envolvente, [(b,) for b in (0.0, 0.5, 1.0)]),
    ("Patrones de velas", "martillo", i_martillo, [(m,) for m in (2.0, 3.0)]),
    ("Patrones de velas", "vela_interior", i_interior, [(0,)]),
    ("Patrones de velas", "tres_dentro", i_tres_dentro, [(0,)]),
    ("Estructura de sesión", "rango_asia", i_asia, [(f,) for f in (12, 16, 20)]),
    ("Estructura de sesión", "sentido_del_dia", i_apertura_dia, [(h,) for h in (8, 12, 14, 16, 20)]),
    ("Pivotes", "pivote_rebote", i_pivote_rebote, [(1,), (2,)]),
    ("Pivotes", "pivote_ruptura", i_pivote_ruptura, [(1,), (2,)]),
    ("Estadística", "zscore", i_zscore, [(n, k) for n in (20, 50) for k in (2.0, 2.5)]),
    ("Estadística", "rachas", i_rachas, [(k,) for k in (3, 4, 5)]),
    ("Calendario", "hora_madrid", i_hora, [(h,) for h in range(0, 24, 2)]),
    ("Calendario", "dia_semana", i_dia_semana, [(w,) for w in range(7)]),
]
FUNC = {nombre: f for _, nombre, f, _ in IDEAS}
FAMILIA = {nombre: fam for fam, nombre, _, _ in IDEAS}
SIN_VECINOS = {"sentido_del_dia", "vela_interior", "tres_dentro", "hora_madrid", "dia_semana", "pivote_rebote", "pivote_ruptura"}


# ------------------------------------------------------------------ resultados de cada entrada posible

def resultados(d, lado, k, r):
    """Para cada vela de señal i (entrada en la apertura de i+1): (R neto, índice de la vela de salida)."""
    n = d.n
    R = np.full(n, np.nan)
    X = np.full(n, -1, dtype=np.int64)
    e = np.arange(n) + 1
    ok = (e + TOPE <= n) & np.isfinite(d.atr)
    e = e[ok]
    i = e - 1
    ent = d.o[e]
    D = k * d.atr[i]
    signo = 1 if lado == "L" else -1
    stop = ent - signo * D
    obj = ent + signo * r * D
    res = np.full(len(e), np.nan)
    sal = np.full(len(e), -1, dtype=np.int64)
    vivo = np.ones(len(e), bool)
    for m in range(TOPE):
        b = e + m
        if signo == 1:
            ts, to = d.l[b] <= stop, d.h[b] >= obj
        else:
            ts, to = d.h[b] >= stop, d.l[b] <= obj
        hs = vivo & ts
        res[hs], sal[hs] = -1.0, b[hs]
        vivo &= ~hs
        ho = vivo & to
        res[ho], sal[ho] = r, b[ho]
        vivo &= ~ho
    b = e + TOPE - 1
    res[vivo] = signo * (d.c[b[vivo]] - ent[vivo]) / D[vivo]
    sal[vivo] = b[vivo]
    res -= COSTE / 100 * ent / D
    R[i], X[i] = res, sal
    return R, X


def operar(senal, R, X):
    """Operaciones sin solaparse: (índices de señal, R)."""
    idx = np.flatnonzero(senal & np.isfinite(R))
    idx = idx[idx >= CALENTAMIENTO]
    tomadas = []
    p = 0
    while p < len(idx):
        i = idx[p]
        tomadas.append(i)
        p = np.searchsorted(idx, X[i], side="left") if X[i] > i else p + 1
    tomadas = np.array(tomadas, dtype=np.int64)
    return tomadas, R[tomadas] if len(tomadas) else np.array([])


def caida_max(rs):
    if len(rs) == 0:
        return 0.0
    eq = np.cumsum(rs)
    return float(np.max(np.maximum.accumulate(np.maximum(eq, 0)) - eq))


def metricas(ts, rs):
    n = len(rs)
    if n == 0:
        return {"n": 0, "media": 0.0, "total": 0.0, "caida": 0.0, "ratio": 0.0, "aciertos": 0.0, "pf": 0.0}
    o = np.argsort(ts, kind="stable")
    rs = rs[o]
    dd = caida_max(rs)
    g, p = rs[rs > 0].sum(), -rs[rs < 0].sum()
    tot = float(rs.sum())
    return {"n": int(n), "media": float(rs.mean()), "total": tot, "caida": dd,
            "ratio": tot / dd if dd > 0 else (tot if tot > 0 else 0.0),
            "aciertos": float((rs > 0).mean() * 100), "pf": float(g / p) if p > 0 else 99.0}


# ------------------------------------------------------------------ motor

class Motor:
    def __init__(self, carpeta):
        self.d = {}
        for m in MONEDAS:
            with open(os.path.join(carpeta, "%s-1h.json" % m)) as fh:
                self.d[m] = Datos(json.load(fh))
        self._res = {}
        self._sen = {}

    def res(self, m, lado, k, r):
        key = (m, lado, round(k, 4), round(r, 4))
        if key not in self._res:
            if len(self._res) > 400:
                self._res.clear()
            self._res[key] = resultados(self.d[m], lado, k, r)
        return self._res[key]

    def senal(self, m, idea, params, lado, filtro, guardar=True):
        key = (m, idea, params)
        if key in self._sen:
            sl, ss = self._sen[key]
        else:
            sl, ss = FUNC[idea](self.d[m], *params)
            if guardar:
                self._sen[key] = (sl, ss)
        d = self.d[m]
        s = sl if lado == "L" else ss
        if filtro == "contexto4h":
            s = s & (d.ctx_alcista if lado == "L" else d.ctx_bajista)
        elif filtro == "ema200":
            e = d.ema(200)
            s = s & ((d.c > e) if lado == "L" else (d.c < e))
        return s

    def probar(self, idea, params, lado, filtro, k, r, guardar=True):
        """Operaciones de las 5 monedas: lista de (moneda, tiempo de entrada, R)."""
        mon, ts, rs = [], [], []
        for m in MONEDAS:
            s = self.senal(m, idea, params, lado, filtro, guardar)
            R, X = self.res(m, lado, k, r)
            idx, rr = operar(s, R, X)
            mon += [m] * len(idx)
            ts.append(self.d[m].t[idx] + H1 if len(idx) else np.array([], dtype=np.int64))
            rs.append(rr)
        return np.array(mon), np.concatenate(ts), np.concatenate(rs)


def partir(mon, ts, rs):
    a = ts < CORTE
    return (mon[a], ts[a], rs[a]), (mon[~a], ts[~a], rs[~a])


def montecarlo(rs, vueltas=10000, semilla=7):
    """10.000 vueltas sacando operaciones al azar con reposición: % ganadoras y caída del peor 5 %."""
    rng = np.random.default_rng(semilla)
    n = len(rs)
    tot = np.empty(vueltas)
    dds = np.empty(vueltas)
    for b in range(0, vueltas, 1000):
        mtx = rs[rng.integers(0, n, size=(1000, n))]
        eq = np.cumsum(mtx, axis=1)
        pk = np.maximum.accumulate(np.maximum(eq, 0), axis=1)
        tot[b:b + 1000] = eq[:, -1]
        dds[b:b + 1000] = (pk - eq).max(axis=1)
    return float((tot > 0).mean() * 100), float(np.percentile(dds, 95))


def vecino(params, k, r, rng):
    """Parámetros al ±20 % (enteros redondeados; signo y tipo conservados)."""
    nuevos = []
    for p in params:
        if isinstance(p, int) and not isinstance(p, bool):
            q = int(round(p * rng.uniform(0.8, 1.2)))
            nuevos.append(max(2, q) if p >= 2 else q)
        else:
            nuevos.append(round(p * rng.uniform(0.8, 1.2), 3))
    return tuple(nuevos), round(k * rng.uniform(0.8, 1.2), 3), round(r * rng.uniform(0.8, 1.2), 3)


def nombre(e):
    lado = "COMPRA" if e["lado"] == "L" else "VENTA"
    p = ",".join(str(x) for x in e["params"])
    return "%s(%s) %s · filtro %s · stop %g ATR · objetivo %g R" % (e["idea"], p, lado, e["filtro"], e["k"], e["r"])


def main(carpeta, salida):
    os.makedirs(salida, exist_ok=True)
    mt = Motor(carpeta)
    # ---------------- paso 1: todas las estrategias, solo con los datos de búsqueda (antes del corte)
    todas = []
    sid = 0
    for fam, idea, _, rejilla in IDEAS:
        for params in rejilla:
            for lado, filtro, k, r in itertools.product("LS", FILTROS, STOPS, OBJETIVOS):
                sid += 1
                mon, ts, rs = mt.probar(idea, params, lado, filtro, k, r)
                (_, ti, ri), _ = partir(mon, ts, rs)
                met = metricas(ti, ri)
                todas.append({"id": sid, "familia": fam, "idea": idea, "params": params, "lado": lado,
                              "filtro": filtro, "k": k, "r": r, **{"b_" + a: b for a, b in met.items()}})
        print("paso 1:", idea, sid, flush=True)
    ideas_base = sum(len(rej) for _, _, _, rej in IDEAS)
    ganadoras = [e for e in todas if e["b_n"] > 0 and e["b_media"] > 0]
    con100 = [e for e in ganadoras if e["b_n"] >= 100]

    # ---------------- paso 2a: Monte Carlo a las ganadoras con 100+ operaciones
    pasa_mc = []
    for e in con100:
        mon, ts, rs = mt.probar(e["idea"], e["params"], e["lado"], e["filtro"], e["k"], e["r"])
        (_, ti, ri), _ = partir(mon, ts, rs)
        ri = ri[np.argsort(ti, kind="stable")]
        pct_gana, dd95 = montecarlo(ri, vueltas=10000)
        e["mc_pct"], e["mc_caida95"] = pct_gana, dd95
        if pct_gana >= 95:
            pasa_mc.append(e)
    # quitar casi duplicados: la mejor por idea + dirección + filtro
    mejor = {}
    for e in pasa_mc:
        key = (e["idea"], e["lado"], e["filtro"])
        if key not in mejor or e["b_ratio"] > mejor[key]["b_ratio"]:
            mejor[key] = e
    unicas = sorted(mejor.values(), key=lambda e: -e["b_ratio"])

    # ---------------- paso 2b: permutación de parámetros (±20 %), costes al doble
    rng = np.random.default_rng(11)
    estables = []
    candidatos = unicas[:60]
    for e in candidatos:
        medias = []
        for _ in range(150):
            if e["idea"] in SIN_VECINOS:
                p = e["params"]
                _, k, r = vecino(e["params"], e["k"], e["r"], rng)
            else:
                p, k, r = vecino(e["params"], e["k"], e["r"], rng)
            mon, ts, rs = mt.probar(e["idea"], p, e["lado"], e["filtro"], k, r, guardar=False)
            (_, ti, ri), _ = partir(mon, ts, rs)
            medias.append(float(ri.mean()) if len(ri) else 0.0)
        medias = np.array(medias)
        e["vec_pct_gana"] = float((medias > 0).mean() * 100)
        e["vec_mediana"] = float(np.median(medias))
        e["vec_p10"] = float(np.percentile(medias, 10))
        # costes al doble: restar otra vez el coste de cada operación
        mon, ts, rs = mt.probar(e["idea"], e["params"], e["lado"], e["filtro"], e["k"], e["r"])
        (mi, ti, ri), _ = partir(mon, ts, rs)
        idxs = [np.searchsorted(mt.d[m].t, t - H1) for m, t in zip(mi, ti)]
        extra = np.array([COSTE / 100 * mt.d[m].o[i + 1] / (e["k"] * mt.d[m].atr[i]) for m, i in zip(mi, idxs)])
        e["coste_doble_media"] = float((ri - extra).mean()) if len(ri) else 0.0
        e["estable"] = e["vec_pct_gana"] >= 80 and e["coste_doble_media"] > 0
        if e["estable"]:
            estables.append(e)
    # finalistas: 10 con más R ganado por cada R de caída, una por idea
    finalistas, vistas = [], set()
    for e in sorted(estables, key=lambda e: -e["b_ratio"]):
        if e["idea"] in vistas:
            continue
        vistas.add(e["idea"])
        finalistas.append(e)
        if len(finalistas) == 10:
            break

    # ---------------- paso 3: examen fuera de muestra (último año, no visto)
    def examen(e):
        mon, ts, rs = mt.probar(e["idea"], e["params"], e["lado"], e["filtro"], e["k"], e["r"])
        _, (mo, to, ro) = partir(mon, ts, rs)
        met = metricas(to, ro)
        e.update({"x_" + a: b for a, b in met.items()})
        e["x_por_moneda"] = {m: round(float(ro[mo == m].mean()), 3) if (mo == m).any() else None
                             for m in MONEDAS}
        (mi, ti, ri), _ = partir(mon, ts, rs)
        e["b_por_moneda"] = {m: round(float(ri[mi == m].mean()), 3) if (mi == m).any() else None
                             for m in MONEDAS}
        return e

    for e in finalistas:
        examen(e)
    # ¿cuántas de las ganadoras del paso 1 siguen ganando el último año? (control de la búsqueda)
    muestra = [examen(dict(e)) for e in rng.choice(np.array(ganadoras, dtype=object),
                                                   size=min(400, len(ganadoras)), replace=False)]
    siguen = sum(1 for e in muestra if e["x_n"] > 0 and e["x_media"] > 0)
    # referencia: lo más parecido a tu regla actual (ruptura 20 + contexto 4h) con el mismo motor
    refs = []
    for lado in "LS":
        e = {"id": 0, "familia": "Rupturas", "idea": "donchian", "params": (20,), "lado": lado,
             "filtro": "contexto4h", "k": 2.0, "r": 2.0}
        mon, ts, rs = mt.probar("donchian", (20,), lado, "contexto4h", 2.0, 2.0)
        (_, ti, ri), _ = partir(mon, ts, rs)
        e.update({"b_" + a: b for a, b in metricas(ti, ri).items()})
        refs.append(examen(e))

    resumen = {
        "ideas_base": ideas_base, "familias": len({f for f, _, _, _ in IDEAS}), "estrategias": len(todas),
        "ganadoras_busqueda": len(ganadoras), "con_100_ops": len(con100), "pasan_montecarlo": len(pasa_mc),
        "unicas_tras_montecarlo": len(unicas), "probadas_vecinos": len(candidatos), "estables": len(estables),
        "finalistas": len(finalistas), "muestra_control": len(muestra), "muestra_siguen_ganando": siguen,
        "corte": "2025-12-01", "datos_desde": datetime.fromtimestamp(int(mt.d["BTC"].t[0]), MADRID).isoformat(),
        "datos_hasta": datetime.fromtimestamp(int(mt.d["BTC"].t[-1]), MADRID).isoformat(),
    }
    fams = {}
    for e in todas:
        f = fams.setdefault(e["familia"], {"total": 0, "ganan": 0})
        f["total"] += 1
        f["ganan"] += int(e["b_n"] > 0 and e["b_media"] > 0)
    resumen["por_familia"] = fams

    def limpio(e):
        return {a: (list(b) if isinstance(b, tuple) else b) for a, b in e.items()}
    with open(os.path.join(salida, "resultado.json"), "w") as fh:
        json.dump({"resumen": resumen, "finalistas": [limpio(e) for e in finalistas],
                   "referencia_regla_actual": [limpio(e) for e in refs],
                   "estables": [limpio(e) for e in estables],
                   "top_montecarlo": [limpio(e) for e in unicas[:60]]}, fh, indent=1, ensure_ascii=False)
    with open(os.path.join(salida, "todas.csv"), "w") as fh:
        cols = ["id", "familia", "idea", "params", "lado", "filtro", "k", "r", "b_n", "b_media", "b_total",
                "b_caida", "b_ratio", "b_aciertos", "b_pf"]
        fh.write(";".join(cols) + "\n")
        for e in todas:
            fh.write(";".join(str(e[c]) if not isinstance(e[c], float) else "%.4f" % e[c] for c in cols) + "\n")
    print(json.dumps(resumen, indent=1, ensure_ascii=False))
    for e in finalistas:
        print("%-70s búsqueda n=%d media=%+.3f ratio=%.2f | examen n=%d media=%+.3f total=%+.1f" % (
            nombre(e), e["b_n"], e["b_media"], e["b_ratio"], e["x_n"], e["x_media"], e["x_total"]))
    for e in refs:
        print("REF", nombre(e), "búsqueda %+.3f (%d) | examen %+.3f (%d)" % (e["b_media"], e["b_n"], e["x_media"], e["x_n"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
