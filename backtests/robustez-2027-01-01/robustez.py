"""Pruebas de fiabilidad de la regla «ruptura 20 + contexto 4h» (como StrategyQuant / Build Alpha, pero abiertas):
rejilla de ajustes vecinos, probabilidad de sobreajuste (PBO, CSCV), Sharpe deflactado (DSR),
Montecarlo de caídas y elección año a año. Solo lectura del código congelado."""
import itertools, json, math, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy.stats import norm, skew, kurtosis
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cuaderno-2027", "congelado")
sys.path.insert(0, R)
import cripto, pro
DATOS = sys.argv[1]
MONEDAS = ["BTC", "ETH", "SOL", "DOGE", "XLM"]
REJ = list(itertools.product([10, 15, 20, 25, 30, 40, 50], [5, 7, 10, 14, 20], [30, 50, 100]))
ELEGIDA = (20, 10, 50)

def velas(m):
    df = pd.read_feather(os.path.join(DATOS, m + "_USD-1h.feather"))
    return [{"t": int(r.date.timestamp()), "o": r.open, "h": r.high, "l": r.low, "c": r.close, "v": r.volume} for r in df.itertuples()]

def trabajo(args):
    m, (nr, ns, ne) = args
    v1 = velas(m); v4 = cripto.agrupar_4h(v1); at = pro.atr(v1)
    co = dict(cripto.fugas_de(m)); co = {"spread": co["spread"], "desliz": co["desliz"] / 100.0}
    out = []
    for s in cripto.senales(v1, v4, n_ruptura=nr, n_stop=ns, n_ema=ne):
        j = s["j"]; largo = s["lado"] == "COMPRA"
        if j + 1 >= len(v1): continue
        e0 = v1[j + 1]["o"]
        if not (s["zona"][0] <= e0 <= s["zona"][1]) or ((e0 <= s["stop"]) if largo else (e0 >= s["stop"])): continue
        r = pro.simular(v1, s, at, "base", co)
        if r: out.append((v1[r[1]]["t"] // 86400, r[0]))
    return (m, (nr, ns, ne), out)

if __name__ == "__main__":
    with Pool(int(os.environ.get("HILOS", "4"))) as p:
        res = p.map(trabajo, [(m, g) for g in REJ for m in MONEDAS], chunksize=1)
    d0 = pd.Timestamp("2020-01-01", tz="UTC").timestamp() // 86400; d1 = pd.Timestamp("2027-01-01", tz="UTC").timestamp() // 86400
    dias = np.arange(d0, d1); M = np.zeros((len(dias), len(REJ))); ops = {g: [] for g in REJ}
    for m, g, out in res:
        k = REJ.index(g)
        for d, r in out:
            if d0 <= d < d1: M[int(d - d0), k] += 0.01 * r; ops[g].append((d, r))
    sr = M.mean(0) / M.std(0)                       # Sharpe diario de cada ajuste
    ke = REJ.index(ELEGIDA); x = M[:, ke]
    # Sharpe deflactado (Bailey y López de Prado 2014)
    def dsr(n):
        g = 0.5772156649; v = sr.var(ddof=1)
        sr0 = math.sqrt(v) * ((1 - g) * norm.ppf(1 - 1 / n) + g * norm.ppf(1 - 1 / (n * math.e)))
        T = len(x); s = sr[ke]; sk = skew(x); ku = kurtosis(x, fisher=False)
        return float(norm.cdf((s - sr0) * math.sqrt(T - 1) / math.sqrt(1 - sk * s + (ku - 1) / 4 * s * s))), sr0
    # PBO por CSCV (Bailey, Borwein, López de Prado y Zhu 2017), 16 bloques
    B = 16; bl = np.array_split(np.arange(len(dias)), B); logits = []
    for comb in itertools.combinations(range(B), B // 2):
        ins = np.concatenate([bl[i] for i in comb]); oos = np.concatenate([bl[i] for i in range(B) if i not in comb])
        si = M[ins].mean(0) / M[ins].std(0); so = M[oos].mean(0) / M[oos].std(0)
        mejor = int(np.argmax(si)); w = (so < so[mejor]).sum() + 0.5 * (so == so[mejor]).sum() - 0.5
        w = min(max(w / len(REJ), 1e-6), 1 - 1e-6); logits.append(math.log(w / (1 - w)))
    pbo = float(np.mean(np.array(logits) <= 0))
    # Montecarlo: orden de las operaciones al azar (5000 veces), caída máxima en R
    rs = np.array([r for _, r in sorted(ops[ELEGIDA])]); rng = np.random.default_rng(7); cds = []
    for _ in range(5000):
        c = np.cumsum(rng.permutation(rs)); cds.append(float((np.maximum.accumulate(np.maximum(c, 0)) - c).max()))
    c = np.cumsum(rs); cd_real = float((np.maximum.accumulate(np.maximum(c, 0)) - c).max())
    # Elección año a año: el mejor ajuste de los 2 años anteriores, probado en el año siguiente
    an = pd.to_datetime(dias * 86400, unit="s").year.values; wf = []
    for y in range(2022, 2027):
        tr = (an >= y - 2) & (an < y); te = an == y
        k = int(np.argmax(M[tr].mean(0) / M[tr].std(0)))
        wf.append({"anio": y, "elegido_por_datos": REJ[k], "R_elegido": round(float(M[te, k].sum() * 100), 1),
                   "R_20_10_50": round(float(M[te, ke].sum() * 100), 1), "R_mediana_rejilla": round(float(np.median(M[te].sum(0)) * 100), 1)})
    orden = np.argsort(-sr); rango = int(np.where(orden == ke)[0][0]) + 1
    sal = {"ajustes": len(REJ), "dias": len(dias), "operaciones_elegida": len(rs), "R_total_elegida": round(float(rs.sum()), 1),
           "sharpe_anual_elegida": round(float(sr[ke] * math.sqrt(365)), 2), "puesto_elegida": rango,
           "ajustes_con_R_positivo_%": round(100 * float((M.sum(0) > 0).mean()), 1),
           "sharpe_anual_mediana": round(float(np.median(sr) * math.sqrt(365)), 2),
           "PBO": round(pbo, 3), "DSR_N105": round(dsr(len(REJ))[0], 4), "DSR_N1000": round(dsr(1000)[0], 4),
           "caida_R_real": round(cd_real, 1), "caida_R_montecarlo_p50": round(float(np.percentile(cds, 50)), 1),
           "caida_R_montecarlo_p95": round(float(np.percentile(cds, 95)), 1), "caida_R_montecarlo_p99": round(float(np.percentile(cds, 99)), 1),
           "ano_a_ano": wf}
    json.dump(sal, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in sal.items() if k != "ano_a_ano"}, ensure_ascii=False))
    for f in wf: print(f)
