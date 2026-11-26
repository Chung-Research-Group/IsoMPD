"""Clusters and split of version 48 (data root repo_v48; groups are clusters). Writes into /home/claude/x/v48/calc_S only.
(1) counts; (2) test errors at 298 K of the K(x) model and the extended model for three training sets: of record (1,470), with the 183 removed structures (the training set of version 47),
and without the training structures linked to a test structure through an equal cell mass as well; (3) cross-validation with other folds; (4) random test sets drawn from the cross-validation."""
import csv, sys, time, collections, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); sys.path.insert(0, "/home/claude/x/v47/calc_A")
import common as C
import common_a as A0
OUT = "/home/claude/x/v48/calc_S"; t0 = time.time(); GASES = C.GASES; VAR = {"kx": "baseline", "ext": "A"}
L = C.load(); ids = [str(m) for m in L["ids"]]; n = len(ids); split = np.array(L["split"]); grp = np.array(L["grp"])
CA = {r["mof"]: r for r in csv.DictReader(open("/home/claude/x/v47/calc_A/cluster_assignment.csv"))}
old = np.array([{"val": "validation"}.get(r["split"], r["split"]) for r in csv.DictReader(open("/home/claude/repo_v14c/data/ml_package/data/CO2/mof_ids.csv"))])
assert [r["mof_id"] for r in csv.DictReader(open("/home/claude/repo_v14c/data/ml_package/data/CO2/mof_ids.csv"))] == ids
pg = np.array([CA[m]["group"] for m in ids]); clM = np.array([CA[m]["cluster_with_same_mass"] for m in ids]); assert all("c" + CA[m]["cluster"] == g for m, g in zip(ids, grp))
excl = np.array([m in C.EXCL for m in ids]); te = np.where((split == "test") & ~excl)[0]; tr = split == "train"
def dump(name, rows):
    f = []
    for r in rows: f += [k for k in r if k not in f]
    w = csv.DictWriter(open(f"{OUT}/{name}", "w", newline=""), fieldnames=f, restval=""); w.writeheader(); w.writerows(rows)
# (1) counts
size = collections.Counter(grp); psize = collections.Counter(pg); npg = collections.defaultdict(set)
for g, p in zip(grp, pg): npg[g].add(p)
cnt = dict(structures=n, clusters=len(size), clusters_single=sum(v == 1 for v in size.values()), cluster_largest=max(size.values()), clusters_10_or_more=sum(v >= 10 for v in size.values()),
           parent_groups=len(psize), parent_groups_single=sum(v == 1 for v in psize.values()), clusters_with_two_or_more_parent_groups=sum(len(v) > 1 for v in npg.values()),
           structures_in_clusters_of_two_or_more=sum(v for v in size.values() if v > 1),
           train=int(tr.sum()), validation=int((split == "validation").sum()), test=int((split == "test").sum()), unused=int((split == "unused").sum()),
           unused_from_training=int(((split == "unused") & (old == "train")).sum()), unused_from_validation=int(((split == "unused") & (old == "validation")).sum()),
           test_evaluated=len(te), test_clusters=len(set(grp[te])), test_clusters_all206=len(set(grp[split == "test"])), train_clusters=len(set(grp[tr])), validation_clusters=len(set(grp[split == "validation"])),
           test_with_removed_structure=int(sum(any((grp == grp[i]) & (split == "unused")) for i in te)), test_clusters_single_in_test=sum(v == 1 for v in collections.Counter(grp[te]).values()),
           train_validation_shared_clusters=len(set(grp[tr]) & set(grp[split == "validation"])))
trM = tr & ~np.isin(clM, list(set(clM[split == "test"]))); cnt["train_without_same_mass"] = int(trM.sum()); cnt["clusters_with_same_mass"] = len(set(clM))
dump("s2_counts.csv", [dict(key=k, value=v) for k, v in cnt.items()]); print(cnt, flush=True)
# (2) training sets
SETS = {"record": tr, "with_removed": tr | ((split == "unused") & (old == "train")), "without_same_mass": trM}; rows = []; E = {}
for g in GASES:
    d = L[g]; BL = C.blocks(L, g)
    for mod, v in VAR.items():
        Z = C.design(BL, C.VARIANTS[v])
        for name, m in SETS.items():
            E[(g, mod, name)] = e = C.errors(d, C.predict_nodes(C.fit_nodes(Z, d, m), Z, d, te), te); ks, vals = A0.gmeans(e, grp[te]); lo, hi = A0.boot(vals)
            row = dict(gas=g, model=mod, training_set=name, n_train=int(m.sum()), n_test=len(te), n_clusters=len(vals), median=float(np.median(vals)), ci_lo=lo, ci_hi=hi, p90=float(np.quantile(vals, .9)))
            if name != "record":
                ks, dd = A0.gmeans(e - E[(g, mod, "record")], grp[te]); lo, hi = A0.boot(dd); row.update(diff_to_record_median=float(np.median(dd)), diff_lo=lo, diff_hi=hi, diff_mean=float(dd.mean()))
            rows.append(row); print(f"{g:4s} {mod:4s} {name:18s} n_train {int(m.sum()):5d}: {row['median']:.2f} [{row['ci_lo']:.2f}, {row['ci_hi']:.2f}] ({time.time() - t0:.0f} s)", flush=True)
