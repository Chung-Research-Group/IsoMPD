"""B7 (not requested; added because the extended K(x) model is the most accurate model of the manuscript). Polynomial ridge of degree 1 and 2 in the 17 input quantities of the
extended K(x) model (ext_route.py, route "kn3x": the 18 columns without the redundant ln K(0) - ln N_max; a missing U_sat of a gas is replaced by the U_W of that gas) against the
GBT of the extended model: (1) test set, 298 K, stored predictions tables/routes_ext.pkl (read only); (2) five-fold cross-validation with the folds of run2_cv.py against the
record "A" of ext_cv/cv_per_structure.csv. Same targets, pipeline, and statistics as B1 and B3. Writes b7_extended.csv."""
import csv, sys, pickle, time, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
import blib as B
from blib import R
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.linear_model import RidgeCV
t0 = time.time(); L = C.load(); grp = L["grp"]; n = len(grp); lnM = np.log(L["Mc"]); rows = []
fill = {g: np.where(np.isnan(L[g]["us"]), L[g]["uw"], L[g]["us"]) for g in C.GASES}
def inputs(g):
    """17 inputs: ln[K(0)/M], ln[N_max/M], U_W, U_sat of the gas; PLD, LCD, ASA, void fraction, density; ln[K(0)/M], U_W, ln[N_max/M], U_sat of the other two gases."""
    d = L[g]; oth = [h for h in C.GASES if h != g]; geo = d["X"][:, [d["names"].index(k) for k in R.GEO]]
    return np.c_[d["k0"] - lnM, np.log(d["n"] - 1.0) - lnM, d["uw"], fill[g], geo, np.column_stack([L[h]["k0"] - lnM for h in oth] + [L[h]["uw"] for h in oth] + [np.log(L[h]["n"] - 1.0) - lnM for h in oth] + [fill[h] for h in oth])]
G = np.unique(grp); perm = np.random.default_rng(2025).permutation(len(G)); fold_of = {}
for k, part in enumerate(np.array_split(G[perm], 5)):
    for x in part: fold_of[x] = k
