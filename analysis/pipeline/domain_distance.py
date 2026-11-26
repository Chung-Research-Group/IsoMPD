"""Does the error of a test MOF grow with its distance to the training set in the space of the inputs?

For each gas and for the K(x) model (4 inputs: ln K_H, U_W, ln N_sat, U_sat) and the extended model (18 input quantities), the inputs are standardized with the
mean and the standard deviation of the training MOFs. d is the mean Euclidean distance of a MOF to its five nearest training MOFs. The reference scale is
the same distance for the training MOFs themselves (each to its five nearest other training MOFs). Test MOFs: the 201 of the evaluation, RMSRE at 298 K.
For the distance only, a saturation energy that is not defined (fewer than one molecule in the cell at saturation) is replaced by U_W of the gas.
Also: cost of TMMC and of the inputs against the saturation loading (quartiles of the data set), for the extrapolation of the costs to other databases.
Writes tables/c_domain_distance.csv and tables/c_cost_by_nsat.csv."""
import csv, sys, numpy as np
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km, load_c as lc
from metrics_c_const import EXCL
TAB = R.TAB; P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); D = R.D; K = 5
L = {}
for g in R.GASES:
    X, names, ln, n, ids, split = km.load_gas(D, g); W = np.load(D / f"ml_package/data/widom_{g}.npz"); SG = np.load(D / f"ml_package/data/saturation_energy_{g}.npz"); assert [str(x) for x in SG["mof_ids"]] == [str(x) for x in ids]
    L[g] = dict(X=X, c={k: names.index(k) for k in names}, ln=ln, n=n, ids=[str(i) for i in ids], split=split, k0=W["lnK0"], uw=W["energy_K"], us=SG["usat_K"], usd=np.where(np.isfinite(SG["usat_K"]), SG["usat_K"], W["energy_K"]), Mc=np.array([R.cell_mass(m) for m in ids]))
ids = L["CO2"]["ids"]; split = L["CO2"]["split"]; B = {g: R.build(g) for g in R.GASES}; tr = np.where(split == "train")[0]; te = np.array([i for i in np.where(split == "test")[0] if ids[i] not in EXCL]); assert len(te) == 201
def knn(A, Bm, k, skip_self=False):
    d = np.sqrt(((A[:, None, :] - Bm[None, :, :]) ** 2).sum(-1)); d.sort(axis=1); return d[:, 1:k + 1].mean(1) if skip_self else d[:, :k].mean(1)
