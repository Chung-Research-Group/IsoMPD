"""Widom-only route b1 (K(x) regressors trained on predicted N_max and U_sat, with geometry and the Widom results of the three gases):
(1) test set: errors at 250, 298, 350 K and process-relevant quantities; (2) nested grouped five-fold cross-validation over all MOFs at 298 K,
against the route of the package (kx-geometry: N_max from geometry and own-gas Widom results, regressors without U_sat)."""
import sys, pickle, csv, numpy as np, multiprocessing as mp
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
R = C.R
L = C.load(); ids = L["ids"]; split = L["split"]; grp = L["grp"]; Mc = L["Mc"]; nall = len(ids)
geo = L["CO2"]["X"][:, [L["CO2"]["names"].index(k) for k in R.GEO]]; PLD, LCD, ASA, VF, RHO = geo.T; lnMc = np.log(Mc); lnVp = np.log(VF) + lnMc - np.log(RHO); lnVg = np.log(VF) - np.log(RHO); SAc = ASA * Mc
k0 = {g: L[g]["k0"] for g in C.GASES}; uw = {g: L[g]["uw"] for g in C.GASES}; us = {g: L[g]["us"] for g in C.GASES}; lnN = {g: np.log(L[g]["n"] - 1.0) for g in C.GASES}
Wall = np.column_stack([k0[g] for g in C.GASES] + [uw[g] for g in C.GASES]); F2 = np.c_[geo, lnMc, lnVp, lnVg, SAc, Wall]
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
    return np.c_[k0[g], NH[g], k0[g] - NH[g], uw[g], UH[g], geo, lnMc, lnVp, np.column_stack([k0[h] for h in oth] + [uw[h] for h in oth] + [NH[h] for h in oth] + [UH[h] for h in oth])]
def split_err(g, lnpi, i):
    q = C.isotherm(lnpi); q0 = L[g]["q0"][i]; fl = max(1e-8, 1e-6 * q0.max()); rel = (q - q0) / np.maximum(q0, fl); return C.rmsre(q, q0), 100 * np.median(np.abs(rel[lo])), 100 * np.median(np.abs(rel[hi]))

def cv_fold(k):
    itr = np.where(FOLD != k)[0]; idx = np.where(FOLD == k)[0]; assert not set(grp[itr]) & set(grp[idx]); trm = np.zeros(nall, bool); trm[itr] = True; out = {}
    NH, UH = predicted_saturation(itr, seed=100 + k)
    for g in C.GASES:
        d = L[g]
        # route of the package: N_max from geometry, cell mass and the own-gas Widom results; regressors without U_sat trained on the simulated N_max
        F0 = np.c_[geo, lnMc, k0[g], uw[g]]; n0 = R.fit(F0[itr], lnN[g][itr]).predict(F0); Zt = np.c_[k0[g], lnN[g], k0[g] - lnN[g], uw[g]]; Zp = np.c_[k0[g], n0, k0[g] - n0, uw[g]]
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
    # ---------------- (1) test set
    tr = split == "train"; itr = np.where(tr)[0]; te = np.where((split == "test") & ~L["excl"])[0]
    NH, UH = predicted_saturation(itr); PRED = {}
    gm = lambda e: float(np.median(C.group_means(np.asarray(e), grp[te])[1]))
    print("test set, b1: median RMSRE (%) at 250 / 298 / 350 K")
    for g in C.GASES:
        d = L[g]; Z = design_b1(g, NH, UH); nn = np.maximum(3, np.rint(np.exp(NH[g])) + 1).astype(int)
        MK = [R.fit(Z[tr], d["Y"][tr, j] - k0[g][tr]) for j in range(1, 14)]; MU = [R.fit(Z[tr], d["U"][tr, j] - uw[g][tr]) for j in range(14)]
        Kp = np.c_[k0[g][te], np.column_stack([m.predict(Z[te]) for m in MK]) + k0[g][te, None]]; Up = np.column_stack([m.predict(Z[te]) for m in MU]) + uw[g][te, None]
        PRED[g] = {ids[i]: (R.norm(C.lnpi_from_nodes(Kp[j], nn[i])), R.eps_from_nodes(Up[j], nn[i])) for j, i in enumerate(te)}; row = []
        for T in (250.0, 298.0, 350.0):
            e = []
            for i in te:
                n = d["n"][i]; q0 = R.loading(R.norm(d["ln"][i, :n]), d["en"][i, :n] - d["en"][i, 0], T, PB); l, en = PRED[g][ids[i]]; e.append(C.rmsre(R.loading(l, en, T, PB), q0))
            row.append(gm(e))
        print("  ", g, " / ".join("%.1f" % v for v in row), flush=True)
    pickle.dump(PRED, open("/home/claude/x/v36/routes_b1.pkl", "wb"))
    B = {g: R.build(g) for g in C.GASES}
    def q(route, g, m, p):
        if route == "reference": l, e, _ = B[g]["ref"][m]
        elif route == "b1": l, e = PRED[g][m]
        else: l, e = B[g]["routes"][route][m]
        return R.loading(R.norm(np.asarray(l, float)), np.asarray(e, float), 298.0, np.atleast_1d(p))[0] / B[g]["Mc"][m]
    def props(route, m):
        c = {p: q(route, "CO2", m, p) for p in (0.1, 1.0, 5.0)}; n2 = {p: q(route, "N2", m, p) for p in (0.1, 1.0)}; ch4 = {p: q(route, "CH4", m, p) for p in (0.1, 1.0)}
        return dict(wc=c[1.0] - c[0.1], wc_psa=c[5.0] - c[1.0], s_n2=c[1.0] / n2[1.0], s_n2_01=c[0.1] / n2[0.1], s_ch4=c[1.0] / ch4[1.0], s_ch4_01=c[0.1] / ch4[0.1])
    test = [ids[i] for i in te]; ref = {m: props("reference", m) for m in test}
    print("\nprocess-relevant quantities at 298 K, test set: Spearman / median error (%) / of the 20 best by reference, number among the 40 best by prediction")
    print("   %-12s" % "route" + "".join("%-22s" % k for k in ("WC 1-0.1 bar", "WC 5-1 bar", "CO2/N2 1 bar", "CO2/N2 0.1 bar", "CO2/CH4 1 bar", "CO2/CH4 0.1 bar")))
    for route in ("kn3", "kn3_geow", "b1", "langmuir"):
        pr = {m: props(route, m) for m in test}; s = "   %-12s" % {"kn3": "kx", "kn3_geow": "kx-geometry", "b1": "b1", "langmuir": "Langmuir"}[route]
        for key in ("wc", "wc_psa", "s_n2", "s_n2_01", "s_ch4", "s_ch4_01"):
            p = np.array([pr[m][key] for m in test]); t = np.array([ref[m][key] for m in test]); top = set(np.argsort(-t)[:20]); s += "%-22s" % ("%.2f / %2.0f / %d" % (spearmanr(p, t)[0], 100 * np.median(np.abs(p / t - 1)), len(top & set(np.argsort(-p)[:40]))))
        print(s, flush=True)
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
    with open("/home/claude/x/v36/widom_only_cv.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
