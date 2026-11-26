"""Widom-only route, second look (test set): K(x) regressors trained on the predicted saturation values (out-of-fold predictions for
the training MOFs) instead of the simulated ones, with and without the geometry and the Widom results of the other gases.
b0: inputs ln K(0), U_W, predicted N_max, predicted U_sat of the gas.      b1: b0 + geometry + Widom results and predicted values of the other gases.
b2: as b1, but the nodes are placed on a grid of 1.25 x predicted N_max in absolute loading; beyond the simulated range, ln K is set to a low value (closed)."""
import sys, pickle, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
R = C.R
L = C.load(); ids = L["ids"]; split = L["split"]; tr = split == "train"; te = np.where((split == "test") & ~L["excl"])[0]; grp = L["grp"]; Mc = L["Mc"]; itr = np.where(tr)[0]
geo = L["CO2"]["X"][:, [L["CO2"]["names"].index(k) for k in R.GEO]]; PLD, LCD, ASA, VF, RHO = geo.T; lnMc = np.log(Mc); lnVp = np.log(VF) + lnMc - np.log(RHO); lnVg = np.log(VF) - np.log(RHO); SAc = ASA * Mc
k0 = {g: L[g]["k0"] for g in C.GASES}; uw = {g: L[g]["uw"] for g in C.GASES}; us = {g: L[g]["us"] for g in C.GASES}; lnN = {g: np.log(L[g]["n"] - 1.0) for g in C.GASES}
Wall = np.column_stack([k0[g] for g in C.GASES] + [uw[g] for g in C.GASES]); F2 = np.c_[geo, lnMc, lnVp, lnVg, SAc, Wall]
def sat_models(train_idx):
    """N_max and U_sat predictors trained on the given structures; returns predictions for all structures."""
    out = {}
    for g in C.GASES:
        nhat = R.fit(F2[train_idx], (lnN[g] - lnVp)[train_idx]).predict(F2) + lnVp
        ok = train_idx[np.isfinite(us[g][train_idx])]; F3 = np.c_[F2, nhat - lnVp]; uhat = R.fit(F3[ok], (us[g] - uw[g])[ok]).predict(F3) + uw[g]
        out[g] = (nhat, uhat)
    return out
# out-of-fold predictions for the training MOFs (inner grouped five-fold), full-training-set predictions for the others
Gt = np.unique(grp[itr]); perm = np.random.default_rng(7).permutation(len(Gt)); fo = {}
for k, part in enumerate(np.array_split(Gt[perm], 5)):
    for x in part: fo[x] = k
NH = {g: np.zeros(len(ids)) for g in C.GASES}; UH = {g: np.zeros(len(ids)) for g in C.GASES}
full = sat_models(itr)
for g in C.GASES: NH[g][:] = full[g][0]; UH[g][:] = full[g][1]
for k in range(5):
    inner = np.array([i for i in itr if fo[grp[i]] != k]); held = np.array([i for i in itr if fo[grp[i]] == k]); s = sat_models(inner)
    for g in C.GASES: NH[g][held] = s[g][0][held]; UH[g][held] = s[g][1][held]
for g in C.GASES:
    r = np.exp(NH[g][itr] - lnN[g][itr]); rt = np.exp(NH[g][te] - lnN[g][te]); print(g, "N_max ratio p10-p90: training (out of fold) %.2f-%.2f, test %.2f-%.2f" % (np.quantile(r, .1), np.quantile(r, .9), np.quantile(rt, .1), np.quantile(rt, .9)), flush=True)
pickle.dump(dict(NH=NH, UH=UH), open("/home/claude/x/v36/sat_oof.pkl", "wb"))
def gmed(e): return float(np.median(C.group_means(e, grp[te])[1]))
PB = C.P; lo = (PB >= 0.05 - 1e-12) & (PB < 1.0); hi = PB >= 10.0
def evaluate(g, lnpis):
    d = L[g]; e, el, eh = [], [], []
    for k, i in enumerate(te):
        q = C.isotherm(lnpis[k]); q0 = d["q0"][i]; fl = max(1e-8, 1e-6 * q0.max()); rel = (q - q0) / np.maximum(q0, fl)
        e.append(C.rmsre(q, q0)); el.append(100 * np.median(np.abs(rel[lo]))); eh.append(100 * np.median(np.abs(rel[hi])))
    return gmed(np.array(e)), gmed(np.array(el)), gmed(np.array(eh))
