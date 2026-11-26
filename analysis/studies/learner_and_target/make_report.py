"""Builds report.md from the CSV files of this directory (tables are generated from the files, so that the report cannot differ from them)."""
import csv
rd = lambda f: list(csv.DictReader(open(f)))
F = lambda r, k, n=2: f"{float(r[k]):.{n}f}"
S = lambda r, k, n=2: f"{float(r[k]):+.{n}f}"
G = ("CO2", "CH4", "N2"); out = []
def table(head, rows):
    out.append("| " + " | ".join(head) + " |"); out.append("|" + "|".join(["---"] * len(head)) + "|")
    for r in rows: out.append("| " + " | ".join(str(x) for x in r) + " |")
    out.append("")
W = out.append

W("""# Task B: is a tree ensemble needed? Controls for the learner and for the target of the K(x) model

Written 23 Nov 2026 by the calculation agent B. Every number in the tables is read from the CSV files of this directory, which are written by the scripts listed in section 5.
Statements are marked [computed] (from the scripts) or [judgment].

## 1. Definitions

**Data.** As in routes.build(): km.load_gas, Widom ln K(0) and U_W, saturation energy U_sat, cell mass M = R.cell_mass (kg per mol of simulation cells), N_max = n - 1,
Y[i] = km.lnk_nodes (ln K at the 14 nodes x = 0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, ..., 1.0), U[i] = R.u_nodes (energy per molecule at the 14 nodes).
Training set: the 1,470 MOFs with split == "train". Test set: split == "test" without the five ids of metrics_c_const.EXCL (201 MOFs, 172 parent groups).

**GBT K(x) model (reference).** Stored route "kn3" of R.build(g). Refitted here for the checks with R.fit (HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, random_state=0))
on Zg = [ln K(0) - ln M, ln N_max - ln M, ln K(0) - ln N_max, U_W, U_sat (NaN kept)], targets Y[:, j] - ln K(0), j = 1..13. Each of the 13 regressors has 300 trees with 31 leaves,
that is, 9,300 leaf values per node [computed].

**Polynomial models.** make_pipeline(StandardScaler(), PolynomialFeatures(degree), RidgeCV(alphas=np.logspace(-4, 2, 13))), one pipeline per node, same targets Y[:, j] - ln K(0), j = 1..13,
fitted on the 1,470 training MOFs. RidgeCV chooses the regularization strength alpha of each node by its built-in leave-one-out error on the training MOFs; no validation or test MOF enters.
"OLS" replaces RidgeCV by LinearRegression(). Inputs:
- variant a: Za = [ln K(0) - ln M, ln N_max - ln M, U_W, U_sat], a missing U_sat replaced by U_W (four inputs; the third column of Zg is the difference of the first two and is left out);
- variant b: Za plus a fifth input column that is 1 where U_sat is missing and 0 otherwise; the five columns go through the same pipeline, so that the indicator also enters the products;
- variant c (added because "plus an indicator column" can be read in two ways): polynomial in the four inputs of variant a, and the standardized indicator as one additional linear term.
U_sat is missing for 56 CH4 and 32 N2 structures (44 and 23 of them in the training set, 4 and 2 among the 201 test MOFs) and for no CO2 structure; all of them have N_max = 4 [computed].
For CO2 the indicator is zero everywhere and the variants a, b, and c give identical predictions.

**Number of fitted coefficients per node.** Terms of PolynomialFeatures without the constant, plus the intercept: 5 (degree 1), 15 (degree 2), 35 (degree 3) for variant a. The constant column of
PolynomialFeatures gets the coefficient 0 because RidgeCV fits the intercept. In addition, each node has one alpha chosen from 13 values, and the scaler has 4 means and 4 scales shared by all nodes.
Variant b has 6, 21, and 56 nominal coefficients, of which 6, 19, and 45 are independent for CH4 and N2 (the squared indicator equals the indicator, and its products with U_W and U_sat are linearly dependent);
the column rank_design of b1_test.csv gives the rank of the centered design matrix. Variant c has 6, 16, and 36.

**Isotherm error at 298 K (copied from metrics_c.py).** ln Pi = R.norm(km.lnpi_from_nodes([ln K(0), prediction + ln K(0)], n)); q = R.loading(ln Pi, e, 298, P) with P = np.geomspace(1e-5, 100, 100);
EV = P >= 0.05 (1 - 1e-9) (47 pressures); RMSRE = 100 sqrt(mean((((q - qref)/max(qref, fl))[EV])^2)), fl = max(1e-8, 1e-6 max(qref)), qref from the reference MPD.
MAE ("mae" of metrics_c.py) = mean(|q - qref|[EV])/M in mol/kg. Step = has_step(ln Pi, 0.05, 100.0) of analysis_paired for the predicted MPD; none of the 201 reference MPDs of any gas has a step
by this test [computed], so every predicted step is spurious.

**Statistics (copied from metrics_c.py).** Mean over the MOFs of each parent group, then over the 172 groups: median, np.quantile(., 0.9), and for the MAE the mean. CI: 95% percentile bootstrap over
groups, 10,000 resamples, np.random.default_rng(0) (function boot). Paired difference (polynomial minus GBT): per-structure difference, mean within the group, median over groups, with the same bootstrap;
"groups better" counts the groups with a negative difference. The difference of the two medians and the median of the paired differences are different statistics and can differ in sign.
The CI of the difference of the 90th percentiles resamples the same groups for both models.

**Other temperatures (copied from temp_range.py).** q = R.loading(ln Pi predicted, eps predicted, T, P) against q1 = R.loading(ln Pi reference, simulated energies, T, P), both first order;
floor fl = max(1e-8, 1e-6 max(q1)). Predicted macrostate energies: R.eps_from_nodes(prediction + U_W, n) with 14 regressors on U[:, j] - U_W, j = 0..13 (GBT: stored route "kn3"; polynomial: the same pipeline as for the K nodes).

**Cross-validation (as ext_cv/run2_cv.py).** All 2,064 MOFs, 1,633 parent groups, five folds over the groups with np.random.default_rng(2025).permutation; functions of ext_cv/common.py
(C.load, C.blocks, C.errors, C.errors_T, C.group_means, C.boot_median). Median and np.percentile(., 90) over the 1,633 group means. The GBT errors are the columns "<gas>|baseline|<T>" of ext_cv/cv_per_structure.csv.

**Learning curve (as learning_curve.py).** Subsets np.random.default_rng(1000 + seed).choice(tr_all, s, replace=False), seeds 0, 1, 2; test-set median at 298 K. The alpha of every node is chosen again on each subset.

**Unanchored target (B5).** Same inputs Zg and GBT settings; 13 regressors on Y[:, j] - ln M (that is, ln[K(x_j)/M]) instead of Y[:, j] - ln K(0); the prediction plus ln M gives ln K(x_j); the node x = 0 is the Widom ln K(0).

## 2. Results
""")

