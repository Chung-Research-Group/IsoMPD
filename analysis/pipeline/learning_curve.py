"""Learning curve of the K(x) model (4 inputs) and of the extended K(x) model (18 inputs), and the CPU time of the regression.

The models are trained on subsets of the 1,470 training MOFs and tested on the same 201 test MOFs (165 clusters) at 298 K, 0.05 to 100 bar.
Subsets: (i) random, three seeds for each size; (ii) farthest-point sampling in the standardized space of the nine inputs (ln K_H, U_W, ln N_sat of
the three gases), which needs no TMMC simulation; (iii) the full training set. For each subset the measured TMMC cost of its MOFs (three gases) is recorded,
so that the total cost of a screening that runs TMMC for the training MOFs only can be computed (learning_cost.py).
Writes tables/c_learning_curve.csv and tables/c_ml_time.csv."""
import csv, sys, time, collections, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km, load_c as lc
from metrics_c_const import EXCL
TAB = R.TAB; P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); D = R.D
SIZES = (50, 100, 200, 400, 800, 1200); SEEDS = (0, 1, 2)
L = {}
for g in R.GASES:
    X, names, ln, n, ids, split = km.load_gas(D, g); W = np.load(D / f"ml_package/data/widom_{g}.npz"); SG = np.load(D / f"ml_package/data/saturation_energy_{g}.npz"); assert [str(x) for x in SG["mof_ids"]] == [str(x) for x in ids]
    L[g] = dict(X=X, c={k: names.index(k) for k in names}, ln=ln, n=n, ids=[str(i) for i in ids], split=split, k0=W["lnK0"], uw=W["energy_K"], us=SG["usat_K"], Mc=np.array([R.cell_mass(m) for m in ids]))
ids = L["CO2"]["ids"]; split = L["CO2"]["split"]; assert all(L[g]["ids"] == ids and (L[g]["split"] == split).all() for g in R.GASES)
B = {g: R.build(g) for g in R.GASES}; tr_all = np.where(split == "train")[0]; assert len(tr_all) == 1470
# measured cost of the simulations of each MOF, three gases (core-hours)
T = lc.timings(); WD = {g: lc.widom(g) for g in ("CO2", "CH4")}
tmmc = np.array([sum(T[(g, "TMMC")][m] for g in R.GASES) for m in ids]); sat = np.array([sum(T[(g, "saturation_GCMC")][m] for g in R.GASES) for m in ids])
wid = np.array([(WD["CO2"][m]["cpu"] + WD["CH4"][m]["cpu"]) / 3600 for m in ids]); inp = sat + wid
print(f"per MOF, three gases (mean of {len(ids):,}): TMMC {tmmc.mean():.2f}, inputs {inp.mean():.2f} core-hours; training MOFs: TMMC {tmmc[tr_all].mean():.2f}, total {tmmc[tr_all].sum():.0f}", flush=True)
# inputs and targets
Z = {}; Y = {}; U = {}
for g in R.GASES:
    d = L[g]; lnN = np.log((d["n"] - 1).astype(float)); others = [h for h in R.GASES if h != g]; lnM = np.log(d["Mc"]); base = np.c_[d["k0"] - lnM, lnN - lnM, d["k0"] - lnN, d["uw"], d["us"]]
    geo = d["X"][:, [d["c"][k] for k in R.GEO]]
    cross = np.column_stack([L[h]["k0"] - lnM for h in others] + [L[h]["uw"] for h in others] + [np.log((L[h]["n"] - 1).astype(float)) - lnM for h in others] + [L[h]["us"] for h in others])
    Z[g] = dict(kx=base, kx_ext=np.c_[base, geo, cross]); Y[g] = np.array([km.lnk_nodes(d["ln"][i], d["n"][i]) for i in range(len(ids))])
    U[g] = np.array([R.u_nodes(B[g]["ref"][m][1], B[g]["n"][m]) for m in ids])
