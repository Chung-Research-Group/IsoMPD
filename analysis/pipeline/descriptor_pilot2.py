"""Pilot, part 2: ablation of the additional inputs and their effect on the process-relevant quantities (test set, 204 MOFs)."""
import csv, sys, numpy as np
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
sys.path.insert(0, "/home/claude/paper/scripts"); import kcurve_model as km
EXCL = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 - 1e-12; GEO = R.GEO; D = R.D; rng = np.random.default_rng(7); PQ = np.array([0.1, 1.0, 5.0])
L = {}
for g in R.GASES:
    X, names, ln, n, ids, split = km.load_gas(D, g); c = {k: names.index(k) for k in names}
    en = np.load(D / f"ml_package/data/reweighting_energy_{g}.npz")["energy_K"]; W = np.load(D / f"ml_package/data/widom_{g}.npz")
    L[g] = dict(X=X, c=c, ln=ln, n=n, ids=ids, split=split, en=en, k0=W["lnK0"], uw=W["energy_K"], Mc=np.array([R.cell_mass(m) for m in ids]))
ids = L["CO2"]["ids"]; split = L["CO2"]["split"]; grp = np.array([R.GRP[str(m)] for m in ids]); te = np.array([(split[i] == "test") and (str(ids[i]) not in EXCL) for i in range(len(ids))]); assert te.sum() == 204
def boot(x, nb=10000, seed=0):
    r = np.random.default_rng(seed); s = np.median(x[r.integers(0, len(x), (nb, len(x)))], axis=1); return np.percentile(s, 2.5), np.percentile(s, 97.5)
NAMES = ["K(x) model", "A: geometry, cell mass, other gases", "B: A + energy at saturation", "C: other gases + energy at saturation", "D: B + one GCMC point at 1 bar"]
Q = {}; E = {}; rows = []
for g in R.GASES:
    d = L[g]; X, c, ln, n, en, k0, uw, Mc = (d[k] for k in ("X", "c", "ln", "n", "en", "k0", "uw", "Mc")); Nmax = (n - 1).astype(float); lnN = np.log(Nmax); tr = split == "train"; others = [h for h in R.GASES if h != g]
    Y = np.array([km.lnk_nodes(ln[i], n[i]) for i in range(len(ids))]); base = np.c_[k0, lnN, k0 - lnN, uw]; geo = np.c_[X[:, [c[k] for k in GEO]], np.log(Mc)]
    cross = np.column_stack([L[h]["k0"] for h in others] + [L[h]["uw"] for h in others] + [np.log((L[h]["n"] - 1).astype(float)) for h in others])
    ns = np.maximum(1, np.round(Nmax / 1.1)).astype(int); usat = np.array([(en[i, min(ns[i], n[i] - 1)] - en[i, 0]) / min(ns[i], n[i] - 1) for i in range(len(ids))])
    q0 = {i: R.loading(R.norm(ln[i, :n[i]]), en[i, :n[i]] - en[i, 0], 298.0, P) for i in np.where(te)[0]}
    qall = [R.loading(R.norm(ln[i, :n[i]]), en[i, :n[i]] - en[i, 0], 298.0, np.array([1.0]))[0] for i in range(len(ids))]; q1 = np.log(np.maximum(np.array(qall) * np.exp(0.02 * rng.standard_normal(len(ids))), 1e-12))
    V = dict(zip(NAMES, [base, np.c_[base, geo, cross], np.c_[base, geo, cross, usat], np.c_[base, cross, usat], np.c_[base, geo, cross, usat, q1, q1 - lnN]]))
    Q[(g, "ref")] = np.array([R.loading(R.norm(ln[i, :n[i]]), en[i, :n[i]] - en[i, 0], 298.0, PQ) for i in np.where(te)[0]])
    for name, Z in V.items():
        Kp = np.c_[k0, np.column_stack([R.fit(Z[tr], Y[tr, j] - k0[tr]).predict(Z) for j in range(1, 14)]) + k0[:, None]]; e = []; qq = []
        for i in np.where(te)[0]:
            l = km.lnpi_from_nodes(Kp[i], n[i]); ee = en[i, :n[i]] - en[i, 0]; q = R.loading(l, ee, 298.0, P); fl = max(1e-8, 1e-6 * q0[i].max())
            e.append(100 * np.sqrt(np.mean((((q - q0[i]) / np.maximum(q0[i], fl))[EV]) ** 2))); qq.append(R.loading(l, ee, 298.0, PQ))
        E[(g, name)] = np.array(e); Q[(g, name)] = np.array(qq)
    gt = grp[te]; G = sorted(set(gt)); b = np.array([E[(g, NAMES[0])][gt == x].mean() for x in G])
    for name in NAMES:
        a = np.array([E[(g, name)][gt == x].mean() for x in G]); lo, hi = boot(a - b); rows.append(dict(gas=g, inputs=name, test_median=np.median(a), test_p90=np.percentile(a, 90), diff_median=np.median(a - b), diff_lo=lo, diff_hi=hi))
        print(f"{g:4s} {name:42s} {np.median(a):5.2f} (p90 {np.percentile(a, 90):5.1f}; diff {np.median(a - b):+.2f}, CI {lo:+.2f} to {hi:+.2f})", flush=True)
with open(R.TAB / "c_descriptor_pilot2.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
# process-relevant quantities: CO2 working capacities and ideal selectivities (ratio of single-component uptakes)
def quant(name):
    c, m, nn = Q[("CO2", name)], Q[("CH4", name)], Q[("N2", name)]
    return {"WC 1-0.1 bar": c[:, 1] - c[:, 0], "WC 5-1 bar": c[:, 2] - c[:, 1], "S CO2/N2 1 bar": c[:, 1] / nn[:, 1], "S CO2/N2 0.1 bar": c[:, 0] / nn[:, 0], "S CO2/CH4 1 bar": c[:, 1] / m[:, 1], "S CO2/CH4 0.1 bar": c[:, 0] / m[:, 0]}
ref = quant("ref"); prow = []
print("\nprocess-relevant quantities: Spearman rho (median absolute relative error, %)")
for name in NAMES:
    q = quant(name); s = []
    for k in ref:
        rho = spearmanr(q[k], ref[k])[0]; err = 100 * np.median(np.abs(q[k] / ref[k] - 1)); s.append(f"{rho:.2f} ({err:.0f})"); prow.append(dict(inputs=name, quantity=k, spearman=rho, median_abs_rel_err_pct=err))
    print(f"{name:42s} " + " | ".join(s))
with open(R.TAB / "c_descriptor_pilot2_process.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(prow[0])); w.writeheader(); w.writerows(prow)