# ---------------- B1
B1 = rd("b1_test.csv")
W("### B1. Test set, 298 K (201 MOFs, 172 parent groups)\n")
W("RMSRE in %, 0.05 to 100 bar. Paired difference: polynomial minus GBT K(x), median over groups. File: b1_test.csv (per structure: b1_by_mof.csv; alpha of each node: b1_alpha.csv).\n")
for g in G:
    W(f"**{g}**\n"); rows = []
    for r in B1:
        if r["gas"] != g or "refitted" in r["model"]: continue
        if g == "CO2" and ("variant b" in r["model"] or "variant c" in r["model"]): continue
        gbt = r["model"].startswith("GBT")
        rows.append([r["model"].replace("polynomial degree", "degree").replace(", U_sat variant", ", variant"), "9,300 leaf values" if gbt else r["n_coef_per_node"] + ("" if r["rank_design"] == str(int(r["n_coef_per_node"]) - 1) else f" (rank {int(r['rank_design']) + 1})"),
                     f"{F(r, 'rmsre_median')} [{F(r, 'rmsre_lo')}, {F(r, 'rmsre_hi')}]", F(r, "rmsre_p90"), F(r, "mae_mean", 4), r["n_step"],
                     "" if gbt else f"{S(r, 'diff_to_gbt_median')} [{S(r, 'diff_lo')}, {S(r, 'diff_hi')}]", "" if gbt else f"{r['n_groups_better_than_gbt']} ({F(r, 'better_than_gbt_pct', 1)}%)",
                     "" if gbt else f"{S(r, 'p90_minus_gbt_p90')} [{S(r, 'p90_diff_lo')}, {S(r, 'p90_diff_hi')}]"])
    table(["model", "coefficients per node", "median [95% CI]", "p90", "MAE (mol/kg)", "steps (of 201)", "paired median difference to GBT [95% CI]", "groups better than GBT (of 172)", "difference of p90 [95% CI]"], rows)
    if g == "CO2": W("For CO2 the variants b and c are identical to variant a (no missing U_sat).\n")
