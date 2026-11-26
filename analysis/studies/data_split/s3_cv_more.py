"""Langmuir model for all 2,064 structures at 298 K (no fitted parameter), next to the cross-validation of record of the K(x) model and the extended model. Statistic: median over the cluster means.
Writes s3_cv_models.csv and s3_cv_langmuir_by_mof.csv into /home/claude/x/v48/calc_S."""
import csv, sys, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); sys.path.insert(0, "/home/claude/x/v47/calc_A")
import common as C
import common_a as A0
R = C.R; OUT = "/home/claude/x/v48/calc_S"; L = C.load(); ids = [str(m) for m in L["ids"]]; grp = np.array(L["grp"]); split = np.array(L["split"])
REC = {r["mof"]: r for r in csv.DictReader(open("/home/claude/x/v14/c/ext_cv/cv_per_structure.csv"))}; rows = []; by = {m: {} for m in ids}
excl = np.array([m in C.EXCL for m in ids]); te = np.where((split == "test") & ~excl)[0]
for g in C.GASES:
    d = L[g]; el = np.array([C.rmsre(C.isotherm(R.lnpi_langmuir(d["k0"][i], (d["n"][i] - 1) / 1.1, d["n"][i])), d["q0"][i]) for i in range(len(ids))])
    for m, e in zip(ids, el): by[m][g] = e
    ek = np.array([float(REC[m][f"{g}|baseline|298"]) for m in ids]); ex = np.array([float(REC[m][f"{g}|A|298"]) for m in ids])
    for name, e in (("langmuir", el), ("kx", ek), ("ext", ex)):
        ks, v = A0.gmeans(e, grp); lo, hi = A0.boot(v); row = dict(gas=g, model=name, n_mof=len(e), n_clusters=len(v), median=float(np.median(v)), ci_lo=lo, ci_hi=hi, p90=float(np.quantile(v, .9)))
        if name != "kx":
            ks, dd = A0.gmeans(ek - e, grp); lo, hi = A0.boot(dd); row.update(kx_minus_model_median=float(np.median(dd)), diff_lo=lo, diff_hi=hi, frac_clusters_kx_better=float((dd < 0).mean()))
        rows.append(row)
    ks, v = A0.gmeans(el[te], grp[te]); rows.append(dict(gas=g, model="langmuir_test_set", n_mof=len(te), n_clusters=len(v), median=float(np.median(v))))
f = []
for r in rows: f += [k for k in r if k not in f]
w = csv.DictWriter(open(f"{OUT}/s3_cv_models.csv", "w", newline=""), fieldnames=f, restval=""); w.writeheader(); w.writerows(rows)
w = csv.writer(open(f"{OUT}/s3_cv_langmuir_by_mof.csv", "w", newline="")); w.writerow(["mof", "cluster"] + list(C.GASES)); w.writerows([[m, grp[i]] + [f"{by[m][g]:.6g}" for g in C.GASES] for i, m in enumerate(ids)])
for r in rows: print(r["gas"], r["model"], f'{r["median"]:.2f}', (f'[{r["ci_lo"]:.2f}, {r["ci_hi"]:.2f}]' if "ci_lo" in r else ""), (f'K(x) minus model {r["kx_minus_model_median"]:+.2f} [{r["diff_lo"]:+.2f}, {r["diff_hi"]:+.2f}], K(x) better for {100 * r["frac_clusters_kx_better"]:.0f}%' if "kx_minus_model_median" in r else ""))
