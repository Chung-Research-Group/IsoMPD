"""K(x) model with one GCMC point as an anchor (emulated with the reference MPDs).
For each MOF and gas, one GCMC simulation is run at the pressure at which the Langmuir model with the same inputs predicts half of the saturation loading,
ln(P*/P0) = ln N_sat - ln K(0), capped at 100 bar; the pressure follows from the inputs alone. The simulation is emulated by the mean loading of the reference MPD at P* and 298 K
with 2% multiplicative noise. Its result enters the model as two further inputs: the fractional loading x_a = <N>/(N_max - 1) and ln K_a - ln K(0), with
ln K_a = ln(<N> + 1) - ln(P*/P0), the value of ln K at the most probable loading. The 13 nodes are predicted as before.
Five-fold grouped cross-validation (folds of ext_cv/run2_cv.py) and the test set. Writes tables/c_anchor_gcmc.csv."""
import sys, csv, numpy as np, multiprocessing as mp
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
SEED = 2025; K = 5; L = C.load(); grp = L["grp"]; n = len(grp)
G = np.unique(grp); perm = np.random.default_rng(SEED).permutation(len(G)); fold_of = {x: k for k, part in enumerate(np.array_split(G[perm], K)) for x in part}; fold = np.array([fold_of[x] for x in grp])
BL = {}; INFO = {}
for g in C.GASES:
    d = L[g]; B = C.blocks(L, g); ugc, _ = C.usat_gc(d); B["usat_real"] = (ugc * (1.0 + 0.01 * np.random.default_rng(99).standard_normal(n)))[:, None]
    nsat = (d["n"] - 1.0) / 1.1; lp = np.minimum(np.log(nsat) - d["k0"], np.log(100.0 / C.P0)); rng = np.random.default_rng(11)
    Na = np.array([C.isotherm(d["ln"][i, :d["n"][i]], lp=np.array([lp[i]]))[0] for i in range(n)]) * (1.0 + 0.02 * rng.standard_normal(n)); Na = np.clip(Na, 0.05, d["n"] - 1.0)
    lnKa = np.log(Na + 1.0) - lp; xa = Na / (d["n"] - 2.0)
    true = np.array([np.interp(Na[i], np.arange(d["n"][i] - 1), d["ln"][i, 1:d["n"][i]] - d["ln"][i, :d["n"][i] - 1] + np.log(np.arange(d["n"][i] - 1) + 1.0)) for i in range(n)])
    B["anchor"] = np.c_[xa, lnKa - d["k0"]]; BL[g] = B
    INFO[g] = dict(x_median=float(np.median(xa)), x_p10=float(np.quantile(xa, .1)), x_p90=float(np.quantile(xa, .9)), capped=float(np.mean(lp >= np.log(100.0 / C.P0) - 1e-9)), dev_median=float(np.median(np.abs(lnKa - true))), dev_p90=float(np.quantile(np.abs(lnKa - true), .9)))
VAR = {"kx": ["base"], "kx_anchor": ["base", "anchor"], "ext_usat": ["base", "geo", "mass", "xw", "xn", "usat_real"], "ext_usat_anchor": ["base", "geo", "mass", "xw", "xn", "usat_real", "anchor"]}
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
    for g in C.GASES: print(g, "anchor: x median %.2f (10th to 90th percentile %.2f to %.2f); pressure capped at 100 bar for %.0f%% of the MOFs; |ln K_a - true ln K| median %.3f, P90 %.3f" % (INFO[g]["x_median"], INFO[g]["x_p10"], INFO[g]["x_p90"], 100 * INFO[g]["capped"], INFO[g]["dev_median"], INFO[g]["dev_p90"]), flush=True)
    with mp.Pool(2) as pool: res = pool.map(work, [(g, k) for g in C.GASES for k in list(range(K)) + ["test"]], chunksize=1)
    rows = []
    for name, sel in (("five-fold cross-validation", lambda k: k != "test"), ("test set", lambda k: k == "test")):
        for g in C.GASES:
            E = {v: np.full(n, np.nan) for v in VAR}
            for gg, k, idx, out in res:
                if gg == g and sel(k):
                    for v, e in out.items(): E[v][idx] = e
            ok = np.isfinite(E["kx"]); gm = {v: C.group_means(E[v][ok], grp[ok])[1] for v in VAR}
            for v, ref in (("kx", None), ("kx_anchor", "kx"), ("ext_usat", None), ("ext_usat_anchor", "ext_usat")):
                dd = gm[v] - gm[ref] if ref else None; lo, hi = boot(dd) if ref else (np.nan, np.nan)
                rows.append(dict(evaluation=name, gas=g, model=v, n_groups=len(gm[v]), median=round(float(np.median(gm[v])), 3), p90=round(float(np.quantile(gm[v], .9)), 3), reference=ref or "", diff=round(float(np.median(dd)), 3) if ref else "", lo=round(float(lo), 3) if ref else "", hi=round(float(hi), 3) if ref else ""))
                r = rows[-1]; print(f"{name[:9]:9s} {g:3s} {v:16s} median {r['median']:5.2f}  P90 {r['p90']:5.1f}" + (f"  vs {ref}: {r['diff']:+.2f} ({r['lo']:+.2f}, {r['hi']:+.2f})" if ref else ""), flush=True)
    with open("/home/claude/x/v14/c/tables/c_anchor_gcmc.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
