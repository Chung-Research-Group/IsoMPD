"""B3, tail of the cross-validated errors: number of the 2,064 structures above 50% and 100% RMSRE (298 K) for the polynomial models and the record of the GBT,
and the standardized inputs of the worst structures of the degree-2 polynomial. Reads b3_cv_per_structure.csv and ext_cv/cv_per_structure.csv. Writes b3_cv_tail.csv."""
import csv, sys, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
P = list(csv.DictReader(open("b3_cv_per_structure.csv"))); REC = list(csv.DictReader(open(f"{C.OUT}/cv_per_structure.csv"))); assert [r["mof"] for r in P] == [r["mof"] for r in REC]
L = C.load(); rows = []
for g in C.GASES:
    e = {"gbt_record": np.array([float(r[f"{g}|baseline|298"]) for r in REC])}
    for c in ("poly1a", "poly2a", "poly3a", "poly2a_ols", "poly2b", "poly2c"): e[c] = np.array([float(r[f"{g}|{c}|298"]) for r in P])
    for c, v in e.items():
        rows.append(dict(gas=g, model=c, n_structures=len(v), n_above_25=int((v > 25).sum()), n_above_50=int((v > 50).sum()), n_above_100=int((v > 100).sum()), max=float(v.max()), p99=float(np.percentile(v, 99)), mean=float(v.mean()), median_structures=float(np.median(v))))
        print(g, c, {k: (round(x, 2) if isinstance(x, float) else x) for k, x in rows[-1].items() if k not in ("gas", "model")})
    d = L[g]; lnM = np.log(L["Mc"]); Z = np.c_[d["k0"] - lnM, np.log(d["n"] - 1.0) - lnM, d["uw"], np.where(np.isnan(d["us"]), d["uw"], d["us"])]; zs = (Z - Z.mean(0)) / Z.std(0)
    for i in np.argsort(-e["poly2a"])[:5]:
        print(f"   worst of poly2a: {L['ids'][i]:28s} poly2a {e['poly2a'][i]:7.1f}  GBT {e['gbt_record'][i]:6.1f}  poly3a {e['poly3a'][i]:6.1f}  n = {d['n'][i]:3d}  z-scores of the inputs (all 2,064): " + " ".join(f"{x:+.1f}" for x in zs[i]) + f"  U_sat - U_W = {Z[i, 3] - Z[i, 2]:+.0f} K")
    for i in np.argsort(-e["poly3a"])[:3]:
        print(f"   worst of poly3a: {L['ids'][i]:28s} poly3a {e['poly3a'][i]:7.1f}  GBT {e['gbt_record'][i]:6.1f}  poly2a {e['poly2a'][i]:6.1f}  n = {d['n'][i]:3d}  z-scores: " + " ".join(f"{x:+.1f}" for x in zs[i]))
with open("b3_cv_tail.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
