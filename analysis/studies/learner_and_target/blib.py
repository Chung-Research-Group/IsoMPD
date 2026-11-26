"""Shared functions of the calculations of task B (controls for the learner and for the target of the K(x) model).
Nothing here writes a file. The statistics are copied from /home/claude/x/v14/c/metrics_c.py (boot, gagg, err, mae, step) and
temp_range.py (error at other temperatures); those scripts are not imported."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import sys, collections
import numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
from metrics_c_const import EXCL
from analysis_paired import has_step
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.linear_model import RidgeCV, LinearRegression

P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9)
ALPHAS = np.logspace(-4, 2, 13)
INPUTS = ["ln[K(0)/M]", "ln[N_max/M]", "U_W", "U_sat"]          # the four inputs of the polynomial (variant a); variant b appends "U_sat missing"

def boot(x, f=np.median, n=10000, seed=0):                      # copied from metrics_c.py
    r = np.random.default_rng(seed); x = np.asarray(x); s = f(x[r.integers(0, len(x), (n, len(x)))], axis=1); return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))

def gagg(rows, key):                                            # copied from metrics_c.py: mean over the MOFs of each parent group, groups in sorted order
    d = collections.defaultdict(list)
    for r in rows: d[r["group"]].append(r[key])
    return np.array([np.mean(d[k]) for k in sorted(d)])

def load(g):
    """Data of one gas in the conventions of routes.build()."""
    X, names, ln, n, ids, split = km.load_gas(R.D, g); ids = [str(m) for m in ids]
    W = np.load(R.D / f"ml_package/data/widom_{g}.npz"); SG = np.load(R.D / f"ml_package/data/saturation_energy_{g}.npz")
    E = np.load(R.D / f"ml_package/data/reweighting_energy_{g}.npz")
    assert [str(x) for x in W["mof_ids"]] == ids == [str(x) for x in SG["mof_ids"]] == [str(x) for x in E["mof_ids"]]
    k0 = W["lnK0"]; uw = W["energy_K"]; us = SG["usat_K"]; en = E["energy_K"]; Mc = np.array([R.cell_mass(m) for m in ids]); lnM = np.log(Mc)
    Nmax = X[:, names.index("Nmax")]; assert np.allclose(Nmax, n - 1); lnN = np.log(Nmax)
    Y = np.array([km.lnk_nodes(ln[i], n[i]) for i in range(len(ids))]); assert np.median(np.abs(Y[:, 0] - k0)) < 0.02   # version 89: K(0) of the inputs from Widom insertions of 10,000 cycles; the reference keeps 100,000
    U = np.array([R.u_nodes(en[i], n[i]) for i in range(len(ids))])
    miss = np.isnan(us); usf = np.where(miss, uw, us)
    d = dict(gas=g, ids=ids, split=split, n=n, ln=ln, en=en, k0=k0, uw=uw, us=us, Mc=Mc, lnM=lnM, lnN=lnN, Y=Y, U=U, miss=miss,
             Zg=np.c_[k0 - lnM, lnN - lnM, k0 - lnN, uw, us],                    # inputs of the GBT K(x) model (routes.build, Z3; NaN kept)
             Za=np.c_[k0 - lnM, lnN - lnM, uw, usf],                             # polynomial, variant a: a missing U_sat is replaced by U_W
             Zb=np.c_[k0 - lnM, lnN - lnM, uw, usf, miss.astype(float)],         # polynomial, variant b: as a, plus an indicator column (1 if U_sat is missing)
             grp=np.array([R.GRP[m] for m in ids]))
    d["tr"] = np.where(split == "train")[0]; d["te"] = np.array([i for i in np.where(split == "test")[0] if ids[i] not in EXCL])
    assert len(d["tr"]) == 1470 and len(d["te"]) == 201 and len(set(d["grp"][d["te"]])) == 165
    return d

def poly(deg, ols=False):
    """The pipeline of the lead agent; ols=True: ordinary least squares in place of the search over the regularization strength."""
    return make_pipeline(StandardScaler(), PolynomialFeatures(deg), LinearRegression() if ols else RidgeCV(alphas=ALPHAS))

def fit_poly_K(d, Z, tr, deg, ols=False):
    """13 polynomial models of ln K(x_j) - ln K(0), j = 1..13."""
    return [poly(deg, ols).fit(Z[tr], d["Y"][tr, j] - d["k0"][tr]) for j in range(1, 14)]
def fit_poly_U(d, Z, tr, deg, ols=False):
    """14 polynomial models of u(x_j) - U_W, j = 0..13."""
    return [poly(deg, ols).fit(Z[tr], d["U"][tr, j] - d["uw"][tr]) for j in range(14)]
def fit_gbt_K(d, tr, Z=None):
    Z = d["Zg"] if Z is None else Z; return [R.fit(Z[tr], d["Y"][tr, j] - d["k0"][tr]) for j in range(1, 14)]
def fit_gbt_U(d, tr):
    return [R.fit(d["Zg"][tr], d["U"][tr, j] - d["uw"][tr]) for j in range(14)]
def predict_K(models, d, Z, idx):
    return np.c_[d["k0"][idx], np.column_stack([m.predict(Z[idx]) for m in models]) + d["k0"][idx][:, None]]
def predict_U(models, d, Z, idx):
    return np.column_stack([m.predict(Z[idx]) for m in models]) + d["uw"][idx][:, None]

def mpds(d, Kp, idx):
    """Normalized ln Pi of the structures idx from their predicted nodes (as routes.build: n = N_max + 1 macrostates)."""
    return [R.norm(np.asarray(km.lnpi_from_nodes(Kp[k], int(d["n"][i])), float)) for k, i in enumerate(idx)]

def rows298(d, b, lnpis, idx, route):
    """Per-structure metrics at 298 K exactly as metrics_c.py: rmsre (0.05 to 100 bar, 47 pressures), mae (mol/kg), step."""
    out = []
    for l, i in zip(lnpis, idx):
        m = d["ids"][i]; l0, e0, v0 = b["ref"][m]; qref = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * qref.max())
        q = R.loading(l, np.zeros(len(l)), 298.0, P)                                             # at 298 K the energies do not enter (factor 1/T - 1/T0 = 0)
        out.append(dict(gas=d["gas"], mof=m, group=b["grp"][m], route=route, rmsre=100 * np.sqrt(np.mean((((q - qref) / np.maximum(qref, fl))[EV]) ** 2)),
                        mae=float(np.mean(np.abs(q - qref)[EV]) / b["Mc"][m]), step=int(has_step(l, 0.05, 100.0))))
    return out

def summary(rows):
    v = gagg(rows, "rmsre"); lo, hi = boot(v)
    return dict(n_mof=len(rows), n_group=len(v), rmsre_median=float(np.median(v)), rmsre_lo=lo, rmsre_hi=hi, rmsre_p90=float(np.quantile(v, .9)), mae_mean=float(gagg(rows, "mae").mean()),
                n_step=int(sum(r["step"] for r in rows)))

def paired(rows_a, rows_b, key="rmsre", f=np.median):
    """First minus second, as c_paired.csv: per-structure difference, mean within each parent group, statistic over groups; the bootstrap resamples the groups."""
    ra = {r["mof"]: r for r in rows_a}; rb = {r["mof"]: r for r in rows_b}; assert set(ra) == set(rb)
    dd = gagg([dict(group=ra[m]["group"], d=ra[m][key] - rb[m][key]) for m in ra], "d"); lo, hi = boot(dd, f)
    return dict(diff=float(f(dd)), diff_lo=lo, diff_hi=hi, first_better_pct=float(100 * np.mean(dd < 0)), n_first_better=int(np.sum(dd < 0)), n_second_better=int(np.sum(dd > 0)), n_group=len(dd))

def stored_rows(d, b, route="kn3"):
    """Per-structure metrics of a stored route (test MOFs without the five excluded ones), as metrics_c.py."""
    out = []
    for i in d["te"]:
        m = d["ids"][i]; l0, e0, v0 = b["ref"][m]; qref = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * qref.max())
        l, e = b["routes"][route][m]; l = R.norm(np.asarray(l, float)); q = R.loading(l, e, 298.0, P)
        out.append(dict(gas=d["gas"], mof=m, group=b["grp"][m], route=route, rmsre=100 * np.sqrt(np.mean((((q - qref) / np.maximum(qref, fl))[EV]) ** 2)),
                        mae=float(np.mean(np.abs(q - qref)[EV]) / b["Mc"][m]), step=int(has_step(l, 0.05, 100.0))))
    return out

def median298(d, b, Kp, idx):
    """Median over the parent groups of the group-mean RMSRE at 298 K and the 90th percentile (as learning_curve.py)."""
    e = collections.defaultdict(list)
    for l, i in zip(mpds(d, Kp, idx), idx):
        m = d["ids"][i]; l0, e0, _ = b["ref"][m]; q0 = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max()); q = R.loading(l, e0, 298.0, P)
        e[b["grp"][m]].append(100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2)))
    v = np.array([np.mean(e[k]) for k in sorted(e)]); return float(np.median(v)), float(np.quantile(v, 0.9))

def errT(d, b, lnpis, epss, idx, T):
    """RMSRE at temperature T as temp_range.py: first-order extrapolation of the predicted MPD with the predicted macrostate energies against the
    first-order extrapolation of the reference MPD with the simulated energies; floor from the reference isotherm at T. Returns {group: [errors]}."""
    e = collections.defaultdict(list)
    for l, ee, i in zip(lnpis, epss, idx):
        m = d["ids"][i]; l0, e0, v0 = b["ref"][m]; q1 = R.loading(l0, e0, T, P); fl = max(1e-8, 1e-6 * q1.max())
        e[b["grp"][m]].append(100 * np.sqrt(np.mean((((R.loading(l, ee, T, P) - q1) / np.maximum(q1, fl))[EV]) ** 2)))
    return e
def gmed(e):                                                    # copied from temp_range.py
    v = np.array([np.mean(e[k]) for k in sorted(e)]); return float(np.median(v)), float(np.quantile(v, 0.9))
def gvec(e): return np.array([np.mean(e[k]) for k in sorted(e)])

def boot_stat_diff(a, b, stat, n=10000, seed=0):
    """Percentile interval of stat(a) - stat(b) when the same parent groups are resampled for both (same resamples as boot)."""
    r = np.random.default_rng(seed); a = np.asarray(a); b = np.asarray(b); idx = r.integers(0, len(a), (n, len(a))); s = stat(a[idx], axis=1) - stat(b[idx], axis=1)
    return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))
q90 = lambda x, axis=None: np.quantile(x, 0.9, axis=axis)

def group_vectors(rows_a, rows_b, key="rmsre"):
    """Group means of two sets of per-structure rows in the same (sorted) group order."""
    ra = {r["mof"]: r for r in rows_a}; rb = {r["mof"]: r for r in rows_b}; assert set(ra) == set(rb)
    return gagg([dict(group=ra[m]["group"], d=ra[m][key]) for m in ra], "d"), gagg([dict(group=ra[m]["group"], d=rb[m][key]) for m in ra], "d")

def poly_c(deg, ols=False):
    """Variant c: polynomial in the four inputs; the indicator of a missing U_sat (fifth column, standardized) enters as one additional linear term."""
    from sklearn.compose import ColumnTransformer
    return make_pipeline(ColumnTransformer([("p", make_pipeline(StandardScaler(), PolynomialFeatures(deg)), [0, 1, 2, 3]), ("i", StandardScaler(), [4])]), LinearRegression() if ols else RidgeCV(alphas=ALPHAS))
