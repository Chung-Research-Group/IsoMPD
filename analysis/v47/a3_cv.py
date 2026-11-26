"""A3: grouped five-fold cross-validation over all 2,064 MOFs at 298 K, K(x) model (variant "baseline") and extended K(x) model (variant "A") of ext_cv/common.py.
Usage: python3 a3_cv.py GROUPING [SEED]    GROUPING: group (folds over the parent groups, as ext_cv/run2_cv.py), cluster (folds over the clusters: parent group or
near-twin under criterion G), clusterM (addition: cluster plus identical unit-cell molar mass). SEED: 2025 by default (the seed of record).
The fold assignment copies run2_cv.py: G = np.unique(labels); perm = np.random.default_rng(SEED).permutation(len(G)); np.array_split(G[perm], 5).
Single process. Writes a3_run_{GROUPING}_seed{SEED}.npz (per-structure RMSRE at 298 K) and appends to a3_cv_log.txt."""
import sys, time, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
import common_a as A0
GROUPING = sys.argv[1]; SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 2025; K = 5; VAR = ("baseline", "A"); assert GROUPING in ("group", "cluster", "clusterM")
t0 = time.time(); L = C.load(); grp = L["grp"]; n = len(grp)
ids, split, grp2, A = A0.load_geo(); assert list(ids) == list(L["ids"]) and np.array_equal(grp, grp2)
if GROUPING == "group": lab = grp
else: lab, cross = A0.clusters(ids, grp, A, "G", same_mass=(GROUPING == "clusterM"))
G = np.unique(lab); perm = np.random.default_rng(SEED).permutation(len(G)); fold_of = {}
for k, part in enumerate(np.array_split(G[perm], K)):
    for x in part: fold_of[x] = k
fold = np.array([fold_of[x] for x in lab])
log = open(f"{A0.OUT}/a3_cv_log.txt", "a")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n"); log.flush()
say(f"\n=== grouping {GROUPING}, seed {SEED}: {n} MOFs, {len(G)} units; fold sizes (MOFs) {np.bincount(fold).tolist()}, units {[int((np.array([fold_of[x] for x in G]) == k).sum()) for k in range(K)]}, parent groups {[len(set(grp[fold == k])) for k in range(K)]}")
BL = {g: C.blocks(L, g) for g in C.GASES}; E = {(g, v): np.full(n, np.nan) for g in C.GASES for v in VAR}
for g in C.GASES:
    d = L[g]
    for k in range(K):
        tr = fold != k; idx = np.where(fold == k)[0]
        assert not set(lab[tr]) & set(lab[idx]) and not set(grp[tr]) & set(grp[idx])                 # no unit and no parent group on both sides
        if GROUPING != "group":                                                                   # no near-twin under G (either direction) across the fold boundary
            T = A0.twin_matrix(A, idx, np.where(tr)[0], "G") | A0.twin_matrix(A, np.where(tr)[0], idx, "G").T; assert not T.any()
        for v in VAR:
            Z = C.design(BL[g], C.VARIANTS[v]); assert Z.shape[1] == {"baseline": 5, "A": 18}[v]
            E[(g, v)][idx] = C.errors(d, C.predict_nodes(C.fit_nodes(Z, d, tr), Z, d, idx), idx)
        say(f"  {g} fold {k} done ({time.time() - t0:.0f} s)")
assert all(np.isfinite(e).all() for e in E.values())
np.savez(f"{A0.OUT}/a3_run_{GROUPING}_seed{SEED}.npz", ids=np.array(ids), group=grp, label=np.array(lab).astype(str), fold=fold, **{f"{g}|{v}": E[(g, v)] for g in C.GASES for v in VAR})
for g in C.GASES:
    for v in VAR:
        gm = C.group_means(E[(g, v)], grp)[1]; say(f"  {g} {v:8s} median over the {len(gm)} parent-group means {np.median(gm):.4f}, p90 {np.percentile(gm, 90):.2f}, mean {gm.mean():.3f}")
say(f"total {time.time() - t0:.0f} s"); log.close()
