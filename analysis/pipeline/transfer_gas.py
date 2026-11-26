"""Transfer of the K(x) model between adsorbates (no new simulations).
  same     : trained on the training MOFs of the same gas (the model of the main text; check against c_summary)
  loo      : trained on the training MOFs of the two other gases only (the held-out gas is never seen)
  pooled   : trained on the training MOFs of all three gases
Inputs of the K(x) model (ln K(0), ln N_max, their difference, U_W, U_sat), and the same without U_sat and without U_W and U_sat. Test: the 201 test MOFs of each gas, RMSRE at 298 K, 0.05-100 bar,
group means, median over groups. Writes tables/c_transfer_gas.csv."""
import sys, csv, collections
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor as HGB
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9)
EXCL = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}
B = {g: R.build(g) for g in R.GASES}; D = {}
for g, b in B.items():
    ids = b["ids"]; k0 = np.array([b["k0"][m] for m in ids]); uw = np.array([b["uw"][m] for m in ids]); us = np.array([b["us"][m] for m in ids]); N = np.array([b["Nmax"][m] for m in ids])
    Y = np.array([km.lnk_nodes(b["ref"][m][0], b["n"][m]) for m in ids]); assert np.median(np.abs(Y[:, 0] - k0)) < 0.02   # version 89: K(0) of the inputs from Widom insertions of 10,000 cycles; the reference keeps 100,000
    lnM = np.log(np.array([b["Mc"][m] for m in ids])); D[g] = dict(ids=ids, Z=np.c_[k0 - lnM, np.log(N) - lnM, k0 - np.log(N), uw, us], G=Y[:, 1:] - k0[:, None], tr=np.array(b["split"]) == "train", k0=k0)
def evaluate(g, models, cols):
    b = B[g]; d = D[g]; idx = {m: i for i, m in enumerate(d["ids"])}; test = [m for m in b["test"] if m not in EXCL]
    Z = d["Z"][[idx[m] for m in test]][:, cols]; Gp = np.column_stack([mm.predict(Z) for mm in models]); out = collections.defaultdict(list)
    for j, m in enumerate(test):
        l0, e0, _ = b["ref"][m]; q0 = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max())
        l = km.lnpi_from_nodes(np.r_[b["k0"][m], Gp[j] + b["k0"][m]], b["n"][m]); q = R.loading(l, np.zeros(len(l)), 298.0, P)
        out[b["grp"][m]].append(100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2)))
    v = np.array([np.mean(x) for x in out.values()]); return float(np.median(v)), float(np.quantile(v, .9))
rows = []
for var, cols in (("K(x) model", [0, 1, 2, 3, 4]), ("without U_sat", [0, 1, 2, 3]), ("without U_W and U_sat", [0, 1, 2])):
    for g in R.GASES:
        sets = {"same": [g], "loo": [h for h in R.GASES if h != g], "pooled": list(R.GASES)}
        for name, gs in sets.items():
            Z = np.vstack([D[h]["Z"][D[h]["tr"]][:, cols] for h in gs]); G = np.vstack([D[h]["G"][D[h]["tr"]] for h in gs])
            models = [HGB(**km.GBT).fit(Z, G[:, j]) for j in range(13)]; med, p90 = evaluate(g, models, cols)
            rows.append(dict(inputs=var, test_gas=g, training=name, train_gases="+".join(gs), n_train=len(Z), rmsre_median=med, rmsre_p90=p90))
            print(var, g, name, "+".join(gs), len(Z), "median %.1f p90 %.1f" % (med, p90)); sys.stdout.flush()
with open(R.TAB / "c_transfer_gas.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