A = rd("b1_alpha_sensitivity.csv")
W("Sensitivity of the degree-2 and degree-3 polynomial (variant a) to the regularization, test-set median (p90). File: b1_alpha_sensitivity.csv.\n")
names = list(dict.fromkeys(r["regression"] for r in A))
table(["regularization"] + [f"{g}, degree {d}" for d in (2, 3) for g in G], [[nm] + [next(f"{F(r, 'rmsre_median')} ({F(r, 'rmsre_p90')})" for r in A if r["regression"] == nm and r["gas"] == g and r["degree"] == str(d)) for d in (2, 3) for g in G] for nm in names])
AL = rd("b1_alpha.csv")
W("Alpha chosen by RidgeCV for the 13 nodes (x = 0.02 ... 1.0), degree 2, variant a:\n")
for r in AL:
    if r["degree"] == "2" and r["usat_variant"] == "a": W(f"- {r['gas']}: " + ", ".join(f"{float(v):g}" for k, v in r.items() if k.startswith("node")) + f" (at the lower bound 1e-4: {r['n_at_lower_bound']} node(s); at the upper bound 100: {r['n_at_upper_bound']} node(s))")
W("")

# ---------------- B2
B2 = rd("b2_temperature.csv")
W("### B2. Temperatures (test set)\n")
W("Median RMSRE (%), first-order extrapolation with predicted energies against the reference MPD with simulated energies. Degree-2 polynomial ridge for the 13 K nodes and the 14 energy nodes. "
  "Paired difference: polynomial (variant a) minus GBT. File: b2_temperature.csv (also p90, variant b, and the two mixed cases: polynomial MPD with GBT energies, GBT MPD with polynomial energies).\n")
for g in G:
    W(f"**{g}**\n")
    table(["T (K)", "GBT K(x), recomputed from route kn3", "c_temp_range.csv, kn3_median", "degree 2, variant a", "paired median difference [95% CI]", "groups better than GBT (%)", "degree 2, variant b"],
          [[f"{float(r['T']):.0f}", F(r, "gbt_median"), F(r, "gbt_record_c_temp_range"), F(r, "poly2a_median"), f"{S(r, 'poly2a_minus_gbt_median')} [{S(r, 'poly2a_minus_gbt_lo')}, {S(r, 'poly2a_minus_gbt_hi')}]", F(r, "poly2a_better_pct", 0), F(r, "poly2b_median")] for r in B2 if r["gas"] == g])

# ---------------- B3
B3 = rd("b3_cv.csv")
W("### B3. Five-fold cross-validation over the parent groups (2,064 MOFs, 1,633 groups, folds of run2_cv.py)\n")
W("RMSRE (%) pooled over the five held-out folds; median, 90th percentile, and mean over the 1,633 group means. Paired difference to the record of the GBT K(x) model (ext_cv/cv_per_structure.csv, \"baseline\"), "
  "median over groups, CI from C.boot_median. File: b3_cv.csv (per structure: b3_cv_per_structure.csv).\n")
lab = {"gbt_refit": "GBT K(x), refitted here", "poly1a": "degree 1, variant a", "poly2a": "degree 2, variant a", "poly3a": "degree 3, variant a", "poly2a_ols": "degree 2, OLS, variant a", "poly1b": "degree 1, variant b", "poly2b": "degree 2, variant b",
       "poly3b": "degree 3, variant b", "poly2c": "degree 2, variant c"}
for g in G:
    W(f"**{g}**\n"); rows = []; first = next(r for r in B3 if r["gas"] == g and r["T"] == "298")
    rows.append(["298", "GBT K(x), record (cv_per_structure.csv)", F(first, "gbt_record_median"), F(first, "gbt_record_p90"), F(first, "gbt_record_mean"), "", "", "", ""])
    for T in ("298", "250", "350"):
        for r in B3:
            if r["gas"] != g or r["T"] != T or r["model"] == "gbt_refit": continue
            if g == "CO2" and r["model"][-1] in "bc": continue
            if T != "298" and r["model"] != "poly2a": continue
            rows.append([T, lab[r["model"]], F(r, "median_rmsre"), F(r, "p90"), F(r, "mean"), f"{S(r, 'diff_to_gbt_median')} [{S(r, 'diff_lo')}, {S(r, 'diff_hi')}]", F({"x": 100 * float(r["frac_groups_better_than_gbt"])}, "x", 1), r["folds_better_than_gbt"] + " of 5",
                         f"{S(r, 'p90_diff')} [{S(r, 'p90_diff_lo')}, {S(r, 'p90_diff_hi')}]"])
            if T != "298": rows[-1][1] += f" (GBT record at {T} K: {F(r, 'gbt_record_median')})"
    table(["T (K)", "model", "median", "p90", "mean", "paired median difference to GBT [95% CI]", "groups better than GBT (%)", "folds with a negative median difference", "difference of p90 [95% CI]"], rows)
