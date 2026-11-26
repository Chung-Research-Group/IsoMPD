"""B6, verification. The predictions are computed from b6_coefficients_<gas>.csv alone (numpy; no scikit-learn object) and compared with (1) the scikit-learn pipelines
for the first five test MOFs (13 K nodes and 14 energy nodes) and for all 201 test MOFs, and (2) the medians of B1 (298 K) and B2 (250 and 350 K). Writes b6_verification.csv."""
import csv, numpy as np, blib as B
from blib import R
def read(g):
    S = dict(mean=np.zeros(4), scale=np.zeros(4)); M = {}
    for r in csv.DictReader(open(f"b6_coefficients_{g}.csv")):
        v = float(r["value"])
        if r["quantity"] == "scaler_mean": S["mean"][int(r["powers"]) - 1] = v
        elif r["quantity"] == "scaler_scale": S["scale"][int(r["powers"]) - 1] = v
        else:
            m = M.setdefault((r["target"], int(r["node"])), dict(c=[], p=[]))
            if r["quantity"] == "intercept": m["b"] = v
            elif r["quantity"] == "coefficient": m["c"].append(v); m["p"].append([int(x) for x in r["powers"].split()])
    return S, M
def predict(S, M, target, nodes, Zraw):
    z = (Zraw - S["mean"]) / S["scale"]; out = []
    for j in nodes:
        m = M[(target, j)]; T = np.column_stack([np.prod(z ** np.array(p), axis=1) for p in m["p"]]); out.append(m["b"] + T @ np.array(m["c"]))
    return np.column_stack(out)
B1 = {r["gas"]: float(r["rmsre_median"]) for r in csv.DictReader(open("b1_test.csv")) if r["model"] == "polynomial degree 2, ridge, U_sat variant a"}
B2 = {(r["gas"], float(r["T"])): float(r["poly2a_median"]) for r in csv.DictReader(open("b2_temperature.csv"))}
rows = []
for g in R.GASES:
    d = B.load(g); b = R.build(g); tr, te = d["tr"], d["te"]; Z = d["Za"]; S, M = read(g)
    MK = B.fit_poly_K(d, Z, tr, 2); MU = B.fit_poly_U(d, Z, tr, 2)
    pk = np.column_stack([m.predict(Z[te]) for m in MK]); pu = np.column_stack([m.predict(Z[te]) for m in MU])
    ck = predict(S, M, "lnK_minus_lnK0", range(1, 14), Z[te]); cu = predict(S, M, "u_minus_UW", range(14), Z[te])
    five = [d["ids"][i] for i in te[:5]]
    Kp = np.c_[d["k0"][te], ck + d["k0"][te][:, None]]; Up = cu + d["uw"][te][:, None]; lp = B.mpds(d, Kp, te); ep = [R.eps_from_nodes(Up[k], int(d["n"][i])) for k, i in enumerate(te)]
    med = {T: B.gmed(B.errT(d, b, lp, ep, te, T))[0] for T in (250.0, 298.0, 350.0)}; m298 = B.median298(d, b, Kp, te)[0]
    rows.append(dict(gas=g, five_test_mofs="; ".join(five), max_abs_diff_lnK_five=float(np.abs(ck[:5] - pk[:5]).max()), max_abs_diff_u_K_five=float(np.abs(cu[:5] - pu[:5]).max()),
                     max_abs_diff_lnK_201=float(np.abs(ck - pk).max()), max_abs_diff_u_K_201=float(np.abs(cu - pu).max()), median_298_from_csv=m298, median_298_b1=B1[g],
                     median_250_from_csv=med[250.0], median_250_b2=B2[(g, 250.0)], median_350_from_csv=med[350.0], median_350_b2=B2[(g, 350.0)]))
    r = rows[-1]; print(g, "five test MOFs:", five)
    print(f"   CSV against pipeline, five test MOFs: max |difference| of ln K(x) - ln K(0) {r['max_abs_diff_lnK_five']:.2e}, of u(x) - U_W {r['max_abs_diff_u_K_five']:.2e} K; all 201: {r['max_abs_diff_lnK_201']:.2e}, {r['max_abs_diff_u_K_201']:.2e} K")
    print(f"   medians from the CSV alone: 298 K {m298:.4f} (B1 {B1[g]:.4f}); 250 K {med[250.0]:.4f} (B2 {B2[(g, 250.0)]:.4f}); 350 K {med[350.0]:.4f} (B2 {B2[(g, 350.0)]:.4f})")
    for k in range(5): print(f"   {five[k]:28s} ln K(x)-ln K(0), nodes 1..13, CSV:      " + " ".join(f"{v:+.4f}" for v in ck[k])); print(f"   {'':28s}                              pipeline: " + " ".join(f"{v:+.4f}" for v in pk[k]))
    assert r["max_abs_diff_lnK_201"] < 1e-9 and r["max_abs_diff_u_K_201"] < 1e-6 and abs(m298 - B1[g]) < 1e-9
with open("b6_verification.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