fold = np.array([fold_of[x] for x in grp]); gfold = np.array([fold_of[x] for x in G])
REC = list(csv.DictReader(open(f"{C.OUT}/cv_per_structure.csv"))); assert [r["mof"] for r in REC] == list(L["ids"]) and [int(r["fold"]) for r in REC] == list(fold)
PX = pickle.load(open(R.TAB / "routes_ext.pkl", "rb"))
for g in C.GASES:
    d = B.load(g); b = R.build(g); tr, te = d["tr"], d["te"]; Z = inputs(g); assert Z.shape[1] == 17 and np.isfinite(Z).all() and list(L["ids"]) == d["ids"]
    ext = B.rows298(d, b, [R.norm(np.asarray(PX[g][d["ids"][i]][0], float)) for i in te], te, "kn3x"); s0 = B.summary(ext)
    rows.append(dict(gas=g, evaluation="test set (172 groups)", model="GBT, extended K(x), stored (routes_ext.pkl)", n_coef_per_node="", median=s0["rmsre_median"], lo=s0["rmsre_lo"], hi=s0["rmsre_hi"], p90=s0["rmsre_p90"], mae_mean=s0["mae_mean"], n_step=s0["n_step"]))
    print(f"{g}: extended GBT, stored: {s0['rmsre_median']:.3f} [{s0['rmsre_lo']:.2f}, {s0['rmsre_hi']:.2f}] p90 {s0['rmsre_p90']:.2f} steps {s0['n_step']}", flush=True)
    for deg in (1, 2):
        M = [make_pipeline(StandardScaler(), PolynomialFeatures(deg), RidgeCV(alphas=B.ALPHAS)).fit(Z[tr], d["Y"][tr, j] - d["k0"][tr]) for j in range(1, 14)]; al = [float(m[-1].alpha_) for m in M]
        rr = B.rows298(d, b, B.mpds(d, B.predict_K(M, d, Z, te), te), te, f"poly{deg}x"); s = B.summary(rr); p = B.paired(rr, ext); nt = M[0][1].n_output_features_ - 1
        rows.append(dict(gas=g, evaluation="test set (172 groups)", model=f"polynomial degree {deg}, ridge, 17 inputs", n_coef_per_node=nt + 1, median=s["rmsre_median"], lo=s["rmsre_lo"], hi=s["rmsre_hi"], p90=s["rmsre_p90"], mae_mean=s["mae_mean"], n_step=s["n_step"],
                         diff_to_gbt_median=p["diff"], diff_lo=p["diff_lo"], diff_hi=p["diff_hi"], groups_better_pct=p["first_better_pct"], alpha_min=min(al), alpha_max=max(al), n_alpha_at_upper_bound=sum(a == B.ALPHAS[-1] for a in al)))
        r = rows[-1]; print(f"   test, degree {deg} ({nt}+1 coefficients): {r['median']:.3f} [{r['lo']:.2f}, {r['hi']:.2f}] p90 {r['p90']:.2f} steps {r['n_step']} | diff {r['diff_to_gbt_median']:+.3f} [{r['diff_lo']:+.3f}, {r['diff_hi']:+.3f}] better {r['groups_better_pct']:.1f}% | alpha {min(al):g}..{max(al):g}, at upper bound {r['n_alpha_at_upper_bound']}", flush=True)
    # cross-validation
    dc = L[g]; rec = np.array([float(r[f"{g}|A|298"]) for r in REC]); gr = C.group_means(rec, grp)[1]
    rows.append(dict(gas=g, evaluation="five-fold CV (1,633 groups)", model="GBT, extended K(x), record A (cv_per_structure.csv)", n_coef_per_node="", median=float(np.median(gr)), p90=float(np.percentile(gr, 90)), mean=float(gr.mean()), n_structures_above_100=int((rec > 100).sum()), max_structure=float(rec.max())))
    print(f"   CV record of the extended GBT: {np.median(gr):.3f} p90 {np.percentile(gr, 90):.2f} mean {gr.mean():.3f}")
    for deg in (1, 2):
        e = np.full(n, np.nan)
        for k in range(5):
            trk = fold != k; idx = np.where(fold == k)[0]
            M = [make_pipeline(StandardScaler(), PolynomialFeatures(deg), RidgeCV(alphas=B.ALPHAS)).fit(Z[trk], dc["Y"][trk, j] - dc["k0"][trk]) for j in range(1, 14)]
            e[idx] = C.errors(dc, np.c_[dc["k0"][idx], np.column_stack([m.predict(Z[idx]) for m in M]) + dc["k0"][idx, None]], idx)
        a = C.group_means(e, grp)[1]; dd = a - gr; lo, hi = C.boot_median(dd)
        rows.append(dict(gas=g, evaluation="five-fold CV (1,633 groups)", model=f"polynomial degree {deg}, ridge, 17 inputs", n_coef_per_node=M[0][1].n_output_features_, median=float(np.median(a)), p90=float(np.percentile(a, 90)), mean=float(a.mean()),
                         diff_to_gbt_median=float(np.median(dd)), diff_lo=float(lo), diff_hi=float(hi), groups_better_pct=float(100 * np.mean(dd < 0)), folds_better=sum(int(np.median(dd[gfold == k]) < 0) for k in range(5)),
                         n_structures_above_100=int((e > 100).sum()), max_structure=float(e.max())))
        r = rows[-1]; print(f"   CV, degree {deg}: {r['median']:.3f} p90 {r['p90']:.2f} mean {r['mean']:.3f} | diff {r['diff_to_gbt_median']:+.3f} [{r['diff_lo']:+.3f}, {r['diff_hi']:+.3f}] better {r['groups_better_pct']:.1f}% folds {r['folds_better']}/5 | above 100%: {r['n_structures_above_100']}, max {r['max_structure']:.0f}  [{time.time() - t0:.0f} s]", flush=True)
keys = list(dict.fromkeys(k for r in rows for k in r))
with open("b7_extended.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys, restval=""); w.writeheader(); w.writerows(rows)
