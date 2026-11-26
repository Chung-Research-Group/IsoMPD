"""Widom-only model (version 37, inputs per mass of the simulation cell): nested grouped five-fold cross-validation over all MOFs at 298 K,
against the simpler route (kx-geometry: N_max from geometry and own-gas Widom results, regressors without U_sat) and the K(x) model.
Both stages are trained without the parent groups of the fold that is predicted. Writes widom_only_cv.csv next to this script."""
import sys, pickle, csv, numpy as np, multiprocessing as mp
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
R = C.R
L = C.load(); ids = L["ids"]; split = L["split"]; grp = L["grp"]; Mc = L["Mc"]; nall = len(ids)
geo = L["CO2"]["X"][:, [L["CO2"]["names"].index(k) for k in R.GEO]]; PLD, LCD, ASA, VF, RHO = geo.T; lnMc = np.log(Mc); lnVp = np.log(VF) + lnMc - np.log(RHO); lnVg = np.log(VF) - np.log(RHO); SAc = ASA * Mc
k0 = {g: L[g]["k0"] for g in C.GASES}; uw = {g: L[g]["uw"] for g in C.GASES}; us = {g: L[g]["us"] for g in C.GASES}; lnN = {g: np.log(L[g]["n"] - 1.0) for g in C.GASES}
Wall = np.column_stack([k0[g] - lnMc for g in C.GASES] + [uw[g] for g in C.GASES]); F2 = np.c_[geo, lnVg, Wall]
PB = C.P; lo = (PB >= 0.05 - 1e-12) & (PB < 1.0); hi = PB >= 10.0

def sat_models(train_idx):
    out = {}
    for g in C.GASES:
        nhat = R.fit(F2[train_idx], (lnN[g] - lnVp)[train_idx]).predict(F2) + lnVp
        ok = train_idx[np.isfinite(us[g][train_idx])]; F3 = np.c_[F2, nhat - lnVp]; out[g] = (nhat, R.fit(F3[ok], (us[g] - uw[g])[ok]).predict(F3) + uw[g])
    return out
def predicted_saturation(itr, seed=7):
    """Predicted ln N_max and U_sat for all structures: out of fold for the structures of itr, from the model of all of itr for the others."""
    Gt = np.unique(grp[itr]); perm = np.random.default_rng(seed).permutation(len(Gt)); fo = {}
    for k, part in enumerate(np.array_split(Gt[perm], 5)):
        for x in part: fo[x] = k
    full = sat_models(itr); NH = {g: full[g][0].copy() for g in C.GASES}; UH = {g: full[g][1].copy() for g in C.GASES}; f = np.array([fo[grp[i]] for i in itr])
    for k in range(5):
        s = sat_models(itr[f != k]); held = itr[f == k]
        for g in C.GASES: NH[g][held] = s[g][0][held]; UH[g][held] = s[g][1][held]
    return NH, UH
def design_b1(g, NH, UH):
    oth = [h for h in C.GASES if h != g]
    return R.design_widom(g, k0, uw, NH, UH, geo, lnMc, lnVp)
def split_err(g, lnpi, i):
    q = C.isotherm(lnpi); q0 = L[g]["q0"][i]; fl = max(1e-8, 1e-6 * q0.max()); rel = (q - q0) / np.maximum(q0, fl); return C.rmsre(q, q0), 100 * np.median(np.abs(rel[lo])), 100 * np.median(np.abs(rel[hi]))