TL = rd("b3_cv_tail.csv")
W("Upper tail of the cross-validated errors at 298 K, number of the 2,064 structures above a threshold (b3_cv_tail.csv):\n")
table(["gas", "model", "> 25%", "> 50%", "> 100%", "largest (%)"], [[r["gas"], {"gbt_record": "GBT K(x), record"}.get(r["model"], lab.get(r["model"], r["model"])), r["n_above_25"], r["n_above_50"], r["n_above_100"], F(r, "max", 0)] for r in TL if r["model"] in ("gbt_record", "poly1a", "poly2a", "poly3a")])

# ---------------- B4
B4 = rd("b4_learning.csv")
W("### B4. Learning curve (test set, 298 K)\n")
W("Median RMSRE (%): mean over the three random subsets (smallest to largest of the three). 1,470 = full training set (one run). 1,200 is added because the record contains it. File: b4_learning.csv (every run: b4_learning_runs.csv).\n")
for g in G:
    W(f"**{g}**\n")
    table(["training MOFs", "GBT K(x)", "degree 1, variant a", "degree 2, variant a"],
          [[f"{int(float(r['n_train'])):,}"] + [(f"{F(r, k + '_mean')} ({F(r, k + '_min')} to {F(r, k + '_max')})" if r["n_runs"] != "1" else F(r, k + "_mean")) for k in ("gbt", "poly1a", "poly2a")] for r in B4 if r["gas"] == g])

# ---------------- B5
B5 = rd("b5_target.csv"); B5c = rd("b5_target_cv.csv")
W("### B5. Target of the GBT\n")
W("Test set, 298 K. Paired difference: unanchored minus K(x) model (stored route kn3). File: b5_target.csv (per structure: b5_by_mof.csv).\n")
table(["gas", "model", "median [95% CI]", "p90", "MAE (mol/kg)", "steps (of 201)", "paired median difference to K(x) [95% CI]", "groups better than K(x) (of 172)"],
      [[r["gas"], r["model"], f"{F(r, 'rmsre_median')} [{F(r, 'rmsre_lo')}, {F(r, 'rmsre_hi')}]", F(r, "rmsre_p90"), F(r, "mae_mean", 4), r["n_step"]] +
       (["", ""] if "stored" in r["model"] else [f"{S(r, 'diff_to_kx_median')} [{S(r, 'diff_lo')}, {S(r, 'diff_hi')}]", f"{r['n_groups_better_than_kx']} ({F(r, 'better_than_kx_pct', 1)}%)"]) for r in B5])
W("The same control in the five-fold cross-validation (added; 2,064 MOFs, 1,633 groups; GBT with the target ln[K(x)/M], node x = 0 at the Widom value, against the record of the K(x) model). File: b5_target_cv.csv.\n")
table(["gas", "unanchored: median", "p90", "mean", "K(x) record: median", "p90", "mean", "paired median difference [95% CI]", "groups for which the unanchored target is better (%)", "folds with a negative median difference"],
      [[r["gas"], F(r, "median_rmsre"), F(r, "p90"), F(r, "mean"), F(r, "kx_record_median"), F(r, "kx_record_p90"), F(r, "kx_record_mean"), f"{S(r, 'diff_to_kx_median')} [{S(r, 'diff_lo')}, {S(r, 'diff_hi')}]", F({"x": 100 * float(r["frac_groups_better_than_kx"])}, "x", 1),
        r["folds_better_than_kx"] + " of 5"] for r in B5c])

# ---------------- B6
V = rd("b6_verification.csv")
W("### B6. Coefficients for the SI\n")
W("""Files b6_coefficients_CO2.csv, b6_coefficients_CH4.csv, b6_coefficients_N2.csv: degree-2 ridge model, variant a (chosen as the cleaner one, see section 4), trained on the 1,470 training MOFs.
Long format with the columns gas, target, quantity, node, x, term, powers, value (467 rows per gas; values with full double precision):
- quantity = scaler_mean and scaler_scale: one row per input (term = name of the input, powers = number of the input 1..4); the scaler is the same for all nodes and both targets;
- quantity = alpha, intercept: one row per node; quantity = coefficient: one row per node and term, 15 terms of PolynomialFeatures in its order: 1, z1, z2, z3, z4, z1^2, z1 z2, z1 z3, z1 z4, z2^2, z2 z3, z2 z4, z3^2, z3 z4, z4^2
  (powers = exponents of z1..z4; the coefficient of the constant term "1" is 0, the intercept is separate);
- target = lnK_minus_lnK0: nodes 1..13 (x = 0.02 ... 1.0), prediction of ln K(x) - ln K(0); target = u_minus_UW: nodes 0..13, prediction of u(x) - U_W in K (the energy nodes used in B2; added so that the file is complete for other temperatures).
Inputs: 1 = ln[K(0)/M], 2 = ln[N_max/M], 3 = U_W (K), 4 = U_sat (K; U_W where U_sat is not defined); K(0) and N_max per simulation cell, M in kg per mol of simulation cells.
Prediction: z_k = (input_k - scaler_mean_k)/scaler_scale_k; value = intercept + sum over the terms of coefficient * z1^p1 z2^p2 z3^p3 z4^p4.

Verification (b6_verify.py, b6_verification.csv): the predictions computed with numpy from the CSV file alone against the scikit-learn pipelines.
""")
table(["gas", "five test MOFs: max abs difference of ln K(x) - ln K(0)", "of u(x) - U_W (K)", "all 201 test MOFs: ln K", "u (K)", "median at 298 K from the CSV (B1)", "250 K (B2)", "350 K (B2)"],
      [[r["gas"], f"{float(r['max_abs_diff_lnK_five']):.1e}", f"{float(r['max_abs_diff_u_K_five']):.1e}", f"{float(r['max_abs_diff_lnK_201']):.1e}", f"{float(r['max_abs_diff_u_K_201']):.1e}", f"{F(r, 'median_298_from_csv', 4)} ({F(r, 'median_298_b1', 4)})",
        f"{F(r, 'median_250_from_csv', 4)} ({F(r, 'median_250_b2', 4)})", f"{F(r, 'median_350_from_csv', 4)} ({F(r, 'median_350_b2', 4)})"] for r in V])
