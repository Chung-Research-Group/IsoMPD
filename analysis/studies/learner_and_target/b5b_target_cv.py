"""B5, cross-validated: the GBT with the unanchored target ln[K(x)/M] (node x = 0 at the Widom value) in the five folds of ext_cv/run2_cv.py (seed 2025) against the
record of the K(x) model ("baseline" of ext_cv/cv_per_structure.csv). Same inputs and GBT settings. Writes b5_target_cv.csv."""
import csv, sys, time, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
import blib as B
from blib import R
SEED = 2025; K = 5; t0 = time.time()
L = C.load(); grp = L["grp"]; n = len(grp); G = np.unique(grp); perm = np.random.default_rng(SEED).permutation(len(G)); fold_of = {}
for k, part in enumerate(np.array_split(G[perm], K)):
    for x in part: fold_of[x] = k
fold = np.array([fold_of[x] for x in grp]); gfold = np.array([fold_of[x] for x in G])
REC = list(csv.DictReader(open(f"{C.OUT}/cv_per_structure.csv"))); assert [r["mof"] for r in REC] == list(L["ids"]) and [int(r["fold"]) for r in REC] == list(fold)
rows = []
for g in C.GASES:
    d = L[g]; lnM = np.log(L["Mc"]); Z = C.design(C.blocks(L, g), C.VARIANTS["baseline"]); e = np.full(n, np.nan)
    for k in range(K):
        tr = fold != k; idx = np.where(fold == k)[0]
        M = [R.fit(Z[tr], d["Y"][tr, j] - lnM[tr]) for j in range(1, 14)]; Kp = np.c_[d["k0"][idx], np.column_stack([m.predict(Z[idx]) for m in M]) + lnM[idx, None]]; e[idx] = C.errors(d, Kp, idx)
    rec = np.array([float(r[f"{g}|baseline|298"]) for r in REC]); a = C.group_means(e, grp)[1]; b = C.group_means(rec, grp)[1]; dd = a - b; lo, hi = C.boot_median(dd)
    l9, h9 = B.boot_stat_diff(a, b, lambda x, axis: np.percentile(x, 90, axis=axis)); lm, hm = B.boot(dd, np.mean)
    rows.append(dict(gas=g, model="GBT, target ln[K(x)/M], node x = 0 at the Widom value", n_mofs=n, n_groups=len(a), median_rmsre=float(np.median(a)), p90=float(np.percentile(a, 90)), mean=float(a.mean()), kx_record_median=float(np.median(b)),
                     kx_record_p90=float(np.percentile(b, 90)), kx_record_mean=float(b.mean()), diff_to_kx_median=float(np.median(dd)), diff_lo=float(lo), diff_hi=float(hi), frac_groups_better_than_kx=float(np.mean(dd < 0)),
                     folds_better_than_kx=sum(int(np.median(dd[gfold == k]) < 0) for k in range(K)), p90_diff=float(np.percentile(a, 90) - np.percentile(b, 90)), p90_diff_lo=l9, p90_diff_hi=h9, mean_diff=float(dd.mean()), mean_diff_lo=lm, mean_diff_hi=hm))
    r = rows[-1]; print(f"{g}: unanchored target {r['median_rmsre']:.3f} p90 {r['p90']:.2f} mean {r['mean']:.3f} | K(x) record {r['kx_record_median']:.3f} p90 {r['kx_record_p90']:.2f} mean {r['kx_record_mean']:.3f} | diff {r['diff_to_kx_median']:+.3f} "
                     f"[{r['diff_lo']:+.3f}, {r['diff_hi']:+.3f}] better {100 * r['frac_groups_better_than_kx']:.1f}% folds {r['folds_better_than_kx']}/5 | p90 diff {r['p90_diff']:+.2f} [{r['p90_diff_lo']:+.2f}, {r['p90_diff_hi']:+.2f}] mean diff {r['mean_diff']:+.2f} [{r['mean_diff_lo']:+.2f}, {r['mean_diff_hi']:+.2f}]  [{time.time() - t0:.0f} s]", flush=True)
with open("b5_target_cv.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
