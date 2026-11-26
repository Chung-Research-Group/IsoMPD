"""Second-order temperature extrapolation of the predicted MPDs: a model of the energy variances of the macrostates.
Target: s(N) = sigma^2(N)/N at the 14 fractional loadings of the energy model (predicted as ln s), same regressors and inputs as the K(x) model
and as the extended K(x) model. Test set, evaluation window 0.05 to 100 bar; the reference is the reference MPD with the second-order form.
Writes tables/c_var_model.csv and tables/routes_var.pkl (predicted variances of the test MOFs)."""
import csv, sys, collections, pickle, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
from metrics_c_const import EXCL
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); D = R.D
TS = (200.0, 210.0, 220.0, 230.0, 240.0, 250.0, 260.0, 270.0, 278.0, 298.0, 318.0, 330.0, 340.0, 350.0, 360.0, 373.0, 385.0, 398.0, 400.0)
s_nodes = lambda v, n: np.interp(km.XN * (n - 2) + 1, np.arange(1, n), v[1:n] / np.arange(1, n))
def var_from_nodes(s, n): N = np.arange(1, n); return np.r_[0.0, np.interp(N, km.XN * (n - 2) + 1, s) * N]
def gmed(d): v = np.array([np.mean(d[k]) for k in sorted(d)]); return float(np.median(v)), float(np.quantile(v, 0.9))
L = {}
for g in R.GASES:
    X, names, ln, n, ids, split = km.load_gas(D, g); W = np.load(D / f"ml_package/data/widom_{g}.npz"); SG = np.load(D / f"ml_package/data/saturation_energy_{g}.npz"); assert [str(x) for x in SG["mof_ids"]] == [str(x) for x in ids]
    L[g] = dict(X=X, c={k: names.index(k) for k in names}, n=n, ids=ids, split=split, k0=W["lnK0"], uw=W["energy_K"], us=SG["usat_K"], var=np.load(D / f"ml_package/data/reweighting_variance_{g}.npz")["variance_K2"], Mc=np.array([R.cell_mass(m) for m in ids]))
PX = pickle.load(open(R.TAB / "routes_ext.pkl", "rb")); rows = []; VP = {}
for g in R.GASES:
    d = L[g]; n, ids, split, k0, uw, var = (d[k] for k in ("n", "ids", "split", "k0", "uw", "var")); lnN = np.log((n - 1).astype(float)); tr = split == "train"; others = [h for h in R.GASES if h != g]
    S = np.array([s_nodes(var[i], n[i]) for i in range(len(ids))]); assert np.all(S > 0); NERR = {}
    lnM = np.log(d["Mc"]); base = np.c_[k0 - lnM, lnN - lnM, k0 - lnN, uw, d["us"]]; geo = d["X"][:, [d["c"][k] for k in R.GEO]]
    cross = np.column_stack([L[h]["k0"] - lnM for h in others] + [L[h]["uw"] for h in others] + [np.log((L[h]["n"] - 1).astype(float)) - lnM for h in others] + [L[h]["us"] for h in others])
    b = R.build(g); test = [m for m in b["test"] if m not in EXCL]; idx = {str(m): i for i, m in enumerate(ids)}; VP[g] = {}
    for tag, Z in (("kn3", base), ("kn3x", np.c_[base, geo, cross])):
        Sp = np.exp(np.column_stack([R.fit(Z[tr], np.log(S[tr, j])).predict(Z) for j in range(14)]))
        VP[g][tag] = {m: var_from_nodes(Sp[idx[m]], n[idx[m]]) for m in test}
        te = np.array([idx[m] for m in test]); NERR[tag] = 100 * float(np.median(np.abs(Sp[te] / S[te] - 1))); print(g, tag, "variance nodes: median relative error %.1f%%" % NERR[tag], flush=True)
    for T in TS:
        E = collections.defaultdict(lambda: collections.defaultdict(list))
        for m in test:
            l0, e0, v0 = b["ref"][m]; q2 = R.loading(l0, e0, T, P, v0); fl = max(1e-8, 1e-6 * q2.max()); grp = b["grp"][m]
            rm = lambda q: 100 * np.sqrt(np.mean((((q - q2) / np.maximum(q2, fl))[EV]) ** 2))
            E["ref_first"][grp].append(rm(R.loading(l0, e0, T, P)))
            ll, el = b["routes"]["langmuir"][m]; E["langmuir_first"][grp].append(rm(R.loading(R.norm(np.asarray(ll, float)), np.asarray(el, float), T, P)))
            for tag, (l, e) in (("kn3", b["routes"]["kn3"][m]), ("kn3x", PX[g][m])):
                l = R.norm(np.asarray(l, float)); e = np.asarray(e, float)
                E[tag + "_first"][grp].append(rm(R.loading(l, e, T, P))); E[tag + "_second"][grp].append(rm(R.loading(l, e, T, P, VP[g][tag][m])))
                if tag == "kn3": E["kn3_second_refvar"][grp].append(rm(R.loading(l, e, T, P, v0[:len(l)])))
        r = dict(gas=g, T=T, var_node_err_kn3=NERR["kn3"], var_node_err_kn3x=NERR["kn3x"]); r.update({k: gmed(v)[0] for k, v in E.items()}); r.update({k + "_p90": gmed(v)[1] for k, v in E.items()}); rows.append(r)
        print(g, T, " ".join(f"{k}={r[k]:.2f}" for k in ("ref_first", "kn3_first", "kn3_second", "kn3_second_refvar", "kn3x_first", "kn3x_second")), flush=True)
with open(R.TAB / "c_var_model.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
pickle.dump(VP, open(R.TAB / "routes_var.pkl", "wb"))