W("The five test MOFs are the first five of the 201 in the order of the data set: " + V[0]["five_test_mofs"] + ".\n")
# ---------------- B7
B7 = rd("b7_extended.csv")
W("### B7. Not requested: the same control for the extended K(x) model (17 input quantities)\n")
W("Added because the extended K(x) model is the most accurate model of the manuscript and the question of the task applies to it as well. Polynomial ridge (same pipeline and alpha grid) in the 17 input quantities of ext_route.py "
  "(its 18 columns without the redundant ln K(0) - ln N_max; a missing U_sat of a gas replaced by the U_W of that gas) against the GBT of the extended model: stored predictions tables/routes_ext.pkl on the test set, "
  "record \"A\" of ext_cv/cv_per_structure.csv in the cross-validation. Paired difference: polynomial minus extended GBT. File: b7_extended.csv.\n")
def opt(r, k, n=2, sign=False): return "" if r.get(k, "") == "" else (f"{float(r[k]):+.{n}f}" if sign else f"{float(r[k]):.{n}f}")
table(["gas", "evaluation", "model", "coefficients per node", "median", "p90", "mean (CV)", "paired median difference [95% CI]", "groups better (%)", "structures above 100% (CV)", "largest structure error (CV, %)"],
      [[r["gas"], r["evaluation"], r["model"], r["n_coef_per_node"], opt(r, "median") + (f" [{opt(r, 'lo')}, {opt(r, 'hi')}]" if r.get("lo", "") != "" else ""), opt(r, "p90"), opt(r, "mean"),
        "" if r.get("diff_to_gbt_median", "") == "" else f"{opt(r, 'diff_to_gbt_median', 2, True)} [{opt(r, 'diff_lo', 2, True)}, {opt(r, 'diff_hi', 2, True)}]", opt(r, "groups_better_pct", 1), r.get("n_structures_above_100", ""), opt(r, "max_structure", 0)] for r in B7])

