"""D5: nested grouped five-fold cross-validation of the Widom-only model (route "b1") and of the K(x) model ("kx") over all 2,064 MOFs at 298 K.
Copy of the functions of /home/claude/x/v37/widom_only_cv.py (the source of the SI numbers wcv.*), without the route "kx-geometry" and without multiprocessing;
in addition to the three numbers per structure of the original (RMSRE; median |relative error| below 1 bar and at or above 10 bar), the relative errors at the
47 pressures are kept, so that paired differences with CIs can be computed.
Usage: python3 d5_cv.py 0 1 2 3 4   (folds to compute; writes d5_cv_fold<k>.pkl)      python3 d5_cv.py agg   (writes d5_cv.csv and d5_cv_bands.csv)"""
import sys, time, pickle, csv, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
import dlib as DL
R = C.R; PB = C.P; lo = (PB >= 0.05 - 1e-12) & (PB < 1.0); hi = PB >= 10.0; EVI = np.where(C.EV)[0]
if sys.argv[1] != "agg":
    t0 = time.time(); L = C.load(); ids = L["ids"]; split = L["split"]; grp = L["grp"]; Mc = L["Mc"]; nall = len(ids)
    geo = L["CO2"]["X"][:, [L["CO2"]["names"].index(k) for k in R.GEO]]; PLD, LCD, ASA, VF, RHO = geo.T; lnMc = np.log(Mc); lnVp = np.log(VF) + lnMc - np.log(RHO); lnVg = np.log(VF) - np.log(RHO); SAc = ASA * Mc
    k0 = {g: L[g]["k0"] for g in C.GASES}; uw = {g: L[g]["uw"] for g in C.GASES}; us = {g: L[g]["us"] for g in C.GASES}; lnN = {g: np.log(L[g]["n"] - 1.0) for g in C.GASES}
    Wall = np.column_stack([k0[g] - lnMc for g in C.GASES] + [uw[g] for g in C.GASES]); F2 = np.c_[geo, lnVg, Wall]
    def sat_models(train_idx):
        out = {}
        for g in C.GASES:
            nhat = R.fit(F2[train_idx], (lnN[g] - lnVp)[train_idx]).predict(F2) + lnVp
            ok = train_idx[np.isfinite(us[g][train_idx])]; F3 = np.c_[F2, nhat - lnVp]; out[g] = (nhat, R.fit(F3[ok], (us[g] - uw[g])[ok]).predict(F3) + uw[g])
        return out
    def predicted_saturation(itr, seed=7):
        Gt = np.unique(grp[itr]); perm = np.random.default_rng(seed).permutation(len(Gt)); fo = {}
        for k, part in enumerate(np.array_split(Gt[perm], 5)):
            for x in part: fo[x] = k
        full = sat_models(itr); NH = {g: full[g][0].copy() for g in C.GASES}; UH = {g: full[g][1].copy() for g in C.GASES}; f = np.array([fo[grp[i]] for i in itr])
        for k in range(5):
            s = sat_models(itr[f != k]); held = itr[f == k]
            for g in C.GASES: NH[g][held] = s[g][0][held]; UH[g][held] = s[g][1][held]
        return NH, UH
    def split_err(g, lnpi, i):
        q = C.isotherm(lnpi); q0 = L[g]["q0"][i]; fl = max(1e-8, 1e-6 * q0.max()); rel = (q - q0) / np.maximum(q0, fl)
        return np.r_[C.rmsre(q, q0), 100 * np.median(np.abs(rel[lo])), 100 * np.median(np.abs(rel[hi])), rel[EVI]]
    G = np.unique(grp); perm = np.random.default_rng(2025).permutation(len(G)); fold_of = {}
    for k, part in enumerate(np.array_split(G[perm], 5)):
        for x in part: fold_of[x] = k
    FOLD = np.array([fold_of[x] for x in grp])
    for k in [int(a) for a in sys.argv[1:]]:
        t1 = time.time(); itr = np.where(FOLD != k)[0]; idx = np.where(FOLD == k)[0]; assert not set(grp[itr]) & set(grp[idx]); out = {}
        NH, UH = predicted_saturation(itr, seed=100 + k)
        for g in C.GASES:
            d = L[g]; Zt = np.c_[k0[g] - lnMc, lnN[g] - lnMc, k0[g] - lnN[g], uw[g]]
            Z = R.design_widom(g, k0, uw, NH, UH, geo, lnMc, lnVp); M = [R.fit(Z[itr], d["Y"][itr, j] - k0[g][itr]) for j in range(1, 14)]; Kp = np.c_[k0[g][idx], np.column_stack([m.predict(Z[idx]) for m in M]) + k0[g][idx, None]]
            nn = np.maximum(3, np.rint(np.exp(NH[g])) + 1).astype(int); out[(g, "b1")] = np.array([split_err(g, C.lnpi_from_nodes(Kp[j], nn[i]), i) for j, i in enumerate(idx)])
            Zs = np.c_[Zt, us[g]]; M = [R.fit(Zs[itr], d["Y"][itr, j] - k0[g][itr]) for j in range(1, 14)]; Kp = np.c_[k0[g][idx], np.column_stack([m.predict(Zs[idx]) for m in M]) + k0[g][idx, None]]
            out[(g, "kx")] = np.array([split_err(g, C.lnpi_from_nodes(Kp[j], d["n"][i]), i) for j, i in enumerate(idx)])
        pickle.dump(dict(k=k, idx=idx, out=out, grp=grp, ids=ids), open("d5_cv_fold%d.pkl" % k, "wb")); print("fold %d: %d structures, %.0f s (load %.0f s)" % (k, len(idx), time.time() - t1, t1 - t0)); sys.stdout.flush()
