"""Version 89: Table S20 (models with inputs from 10,000 and from 100,000 Widom cycles) recomputed from the pipeline outputs of the two states
(new: current tables; old: x/v88/backup_state and x/v89/backup). Median over cluster means; median paired difference (new - old) with 95% bootstrap CI (10,000 resamples of clusters)."""
import csv, numpy as np, collections
def gm(e, grp):
    d = collections.defaultdict(list)
    for x, g in zip(e, grp): d[g].append(x)
    ks = sorted(d); return ks, np.array([np.mean(d[k]) for k in ks])
def paired(a, b, grp, seed=0):
    ks, ma = gm(a, grp); _, mb = gm(b, grp); d = ma - mb; r = np.random.default_rng(seed); bs = np.array([np.median(d[r.integers(0, len(d), len(d))]) for _ in range(10000)])
    return np.median(ma), np.median(mb), np.median(d), np.percentile(bs, 2.5), np.percentile(bs, 97.5)
new = {r["mof"]: r for r in csv.DictReader(open("/home/claude/x/v14/c/ext_cv/cv_per_structure.csv"))}; old = {r["mof"]: r for r in csv.DictReader(open("/home/claude/x/v89/backup/x/v14/c/ext_cv/cv_per_structure.csv"))}
ids = list(new); assert set(ids) == set(old); grp = [new[m]["group"] for m in ids]; out = []
print("five-fold cross-validation (298 K): new (10,000) | old (100,000) | median paired difference (95% CI)")
for v, lab in (("baseline", "K(x)"), ("A", "extended K(x)")):
    for g in ("CO2", "CH4", "N2"):
        r = paired([float(new[m][f"{g}|{v}|298"]) for m in ids], [float(old[m][f"{g}|{v}|298"]) for m in ids], grp); print(f"  {lab:14s} {g:4s} {r[0]:.2f} | {r[1]:.2f} | {r[2]:+.2f} ({r[3]:+.2f} to {r[4]:+.2f})"); out.append(("cv", lab, g) + r)
def test(path):
    d = collections.defaultdict(dict)
    for r in csv.DictReader(open(path)): d[(r["gas"], r["route"])][r["mof"]] = (float(r["rmsre"]), r["group"])
    return d
tn = test("/home/claude/x/v14/c/tables/c_metrics_by_mof.csv"); to = test("/home/claude/x/v88/backup_state/tables/c_metrics_by_mof.csv")
print("test MOFs: new | old | median paired difference (95% CI)")
for route, lab in (("kn3", "K(x)"), ("kn3x", "extended K(x)"), ("kn3_geow", "Widom-only"), ("langmuir", "Langmuir")):
    for g in ("CO2", "CH4", "N2"):
        a = tn[(g, route)]; b = to[(g, route)]; ms = sorted(a); assert ms == sorted(b)
        r = paired([a[m][0] for m in ms], [b[m][0] for m in ms], [a[m][1] for m in ms]); print(f"  {lab:14s} {g:4s} {r[0]:.2f} | {r[1]:.2f} | {r[2]:+.2f} ({r[3]:+.2f} to {r[4]:+.2f})  n={len(ms)}"); out.append(("test", lab, g) + r)
with open("/home/claude/x/v89/work/s20_from_pipeline.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["evaluation", "model", "gas", "median_10000", "median_100000", "diff_median", "diff_lo", "diff_hi"]); w.writerows(out)
