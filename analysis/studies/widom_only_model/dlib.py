"""Task D (v47): library for the controls of the first stage of the Widom-only model (stored route "kn3_geow").

first_stage() is a copy of routes.sat_predictions() (v37) with two switches:
  variant = "stored"   mU is trained on [F2, nhat - lnVp] with nhat = mN.predict(F2) + lnVp, which is in sample for the rows train_idx (the stored model)
            "nested"   mU is trained on out-of-fold nhat of the rows train_idx (inner five folds over the parent groups of train_idx, numpy default_rng(inner_seed), default INNER_SEED = 11);
                       it is applied to the other rows with nhat of mN fitted on all of train_idx (as in the stored model)
            "nochain"  mU is trained on F2 alone (no nhat column)
  perm_seed = None     row order of the training set as stored; an integer permutes the rows of the training set (numpy default_rng(perm_seed)) before every fit
                       of both stages, with the folds and all assignments unchanged
  fp = 0               arithmetic as stored; 1, 2, 3: one expression is replaced by an algebraically identical one with another order of the floating-point operations
                       (1: ln V_p = ln VF - ln rho + ln M; 2: the nhat column of mU is the prediction itself, not (prediction + ln V_p) - ln V_p;
                        3: second stage, the column ln K(0) - ln N_max from the two columns per mass)
  outer_seed = 7       seed of the five outer folds of the first stage (7 is the stored value)
second_stage() is a copy of the Widom-only part of routes.build() (regressors of the 13 ln K nodes; the energy regressors are not needed at 298 K).
Nothing is written outside the directory of the calling script; routes.build(g) and routes.sat_predictions() are called with cache=True only (read)."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import sys, csv, collections
import numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
from metrics_c_const import EXCL
D = R.D; GASES = R.GASES; GEO = R.GEO; GRP = R.GRP; cell_mass = R.cell_mass; fit = R.fit      # fit = HistGradientBoostingRegressor(**km.GBT).fit
INNER_SEED = 11
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); PW = P[EV]

def first_stage(variant="stored", perm_seed=None, keep_models=False, inner_seed=INNER_SEED, outer_seed=7, fp=0):
    L = {}
    for h in GASES:
        X, names, ln, n, ids, split = km.load_gas(D, h); W = np.load(D / f"ml_package/data/widom_{h}.npz"); SG = np.load(D / f"ml_package/data/saturation_energy_{h}.npz")
        assert [str(x) for x in W["mof_ids"]] == [str(x) for x in ids] == [str(x) for x in SG["mof_ids"]]
        L[h] = dict(X=X, c={k: names.index(k) for k in names}, n=n, ids=[str(x) for x in ids], split=split, k0=W["lnK0"], uw=W["energy_K"], us=SG["usat_K"])
    ids = L["CO2"]["ids"]; split = L["CO2"]["split"]; assert all(L[h]["ids"] == ids for h in GASES)
    geo = L["CO2"]["X"][:, [L["CO2"]["c"][k] for k in GEO]]; PLD, LCD, ASA, VF, RHO = geo.T; Mc = np.array([cell_mass(m) for m in ids]); lnMc = np.log(Mc)
    lnVp = np.log(VF) + lnMc - np.log(RHO); lnVg = np.log(VF) - np.log(RHO); SAc = ASA * Mc
    if fp == 1: lnVp = np.log(VF) - np.log(RHO) + lnMc                                                   # D4b: the same quantity with another order of the additions
    F2 = np.c_[geo, lnVg, np.column_stack([L[h]["k0"] - lnMc for h in GASES] + [L[h]["uw"] for h in GASES])]
    lnN = {h: np.log(L[h]["n"] - 1.0) for h in GASES}; grp = np.array([GRP[m] for m in ids]); itr = np.where(split == "train")[0]
    if perm_seed is not None: itr = itr[np.random.default_rng(perm_seed).permutation(len(itr))]          # D4: permuted row order, same set of rows
    nfit = [0]
    def models(train_idx):
        out = {}
        for h in GASES:
            mN = fit(F2[train_idx], (lnN[h] - lnVp)[train_idx]); nhat = mN.predict(F2) + lnVp; nfit[0] += 1
            ok = train_idx[np.isfinite(L[h]["us"][train_idx])]
            if variant == "stored":
                F3 = np.c_[F2, mN.predict(F2)] if fp == 2 else np.c_[F2, nhat - lnVp]                            # D4b (fp == 2): the prediction itself instead of (prediction + lnVp) - lnVp
                mU = fit(F3[ok], (L[h]["us"] - L[h]["uw"])[ok]); out[h] = (mN, mU, nhat, mU.predict(F3) + L[h]["uw"], nhat)
            elif variant == "nested":
                Gi = np.unique(grp[train_idx]); pi = np.random.default_rng(inner_seed).permutation(len(Gi)); fi = {}
                for k, part in enumerate(np.array_split(Gi[pi], 5)):
                    for x in part: fi[x] = k
                fki = np.array([fi[grp[i]] for i in train_idx]); nin = nhat.copy()                     # nin: out of fold for train_idx, nhat (model of all of train_idx) elsewhere
                for k in range(5):
                    sub = train_idx[fki != k]; held = train_idx[fki == k]; assert not set(grp[sub]) & set(grp[held])
                    p = fit(F2[sub], (lnN[h] - lnVp)[sub]).predict(F2) + lnVp; nin[held] = p[held]; nfit[0] += 1
                F3 = np.c_[F2, nin - lnVp]; mU = fit(F3[ok], (L[h]["us"] - L[h]["uw"])[ok]); out[h] = (mN, mU, nhat, mU.predict(F3) + L[h]["uw"], nin)
            elif variant == "nochain":
                mU = fit(F2[ok], (L[h]["us"] - L[h]["uw"])[ok]); out[h] = (mN, mU, nhat, mU.predict(F2) + L[h]["uw"], nhat)
            else: raise ValueError(variant)
            nfit[0] += 1
        return out
    Gt = np.unique(grp[itr]); perm = np.random.default_rng(outer_seed).permutation(len(Gt)); fo = {}
    for k, part in enumerate(np.array_split(Gt[perm], 5)):
        for x in part: fo[x] = k
    full = models(itr); NH = {h: full[h][2].copy() for h in GASES}; UH = {h: full[h][3].copy() for h in GASES}; fk = np.array([fo[grp[i]] for i in itr])
    NIS = {h: full[h][2].copy() for h in GASES}        # nhat of the model of the whole training set for all rows (in sample for the training rows): diagnostic only
    NTR = {h: full[h][4].copy() for h in GASES}        # the nhat column on which mU of the whole training set was trained (training rows): diagnostic only
    for k in range(5):
        s = models(itr[fk != k]); held = itr[fk == k]
        for h in GASES: NH[h][held] = s[h][2][held]; UH[h][held] = s[h][3][held]
    out = dict(ids=ids, NH=NH, UH=UH, geo=geo, lnMc=lnMc, lnVp=lnVp, lnVg=lnVg, SAc=SAc, split=split, grp=grp, itr=itr, NIS=NIS, NTR=NTR, nfit=nfit[0],
               lnN=lnN, us={h: L[h]["us"] for h in GASES}, uw={h: L[h]["uw"] for h in GASES}, fold=dict(zip(itr.tolist(), fk.tolist())))
    if keep_models: out["models"] = {h: full[h][:2] for h in GASES}
    return out

def design_widom(g, k0, uw, NH, UH, geo, lnMc, lnVp, fp=0):
    """Copy of routes.design_widom. fp == 3 (D4b): the third column, ln K(0) - ln N_max, from the two columns per mass (the same quantity, other arithmetic)."""
    oth = [h for h in GASES if h != g]
    if fp == 3: return np.c_[k0[g] - lnMc, NH[g] - lnMc, (k0[g] - lnMc) - (NH[g] - lnMc), uw[g], UH[g], geo, lnVp - lnMc, np.column_stack([k0[h] - lnMc for h in oth] + [uw[h] for h in oth] + [NH[h] - lnMc for h in oth] + [UH[h] for h in oth])]
    return np.c_[k0[g] - lnMc, NH[g] - lnMc, k0[g] - NH[g], uw[g], UH[g], geo, lnVp - lnMc, np.column_stack([k0[h] - lnMc for h in oth] + [uw[h] for h in oth] + [NH[h] - lnMc for h in oth] + [UH[h] for h in oth])]

_GAS = {}
def gas_data(g):
    """Data of the second stage, as in routes.build()."""
    if g not in _GAS:
        X, names, ln, n, ids, split = km.load_gas(D, g); W = np.load(D / f"ml_package/data/widom_{g}.npz"); k0 = W["lnK0"]; uw = W["energy_K"]
        Y = np.array([km.lnk_nodes(ln[i], n[i]) for i in range(len(ids))]); assert np.median(np.abs(Y[:, 0] - k0)) < 0.02   # version 89: K(0) of the inputs from Widom insertions of 10,000 cycles; the reference keeps 100,000
        _GAS[g] = dict(ids=[str(x) for x in ids], split=split, n=n, k0=k0, uw=uw, Y=Y, ln=ln)
    return _GAS[g]

def second_stage(g, SP, itr=None, fp=0):
    """Copy of the Widom-only part of routes.build(): returns {id: ln Pi} for the test MOFs (split == "test"). itr: row indices of the training set in the order
    in which they are passed to the fit (None: boolean mask split == "train", as stored)."""
    d = gas_data(g); ids = d["ids"]; split = d["split"]; k0 = d["k0"]; Y = d["Y"]; assert SP["ids"] == ids
    tr = split == "train" if itr is None else itr; te = np.where(split == "test")[0]
    Wd = {h: np.load(D / f"ml_package/data/widom_{h}.npz") for h in GASES}
    k0d = {h: Wd[h]["lnK0"] for h in GASES}; uwd = {h: Wd[h]["energy_K"] for h in GASES}; Zw = design_widom(g, k0d, uwd, SP["NH"], SP["UH"], SP["geo"], SP["lnMc"], SP["lnVp"], fp=fp)
    mKw = [fit(Zw[tr], Y[tr, j] - k0[tr]) for j in range(1, 14)]
    Kw = np.c_[k0, np.column_stack([m.predict(Zw) for m in mKw]) + k0[:, None]]; Nw = np.exp(SP["NH"][g]); out = {}
    for i in te:
        nn = max(3, int(round(Nw[i])) + 1); out[ids[i]] = km.lnpi_from_nodes(Kw[i], nn)
    return out, Zw

# ---------------- metrics (copied from metrics_c.py and pressure_split.py)
def boot(x, f=np.median, n=10000, seed=0):
    r = np.random.default_rng(seed); x = np.asarray(x); s = f(x[r.integers(0, len(x), (n, len(x)))], axis=1); return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))
def gagg(rows, key):
    d = collections.defaultdict(list)
    for r in rows: d[r["group"]].append(r[key])
    return np.array([np.mean(d[k]) for k in sorted(d)])

_REF = {}
def reference(g):
    """Reference isotherms of the test MOFs at 298 K and the stored predictions of the routes kn3_geow, kn3, langmuir (read from routes_{g}.pkl)."""
    if g not in _REF:
        b = R.build(g); test = [m for m in b["test"] if m not in EXCL]; ref = {}
        for m in test:
            l0, e0, v0 = b["ref"][m]; q0 = R.loading(l0, e0, 298.0, P); ref[m] = dict(q0=q0, fl=max(1e-8, 1e-6 * q0.max()), group=b["grp"][m], Nmax=b["Nmax"][m], us=b["us"][m], uw=b["uw"][m])
        routes = {r: {m: np.asarray(b["routes"][r][m][0], float) for m in test} for r in ("kn3_geow", "kn3", "langmuir")}
        _REF[g] = dict(test=test, ref=ref, routes=routes); del b
    return _REF[g]

def isotherm298(l):
    """Uptake at 298 K from ln Pi as in metrics_c.py (the energies do not enter at the temperature of the MPD)."""
    l = R.norm(np.asarray(l, float)); return R.loading(l, np.zeros(len(l)), 298.0, P)

def per_mof(g, pred):
    """RMSRE (0.05 to 100 bar, 298 K) and relative errors at the 47 pressures for every test MOF. pred: {id: ln Pi}."""
    rf = reference(g); rows = []; rel = []
    for m in rf["test"]:
        r = rf["ref"][m]; q = isotherm298(pred[m]); q0 = r["q0"]
        rows.append(dict(mof=m, group=r["group"], rmsre=100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, r["fl"]))[EV]) ** 2)))); rel.append(((q - q0) / q0)[EV])
    return rows, np.array(rel)

def summary(rows):
    v = gagg(rows, "rmsre"); lo, hi = boot(v); return dict(n_mof=len(rows), n_group=len(v), rmsre_median=float(np.median(v)), rmsre_lo=lo, rmsre_hi=hi, rmsre_p90=float(np.quantile(v, .9)))
def paired(rows_a, rows_b):
    """Median over the parent groups of the group mean of (a - b), with the CI of the bootstrap over groups."""
    b = {r["mof"]: r for r in rows_b}; d = gagg([dict(group=r["group"], d=r["rmsre"] - b[r["mof"]]["rmsre"]) for r in rows_a], "d"); lo, hi = boot(d)
    return dict(diff=float(np.median(d)), lo=lo, hi=hi, first_better_pct=float(100 * np.mean(d < 0)))
def pressure_split(rel):
    """Definition of pressure_split.py: median over all (MOF, pressure) pairs of |q - q0|/q0, below 1 bar (0.05 <= P < 1; 18 pressures) and at or above 10 bar (15 pressures)."""
    return float(100 * np.median(np.abs(rel[:, PW < 1]))), float(100 * np.median(np.abs(rel[:, PW >= 10])))

def first_stage_errors(g, SP):
    """Test set (201 MOFs): median |N_max predicted / simulated - 1| (%), median |ln ratio|, and median |U_sat predicted - simulated| (K) where U_sat is defined."""
    rf = reference(g); idx = {m: i for i, m in enumerate(SP["ids"])}; it = np.array([idx[m] for m in rf["test"]])
    ratio = np.exp(SP["NH"][g][it]) / np.array([rf["ref"][m]["Nmax"] for m in rf["test"]]); us = np.array([rf["ref"][m]["us"] for m in rf["test"]]); ok = np.isfinite(us)
    return dict(nmax_abs_rel_err_median_pct=float(100 * np.median(np.abs(ratio - 1))), nmax_abs_ln_ratio_median=float(np.median(np.abs(np.log(ratio)))), nmax_ratio_median=float(np.median(ratio)),
                n_usat=int(ok.sum()), usat_abs_err_median_K=float(np.median(np.abs(SP["UH"][g][it][ok] - us[ok]))))

def dump(path, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as fh: w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rows)