def cv_fold(k):
    itr = np.where(FOLD != k)[0]; idx = np.where(FOLD == k)[0]; assert not set(grp[itr]) & set(grp[idx]); trm = np.zeros(nall, bool); trm[itr] = True; out = {}
    NH, UH = predicted_saturation(itr, seed=100 + k)
    for g in C.GASES:
        d = L[g]
        # route of the package: N_max from geometry, cell mass and the own-gas Widom results; regressors without U_sat trained on the simulated N_max
        F0 = np.c_[geo, k0[g] - lnMc, uw[g]]; n0 = R.fit(F0[itr], (lnN[g] - lnMc)[itr]).predict(F0) + lnMc; Zt = np.c_[k0[g] - lnMc, lnN[g] - lnMc, k0[g] - lnN[g], uw[g]]; Zp = np.c_[k0[g] - lnMc, n0 - lnMc, k0[g] - n0, uw[g]]
        M = [R.fit(Zt[itr], d["Y"][itr, j] - k0[g][itr]) for j in range(1, 14)]; Kp = np.c_[k0[g][idx], np.column_stack([m.predict(Zp[idx]) for m in M]) + k0[g][idx, None]]
        nn = np.maximum(3, np.rint(np.exp(n0)) + 1).astype(int); out[(g, "kx-geometry")] = np.array([split_err(g, C.lnpi_from_nodes(Kp[j], nn[i]), i) for j, i in enumerate(idx)])
        Z = design_b1(g, NH, UH); M = [R.fit(Z[itr], d["Y"][itr, j] - k0[g][itr]) for j in range(1, 14)]; Kp = np.c_[k0[g][idx], np.column_stack([m.predict(Z[idx]) for m in M]) + k0[g][idx, None]]
        nn = np.maximum(3, np.rint(np.exp(NH[g])) + 1).astype(int); out[(g, "b1")] = np.array([split_err(g, C.lnpi_from_nodes(Kp[j], nn[i]), i) for j, i in enumerate(idx)])
        # K(x) model with the simulated values, for the pressure-resolved errors
        Zs = np.c_[Zt, us[g]]; M = [R.fit(Zs[itr], d["Y"][itr, j] - k0[g][itr]) for j in range(1, 14)]; Kp = np.c_[k0[g][idx], np.column_stack([m.predict(Zs[idx]) for m in M]) + k0[g][idx, None]]
        out[(g, "kx")] = np.array([split_err(g, C.lnpi_from_nodes(Kp[j], d["n"][i]), i) for j, i in enumerate(idx)])
        out[(g, "nratio")] = np.exp(NH[g][idx] - lnN[g][idx]); ok = np.isfinite(us[g][idx]); out[(g, "uerr")] = np.where(ok, UH[g][idx] - us[g][idx], np.nan)
    return k, idx, out

if __name__ == "__main__":
    # ---------------- (2) nested cross-validation
    G = np.unique(grp); perm = np.random.default_rng(2025).permutation(len(G)); fold_of = {}
    for k, part in enumerate(np.array_split(G[perm], 5)):
        for x in part: fold_of[x] = k
    FOLD = np.array([fold_of[x] for x in grp]); globals()["FOLD"] = FOLD
    with mp.Pool(2) as pool: res = pool.map(cv_fold, range(5), chunksize=1)
    E = {}
    for k, idx, out in res:
        for key, v in out.items():
            if key not in E: E[key] = np.full((nall,) + v.shape[1:], np.nan)
            E[key][idx] = v
    print("\nnested five-fold cross-validation, 2,064 MOFs: median over the parent groups of RMSRE (%) | median abs error below 1 bar | at 10 bar and above")
    rows = []
    for g in C.GASES:
        for v in ("kx", "kx-geometry", "b1"):
            a = [np.median(C.group_means(E[(g, v)][:, j], grp)[1]) for j in range(3)]; print("   %-4s %-12s %5.2f | %4.1f | %4.1f" % (g, v, *a)); rows.append(dict(gas=g, route=v, rmsre=a[0], low=a[1], high=a[2]))
        dd = C.group_means(E[(g, "b1")][:, 0], grp)[1] - C.group_means(E[(g, "kx-geometry")][:, 0], grp)[1]; lo_, hi_ = C.boot_median(dd)
        print("   %-4s b1 - kx-geometry: %+.2f (CI %+.2f to %+.2f); b1 better for %.0f%% of the groups" % (g, np.median(dd), lo_, hi_, 100 * np.mean(dd < 0)))
        r = E[(g, "nratio")]; u = E[(g, "uerr")]; print("   %-4s predicted N_max / simulated: p10-p90 %.2f-%.2f; U_sat error: median abs %.0f K" % (g, np.quantile(r, .1), np.quantile(r, .9), np.nanmedian(np.abs(u))))
    with open("/home/claude/x/v37/widom_only_cv.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
