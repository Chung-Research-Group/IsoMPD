"""(1) Effect of removing the Br-containing structures (list from the MOFid strings of the CoRE MOF 2024 information file; 336 structures without a MOFid are not checked):
     K(x) and extended model on the test set, with and without these structures in the training and test sets.
(2) Saturation energy from the saturation GCMC runs (273 K, 100 bar) as a further input: energy per molecule, (U_host-ads + U_ads-ads)/<N>, in K.
     Five-fold grouped cross-validation (folds of ext_cv/run2_cv.py) and test set; comparison with the emulated value used before.
usage: br_and_usat.py BR_SCAN_CSV SATURATION_ENERGY_DIR"""
import sys, csv, numpy as np, multiprocessing as mp
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
scan, satdir = sys.argv[1], sys.argv[2]
L = C.load(); grp = L["grp"]; n = len(grp); ids = list(L["ids"]); BR = {r["coreid"] for r in csv.DictReader(open(scan)) if r["contains_Br"] == "True"}; isbr = np.array([m in BR for m in ids])
SEED = 2025; K = 5; G = np.unique(grp); perm = np.random.default_rng(SEED).permutation(len(G)); fold_of = {x: k for k, part in enumerate(np.array_split(G[perm], K)) for x in part}; fold = np.array([fold_of[x] for x in grp])
BL = {}; INFO = {}
for g in C.GASES:
    d = L[g]; B = C.blocks(L, g); S = {r["coreid"]: r for r in csv.DictReader(open(f"{satdir}/saturation_energy_{g}.csv"))}; assert all(m in S for m in ids)
    Nav = np.array([float(S[m]["N_avg"]) for m in ids]); U = np.array([float(S[m]["U_host_ads_avg_K"]) + float(S[m]["U_ads_ads_avg_K"]) for m in ids]); Ut = np.array([float(S[m]["U_total_avg_K"]) - float(S[m]["U_total_initial_K"]) for m in ids])
    us = np.where(Nav >= 1.0, U / np.maximum(Nav, 1e-9), np.nan); B["usat_gcmc"] = us[:, None]; emu, _ = C.usat_gc(d); ok = np.isfinite(us)
    INFO[g] = dict(n_valid=int(ok.sum()), corr_emulated=float(np.corrcoef(us[ok], emu[ok])[0, 1]), med_ratio=float(np.median(us[ok] / emu[ok])), nsat_ratio=float(np.median(Nav[ok] / ((d["n"][ok] - 1.0) / 1.1))), tot_vs_parts=float(np.median(np.abs(Ut[ok] / U[ok] - 1))))
    B["usat_emul"] = (emu * (1.0 + 0.01 * np.random.default_rng(99).standard_normal(n)))[:, None]; BL[g] = B
VAR = {"kx": ["base"], "kx_usat": ["base", "usat_gcmc"], "kx_usat_emul": ["base", "usat_emul"], "ext": ["base", "geo", "mass", "xw", "xn"], "ext_usat": ["base", "geo", "mass", "xw", "xn", "usat_gcmc"], "ext_usat_emul": ["base", "geo", "mass", "xw", "xn", "usat_emul"]}
def work(task):
    g, k = task; d = L[g]; out = {}
    if k == "test": tr = L["split"] == "train"; idx = np.where((L["split"] == "test") & ~L["excl"])[0]
    elif k == "test_noBr": tr = (L["split"] == "train") & ~isbr; idx = np.where((L["split"] == "test") & ~L["excl"] & ~isbr)[0]
    else: tr = fold != k; idx = np.where(fold == k)[0]
    for v, keys in VAR.items():
        if k == "test_noBr" and v not in ("kx", "ext"): continue
        Z = C.design(BL[g], keys); out[v] = C.errors(d, C.predict_nodes(C.fit_nodes(Z, d, tr), Z, d, idx), idx)
    return g, k, idx, out
def boot(x, nb=5000, seed=0):
    r = np.random.default_rng(seed); s = np.median(x[r.integers(0, len(x), (nb, len(x)))], axis=1); return np.percentile(s, 2.5), np.percentile(s, 97.5)
if __name__ == "__main__":
    print("Br structures in the data set (checked ones):", int(isbr.sum()), "| train", int((isbr & (L["split"] == "train")).sum()), "val", int((isbr & (L["split"] == "val")).sum()), "test", int((isbr & (L["split"] == "test")).sum()))
    for g in C.GASES: print(g, "saturation energy: valid for %d MOFs; correlation with the emulated value %.3f; median ratio %.3f; <N>/N_sat median %.3f; |U_total - U_initial|/(host-ads + ads-ads) - 1 median %.4f" % (INFO[g]["n_valid"], INFO[g]["corr_emulated"], INFO[g]["med_ratio"], INFO[g]["nsat_ratio"], INFO[g]["tot_vs_parts"]), flush=True)
    with mp.Pool(2) as pool: res = pool.map(work, [(g, k) for g in C.GASES for k in list(range(K)) + ["test", "test_noBr"]], chunksize=1)
    rows = []
    for g in C.GASES:
        R = {k: (idx, out) for gg, k, idx, out in res if gg == g}
        for v in ("kx", "ext"):
            a = np.median(C.group_means(R["test"][1][v], grp[R["test"][0]])[1]); idx2, o2 = R["test_noBr"]; b = np.median(C.group_means(o2[v], grp[idx2])[1])
            keep = ~isbr[R["test"][0]]; c = np.median(C.group_means(R["test"][1][v][keep], grp[R["test"][0]][keep])[1])
            print(f"Br  {g:3s} {v:4s} test median: all structures {a:5.2f} ({len(R['test'][0])} MOFs) | Br removed from training and test {b:5.2f} ({len(idx2)} MOFs) | same test MOFs, model trained with Br {c:5.2f}", flush=True)
            rows.append(dict(part="Br", evaluation="test", gas=g, model=v, median=round(float(a), 3), median_noBr=round(float(b), 3), median_same_mofs=round(float(c), 3), n=len(R["test"][0]), n_noBr=len(idx2)))
    for name, keys_ in (("five-fold cross-validation", list(range(K))), ("test set", ["test"])):
        for g in C.GASES:
            E = {v: np.full(n, np.nan) for v in VAR}
            for gg, k, idx, out in res:
                if gg == g and k in keys_:
                    for v, e in out.items(): E[v][idx] = e
            ok = np.isfinite(E["kx"]); gm = {v: C.group_means(E[v][ok], grp[ok])[1] for v in VAR}
            for v, ref in (("kx", None), ("kx_usat", "kx"), ("kx_usat_emul", "kx"), ("ext", None), ("ext_usat", "ext"), ("ext_usat_emul", "ext")):
                dd = gm[v] - gm[ref] if ref else None; lo, hi = boot(dd) if ref else (np.nan, np.nan)
                rows.append(dict(part="usat", evaluation=name, gas=g, model=v, median=round(float(np.median(gm[v])), 3), p90=round(float(np.quantile(gm[v], .9)), 3), reference=ref or "", diff=round(float(np.median(dd)), 3) if ref else "", lo=round(float(lo), 3) if ref else "", hi=round(float(hi), 3) if ref else ""))
                r = rows[-1]; print(f"usat {name[:9]:9s} {g:3s} {v:14s} median {r['median']:5.2f}  P90 {r['p90']:5.1f}" + (f"  vs {ref}: {r['diff']:+.2f} ({r['lo']:+.2f}, {r['hi']:+.2f})" if ref else ""), flush=True)
    keys = sorted({k for r in rows for k in r}); 
    with open("/home/claude/x/v14/c/tables/c_br_usat_real.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rows)
