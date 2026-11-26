"""Does the mean energy per molecule of the saturation GCMC simulation help the K(x) model with three inputs?
Grouped five-fold cross-validation over the 2,095 MOFs (same folds as ext_cv/run2_cv.py) and the test set of the manuscript.
The saturation energy is emulated from the reference MPD (grand-canonical <U>/<N> at 273 K and 100 bar, ext_cv/common.usat_gc) with 1% noise in training and prediction,
because the energies of the saturation GCMC runs are not in the data set. Variants: K(x) (baseline), K(x) + saturation energy, extended, extended + saturation energy."""
import sys, csv, numpy as np, multiprocessing as mp
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
SEED = 2025; K = 5; L = C.load(); grp = L["grp"]; n = len(grp)
G = np.unique(grp); perm = np.random.default_rng(SEED).permutation(len(G)); fold_of = {x: k for k, part in enumerate(np.array_split(G[perm], K)) for x in part}; fold = np.array([fold_of[x] for x in grp])
BL = {}
for g in C.GASES:
    B = C.blocks(L, g); ugc, _ = C.usat_gc(L[g]); B["usat_real"] = (ugc * (1.0 + 0.01 * np.random.default_rng(99).standard_normal(n)))[:, None]; BL[g] = B
VAR = {"kx": ["base"], "kx_usat": ["base", "usat_real"], "ext": ["base", "geo", "mass", "xw", "xn"], "ext_usat": ["base", "geo", "mass", "xw", "xn", "usat_real"]}
def work(task):
    g, k = task; d = L[g]; out = {}
    if k == "test": tr = L["split"] == "train"; idx = np.where((L["split"] == "test") & ~L["excl"])[0]
    else: tr = fold != k; idx = np.where(fold == k)[0]
    for v, keys in VAR.items():
        Z = C.design(BL[g], keys); out[v] = C.errors(d, C.predict_nodes(C.fit_nodes(Z, d, tr), Z, d, idx), idx)
    return g, k, idx, out
def boot(x, nb=5000, seed=0):
    r = np.random.default_rng(seed); s = np.median(x[r.integers(0, len(x), (nb, len(x)))], axis=1); return np.percentile(s, 2.5), np.percentile(s, 97.5)
if __name__ == "__main__":
    with mp.Pool(2) as pool: res = pool.map(work, [(g, k) for g in C.GASES for k in list(range(K)) + ["test"]], chunksize=1)
    rows = []
    for name, sel in (("five-fold cross-validation", lambda k: k != "test"), ("test set", lambda k: k == "test")):
        for g in C.GASES:
            E = {v: np.full(n, np.nan) for v in VAR}
            for gg, k, idx, out in res:
                if gg == g and sel(k):
                    for v, e in out.items(): E[v][idx] = e
            ok = np.isfinite(E["kx"]); gm = {v: C.group_means(E[v][ok], grp[ok])[1] for v in VAR}
            for v, ref in (("kx", None), ("kx_usat", "kx"), ("ext", "kx"), ("ext_usat", "ext")):
                d = gm[v] - gm[ref] if ref else None; lo, hi = boot(d) if ref else (np.nan, np.nan)
                rows.append(dict(evaluation=name, gas=g, model=v, n_groups=len(gm[v]), median=round(float(np.median(gm[v])), 3), p90=round(float(np.quantile(gm[v], .9)), 3), reference=ref or "",
                                 diff=round(float(np.median(d)), 3) if ref else "", lo=round(float(lo), 3) if ref else "", hi=round(float(hi), 3) if ref else "", frac_better=round(float(np.mean(d < 0)), 3) if ref else ""))
                print(rows[-1], flush=True)
    with open("/home/claude/x/v14/c/tables/c_usat_kx.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
