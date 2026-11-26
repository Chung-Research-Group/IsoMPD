"""Process-relevant metrics from single-component isotherms at 298 K (test set):
CO2 working capacity between 1 and 0.1 bar (wc) and between 5 and 1 bar (wc_psa); ideal CO2/N2 and CO2/CH4 selectivity,
the ratio of the single-component uptakes at the same pressure, at 1 bar (s_n2, s_ch4) and at 0.1 bar (s_n2_01, s_ch4_01).
Rank agreement with the reference MPDs and recall of the top structures."""
import csv, sys, numpy as np
from pathlib import Path
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
from metrics_c_const import EXCL, SEEDS, RT
B = {g: R.build(g) for g in R.GASES}
P50 = [r["mof_id"] for r in csv.DictReader(open("/home/claude/repo_data/data/process/membership.csv")) if r["process_50"] == "True"]
test = [m for m in B["CO2"]["test"] if m not in EXCL]; assert all(m in B["CO2"]["test"] for m in P50)
print("process-50 MOFs excluded as near-duplicates:", [m for m in P50 if m in EXCL])
def q(g, route, m, p):
    if route == "reference": l, e, _ = B[g]["ref"][m]
    else: l, e = B[g]["routes"][route][m]
    return R.loading(R.norm(np.asarray(l, float)), np.asarray(e, float), 298.0, np.atleast_1d(p))[0] / B[g]["Mc"][m]
def props(route, m):
    c = {p: q("CO2", route, m, p) for p in (0.1, 1.0, 5.0)}; n2 = {p: q("N2", route, m, p) for p in (0.1, 1.0)}; ch4 = {p: q("CH4", route, m, p) for p in (0.1, 1.0)}
    return dict(wc=c[1.0] - c[0.1], s_n2=c[1.0] / n2[1.0], s_ch4=c[1.0] / ch4[1.0], wc_psa=c[5.0] - c[1.0], s_n2_01=c[0.1] / n2[0.1], s_ch4_01=c[0.1] / ch4[0.1])
# PCA+MLP seed 42 as a route, if trained
for g in R.GASES:
    f = RT / f"runs/pca_mlp/seed42/{g}/reconstructed_mpds.npz"
    if f.exists():
        z = np.load(f); ii = {str(m): i for i, m in enumerate(z["mof_ids"])}
        B[g]["routes"]["pcamlp"] = {m: (R.norm(np.asarray(z["predicted_lnpi"][ii[m], :B[g]["n"][m]], float)), B[g]["ref"][m][1]) for m in B[g]["test"]}
routes = ["langmuir", "kn2", "kn3_nousat", "kn3", "kn3_geo", "kn3_geow", "all_kh", "nn_kh", "all", "nearest"] + (["pcamlp"] if all("pcamlp" in B[g]["routes"] for g in R.GASES) else [])
ref = {m: props("reference", m) for m in test}; rows = []; per = []
for r in routes:
    pr = {m: props(r, m) for m in test}
    for m in test: per.append(dict(route=r, mof=m, in_process_50=int(m in P50), **{k: pr[m][k] for k in pr[m]}, **{"ref_" + k: ref[m][k] for k in ref[m]}))
    for label, S in (("test set", test), ("process 50", [m for m in P50 if m not in EXCL])):
        for key in ("wc", "s_n2", "s_ch4", "wc_psa", "s_n2_01", "s_ch4_01"):
            p = np.array([pr[m][key] for m in S]); t = np.array([ref[m][key] for m in S]); n = len(S); k10 = max(1, int(round(0.1 * n))); k20 = max(1, int(round(0.2 * n)))
            top = set(np.argsort(-t)[:k10]); rec10 = len(top & set(np.argsort(-p)[:k10])) / k10; rec20 = len(top & set(np.argsort(-p)[:k20])) / k10
            rows.append(dict(set=label, n=n, route=r, metric=key, spearman=spearmanr(p, t)[0], median_abs_rel_err_pct=100 * np.median(np.abs(p / t - 1)), top10_recall_in_top10=rec10, top10_recall_in_top20=rec20))
for name, rr in (("c_process_metrics.csv", rows), ("c_process_by_mof.csv", per)):
    with open(R.TAB / name, "w", newline="") as fh: w = csv.DictWriter(fh, fieldnames=list(rr[0])); w.writeheader(); w.writerows(rr)
for label in ("test set", "process 50"):
    print(f"\n{label}: Spearman rho / median |rel. error| % / recall of the reference top 10% within the predicted top 10% and top 20%")
    for r in routes:
        s = [x for x in rows if x["set"] == label and x["route"] == r]
        print(f"  {r:10s} " + " | ".join(f"{x['metric']}: {x['spearman']:.2f} / {x['median_abs_rel_err_pct']:.0f} / {x['top10_recall_in_top10']:.2f}, {x['top10_recall_in_top20']:.2f}" for x in s))
