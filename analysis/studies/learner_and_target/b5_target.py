"""B5. Target of the GBT. Same inputs and settings as the K(x) model (routes.build, Z3: ln[K(0)/M], ln[N_max/M], ln[K(0)/N_max], U_W, U_sat with NaN kept), but the
13 regressors are trained on ln[K(x_j)/M] = ln K(x_j) - ln M instead of ln K(x_j) - ln K(0); the node at x = 0 stays at the Widom value ln K(0).
A second control predicts all 14 nodes, including x = 0, as ln[K(x_j)/M] (no anchoring at all). Test set, 298 K. Writes b5_target.csv and b5_by_mof.csv."""
import csv, numpy as np, blib as B
from blib import R
rows = []; per = []
for g in R.GASES:
    d = B.load(g); b = R.build(g); tr, te = d["tr"], d["te"]; Z = d["Zg"]; lnM = d["lnM"]
    gbt = B.stored_rows(d, b, "kn3"); per += gbt
    M = [R.fit(Z[tr], d["Y"][tr, j] - lnM[tr]) for j in range(14)]
    Pn = np.column_stack([m.predict(Z[te]) for m in M]) + lnM[te][:, None]
    cases = {"GBT K(x), stored route kn3 (target ln K(x) - ln K(0))": gbt,
             "GBT, target ln[K(x)/M], node x = 0 at the Widom value": B.rows298(d, b, B.mpds(d, np.c_[d["k0"][te], Pn[:, 1:]], te), te, "unanchored target, Widom node"),
             "GBT, target ln[K(x)/M] for all 14 nodes (x = 0 predicted)": B.rows298(d, b, B.mpds(d, Pn, te), te, "unanchored target, all nodes predicted")}
    print(g, "node x = 0 predicted as ln[K(0)/M] from inputs that contain ln[K(0)/M]: median |error| %.4f, max %.4f" % (np.median(np.abs(Pn[:, 0] - d["k0"][te])), np.abs(Pn[:, 0] - d["k0"][te]).max()))
    for name, rr in cases.items():
        s = B.summary(rr); p = B.paired(rr, gbt); pm = B.paired(rr, gbt, "mae", np.mean)
        if rr is not gbt: per += rr
        rows.append(dict(gas=g, model=name, **s, diff_to_kx_median=p["diff"], diff_lo=p["diff_lo"], diff_hi=p["diff_hi"], better_than_kx_pct=p["first_better_pct"], n_groups_better_than_kx=p["n_first_better"],
                         mae_diff_mean=pm["diff"], mae_diff_lo=pm["diff_lo"], mae_diff_hi=pm["diff_hi"]))
        r = rows[-1]; print(f"  {name:58s} {r['rmsre_median']:.3f} [{r['rmsre_lo']:.2f}, {r['rmsre_hi']:.2f}] p90 {r['rmsre_p90']:.2f} mae {r['mae_mean']:.4f} steps {r['n_step']} | diff {r['diff_to_kx_median']:+.3f} "
                            f"[{r['diff_lo']:+.3f}, {r['diff_hi']:+.3f}] better {r['n_groups_better_than_kx']}/172 ({r['better_than_kx_pct']:.1f}%)", flush=True)
with open("b5_target.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open("b5_by_mof.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(per[0])); w.writeheader(); w.writerows(per)