RES = {}
for g in C.GASES:
    d = L[g]; oth = [h for h in C.GASES if h != g]; n = d["n"]
    own = lambda N, U: np.c_[k0[g], N, k0[g] - N, uw[g], U]
    cross = np.column_stack([k0[h] for h in oth] + [uw[h] for h in oth] + [NH[h] for h in oth] + [UH[h] for h in oth])
    Zb0 = own(NH[g], UH[g]); Zb1 = np.c_[Zb0, geo, lnMc, lnVp, cross]
    nn = np.maximum(3, np.rint(np.exp(NH[g])) + 1).astype(int)
    # reference rows
    B = R.build(g); m = B["models"]
    Kp = np.c_[k0[g][te], np.column_stack([mm.predict(own(lnN[g], us[g])[te]) for mm in m["mK3"]]) + k0[g][te, None]]; RES[(g, "kx, simulated N_sat and U_sat")] = evaluate(g, [C.lnpi_from_nodes(Kp[k], n[i]) for k, i in enumerate(te)])
    Z = np.c_[k0[g], NH[g], k0[g] - NH[g], uw[g]]; Kp = np.c_[k0[g][te], np.column_stack([mm.predict(Z[te]) for mm in m["mK3n"]]) + k0[g][te, None]]; RES[(g, "3-input regressors, predicted N_max")] = evaluate(g, [C.lnpi_from_nodes(Kp[k], nn[i]) for k, i in enumerate(te)])
    U = UH[g].copy(); U[nn - 1 <= 4] = np.nan; Kp = np.c_[k0[g][te], np.column_stack([mm.predict(own(NH[g], U)[te]) for mm in m["mK3"]]) + k0[g][te, None]]; RES[(g, "4-input regressors, predicted N_max and U_sat")] = evaluate(g, [C.lnpi_from_nodes(Kp[k], nn[i]) for k, i in enumerate(te)])
    for name, Z in (("b0: trained on predicted values, own gas", Zb0), ("b1: b0 + geometry + other gases", Zb1)):
        M = [R.fit(Z[tr], d["Y"][tr, j] - k0[g][tr]) for j in range(1, 14)]; Kp = np.c_[k0[g][te], np.column_stack([mm.predict(Z[te]) for mm in M]) + k0[g][te, None]]
        RES[(g, name)] = evaluate(g, [C.lnpi_from_nodes(Kp[k], nn[i]) for k, i in enumerate(te)])
    # b2: nodes in absolute loading on a grid of 1.25 x predicted N_max
    cgrid = 1.25; ng = np.maximum(3, np.rint(cgrid * np.exp(NH[g])) + 1).astype(int); Yg = np.zeros((len(ids), 14))
    for i in range(len(ids)):
        lnK = np.diff(d["ln"][i, :n[i]]) + np.log(np.arange(1, n[i])); Nj = C.XN * (ng[i] - 2)
        Yg[i] = np.where(Nj <= n[i] - 2, np.interp(Nj, np.arange(n[i] - 1), lnK), lnK[-1] - 8.0)
    M = [R.fit(Zb1[tr], Yg[tr, j] - k0[g][tr]) for j in range(1, 14)]; Kp = np.c_[k0[g][te], np.column_stack([mm.predict(Zb1[te]) for mm in M]) + k0[g][te, None]]
    RES[(g, "b2: b1 on a grid of 1.25 x predicted N_max")] = evaluate(g, [C.lnpi_from_nodes(Kp[k], ng[i]) for k, i in enumerate(te)])
    print(g, flush=True)
    for (gg, name), v in RES.items():
        if gg == g: print("   %-48s RMSRE %5.2f | median abs error below 1 bar %4.1f, at 10 bar and above %4.1f" % (name, *v), flush=True)
pickle.dump(RES, open("/home/claude/x/v36/widom_only_2.pkl", "wb"))