# ---------------- sections 3 to 5
bd = max(max(abs(float(r["diff_lo"]) - float(r["diff_lo_boot_metrics_c"])), abs(float(r["diff_hi"]) - float(r["diff_hi_boot_metrics_c"]))) for r in B3)
W(f"""## 3. Checks

All [computed].
1. GBT K(x) model at 298 K from the stored route "kn3" with the functions copied from metrics_c.py: median 6.7435 / 4.7180 / 2.2607 (record 6.74 / 4.72 / 2.26); CI, p90, MAE, and the number of steps
   (2, 0, 1 of 201) equal tables/c_summary.csv (CO2 5.82 to 7.32, p90 16.55, MAE 0.2035; CH4 4.15 to 5.49, 12.68, 0.1097; N2 1.91 to 2.80, 7.21, 0.0362).
2. The GBT refitted here on Zg reproduces the stored route: largest difference of the RMSRE of a test MOF 0.0 for the three gases. The refitted regressors have the same number of leaves as the stored ones (b["models"]["mK3"]).
3. Polynomial numbers of the lead agent: degree 1 gives 7.94 / 5.65 / 2.81 and degree 2 gives 6.86 / 5.29 / 2.29 (variant a), as reported.
4. B2: the GBT medians recomputed from the route "kn3" equal the column kn3_median of tables/c_temp_range.csv at the nine temperatures and for the three gases (largest absolute difference 0.0). The polynomial at 298 K in B2 equals B1.
5. B3: the folds built here are identical to the column "fold" of ext_cv/cv_per_structure.csv for all 2,064 MOFs. The medians from the stored per-structure errors are 7.2761 / 5.2205 / 2.3112 (cv_pooled.csv: 7.2761 / 5.2205 / 2.3111).
   The GBT refitted here in the five folds gives the same medians (7.2761 / 5.2205 / 2.3111); largest difference to the stored per-structure errors 4.3e-4 (relative 4.9e-6, the rounding of the file to six significant digits).
   C.boot_median and the function boot of metrics_c.py draw the same resamples; the two intervals of every paired difference of b3_cv.csv agree within {bd:.1e}.
6. B4: for the 19 training sets (full set and 6 sizes times 3 seeds) and the three gases, the GBT median and p90 computed here equal tables/c_learning_curve.csv (model "kx") after rounding to the three decimals of that file.
7. B5: the unanchored target gives 6.91 / 5.02 / 2.68 (2.675 for N2); the reviewer reported 6.9 / 5.0 / 2.7.
8. B6: see the verification table; the medians computed from the CSV files alone equal B1 and B2 to all printed digits.
9. B7: the stored extended GBT gives 5.156 / 4.100 / 1.882 on the test set (record 5.16 / 4.10 / 1.88) and its cross-validation record gives 5.768 / 4.167 / 1.987 (cv_pooled.csv, "A": 5.768 / 4.167 / 1.987).
10. No file outside this directory was written by these scripts. Runs: OMP_NUM_THREADS=1, scikit-learn 1.9.1, numpy 2.5.3; the longest script (b3_cv.py) takes about 200 s.

## 4. Interpretation, caveats, and points that look wrong

### What the numbers support

1. [computed] On the test set, no polynomial of degree 2 or 3 differs from the GBT K(x) model by a paired median difference whose CI excludes zero (degree 2, variant a: -0.19 [-0.95, +0.57], +0.32 [-0.26, +0.86], +0.14 [-0.13, +0.32] for CO2, CH4, N2).
   The half-widths of these intervals are 0.2 to 0.8 points, so the test set (172 groups) can neither show nor exclude a difference of a few tenths.
2. [computed] The cross-validation (1,633 groups) resolves it: the GBT is better than the degree-2 polynomial by +0.05 [-0.14, +0.25] (CO2, not resolved), +0.23 [+0.07, +0.40] (CH4), and +0.18 [+0.10, +0.24] (N2) points in the paired median,
   that is 4% and 8% of the GBT medians for CH4 and N2. Medians: 7.52 / 5.62 / 2.63 against 7.28 / 5.22 / 2.31. At 250 K the paired differences are +0.01, +0.37, +0.32 and at 350 K -0.10, +0.11, +0.12.
3. [computed] A linear model (degree 1, 5 coefficients per node) is worse than the GBT in the cross-validation by +0.66 [+0.41, +0.88], +0.56 [+0.35, +0.73], +0.70 [+0.59, +0.85]. Degree 3 (35 coefficients) is level with the GBT for CO2 and CH4
   (+0.07 [-0.15, +0.23], +0.00 [-0.14, +0.10]) and worse for N2 (+0.12 [+0.05, +0.20]).
4. [computed] The 90th percentile of the degree-2 polynomial is higher than that of the GBT on the test set for the three gases (18.38 / 14.38 / 9.02 against 16.55 / 12.68 / 7.21; the CIs of the differences include zero) and in the cross-validation
   for CH4 (+0.78 [+0.06, +1.50]) and N2 (+1.00 [+0.40, +1.55]), but not for CO2 (-0.60 [-1.49, +0.51]).
5. [computed] With few training MOFs the polynomial is more accurate than the GBT: with 200 MOFs the degree-2 polynomial gives 7.47 / 5.66 / 2.51 and the GBT 8.97 / 6.26 / 2.97 (means of three subsets); the degree-2 polynomial with 400 MOFs
   (6.66 / 5.40 / 2.48) is within 0.2 points of its value with all 1,470 (6.86 / 5.29 / 2.29). With 50 MOFs: 9.11 / 6.26 / 2.83 against 10.88 / 7.59 / 4.37. From 50 to 400 MOFs the mean of the degree-2 polynomial is below that of the GBT
   by 0.3 to 1.8 points for every gas and size; at 800 and 1,200 the two are within the spread of the subsets for CO2 and CH4, and the polynomial is lower for N2 (2.22 against 2.77 and 2.30 against 2.49).
6. [computed] Target: the anchored target ln K(x) - ln K(0) is better than ln[K(x)/M] by +0.19 [-0.03, +0.48], +0.12 [-0.05, +0.29], +0.14 [+0.02, +0.31] on the test set (only the N2 interval excludes zero) and by
   +0.11 [+0.04, +0.20], +0.18 [+0.12, +0.25], +0.18 [+0.13, +0.23] in the cross-validation (all three exclude zero; anchored better in 5 of 5 folds for each gas). The MAE in mol/kg does not change (0.2035 / 0.1098 / 0.0366 against 0.2035 / 0.1097 / 0.0362).
7. [judgment] With the four inputs and the anchored target, a tree ensemble is not needed for the median accuracy: a quadratic polynomial with 15 coefficients per node (against 9,300 leaf values) is within the test-set uncertainty and within
   0.25 points in the paired median of the cross-validation (0.25 to 0.40 in the difference of the medians). The GBT is a small improvement for CH4 and N2 and has the better upper tail for these two gases; it is the weaker learner up to 400 training MOFs. "Nearly as accurate" is a fair description of
   the median; it is not a fair description of the tail (points 4 above and caveat 1 below).
8. [judgment] Alternative reading. The near-equality of the learners is consistent with an error at the median that is set by the information in the four inputs and by the representation, not by the regressor; then the result says little about which
   learner to prefer once more inputs are used. B7 tests this: with the 17 inputs of the extended model the quadratic polynomial (171 coefficients per node) again reaches the median accuracy of the GBT (cross-validation 5.41 / 3.94 / 2.32 against
   5.77 / 4.17 / 1.99; better for CO2, level for CH4, worse for N2), but it fails for a few structures by orders of magnitude (13, 3, and 2 structures above 100% against 3, 0, and 0 for the GBT; largest 14,734% against 364%; mean 19.8 / 6.0 / 5.6 against 7.8 / 5.3 / 2.7).
   So the data support "the trees are not needed for the median accuracy" and also "the trees are the safer learner outside the bulk of the training data"; they do not support a claim that the trees are needed for accuracy.

### Caveats

1. [computed] Extrapolation of the polynomial. In the cross-validation the degree-2 polynomial (four inputs) has two CO2 structures near 700% (2011[Cu][nan]3[ASR]6: 718% against 1.0% for the GBT; 2002[Zn][pcu]3[ASR]4: 701% against 15.6%); their inputs lie up to
   4.7 standard deviations from the mean. Degree 3 has one such case for each gas (277%, 739%, 106%). Largest error of the GBT: 131% / 41% / 30%. The number of structures above 25% or 50% is otherwise similar (table of B3). Among the 201 test MOFs there is no such
   case (largest group error of the degree-2 polynomial 48.7 / 28.8 / 19.2% against 54.4 / 24.5 / 20.1% for the GBT), so the test set alone does not show this weakness. A polynomial in the SI should be given with the range of the inputs for which it was fitted.
2. [computed] Regularization. Over eight choices (two grids, OLS, five fixed strengths) the test-set median of degree 2 ranges from 6.79 to 7.41 (CO2), 5.10 to 5.34 (CH4), and 2.29 to 2.57 (N2); OLS gives 7.13 / 5.29 / 2.29.
   For CO2 one node chooses the lower bound of the grid (1e-4, node x = 0.1) and one the upper bound (100, node x = 0.9); with a grid from 1e-8 to 1e6 the node at the lower bound moves to the new lower bound (equivalent to OLS), no other node changes,
   and the median stays at 6.858. For CH4 and N2 all chosen values are inside the grid (0.1 to 1). The CO2 value 6.86 therefore moves by -0.07 to +0.55 points over these choices (OLS: +0.27), which is inside its CI (5.75 to 8.08).
3. [computed] Two statistics. For CO2 the degree-2 polynomial has the higher median (6.86 against 6.74, difference of medians +0.11) and a negative paired median difference (-0.19). Both are inside the noise; the manuscript should say which one it quotes.
4. [computed] Dependence of the GBT on the training set. The test-set medians of the GBT vary between the three random subsets by 0.5 / 0.2 / 0.4 points at 800 MOFs (6.80 to 7.29, 5.27 to 5.50, 2.55 to 2.94) and by 1.0 / 0.5 / 0.2 at 1,200 (6.53 to 7.49, 5.08 to 5.56, 2.40 to 2.61);
   the polynomial varies less (degree 2 at 1,200: 6.58 to 6.90, 5.20 to 5.38, 2.26 to 2.34). The full-set values of the GBT for CH4 (4.72) and N2 (2.26) are below all three runs with 1,200 MOFs.
   [judgment] The gap between the GBT and the polynomial on the test set at full size (CH4: 0.57 in the medians) should therefore not be quoted alone; the cross-validation (0.40 in the medians, 0.23 paired) is the better estimate.
5. [computed] Missing U_sat. Variant a (replace by U_W) was chosen for B2 to B6: 15 coefficients, full rank, no extra column. The variants b and c change the degree-2 medians by at most 0.13 points and in both directions
   (test: CH4 5.29 / 5.40 / 5.30, N2 2.29 / 2.28 / 2.16 for a / b / c; cross-validation: CH4 5.62 / 5.70 / 5.69, N2 2.63 / 2.50 / 2.61), and they add outliers for CH4 in the cross-validation (largest error 54% / 112% / 181%).
   For degree 1 the indicator helps N2 (test 2.81 to 2.43; cross-validation 3.28 to 2.97).
6. [computed] Spurious steps are rare for all models (0 to 4 of 201 isotherms); the degree-2 polynomial has 4 / 2 / 0 and the GBT 2 / 0 / 1. No reference MPD of the test set has a step by this test.
7. [judgment] Tuning. The GBT settings are fixed (km.GBT: 300 iterations, learning rate 0.05, defaults otherwise) and were not tuned; the polynomial has one regularization strength per node tuned by leave-one-out on the training set.
   The comparison is therefore not one of equally tuned learners; the OLS rows show that the tuning of the polynomial changes little. A tuned GBT or other learners (kernel methods, Gaussian processes) were not tried.
8. [computed] B2 on the test set: no paired difference between the degree-2 polynomial and the GBT has a CI that excludes zero at any of the nine temperatures; the CH4 intervals at 250 to 278 K nearly do (+0.40 [-0.06, +1.07] at 250 K), and the cross-validation at 250 K resolves
   +0.37 [+0.22, +0.56] (CH4) and +0.32 [+0.21, +0.41] (N2).
9. [judgment] B7 is outside the task and rests on one choice that was not discussed with anybody (how to fill the missing U_sat of the other gases); it is reported so that the lead agent can decide whether to use or to repeat it.

### Points in the existing analysis

1. [computed] Nothing wrong was found in the numbers of record that this task touches: metrics_c.py (kn3), temp_range.py (kn3_median), ext_cv (baseline, A), and learning_curve.py (kx) all reproduce exactly.
2. [computed] Count of the inputs. The column ln K(0) - ln N_max is the difference of the first two columns, so the K(x) model has four input quantities in five columns and the extended model 17 in 18 columns (ext_route.py says so).
   The comments of ext_cv/common.py and run2_cv.py ("18 input quantities", "3 and 15 input quantities") and the docstring of learning_curve.py ("18 inputs") count columns. The manuscript should use one convention.
3. [computed] learning_curve.py, timing block only: the 14 energy regressors are fitted on U, not on U - U_W as in routes.build(). This affects only tables/c_ml_time.csv (the cost of a fit does not depend on the offset), no accuracy number.
4. [computed] All structures with a missing U_sat have N_max = 4 (56 of the 66 CH4 structures and 32 of the 58 N2 structures with N_max = 4), so for the trees "U_sat missing" is almost the same information as "N_max = 4".

## 5. Files (all in /home/claude/x/v48/calc_B)

| file | content |
|---|---|
| blib.py | shared functions (loading, pipelines, metrics copied from metrics_c.py and temp_range.py, bootstrap); writes nothing |
| b1_test.py -> b1_test.csv, b1_by_mof.csv, b1_alpha.csv | B1 |
| b1b_alpha.py -> b1_alpha_sensitivity.csv | B1, sensitivity to the regularization |
| b2_temperature.py -> b2_temperature.csv | B2 |
| b3_cv.py -> b3_cv.csv, b3_cv_per_structure.csv | B3 |
| b3b_tail.py -> b3_cv_tail.csv | B3, upper tail (run after b3_cv.py) |
| b4_learning.py -> b4_learning.csv, b4_learning_runs.csv | B4 |
| b5_target.py -> b5_target.csv, b5_by_mof.csv | B5, test set |
| b5b_target_cv.py -> b5_target_cv.csv | B5, cross-validation (added) |
| b6_coefficients.py -> b6_coefficients_CO2.csv, b6_coefficients_CH4.csv, b6_coefficients_N2.csv | B6 |
| b6_verify.py -> b6_verification.csv | B6, verification (run after b1_test.py, b2_temperature.py, b6_coefficients.py) |
| b7_extended.py -> b7_extended.csv | B7 (not requested) |
| make_report.py -> report.md | this report; the tables are generated from the CSV files |

Run: cd /home/claude/x/v48/calc_B && OMP_NUM_THREADS=1 python3 <script>.
""")
open("report.md", "w").write("\n".join(out) + "\n")
print("report.md written:", len("\n".join(out).split()), "words; em dashes:", "\n".join(out).count("—"), "en dashes:", "\n".join(out).count("–"))
