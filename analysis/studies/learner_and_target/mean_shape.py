"""Baseline without regression: mean curve of g(x) = ln K(x) - ln K(0) over the training MOFs of each gas, applied with the
K(0) and N_max of each test MOF (energies: mean of u(x) - U_W over the training MOFs). Median RMSRE at 298 K, group means."""
import sys, collections, csv
import numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9)
EXCL = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}
def boot(x, n=10000, seed=0):
    r = np.random.default_rng(seed); x = np.asarray(x); s = np.median(x[r.integers(0, len(x), (n, len(x)))], axis=1); return np.percentile(s, 2.5), np.percentile(s, 97.5)
rows = []
for g in R.GASES:
    b = R.build(g); ids = b["ids"]; split = b["split"]; tr = [m for m, s in zip(ids, split) if s == "train"]
    G = []; U = []
    for m in tr:
        l, e, v = b["ref"][m]; n = b["n"][m]; y = km.lnk_nodes(l, n); G.append(y - y[0]); U.append(R.u_nodes(e, n) - b["uw"][m])
    gbar = np.mean(G, axis=0); gmed = np.median(G, axis=0); ubar = np.nanmean(U, axis=0)
    d = collections.defaultdict(lambda: collections.defaultdict(list))
    for m in b["test"]:
        if m in EXCL: continue
        l0, e0, v0 = b["ref"][m]; n = b["n"][m]; q0 = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max())
        for name, gg in (("mean", gbar), ("median", gmed)):
            l = km.lnpi_from_nodes(b["k0"][m] + gg, n); e = R.eps_from_nodes(ubar + b["uw"][m], n)
            q = R.loading(R.norm(l), e, 298.0, P); d[name][b["grp"][m]].append(100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2)))
        for name in ("kn3", "kn2", "langmuir"):
            l, e = b["routes"][name][m]; q = R.loading(R.norm(np.asarray(l, float)), e, 298.0, P); d[name][b["grp"][m]].append(100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2)))
    for name in d:
        x = np.array([np.mean(d[name][k]) for k in sorted(d[name])]); lo, hi = boot(x)
        rows.append(dict(gas=g, route=name, n_group=len(x), rmsre_median=float(np.median(x)), lo=float(lo), hi=float(hi), p90=float(np.percentile(x, 90))))
        print(g, name, len(x), round(float(np.median(x)), 2), round(float(lo), 2), round(float(hi), 2), round(float(np.percentile(x, 90)), 1))
    print(g, "mean g at nodes:", np.round(gbar, 2))
with open("/home/claude/x/v14/c/tables/c_mean_shape.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
