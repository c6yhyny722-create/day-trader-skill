"""Pruebas de fiabilidad (PBO, Sharpe deflactado, Montecarlo, año a año) para las versiones del registro:
regla base, regla con calma y mitad y mitad. Una operación a la vez por moneda, como el cuaderno."""
import itertools, json, math, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy.stats import norm, skew, kurtosis
AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("RAIZ", os.path.join(AQUI, "..", ".."))
sys.path.insert(0, os.path.join(BASE, "backtests", "cuaderno-2027", "congelado"))
sys.path.insert(0, os.path.join(BASE, "backtests", "cuaderno-2027"))
import cripto, pro, expertos as ex
import apuntar as ap
DATOS = sys.argv[1]
MONEDAS = ["BTC", "ETH", "SOL", "DOGE", "XLM"]
REJ = list(itertools.product([10, 15, 20, 25, 30, 40, 50], [5, 7, 10, 14, 20], [30, 50, 100]))
ELEGIDA = (20, 10, 50)
D0 = int(pd.Timestamp("2020-01-01", tz="UTC").timestamp() // 86400); D1 = int(pd.Timestamp("2027-01-01", tz="UTC").timestamp() // 86400)

def velas(m):
    df = pd.read_feather(os.path.join(DATOS, m + "_USD-1h.feather"))
    return [{"t": int(r.date.timestamp()), "o": r.open, "h": r.high, "l": r.low, "c": r.close, "v": r.volume} for r in df.itertuples()]

def diarias(v1):
    d = {}
    for b in v1: d[b["t"] // 86400] = b["c"]      # último cierre de 1h del día UTC
    return d

def trabajo(args):
    m, (nr, ns, ne) = args
    v1 = velas(m); v4 = cripto.agrupar_4h(v1); at = pro.atr(v1)
    dd = [{"t": k * 86400, "c": c} for k, c in sorted(diarias(v1).items())]; vd = ex.vol_diaria(dd)
    co = dict(cripto.fugas_de(m)); co = {"spread": co["spread"], "desliz": co["desliz"] / 100.0}
    base, calma, libre_b, libre_c = [], [], -1, -1
    for s in cripto.senales(v1, v4, n_ruptura=nr, n_stop=ns, n_ema=ne):
        j = s["j"]; largo = s["lado"] == "COMPRA"
        if j + 1 >= len(v1): continue
        e0 = v1[j + 1]["o"]
        if not (s["zona"][0] <= e0 <= s["zona"][1]) or ((e0 <= s["stop"]) if largo else (e0 >= s["stop"])): continue
        vv = vd.get((v1[j]["t"] + 3600) // 86400 - 1); tranquila = vv is not None and vv[2] is True
        if j <= libre_b and (j <= libre_c or not tranquila): continue
        r = pro.simular(v1, s, at, "base", co)
        if not r: continue
        d = v1[r[1]]["t"] // 86400
        if j > libre_b: base.append((d, r[0])); libre_b = r[1]
        if tranquila and j > libre_c: calma.append((d, r[0])); libre_c = r[1]
    return (m, (nr, ns, ne), base, calma)

def sharpe(x): return x.mean() / x.std() if x.std() > 0 else 0.0

def pruebas(M, ke, nombre):
    sr = np.array([sharpe(M[:, k]) for k in range(M.shape[1])]); x = M[:, ke]
    def dsr(n):
        g = 0.5772156649; v = sr.var(ddof=1)
        sr0 = math.sqrt(v) * ((1 - g) * norm.ppf(1 - 1 / n) + g * norm.ppf(1 - 1 / (n * math.e)))
        s = sr[ke]; sk = skew(x); ku = kurtosis(x, fisher=False)
        return float(norm.cdf((s - sr0) * math.sqrt(len(x) - 1) / math.sqrt(1 - sk * s + (ku - 1) / 4 * s * s)))
    def psr(s0=0.0):
        s = sr[ke]; sk = skew(x); ku = kurtosis(x, fisher=False)
        return float(norm.cdf((s - s0) * math.sqrt(len(x) - 1) / math.sqrt(1 - sk * s + (ku - 1) / 4 * s * s)))
    B = 16; bl = np.array_split(np.arange(M.shape[0]), B); lg = []
    for comb in itertools.combinations(range(B), B // 2):
        ins = np.concatenate([bl[i] for i in comb]); oos = np.concatenate([bl[i] for i in range(B) if i not in comb])
        si = M[ins].mean(0) / M[ins].std(0); so = M[oos].mean(0) / M[oos].std(0)
        b = int(np.argmax(si)); w = ((so < so[b]).sum() + 0.5 * (so == so[b]).sum() - 0.5) / M.shape[1]
        w = min(max(w, 1e-6), 1 - 1e-6); lg.append(math.log(w / (1 - w)))
    eq = np.cumprod(1 + x); cd = float((1 - eq / np.maximum.accumulate(eq)).max())
    rng = np.random.default_rng(7); cds = []
    for _ in range(3000):
        e = np.cumprod(1 + rng.choice(x, len(x))); cds.append(float((1 - e / np.maximum.accumulate(e)).max()))
    an = pd.to_datetime((np.arange(D0, D1)) * 86400, unit="s").year.values; wf = []
    for y in range(2022, 2027):
        tr = (an >= y - 2) & (an < y); te = an == y; k = int(np.argmax(M[tr].mean(0) / M[tr].std(0)))
        wf.append([y, "%d/%d/%d" % REJ[k], round(100 * float(np.prod(1 + M[te, k]) - 1), 1),
                   round(100 * float(np.prod(1 + M[te, ke]) - 1), 1), round(100 * float(np.median(np.prod(1 + M[te], 0) - 1)), 1)])
    return {"version": nombre, "ganancia_total_%": round(100 * float(eq[-1] - 1), 1), "ganancia_anual_%": round(100 * float(eq[-1] ** (365 / len(x)) - 1), 1),
            "sharpe_anual": round(float(sr[ke] * math.sqrt(365)), 2), "sharpe_anual_mediana_rejilla": round(float(np.median(sr) * math.sqrt(365)), 2),
            "puesto": int(np.where(np.argsort(-sr) == ke)[0][0]) + 1, "ajustes_con_ganancia_%": round(100 * float((np.prod(1 + M, 0) > 1).mean()), 1),
            "PBO": round(float(np.mean(np.array(lg) <= 0)), 3), "PSR_contra_0": round(psr(), 4),
            "DSR_N105": round(dsr(105), 4), "DSR_N1000": round(dsr(1000), 4),
            "caida_max_%": round(100 * cd, 1), "caida_montecarlo_p95_%": round(100 * float(np.percentile(cds, 95)), 1), "ano_a_ano": wf}

if __name__ == "__main__":
    with Pool(int(os.environ.get("HILOS", "4"))) as p:
        res = p.map(trabajo, [(m, g) for g in REJ for m in MONEDAS], chunksize=1)
    n = D1 - D0; Mb = np.zeros((n, len(REJ))); Mc = np.zeros((n, len(REJ)))
    for m, g, base, calma in res:
        k = REJ.index(g)
        for d, r in base:
            if D0 <= d < D1: Mb[d - D0, k] += 0.01 * r
        for d, r in calma:
            if D0 <= d < D1: Mc[d - D0, k] += 0.01 * r
    series = {m: diarias(velas(m)) for m in MONEDAS}
    dias, g, _, _ = ap.pata2(series, D0 * 86400)
    ts = np.zeros(n)
    for d, x in zip(dias, g):
        if D0 <= d < D1: ts[d - D0] = x * ap.ESCALA
    Mm = 0.5 * Mc + 0.5 * ts[:, None]            # mitad y mitad: calma al 0,5 % + 0,5 x TSMOM
    ke = REJ.index(ELEGIDA)
    out = [pruebas(Mb, ke, "regla base (1 %)"), pruebas(Mc, ke, "regla con calma (1 %)"), pruebas(Mm, ke, "mitad y mitad")]
    tsr = ts.mean() / ts.std() * math.sqrt(365); eq = np.cumprod(1 + ts)
    out.append({"version": "TSMOM solo (sin rejilla)", "sharpe_anual": round(float(tsr), 2), "ganancia_anual_%": round(100 * float(eq[-1] ** (365 / n) - 1), 1),
                "caida_max_%": round(100 * float((1 - eq / np.maximum.accumulate(eq)).max()), 1)})
    json.dump(out, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    for o in out: print(json.dumps(o, ensure_ascii=False))