else:
    F = [pickle.load(open("d5_cv_fold%d.pkl" % k, "rb")) for k in range(5)]; grp = F[0]["grp"]; nall = len(grp); E = {}
    for f in F:
        for key, v in f["out"].items():
            if key not in E: E[key] = np.full((nall, v.shape[1]), np.nan)
            E[key][f["idx"]] = v
    assert all(np.isfinite(v).all() for v in E.values()); G = np.unique(grp); print("structures", nall, "parent groups", len(G))
    gm = lambda x: C.group_means(x, grp)[1]; PWc = PB[C.EV]
    SRC = {(r["gas"], r["route"]): r for r in csv.DictReader(open("/home/claude/x/v37/widom_only_cv.csv"))}; rows = []; bands = []; maxdiff = 0.0
    RANGES = {"all (RMSRE)": None, "below_1bar": PWc < 1.0, "1_to_10bar": (PWc >= 1.0) & (PWc < 10.0), "from_10bar": PWc >= 10.0}
    edges = [0.05 * (1 - 1e-9), 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0 * (1 + 1e-9)]; BANDS = {"%g_to_%g_bar" % (round(a, 2), round(b, 0) if b > 99 else b): (PWc >= a) & (PWc < b) for a, b in zip(edges[:-1], edges[1:])}
    for g in C.GASES:
        for v in ("kx", "b1"):
            a = [float(np.median(gm(E[(g, v)][:, j]))) for j in range(3)]; s = SRC[(g, v)]; maxdiff = max(maxdiff, *(abs(x - float(s[k])) for x, k in zip(a, ("rmsre", "low", "high"))))
        per = lambda v, sel: E[(g, v)][:, 0] if sel is None else 100 * np.median(np.abs(E[(g, v)][:, 3:][:, sel]), axis=1)
        for name, sel in RANGES.items():
            a = gm(per("b1", sel)); b = gm(per("kx", sel)); d = a - b; ci = DL.boot(d); ca = DL.boot(a); cb = DL.boot(b)
            rows.append(dict(gas=g, pressure_range=name, n_pressures=47 if sel is None else int(sel.sum()), n_mof=nall, n_group=len(G), widom_only=float(np.median(a)), widom_only_lo=ca[0], widom_only_hi=ca[1], kx=float(np.median(b)), kx_lo=cb[0], kx_hi=cb[1],
                             paired_diff_widom_only_minus_kx=float(np.median(d)), paired_lo=ci[0], paired_hi=ci[1], widom_only_better_pct=float(100 * np.mean(d < 0)),
                             widom_only_pooled=np.nan if sel is None else float(100 * np.median(np.abs(E[(g, "b1")][:, 3:][:, sel]))), kx_pooled=np.nan if sel is None else float(100 * np.median(np.abs(E[(g, "kx")][:, 3:][:, sel])))))
            r = rows[-1]; print("%-3s %-12s Widom-only %5.2f [%5.2f, %5.2f] K(x) %5.2f [%5.2f, %5.2f] paired %+.2f [%+.2f, %+.2f] | pooled %5.2f vs %5.2f" % (g, name, r["widom_only"], *ca, r["kx"], *cb, r["paired_diff_widom_only_minus_kx"], *ci, r["widom_only_pooled"], r["kx_pooled"]))
        for name, sel in BANDS.items():
            a = gm(per("b1", sel)); b = gm(per("kx", sel)); d = a - b; ci = DL.boot(d)
            bands.append(dict(gas=g, band=name, n_pressures=int(sel.sum()), widom_only=float(np.median(a)), kx=float(np.median(b)), paired_diff_widom_only_minus_kx=float(np.median(d)), paired_lo=ci[0], paired_hi=ci[1]))
            print("%-3s %-15s Widom-only %5.2f K(x) %5.2f paired %+.2f [%+.2f, %+.2f]" % (g, name, np.median(a), np.median(b), np.median(d), *ci))
    print("reproduction of /home/claude/x/v37/widom_only_cv.csv (routes kx and b1, 18 values): largest absolute difference %.3g" % maxdiff)
    DL.dump("d5_cv.csv", rows); DL.dump("d5_cv_bands.csv", bands)
