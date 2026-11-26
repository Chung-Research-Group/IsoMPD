"""Grouped five-fold cross-validation over all MOFs of the data set (folds over the parent groups R.GRP, seed 2025), same GBT settings.
Variants (common.VARIANTS): baseline = K(x) model (K_H, U_W, N_sat, U_sat); nousat = without U_sat; A = extended model (18 input quantities); A_nousat = extended model
without the three saturation energies. Errors at 298 K (isotherm from the predicted K nodes) and at 250 and 350 K (predicted K nodes and predicted energy nodes).
Writes cv_per_structure.csv, cv_pooled.csv, cv_per_fold.csv (298 K) and cv_temperature.csv, cv_pairs.csv (250, 298, 350 K)."""
import csv, sys, time, numpy as np, multiprocessing as mp
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
SEED = 2025; K = 5; TS = (250.0, 298.0, 350.0)
L = C.load(); grp = L["grp"]; n = len(grp)
G = np.unique(grp); perm = np.random.default_rng(SEED).permutation(len(G)); fold_of = {}
for k, part in enumerate(np.array_split(G[perm], K)):
    for x in part: fold_of[x] = k
fold = np.array([fold_of[x] for x in grp])
BL = {g: C.blocks(L, g) for g in C.GASES}; VAR = dict(C.VARIANTS)
PAIRS = (("baseline", "nousat"), ("A", "A_nousat"), ("A", "baseline"), ("A_nousat", "nousat"), ("A_nousat", "baseline"))

def work(task):
    g, k = task; d = L[g]; tr = fold != k; idx = np.where(fold == k)[0]; out = {}
    assert not set(grp[tr]) & set(grp[idx])                       # no parent group on both sides
    for v, keys in VAR.items():
        Z = C.design(BL[g], keys); Kp = C.predict_nodes(C.fit_nodes(Z, d, tr), Z, d, idx); Up = C.predict_u(C.fit_u(Z, d, tr), Z, d, idx)
        out[v] = {298.0: C.errors(d, Kp, idx), 250.0: C.errors_T(d, Kp, Up, idx, 250.0), 350.0: C.errors_T(d, Kp, Up, idx, 350.0), "check298": C.errors_T(d, Kp, Up, idx, 298.0)}
    return g, k, idx, out

if __name__ == "__main__":
    t0 = time.time(); print("MOFs", n, "groups", len(G), "fold sizes (MOFs):", np.bincount(fold), "groups:", [len(set(grp[fold == k])) for k in range(K)], flush=True)
    with mp.Pool(2) as pool: res = pool.map(work, [(g, k) for g in C.GASES for k in range(K)], chunksize=1)
    E = {(g, v, T): np.full(n, np.nan) for g in C.GASES for v in VAR for T in TS + ("check298",)}
    for g, k, idx, out in res:
        for v, e in out.items():
            for T in e: E[(g, v, T)][idx] = e[T]
    assert all(np.isfinite(e).all() for e in E.values())
    # the two implementations of the isotherm at 298 K (common.isotherm and routes.loading) agree
    print("298 K, two implementations: largest difference %.2e" % max(float(np.abs(E[(g, v, 298.0)] - E[(g, v, "check298")]).max()) for g in C.GASES for v in VAR), flush=True)
    with open(f"{C.OUT}/cv_per_structure.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["mof", "group", "fold", "split_fixed"] + [f"{g}|{v}|{T:.0f}" for g in C.GASES for v in VAR for T in TS])
        for i in range(n): w.writerow([L["ids"][i], grp[i], fold[i], L["split"][i]] + [f"{E[(g, v, T)][i]:.6g}" for g in C.GASES for v in VAR for T in TS])
    rows = []; frows = []; trows = []; prows = []
    for g in C.GASES:
        gfold = np.array([fold_of[x] for x in np.unique(grp)])
        for T in TS:
            gm = {v: C.group_means(E[(g, v, T)], grp)[1] for v in VAR}
            for v in VAR:
                a = gm[v]; trows.append(dict(gas=g, T=T, inputs=v, n_mofs=n, n_groups=len(a), median_rmsre=np.median(a), p90=np.percentile(a, 90), mean=a.mean()))
            for A, B in PAIRS:
                dd = gm[A] - gm[B]; lo, hi = C.boot_median(dd); prows.append(dict(gas=g, T=T, first=A, second=B, diff_median=np.median(dd), diff_lo=lo, diff_hi=hi, frac_groups_first_better=np.mean(dd < 0),
                                                                                  folds_first_better=sum(int(np.median(dd[gfold == k]) < 0) for k in range(K))))
            if T != 298.0: continue
            for v in VAR:
                a, b = gm[v], gm["baseline"]; lo, hi = C.boot_median(a - b); la, ha = C.boot_median(a - gm["A"])
                rows.append(dict(gas=g, inputs=v, n_mofs=n, n_groups=len(a), median_rmsre=np.median(a), p90=np.percentile(a, 90), mean=a.mean(), diff_to_baseline_median=np.median(a - b), diff_lo=lo, diff_hi=hi,
                                 frac_groups_improved=np.mean(a < b), diff_to_A_median=np.median(a - gm["A"]), diff_to_A_lo=la, diff_to_A_hi=ha))
                for k in range(K):
                    s = gfold == k; frows.append(dict(gas=g, inputs=v, fold=k, n_groups=int(s.sum()), median_rmsre=np.median(a[s]), diff_to_baseline_median=np.median((a - b)[s])))
    for name, rr in (("cv_pooled.csv", rows), ("cv_per_fold.csv", frows), ("cv_temperature.csv", trows), ("cv_pairs.csv", prows)):
        with open(f"{C.OUT}/{name}", "w", newline="") as f: w = csv.DictWriter(f, fieldnames=list(rr[0])); w.writeheader(); w.writerows(rr)
    print("\nmedian over group means of RMSRE (%), pooled over the 5 held-out folds")
    for r in trows: print(f"{r['gas']:4s} {r['T']:.0f} K {r['inputs']:9s} {r['median_rmsre']:6.2f}  p90 {r['p90']:5.1f}")
    print("\npaired differences (first - second), median over groups (95% bootstrap), folds in which the first is better")
    for r in prows: print(f"{r['gas']:4s} {r['T']:.0f} K {r['first']:9s} - {r['second']:9s} {r['diff_median']:+.2f} ({r['diff_lo']:+.2f} to {r['diff_hi']:+.2f})  better for {100 * r['frac_groups_first_better']:.0f}% of groups, {r['folds_first_better']} of {K} folds")
    print("total %.0fs" % (time.time() - t0))