rows = []
for g in R.GASES:
    d = L[g]; k0 = d["k0"]; lnN = np.log((d["n"] - 1).astype(float)); others = [h for h in R.GASES if h != g]; lnM = np.log(d["Mc"]); base = np.c_[k0 - lnM, lnN - lnM, k0 - lnN, d["uw"], d["us"]]
    geo = d["X"][:, [d["c"][k] for k in R.GEO]]; cross = np.column_stack([L[h]["k0"] - lnM for h in others] + [L[h]["uw"] for h in others] + [np.log((L[h]["n"] - 1).astype(float)) - lnM for h in others] + [L[h]["us"] for h in others]); crossd = np.column_stack([L[h]["k0"] - lnM for h in others] + [L[h]["uw"] for h in others] + [np.log((L[h]["n"] - 1).astype(float)) - lnM for h in others] + [L[h]["usd"] for h in others])
    Y = np.array([km.lnk_nodes(d["ln"][i], d["n"][i]) for i in range(len(ids))])
    ERR = {}
    for name, z, q in (("kx", base, np.c_[k0 - lnM, d["uw"], lnN - lnM, d["usd"]]), ("kx_ext", np.c_[base, geo, cross], np.c_[k0 - lnM, d["uw"], lnN - lnM, d["usd"], geo, crossd])):   # q: the input quantities, without the redundant column
        M = [R.fit(z[tr], Y[tr, j] - k0[tr]) for j in range(1, 14)]; Kp = np.c_[k0[te], np.column_stack([m.predict(z[te]) for m in M]) + k0[te][:, None]]; err = []
        for k, i in enumerate(te):
            l0, e0, _ = B[g]["ref"][ids[i]]; q0 = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max()); qq = R.loading(R.norm(km.lnpi_from_nodes(Kp[k], d["n"][i])), e0, 298.0, P)
            err.append(100 * np.sqrt(np.mean((((qq - q0) / np.maximum(q0, fl))[EV]) ** 2)))
        err = np.array(err); ERR[name] = err; s = (q - q[tr].mean(0)) / q[tr].std(0); dte = knn(s[te], s[tr], K); dtr = knn(s[tr], s[tr], K, skip_self=True)
        rho, pv = spearmanr(dte, err); edges = np.quantile(dte, [0, .25, .5, .75, 1]); p95, p99 = np.quantile(dtr, [.95, .99]); out95 = dte > p95; out99 = dte > p99
        row = dict(gas=g, model=name, n_test=len(te), spearman=round(float(rho), 3), p_value=float(pv), median_all=round(float(np.median(err)), 2), train_d_median=round(float(np.median(dtr)), 3), train_d_p95=round(float(p95), 3), train_d_p99=round(float(p99), 3), test_d_median=round(float(np.median(dte)), 3))
        for j in range(4):
            m_ = (dte >= edges[j]) & ((dte <= edges[j + 1]) if j == 3 else (dte < edges[j + 1])); row[f"median_q{j + 1}"] = round(float(np.median(err[m_])), 4); row[f"p90_q{j + 1}"] = round(float(np.quantile(err[m_], .9)), 2)
        row.update(n_beyond_p95=int(out95.sum()), median_beyond_p95=round(float(np.median(err[out95])), 2) if out95.any() else "", median_within_p95=round(float(np.median(err[~out95])), 2),
                   n_beyond_p99=int(out99.sum()), median_beyond_p99=round(float(np.median(err[out99])), 2) if out99.any() else "")
        if name == "kx_ext":                                 # both models on the same MOFs: the farthest and the nearest quartile in the space of the extended model
            far = dte >= edges[3]; near = dte < edges[1]; row.update(kx_median_same_q4=round(float(np.median(ERR["kx"][far])), 2), kx_median_same_q1=round(float(np.median(ERR["kx"][near])), 2), frac_ext_better_q4=round(float(np.mean(err[far] < ERR["kx"][far])), 2), frac_ext_better_q1=round(float(np.mean(err[near] < ERR["kx"][near])), 2))
            print('   same MOFs, K(x) model: nearest quartile', row['kx_median_same_q1'], 'farthest', row['kx_median_same_q4'], '| extended better for', row['frac_ext_better_q1'], 'and', row['frac_ext_better_q4'])
        else: row.update(kx_median_same_q4="", kx_median_same_q1="", frac_ext_better_q4="", frac_ext_better_q1="")
        rows.append(row); print({k: row[k] for k in ("gas", "model", "spearman", "p_value", "median_q1", "median_q2", "median_q3", "median_q4", "p90_q1", "p90_q4", "n_beyond_p95", "median_beyond_p95", "median_within_p95", "n_beyond_p99", "median_beyond_p99")}, flush=True)
with open(TAB / "c_domain_distance.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
# cost against the saturation loading (sum over the three gases), quartiles of the MOFs of the data set
# Version 89: the inputs have Widom insertions of 10,000 cycles (one simulation for the three gases), so their cost is read from the timing file of these runs.
T = lc.timings(); WS = {r["coreid"]: float(r["core_hours"]) for r in csv.DictReader(open("/home/claude/x/v87/widom_in/run_core_hours.csv"))}
tm = np.array([sum(T[(g, "TMMC")][m] for g in R.GASES) for m in ids]); inp = np.array([sum(T[(g, "saturation_GCMC")][m] for g in R.GASES) + WS[m] for m in ids])
ns = np.array([L["CO2"]["n"][i] - 1 for i in range(len(ids))], float) / 1.1; e = np.quantile(ns, [0, .25, .5, .75, 1]); crow = []
for j in range(4):
    m_ = (ns >= e[j]) & ((ns <= e[j + 1]) if j == 3 else (ns < e[j + 1])); crow.append(dict(quartile=j + 1, nsat_co2_lo=round(float(e[j]), 1), nsat_co2_hi=round(float(e[j + 1]), 1), n=int(m_.sum()), tmmc=round(float(tm[m_].mean()), 1), inputs=round(float(inp[m_].mean()), 2), ratio=round(float(tm[m_].mean() / inp[m_].mean()), 1)))
    print(crow[-1], flush=True)
with open(TAB / "c_cost_by_nsat.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(crow[0])); w.writeheader(); w.writerows(crow)
