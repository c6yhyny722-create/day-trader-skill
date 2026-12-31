import sys, json, zipfile, glob, os
import pandas as pd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cuaderno-2027", "congelado")
sys.path.insert(0, R)
import cripto, pro
S = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
z = zipfile.ZipFile(sorted(glob.glob(S + "/ud/backtest_results/*.zip"))[-1])
res = json.loads(z.read([n for n in z.namelist() if n.endswith(".json") and "config" not in n][0]))
ft = res["strategy"]["Ruptura20"]["trades"]
ini = pd.Timestamp("2023-06-01", tz="UTC").timestamp(); fin = pd.Timestamp("2026-12-31", tz="UTC").timestamp()
tot = {"coinciden": 0, "solo_nuestro": 0, "solo_freqtrade": 0, "misma_salida": 0}
filas = []
for m in ["BTC", "ETH", "SOL", "DOGE", "XLM"]:
    df = pd.read_feather(f"{S}/ud/data/bitstamp/{m}_USD-1h.feather")
    v1 = [{"t": int(r.date.timestamp()), "o": r.open, "h": r.high, "l": r.low, "c": r.close, "v": r.volume} for r in df.itertuples()]
    at = pro.atr(v1); co = dict(cripto.fugas_de(m)); co = {"spread": co["spread"], "desliz": co["desliz"] / 100.0}
    nuestras = {}
    libre = 0
    for s in cripto.senales(v1, cripto.agrupar_4h(v1), lado="COMPRA"):
        j = s["j"]
        if j + 1 >= len(v1) or not (ini <= v1[j + 1]["t"] < fin) or j + 1 < libre: continue
        e0 = v1[j + 1]["o"]
        if not (s["zona"][0] <= e0 <= s["zona"][1]) or e0 <= s["stop"]: continue
        r = pro.simular(v1, s, at, "base", co)
        if r is None: continue
        nuestras[v1[j + 1]["t"]] = (r[0], v1[r[1]]["t"]); libre = r[1] + 1   # una a la vez, como Freqtrade
    suyas = {int(pd.Timestamp(t["open_date"]).timestamp()): (t["exit_reason"], int(pd.Timestamp(t["close_date"]).timestamp()))
             for t in ft if t["pair"] == m + "/USD"}
    c = set(nuestras) & set(suyas)
    ms = sum(1 for t in c if abs(nuestras[t][1] - suyas[t][1]) <= 3600)
    filas.append((m, len(nuestras), len(suyas), len(c), ms, round(sum(x[0] for x in nuestras.values()), 1)))
print("| Moneda | Nuestro motor | Freqtrade | Misma entrada | Misma salida | R total nuestro |")
print("|---|---|---|---|---|---|")
for f in filas: print("| %s | %d | %d | %d | %d | %+.1f |" % f)