dump("s2_training_sets.csv", rows)
dump("s2_by_mof.csv", [dict(mof=ids[i], cluster=grp[i], has_removed=int(any((grp == grp[i]) & (split == "unused"))), **{f"{g}|{mod}|{name}": f"{E[(g, mod, name)][k]:.6g}" for g in GASES for mod in VAR for name in SETS}) for k, i in enumerate(te)])
# errors of the test structures with and without a removed structure in the cluster (training set of record and of version 47)
has = np.array([any((grp == grp[i]) & (split == "unused")) for i in te]); rows = []
for g in GASES:
    for mod in VAR:
        for name in ("record", "with_removed"):
            for sub, mk in (("with_removed_structure", has), ("without", ~has)):
                ks, vals = A0.gmeans(E[(g, mod, name)][mk], grp[te][mk]); rows.append(dict(gas=g, model=mod, training_set=name, subset=sub, n_mof=int(mk.sum()), n_clusters=len(vals), median=float(np.median(vals))))
dump("s2_subsets.csv", rows)
# (3) other folds: per-structure errors with the folds of calc_A (version 47), recomputed in version 89 with the inputs from 10,000 Widom cycles (x/v89/calc_A89/cv_folds89.py; folds over parent groups, clusters, clusters with equal cell mass; seeds 2025 to 2027 for the clusters), statistic over clusters
PS = {r["mof"]: r for r in csv.DictReader(open("/home/claude/x/v89/calc_A89/a3_per_structure.csv"))}; REC = {r["mof"]: r for r in csv.DictReader(open("/home/claude/x/v14/c/ext_cv/cv_per_structure.csv"))}; rows = []
def med(e): return float(np.median(A0.gmeans(e, grp)[1]))
for g in GASES:
    for mod, v in VAR.items():
        rec = np.array([float(REC[m][f"{g}|{v}|298"]) for m in ids]); row = dict(gas=g, model=mod, cluster_folds_record=med(rec))
        for col, key in (("group_cv", "parent_group_folds"), ("cluster_cv", "cluster_folds_seed2025"), ("clusterM_cv", "cluster_same_mass_folds")): row[key] = med(np.array([float(PS[m][f"{g}|{v}|{col}"]) for m in ids]))
        for s in (2026, 2027):
            z = np.load(f"/home/claude/x/v89/calc_A89/a3_run_cluster_seed{s}.npz", allow_pickle=True); assert [str(x) for x in z["ids"]] == ids; row[f"cluster_folds_seed{s}"] = med(np.asarray(z[f"{g}|{v}"], float))
        rows.append(row); print(row, flush=True)
dump("s2_cv_folds.csv", rows)
# (4) random test sets of clusters (206 structures or more) drawn from the cross-validation of record
cs = np.array(sorted(size)); idx = {c: np.where(grp == c)[0] for c in cs}; sz = np.array([size[c] for c in cs]); rows = []
for g in GASES:
    for mod, v in VAR.items():
        e = np.array([float(REC[m][f"{g}|{v}|298"]) for m in ids]); r = np.random.default_rng(1); meds = []
        for _ in range(5000):
            p = r.permutation(len(cs)); k = np.searchsorted(np.cumsum(sz[p]), 206) + 1; s = np.concatenate([idx[cs[j]] for j in p[:k]]); s = s[~excl[s]]; meds.append(np.median(A0.gmeans(e[s], grp[s])[1]))
        meds = np.array(meds); cur = float(np.median(A0.gmeans(e[te], grp[te])[1])); recv = float(np.median(A0.gmeans(E[(g, mod, "record")], grp[te])[1]))
        rows.append(dict(gas=g, model=mod, cv_all=med(e), mean=float(meds.mean()), sd=float(meds.std()), p2_5=float(np.percentile(meds, 2.5)), p97_5=float(np.percentile(meds, 97.5)), test_set_with_cv_errors=cur,
                         percentile_of_test_set=float((meds < cur).mean() * 100), test_set_record=recv, percentile_of_test_set_record=float((meds < recv).mean() * 100))); print(rows[-1], flush=True)
dump("s2_random_sets.csv", rows); print(f"total {time.time() - t0:.0f} s")
