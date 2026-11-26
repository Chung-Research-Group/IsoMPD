"""Version 89: the cross-validations with other folds (x/v47/calc_A/a3_cv.py) repeated with the inputs from the Widom insertions of 10,000 cycles.
The fold of every structure is read from the run files of version 47 (a3_run_<grouping>_seed<seed>.npz), so the folds are identical to those of the earlier runs.
K(x) model (variant "baseline") and extended K(x) model (variant "A") of ext_cv/common.py, 298 K. Writes a3_run_*.npz and a3_per_structure.csv into this directory."""
import sys, time, csv, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
OLD = "/home/claude/x/v47/calc_A"; OUT = "/home/claude/x/v89/calc_A89"; VAR = ("baseline", "A"); K = 5
RUNS = [("group", 2025), ("cluster", 2025), ("cluster", 2026), ("cluster", 2027), ("clusterM", 2025)]
t0 = time.time(); L = C.load(); ids = [str(x) for x in L["ids"]]; n = len(ids); BL = {g: C.blocks(L, g) for g in C.GASES}; res = {}
for grouping, seed in RUNS:
    z = np.load(f"{OLD}/a3_run_{grouping}_seed{seed}.npz", allow_pickle=True); assert [str(x) for x in z["ids"]] == ids; fold = np.asarray(z["fold"], int); lab = np.asarray(z["label"]).astype(str)
    E = {(g, v): np.full(n, np.nan) for g in C.GASES for v in VAR}
    for g in C.GASES:
        d = L[g]
        for k in range(K):
            tr = fold != k; idx = np.where(fold == k)[0]; assert not set(lab[tr]) & set(lab[idx])
            for v in VAR:
                Z = C.design(BL[g], C.VARIANTS[v]); E[(g, v)][idx] = C.errors(d, C.predict_nodes(C.fit_nodes(Z, d, tr), Z, d, idx), idx)
        print(f"{grouping} {seed} {g} done ({time.time() - t0:.0f} s)", flush=True)
    assert all(np.isfinite(e).all() for e in E.values())
    np.savez(f"{OUT}/a3_run_{grouping}_seed{seed}.npz", ids=np.array(ids), group=z["group"], label=lab, fold=fold, **{f"{g}|{v}": E[(g, v)] for g in C.GASES for v in VAR}); res[(grouping, seed)] = E
    for g in C.GASES:
        for v in VAR: print(f"  {grouping} {seed} {g} {v:8s} median over the cluster means {np.median(C.group_means(E[(g, v)], L['grp'])[1]):.3f}; earlier run (inputs from 100,000 cycles) {np.median(C.group_means(np.asarray(z[f'{g}|{v}'], float), L['grp'])[1]):.3f}", flush=True)
with open(f"{OUT}/a3_per_structure.csv", "w", newline="") as fh:
    w = csv.writer(fh); cols = [(g, v, name, key) for g in C.GASES for v in VAR for name, key in (("group_cv", ("group", 2025)), ("cluster_cv", ("cluster", 2025)), ("clusterM_cv", ("clusterM", 2025)))]
    w.writerow(["mof"] + [f"{g}|{v}|{name}" for g, v, name, key in cols])
    for i in range(n): w.writerow([ids[i]] + [f"{res[key][(g, v)][i]:.6g}" for g, v, name, key in cols])
print(f"total {time.time() - t0:.0f} s")
