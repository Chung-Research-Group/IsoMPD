"""B1, sensitivity to the regularization: degree 2 and 3 (variant a), test set, 298 K, with (i) the grid of the lead agent (13 values, 1e-4 to 1e2), (ii) a wider grid
(29 values, 1e-8 to 1e6), (iii) one fixed strength for all nodes, (iv) ordinary least squares. Writes b1_alpha_sensitivity.csv."""
import csv, numpy as np, blib as B
from blib import R
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.linear_model import RidgeCV, Ridge, LinearRegression
rows = []
for g in R.GASES:
    d = B.load(g); b = R.build(g); tr, te = d["tr"], d["te"]; Z = d["Za"]
    for deg in (2, 3):
        cases = [("RidgeCV, 13 values 1e-4..1e2 (lead agent)", lambda: RidgeCV(alphas=B.ALPHAS)), ("RidgeCV, 29 values 1e-8..1e6", lambda: RidgeCV(alphas=np.logspace(-8, 6, 29))), ("OLS", lambda: LinearRegression())]
        cases += [(f"Ridge, alpha = {a:g} for all nodes", (lambda a=a: Ridge(alpha=a))) for a in (1e-4, 1e-2, 1.0, 10.0, 100.0)]
        for name, reg in cases:
            M = [make_pipeline(StandardScaler(), PolynomialFeatures(deg), reg()).fit(Z[tr], d["Y"][tr, j] - d["k0"][tr]) for j in range(1, 14)]
            med, p90 = B.median298(d, b, B.predict_K(M, d, Z, te), te); al = [float(getattr(m[-1], "alpha_", np.nan)) for m in M]
            rows.append(dict(gas=g, degree=deg, regression=name, rmsre_median=med, rmsre_p90=p90, alpha_per_node=" ".join(f"{a:g}" for a in al) if name.startswith("RidgeCV") else ""))
            print(f"{g} degree {deg} {name:44s} median {med:.3f} p90 {p90:.2f}  {rows[-1]['alpha_per_node']}", flush=True)
with open("b1_alpha_sensitivity.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for deg in (2, 3):
    for g in R.GASES:
        v = [r["rmsre_median"] for r in rows if r["gas"] == g and r["degree"] == deg]; print(f"degree {deg} {g}: range of the median over the 8 regularization choices {min(v):.2f} to {max(v):.2f}")
