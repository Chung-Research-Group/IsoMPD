"""B3. Grouped five-fold cross-validation over all 2,064 MOFs (1,633 parent groups) with the folds of ext_cv/run2_cv.py (seed 2025): polynomial ridge
against the record of the GBT K(x) model ("baseline" of ext_cv/cv_per_structure.csv and cv_pooled.csv). Statistics as run2_cv.py: C.group_means, median over groups,
np.percentile(., 90), C.boot_median (10,000 resamples of the groups, default_rng(0)). The GBT is also refitted here as a check of the folds and of the pipeline.
Writes b3_cv.csv and b3_cv_per_structure.csv."""
import csv, sys, time, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
import blib as B
SEED = 2025; K = 5; t0 = time.time()
L = C.load(); grp = L["grp"]; n = len(grp)
G = np.unique(grp); perm = np.random.default_rng(SEED).permutation(len(G)); fold_of = {}
for k, part in enumerate(np.array_split(G[perm], K)):
    for x in part: fold_of[x] = k
fold = np.array([fold_of[x] for x in grp]); gfold = np.array([fold_of[x] for x in G])
REC = list(csv.DictReader(open(f"{C.OUT}/cv_per_structure.csv"))); assert [r["mof"] for r in REC] == list(L["ids"]) and [int(r["fold"]) for r in REC] == list(fold)
POOL = {r["gas"]: r for r in csv.DictReader(open(f"{C.OUT}/cv_pooled.csv")) if r["inputs"] == "baseline"}
print("MOFs", n, "groups", len(G), "fold sizes (MOFs):", np.bincount(fold), "; folds identical to the fold column of cv_per_structure.csv", flush=True)
rows = []; per = {"mof": list(L["ids"]), "group": list(grp), "fold": list(fold)}
for g in C.GASES:
    d = L[g]; lnM = np.log(L["Mc"]); lnN = np.log(d["n"] - 1.0); miss = np.isnan(d["us"]); usf = np.where(miss, d["uw"], d["us"])
    Za = np.c_[d["k0"] - lnM, lnN - lnM, d["uw"], usf]; Zb = np.c_[Za, miss.astype(float)]; Zg = C.design(C.blocks(L, g), C.VARIANTS["baseline"])
    rec = {T: np.array([float(r[f"{g}|baseline|{T}"]) for r in REC]) for T in (250, 298, 350)}
    gm_rec = {T: C.group_means(rec[T], grp)[1] for T in rec}
    assert abs(np.median(gm_rec[298]) - float(POOL[g]["median_rmsre"])) < 1e-4, (np.median(gm_rec[298]), POOL[g]["median_rmsre"])
    cases = {"gbt_refit": (None, None, Zg), "poly1a": (1, False, Za), "poly2a": (2, False, Za), "poly3a": (3, False, Za), "poly2a_ols": (2, True, Za), "poly1b": (1, False, Zb), "poly2b": (2, False, Zb), "poly3b": (3, False, Zb), "poly2c": (2, False, Zb)}
    E = {(c, T): np.full(n, np.nan) for c in cases for T in (250, 298, 350)}
    for k in range(K):
        tr = fold != k; idx = np.where(fold == k)[0]; assert not set(grp[tr]) & set(grp[idx])
        for c, (deg, ols, Z) in cases.items():
            if c == "gbt_refit": Kp = C.predict_nodes(C.fit_nodes(Z, d, tr), Z, d, idx)
            else:
                mk = (lambda: B.poly_c(deg, ols)) if c.endswith("c") else (lambda: B.poly(deg, ols))
                MK = [mk().fit(Z[tr], d["Y"][tr, j] - d["k0"][tr]) for j in range(1, 14)]; Kp = np.c_[d["k0"][idx], np.column_stack([m.predict(Z[idx]) for m in MK]) + d["k0"][idx, None]]
            E[(c, 298)][idx] = C.errors(d, Kp, idx)
            if c in ("poly2a", "poly2b"):                                  # energy nodes for 250 and 350 K, as C.fit_u / C.predict_u / C.errors_T
                MU = [B.poly(deg, ols).fit(Z[tr], d["U"][tr, j] - d["uw"][tr]) for j in range(14)]; Up = np.column_stack([m.predict(Z[idx]) for m in MU]) + d["uw"][idx, None]
                for T in (250, 350): E[(c, T)][idx] = C.errors_T(d, Kp, Up, idx, float(T))
        print(f"  {g} fold {k} done [{time.time() - t0:.0f} s]", flush=True)
    dmax = float(np.abs(E[("gbt_refit", 298)] - rec[298]).max()); rel = float(np.abs(E[("gbt_refit", 298)] / rec[298] - 1).max())
    print(f"{g}: record of the GBT from cv_per_structure.csv: median {np.median(gm_rec[298]):.4f} (cv_pooled.csv {float(POOL[g]['median_rmsre']):.4f}); GBT refitted here: median "
          f"{np.median(C.group_means(E[('gbt_refit', 298)], grp)[1]):.4f}, largest |difference| per structure {dmax:.2e} (relative {rel:.1e}; the file has 6 significant digits)", flush=True)
    for c in cases:
        for T in (298, 250, 350):
            e = E[(c, T)]
            if not np.isfinite(e).all(): continue
            a = C.group_means(e, grp)[1]; dd = a - gm_rec[T]; lo, hi = C.boot_median(dd); l2, h2 = B.boot(dd); l9, h9 = B.boot_stat_diff(a, gm_rec[T], lambda x, axis: np.percentile(x, 90, axis=axis)); lm, hm = B.boot(dd, np.mean)
            rows.append(dict(gas=g, T=T, model=c, n_mofs=n, n_groups=len(a), median_rmsre=float(np.median(a)), p90=float(np.percentile(a, 90)), mean=float(a.mean()), gbt_record_median=float(np.median(gm_rec[T])), gbt_record_p90=float(np.percentile(gm_rec[T], 90)),
                             gbt_record_mean=float(gm_rec[T].mean()), diff_to_gbt_median=float(np.median(dd)), diff_lo=float(lo), diff_hi=float(hi), diff_lo_boot_metrics_c=l2, diff_hi_boot_metrics_c=h2, frac_groups_better_than_gbt=float(np.mean(dd < 0)),
                             folds_better_than_gbt=sum(int(np.median(dd[gfold == k]) < 0) for k in range(K)), p90_diff=float(np.percentile(a, 90) - np.percentile(gm_rec[T], 90)), p90_diff_lo=l9, p90_diff_hi=h9,
                             mean_diff=float(dd.mean()), mean_diff_lo=lm, mean_diff_hi=hm, max_group=float(a.max()), gbt_record_max_group=float(gm_rec[T].max())))
            r = rows[-1]; per[f"{g}|{c}|{T}"] = [f"{x:.6g}" for x in e]
            print(f"  {g} {T} K {c:11s} median {r['median_rmsre']:.3f} p90 {r['p90']:.2f} mean {r['mean']:.3f} | GBT record {r['gbt_record_median']:.3f} p90 {r['gbt_record_p90']:.2f} mean {r['gbt_record_mean']:.3f} | "
                  f"diff {r['diff_to_gbt_median']:+.3f} [{r['diff_lo']:+.3f}, {r['diff_hi']:+.3f}] better {100 * r['frac_groups_better_than_gbt']:.1f}% folds {r['folds_better_than_gbt']}/5 | p90 diff {r['p90_diff']:+.2f} [{r['p90_diff_lo']:+.2f}, {r['p90_diff_hi']:+.2f}] mean diff {r['mean_diff']:+.2f} [{r['mean_diff_lo']:+.2f}, {r['mean_diff_hi']:+.2f}] max {r['max_group']:.0f} vs {r['gbt_record_max_group']:.0f}", flush=True)
with open("b3_cv.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open("b3_cv_per_structure.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(list(per)); w.writerows(zip(*per.values()))
print("total %.0f s" % (time.time() - t0))