te = [i for i in np.where(split == "test")[0] if ids[i] not in EXCL]; assert len(te) == 201
def errors(g, name, tr):
    d = L[g]; k0 = d["k0"]; z = Z[g][name]; M = [R.fit(z[tr], Y[g][tr, j] - k0[tr]) for j in range(1, 14)]
    Kp = np.c_[k0[te], np.column_stack([m.predict(z[te]) for m in M]) + k0[te][:, None]]; e = collections.defaultdict(list); b = B[g]
    for k, i in enumerate(te):
        m = ids[i]; l0, e0, _ = b["ref"][m]; q0 = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max()); q = R.loading(R.norm(km.lnpi_from_nodes(Kp[k], d["n"][i])), e0, 298.0, P)
        e[b["grp"][m]].append(100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2)))
    v = np.array([np.mean(e[k]) for k in sorted(e)]); return float(np.median(v)), float(np.quantile(v, 0.9))
# farthest-point order of the training MOFs in the standardized space of the nine inputs
F = np.column_stack([np.c_[L[g]["k0"] - np.log(L[g]["Mc"]), L[g]["uw"], np.log((L[g]["n"] - 1).astype(float)) - np.log(L[g]["Mc"])] for g in R.GASES])[tr_all]; F = (F - F.mean(0)) / F.std(0)
order = [int(np.argmin((F ** 2).sum(1)))]; dmin = np.linalg.norm(F - F[order[0]], axis=1)
while len(order) < max(SIZES):
    j = int(np.argmax(dmin)); order.append(j); dmin = np.minimum(dmin, np.linalg.norm(F - F[j], axis=1))
subsets = [("full", len(tr_all), 0, tr_all)]
for s in SIZES:
    subsets.append(("farthest point", s, 0, tr_all[np.array(order[:s])]))
    for seed in SEEDS: subsets.append(("random", s, seed, np.random.default_rng(1000 + seed).choice(tr_all, s, replace=False)))
rows = []; t0 = time.time()
for samp, s, seed, tr in subsets:
    for g in R.GASES:
        for name in ("kx", "kx_ext"):
            med, p90 = errors(g, name, tr)
            rows.append(dict(sampling=samp, n_train=s, seed=seed, gas=g, model=name, rmsre_median=round(med, 3), rmsre_p90=round(p90, 3), tmmc_core_hours=round(float(tmmc[tr].sum()), 1), tmmc_core_hours_per_mof=round(float(tmmc[tr].mean()), 2)))
    print(f"{samp:14s} n={s:5d} seed={seed}  " + "  ".join(f"{r['gas']} {r['model']} {r['rmsre_median']:.1f}" for r in rows[-6:]) + f"  TMMC {tmmc[tr].sum():.0f} core-h  [{time.time() - t0:.0f} s]", flush=True)
with open(TAB / "c_learning_curve.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
# CPU time of the regression (all threads): fit of the 13 K nodes and the 14 energy nodes on the full training set, and prediction of the MPDs and isotherms of the test MOFs
trow = []
for name in ("kx", "kx_ext"):
    fit_s = 0.0; pred_s = 0.0
    for g in R.GASES:
        d = L[g]; k0 = d["k0"]; z = Z[g][name]; c0 = time.process_time()
        MK = [R.fit(z[tr_all], Y[g][tr_all, j] - k0[tr_all]) for j in range(1, 14)]; MU = [R.fit(z[tr_all], U[g][tr_all, j]) for j in range(U[g].shape[1])]; fit_s += time.process_time() - c0
        c0 = time.process_time(); Kp = np.c_[k0[te], np.column_stack([m.predict(z[te]) for m in MK]) + k0[te][:, None]]; Up = np.column_stack([m.predict(z[te]) for m in MU])
        for k, i in enumerate(te):
            l = R.norm(km.lnpi_from_nodes(Kp[k], d["n"][i])); e = R.eps_from_nodes(Up[k], d["n"][i])
            for Tk in (278.0, 298.0, 318.0): R.loading(l, e, Tk, P)
        pred_s += time.process_time() - c0
    trow.append(dict(model=name, fit_core_hours_three_gases=fit_s / 3600, predict_core_hours_per_mof_three_gases=pred_s / 3600 / len(te), fit_core_seconds=fit_s, predict_core_seconds_per_mof=pred_s / len(te)))
    print(trow[-1], flush=True)
with open(TAB / "c_ml_time.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(trow[0])); w.writeheader(); w.writerows(trow)
print("done", flush=True)
