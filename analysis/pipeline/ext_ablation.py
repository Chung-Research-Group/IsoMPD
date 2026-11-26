"""Contribution of the groups of added inputs of the extended K(x) model (ext_route.py), test set, 298 K:
K(x) inputs (K_H, U_W, N_sat, U_sat) + geometric descriptors and cell mass; + ln N_max of the other two gases; + ln K(0) and U_W of the other two gases; + U_sat of the other two gases;
+ all inputs of the other gases; all (the extended model, 18 input quantities). Also the K(x) model and the extended model without the saturation energies (3 and 15 input quantities).
Also copies the grouped five-fold cross-validation of the K(x) model and the extended model (ext_cv/run2_cv.py) into one table."""
import csv, sys, collections, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
from metrics_c_const import EXCL
TAB = R.TAB; P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); D = R.D
def boot(x, f=np.median, n=10000, seed=0):
    r = np.random.default_rng(seed); x = np.asarray(x); s = f(x[r.integers(0, len(x), (n, len(x)))], axis=1); return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))
L = {}
for g in R.GASES:
    X, names, ln, n, ids, split = km.load_gas(D, g); W = np.load(D / f"ml_package/data/widom_{g}.npz"); SG = np.load(D / f"ml_package/data/saturation_energy_{g}.npz"); assert [str(x) for x in SG["mof_ids"]] == [str(x) for x in ids]
    L[g] = dict(X=X, c={k: names.index(k) for k in names}, ln=ln, n=n, ids=ids, split=split, k0=W["lnK0"], uw=W["energy_K"], us=SG["usat_K"], Mc=np.array([R.cell_mass(m) for m in ids]))
B = {g: R.build(g) for g in R.GASES}; rows = []
for g in R.GASES:
    d = L[g]; X, c, ln, n, ids, split, k0, uw, Mc = (d[k] for k in ("X", "c", "ln", "n", "ids", "split", "k0", "uw", "Mc")); lnN = np.log((n - 1).astype(float)); tr = split == "train"; others = [h for h in R.GASES if h != g]
    Y = np.array([km.lnk_nodes(ln[i], n[i]) for i in range(len(ids))]); lnM = np.log(Mc); base3 = np.c_[k0 - lnM, lnN - lnM, k0 - lnN, uw]; base = np.c_[base3, d["us"]]; geo = X[:, [c[k] for k in R.GEO]]
    cross = np.column_stack([L[h]["k0"] - lnM for h in others] + [L[h]["uw"] for h in others] + [np.log((L[h]["n"] - 1).astype(float)) - lnM for h in others]); xu = np.column_stack([L[h]["us"] for h in others])
    b = B[g]; te = [i for i in np.where(split == "test")[0] if str(ids[i]) not in EXCL]; E = {}
    xw = cross[:, :4]; xn = cross[:, 4:]                      # ln K(0) and U_W of the other two gases; ln N_max of the other two gases
    for name, Z in (("kx", base), ("kx_nousat", base3), ("kx_geo", np.c_[base, geo]), ("kx_xn", np.c_[base, xn]), ("kx_xw", np.c_[base, xw]), ("kx_xu", np.c_[base, xu]), ("kx_cross", np.c_[base, cross, xu]),
                    ("kx_ext_nousat", np.c_[base3, geo, cross]), ("kx_ext", np.c_[base, geo, cross, xu])):
        Kp = np.c_[k0, np.column_stack([R.fit(Z[tr], Y[tr, j] - k0[tr]).predict(Z[te]) for j in range(1, 14)]) + k0[te][:, None]] if False else None
        M = [R.fit(Z[tr], Y[tr, j] - k0[tr]) for j in range(1, 14)]; Kp = np.c_[k0[te], np.column_stack([m.predict(Z[te]) for m in M]) + k0[te][:, None]]; e = collections.defaultdict(list)
        for k, i in enumerate(te):
            m = str(ids[i]); l0, e0, _ = b["ref"][m]; q0 = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max()); q = R.loading(R.norm(km.lnpi_from_nodes(Kp[k], n[i])), e0, 298.0, P)
            e[b["grp"][m]].append(100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2)))
        E[name] = np.array([np.mean(e[k]) for k in sorted(e)])
    for name in E:
        v = E[name]; dd = v - E["kx"]; lo, hi = boot(dd) if name != "kx" else (0.0, 0.0)
        ml, mh = boot(v)                                      # CI of the median, as in metrics_c.py
        rows.append(dict(gas=g, evaluation="test set", inputs=name, n_group=len(v), rmsre_median=np.median(v), rmsre_lo=ml, rmsre_hi=mh, rmsre_p90=np.quantile(v, .9), diff=float(np.median(dd)), lo=lo, hi=hi)); print(rows[-1], flush=True)
for r in csv.DictReader(open("/home/claude/x/v14/c/ext_cv/cv_pooled.csv")):
    if r["inputs"] in ("baseline", "A", "nousat", "A_nousat"): rows.append(dict(gas=r["gas"], evaluation="five-fold cross-validation", inputs={"baseline": "kx", "A": "kx_ext", "nousat": "kx_nousat", "A_nousat": "kx_ext_nousat"}[r["inputs"]], n_group=r["n_groups"], rmsre_median=r["median_rmsre"], rmsre_lo="", rmsre_hi="", rmsre_p90=r["p90"], diff=r["diff_to_baseline_median"], lo=r["diff_lo"], hi=r["diff_hi"]))
with open(TAB / "c_ext_ablation.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
