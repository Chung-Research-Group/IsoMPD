"""B1. Test set (201 MOFs, 172 parent groups), 298 K: polynomial ridge regression of degree 1, 2, 3 in the four inputs of the K(x) model against the
gradient-boosted trees (stored route "kn3"). Writes b1_test.csv, b1_by_mof.csv, and b1_alpha.csv (regularization strength chosen for each node)."""
import csv, numpy as np, blib as B
from blib import R
rows = []; per = []; arow = []
for g in R.GASES:
    d = B.load(g); b = R.build(g); tr, te = d["tr"], d["te"]
    ref_step = {d["ids"][i]: int(B.has_step(b["ref"][d["ids"][i]][0], 0.05, 100.0)) for i in te}
    gbt = B.stored_rows(d, b, "kn3"); per += gbt
    Mg = B.fit_gbt_K(d, tr); refit = B.rows298(d, b, B.mpds(d, B.predict_K(Mg, d, d["Zg"], te), te), te, "gbt_refit"); per += refit
    leaves = [sum(t[0].get_n_leaf_nodes() for t in m._predictors) for m in Mg]; stored_leaves = [sum(t[0].get_n_leaf_nodes() for t in m._predictors) for m in b["models"]["mK3"]]; assert leaves == stored_leaves
    def add(name, rr, **kw):
        s = B.summary(rr); p = B.paired(rr, gbt); pm = B.paired(rr, gbt, "mae", np.mean); pr = B.paired(rr, gbt, "rmsre", np.mean); va, vb = B.group_vectors(rr, gbt); l9, h9 = B.boot_stat_diff(va, vb, B.q90)
        s.update(rmsre_mean=float(va.mean()), rmsre_max_group=float(va.max()), diff_to_gbt_median=p["diff"], diff_lo=p["diff_lo"], diff_hi=p["diff_hi"], better_than_gbt_pct=p["first_better_pct"], n_groups_better_than_gbt=p["n_first_better"],
                 n_groups_worse_than_gbt=p["n_second_better"], p90_minus_gbt_p90=float(B.q90(va) - B.q90(vb)), p90_diff_lo=l9, p90_diff_hi=h9, rmsre_mean_diff=pr["diff"], rmsre_mean_diff_lo=pr["diff_lo"], rmsre_mean_diff_hi=pr["diff_hi"],
                 mae_mean_diff=pm["diff"], mae_diff_lo=pm["diff_lo"], mae_diff_hi=pm["diff_hi"], n_step_where_reference_has_none=int(sum(r["step"] and not ref_step[r["mof"]] for r in rr)))
        rows.append(dict(gas=g, model=name, **kw, **s)); return rows[-1]
    blank = dict(degree="", usat="NaN kept", regression="GBT (300 trees per node)", n_inputs=5, n_terms="", n_coef_per_node="", rank_design="", alpha_min="", alpha_max="")
    r0 = add("GBT K(x), stored route kn3", gbt, **blank); r1 = add("GBT K(x), refitted here", refit, **blank)
    print(f"{g}: GBT stored {r0['rmsre_median']:.4f} [{r0['rmsre_lo']:.2f}, {r0['rmsre_hi']:.2f}] p90 {r0['rmsre_p90']:.2f} mean {r0['rmsre_mean']:.2f} mae {r0['mae_mean']:.4f} steps {r0['n_step']} | refit {r1['rmsre_median']:.4f}, largest |difference| per MOF "
          f"{max(abs(x['rmsre'] - y['rmsre']) for x, y in zip(gbt, refit)):.2e} | reference MPDs with a step: {sum(ref_step.values())} | GBT leaves per node (300 trees): {min(leaves)} to {max(leaves)}, mean {np.mean(leaves):.0f}", flush=True)
    r0["gbt_leaf_values_per_node_mean"] = float(np.mean(leaves))
    for var, Z in (("a", d["Za"]), ("b", d["Zb"]), ("c", d["Zb"])):
        for deg, ols in ((1, False), (2, False), (3, False), (2, True)):
            if var == "c": M = [B.poly_c(deg, ols).fit(Z[tr], d["Y"][tr, j] - d["k0"][tr]) for j in range(1, 14)]
            else: M = B.fit_poly_K(d, Z, tr, deg, ols)
            Kp = B.predict_K(M, d, Z, te); name = f"polynomial degree {deg}, {'OLS' if ols else 'ridge'}, U_sat variant {var}"
            rr = B.rows298(d, b, B.mpds(d, Kp, te), te, name); per += rr
            F = M[0][:-1].transform(Z[tr]); const = np.ptp(F, axis=0) == 0; nt = F.shape[1] - 1; assert const[0] and (nt == F.shape[1] - 1)       # column 0 is the constant of PolynomialFeatures
            rank = int(np.linalg.matrix_rank(F[:, 1:] - F[:, 1:].mean(0))); al = [float(m[-1].alpha_) for m in M] if not ols else [0.0]
            if not ols: arow.append(dict(gas=g, degree=deg, usat_variant=var, **{f"node{j + 1}_x{B.km.XN[j + 1]:g}": a for j, a in enumerate(al)}, n_at_lower_bound=sum(a == B.ALPHAS[0] for a in al), n_at_upper_bound=sum(a == B.ALPHAS[-1] for a in al)))
            r = add(name, rr, degree=deg, usat={"a": "replaced by U_W", "b": "replaced by U_W + indicator as a fifth input", "c": "replaced by U_W + indicator as one linear term"}[var], regression="OLS" if ols else "RidgeCV",
                    n_inputs=Z.shape[1], n_terms=nt, n_coef_per_node=nt + 1, rank_design=rank, alpha_min=min(al), alpha_max=max(al))
            print(f"  {name:46s} {r['rmsre_median']:6.3f} [{r['rmsre_lo']:5.2f}, {r['rmsre_hi']:5.2f}] p90 {r['rmsre_p90']:5.2f} mean {r['rmsre_mean']:5.2f} mae {r['mae_mean']:.4f} steps {r['n_step']} | "
                  f"diff {r['diff_to_gbt_median']:+.3f} [{r['diff_lo']:+.3f}, {r['diff_hi']:+.3f}] better {r['n_groups_better_than_gbt']}/172 | p90 diff {r['p90_minus_gbt_p90']:+.2f} [{r['p90_diff_lo']:+.2f}, {r['p90_diff_hi']:+.2f}] "
                  f"mean diff {r['rmsre_mean_diff']:+.2f} [{r['rmsre_mean_diff_lo']:+.2f}, {r['rmsre_mean_diff_hi']:+.2f}] mae diff {r['mae_mean_diff']:+.4f} [{r['mae_diff_lo']:+.4f}, {r['mae_diff_hi']:+.4f}] | coef {nt}+1, rank {rank}", flush=True)
keys = list(dict.fromkeys(k for r in rows for k in r))
with open("b1_test.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys, restval=""); w.writeheader(); w.writerows(rows)
with open("b1_by_mof.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(per[0])); w.writeheader(); w.writerows(per)
with open("b1_alpha.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(arow[0])); w.writeheader(); w.writerows(arow)
