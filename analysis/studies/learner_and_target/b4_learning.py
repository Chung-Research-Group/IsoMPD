"""B4. Learning curve at 298 K (test set, 201 MOFs, 172 parent groups): polynomial ridge of degree 1 and 2 (variant a) and the GBT K(x) model trained on the random subsets of
learning_curve.py (np.random.default_rng(1000 + seed).choice(tr_all, s, replace=False), seeds 0, 1, 2) and on the full training set.
Check: the GBT medians reproduce tables/c_learning_curve.csv (model "kx", rounded there to 3 decimals). Writes b4_learning.csv (summary) and b4_learning_runs.csv (every run)."""
import csv, time, numpy as np, blib as B
from blib import R
SIZES = (50, 100, 200, 400, 800, 1200); SEEDS = (0, 1, 2); t0 = time.time()
REC = {(r["sampling"], int(r["n_train"]), int(r["seed"]), r["gas"]): (float(r["rmsre_median"]), float(r["rmsre_p90"])) for r in csv.DictReader(open(R.TAB / "c_learning_curve.csv")) if r["model"] == "kx"}
D = {g: B.load(g) for g in R.GASES}; BB = {g: R.build(g) for g in R.GASES}; tr_all = D["CO2"]["tr"]; assert all((D[g]["tr"] == tr_all).all() for g in R.GASES) and len(tr_all) == 1470
subsets = [("full", 1470, 0, tr_all)] + [("random", s, seed, np.random.default_rng(1000 + seed).choice(tr_all, s, replace=False)) for s in SIZES for seed in SEEDS]
runs = []; worst = 0.0
for samp, s, seed, tr in subsets:
    for g in R.GASES:
        d = D[g]; b = BB[g]; te = d["te"]; out = {}
        out["gbt"] = B.median298(d, b, B.predict_K(B.fit_gbt_K(d, tr), d, d["Zg"], te), te)
        for deg in (1, 2): out[f"poly{deg}a"] = B.median298(d, b, B.predict_K(B.fit_poly_K(d, d["Za"], tr, deg), d, d["Za"], te), te)
        rec = REC[(samp, s, seed, g)]; worst = max(worst, abs(round(out["gbt"][0], 3) - rec[0]), abs(round(out["gbt"][1], 3) - rec[1]))
        for k, (med, p90) in out.items(): runs.append(dict(sampling=samp, n_train=s, seed=seed, gas=g, model=k, rmsre_median=med, rmsre_p90=p90, gbt_record_median=rec[0] if k == "gbt" else "", n_train_usat_missing=int(d["miss"][tr].sum())))
    print(f"{samp:6s} n={s:5d} seed={seed}  " + "  ".join(f"{r['gas']} {r['model']} {r['rmsre_median']:.3f}" for r in runs[-9:]) + f"  [{time.time() - t0:.0f} s]", flush=True)
print("largest |GBT here (rounded to 3 decimals) - c_learning_curve.csv| over all runs, median and p90: %.1e" % worst)
rows = []
for g in R.GASES:
    for s in SIZES + (1470,):
        row = dict(gas=g, n_train=s, n_runs=1 if s == 1470 else len(SEEDS))
        for k in ("gbt", "poly1a", "poly2a"):
            v = np.array([r["rmsre_median"] for r in runs if r["gas"] == g and r["n_train"] == s and r["model"] == k]); row[f"{k}_mean"] = float(v.mean()); row[f"{k}_min"] = float(v.min()); row[f"{k}_max"] = float(v.max())
        rows.append(row); print(f"{g} n={s:5d}  " + "  ".join(f"{k} {row[k + '_mean']:.2f} ({row[k + '_min']:.2f}-{row[k + '_max']:.2f})" for k in ("gbt", "poly1a", "poly2a")))
for name, rr in (("b4_learning.csv", rows), ("b4_learning_runs.csv", runs)):
    with open(name, "w", newline="") as f: w = csv.DictWriter(f, fieldnames=list(rr[0])); w.writeheader(); w.writerows(rr)
