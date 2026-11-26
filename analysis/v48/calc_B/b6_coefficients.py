"""B6. Coefficients of the degree-2 polynomial ridge model (variant a: four inputs, a missing U_sat replaced by U_W) of each gas, trained on the 1,470 training MOFs.
One CSV per gas (b6_coefficients_<gas>.csv), long format, columns:
  gas, target, quantity, node, x, term, powers, value
  quantity = scaler_mean / scaler_scale (one row per input; the scaler is shared by all nodes and both targets),
             alpha (regularization strength chosen by RidgeCV for the node), intercept, coefficient (one row per term of PolynomialFeatures and node)
  target   = lnK_minus_lnK0 (13 nodes, x > 0; prediction of ln K(x) - ln K(0)) or u_minus_UW (14 nodes; prediction of u(x) - U_W in K, for other temperatures)
  term     = name of PolynomialFeatures.get_feature_names_out with z1..z4 = standardized inputs; powers = exponents of z1..z4
Prediction: z_k = (input_k - scaler_mean_k) / scaler_scale_k; value = intercept + sum over terms of coefficient * z1^p1 z2^p2 z3^p3 z4^p4.
Inputs: 1 ln[K(0)/M], 2 ln[N_max/M], 3 U_W (K), 4 U_sat (K; U_W where U_sat is not defined). K(0) and N_max per simulation cell, M = mass of the simulation cell in kg per mol of cells."""
import csv, numpy as np, blib as B
from blib import R
ZN = ["z1", "z2", "z3", "z4"]
for g in R.GASES:
    d = B.load(g); tr = d["tr"]; Z = d["Za"]; MK = B.fit_poly_K(d, Z, tr, 2); MU = B.fit_poly_U(d, Z, tr, 2); rows = []
    sc = MK[0][0]; pf = MK[0][1]; names = list(pf.get_feature_names_out(ZN)); powers = pf.powers_
    for m in MK + MU: assert np.array_equal(m[0].mean_, sc.mean_) and np.array_equal(m[0].scale_, sc.scale_) and list(m[1].get_feature_names_out(ZN)) == names
    for k, nm in enumerate(B.INPUTS):
        rows.append(dict(gas=g, target="", quantity="scaler_mean", node="", x="", term=nm, powers=k + 1, value=repr(float(sc.mean_[k]))))
        rows.append(dict(gas=g, target="", quantity="scaler_scale", node="", x="", term=nm, powers=k + 1, value=repr(float(sc.scale_[k]))))
    for target, models, nodes in (("lnK_minus_lnK0", MK, range(1, 14)), ("u_minus_UW", MU, range(14))):
        for m, j in zip(models, nodes):
            rg = m[-1]; base = dict(gas=g, target=target, node=j, x=repr(float(B.km.XN[j])))
            rows.append(dict(base, quantity="alpha", term="", powers="", value=repr(float(rg.alpha_)))); rows.append(dict(base, quantity="intercept", term="", powers="", value=repr(float(rg.intercept_))))
            for nm, pw, c in zip(names, powers, rg.coef_): rows.append(dict(base, quantity="coefficient", term=nm, powers=" ".join(map(str, pw)), value=repr(float(c))))
    with open(f"b6_coefficients_{g}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["gas", "target", "quantity", "node", "x", "term", "powers", "value"]); w.writeheader(); w.writerows(rows)
    print(g, "rows", len(rows), "| terms:", names, "| coefficient of the constant term (absorbed by the intercept): max |c| =", max(abs(float(m[-1].coef_[0])) for m in MK + MU),
          "| scaler mean", np.round(sc.mean_, 4), "scale", np.round(sc.scale_, 4))
