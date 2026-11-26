"""Writes report.md from the CSV tables of this directory (no model is trained; all numbers in the tables of the report are read from the CSV files)."""
import csv
rd = lambda f: list(csv.DictReader(open(f))); F = float
R = rd("d_results.csv"); N = rd("d4_noise.csv"); PT = rd("d5_pressure_test.csv"); BT = rd("d5_pressure_bands_test.csv"); CV = rd("d5_cv.csv"); BC = rd("d5_cv_bands.csv"); D1 = rd("d1_reproduction.csv")
G = ("CO2", "CH4", "N2"); row = lambda v, g: [r for r in R if r["variant"] == v and r["gas"] == g][0]
ci = lambda r, a, b, c, p=2: "%+.*f (%+.*f to %+.*f)" % (p, F(r[a]), p, F(r[b]), p, F(r[c]))
T = []
def table(head, rows):
    T.append("| " + " | ".join(head) + " |"); T.append("|" + "|".join("---" for _ in head) + "|"); [T.append("| " + " | ".join(str(x) for x in r) + " |") for r in rows]; T.append("")
def text(s): T.append(s.strip("\n")); T.append("")

text("""
# Task D: Widom-only model, consistency of its first stage

Directory: /home/claude/x/v48/calc_D. All numbers are produced by the scripts of this directory (Section 6). Statements are marked [computed] or [judgment].
Test set: 201 MOFs in 172 parent groups (split "test" without the five ids of metrics_c_const.EXCL), 298 K.

## 1. Answer in brief

1. [computed] D1. The copied code reproduces the stored first stage and the stored route exactly: largest absolute difference 0 for NH and UH of the three gases (2,064 structures) and 0 for ln Pi of the 201 test MOFs; medians 9.853/8.103/3.963 (CO2/CH4/N2), identical to tables/c_summary.csv.
2. [computed] The mismatch exists in the inputs. On the training MOFs, the N_max column on which the U_sat regressor is trained has a median |ln error| of 0.023/0.028/0.022 (in sample), against 0.080/0.090/0.078 for the out-of-fold values and 0.077/0.091/0.061 on the test MOFs.
3. [computed] D2 (nested). Medians 10.37/7.95/4.04 against 9.85/8.10/3.96 (stored). Paired median differences to the stored route: +0.08 (CI -0.09 to +0.29), +0.01 (-0.10 to +0.13), +0.05 (-0.03 to +0.10) percentage points. The N_max predictions are unchanged (identical arrays); the median U_sat errors on the test set are 104.1/44.6/28.5 K against 92.4/48.8/28.7 K, with CIs of the paired differences that include zero.
4. [computed] D3 (no chain). Medians 9.86/8.25/3.93. Paired median differences +0.04 (-0.10 to +0.14), -0.00 (-0.11 to +0.10), -0.01 (-0.05 to +0.03). U_sat errors 105.5/45.9/29.4 K.
5. [computed] D4. km.GBT has random_state=0, but it has no effect (predictions identical to the last bit with random_state=1: no early stopping and no subsampling at this size). Three retrainings with permuted training rows give medians 9.853, 9.853, 9.924 (CO2), 8.103, 8.103, 8.094 (CH4), 3.963, 3.963, 3.950 (N2): spread 0.07/0.01/0.01. Additional design-neutral retrainings that do change the fits (the same arithmetic in another floating-point order, three cases; another seed of the outer folds of the first stage, three seeds) move the medians by up to 0.37/0.17/0.13, with a total spread of 0.69/0.17/0.23.
6. [computed] Against the row permutations, the changes of the medians in D2 (+0.51/-0.15/+0.08) exceed the spread for the three gases, and those in D3 (+0.01/+0.14/-0.03) exceed it for CH4 and N2. Against all design-neutral retrainings, only the CO2 median of D2 (inner seed 11) exceeds the largest change (+0.51 against 0.37); no change of D3 does. Section 3.3 lists the inner seeds 12 and 13.
7. [judgment] The mismatch does not matter for the reported accuracy. No paired difference of D2 (inner seed 11) or D3 has a CI that excludes zero, these paired differences lie within the range of the design-neutral retrainings, and the medians move by amounts that design-neutral changes also produce. The mismatch cannot inflate the test-set numbers, because no information about the test MOFs enters either stage; it could only make the model less accurate than a consistent one, and the consistent variant is not more accurate. The data do not exclude that the nested variant is slightly worse for CO2 (median +0.3 to +0.5 with three inner seeds).
8. [computed] D5. tables/c_pressure_split.csv is reproduced exactly (18 values, largest difference 0). The SI numbers 7.2% and 6.5% come from /home/claude/x/v37/widom_only_cv.py (table widom_only_cv.csv, log widom_only_cv.log, read by si/si_tables.py, lines 174 to 176, as wcv.*). Their definition differs from that of pressure_split.py (Section 2.5). The cross-validation was recomputed for the two routes concerned (299 s of fitting) and reproduces the 18 stored values exactly.
9. [computed] Paired median differences, Widom-only minus K(x), below 1 bar: test set +0.82 (-0.14 to +1.99), +0.03 (-0.15 to +0.35), -0.00 (-0.06 to +0.05); cross-validation +0.28 (+0.03 to +0.59), +0.00 (-0.01 to +0.02), +0.01 (+0.00 to +0.02). Between 1 and 10 bar: test +1.45 (+0.28 to +2.55), +1.61 (+0.76 to +3.06), +0.17 (-0.07 to +0.52); cross-validation +1.93 (+1.55 to +2.33), +0.82 (+0.54 to +1.13), +0.22 (+0.13 to +0.32). At and above 10 bar: test +3.68, +5.27, +2.63; cross-validation +4.22, +3.98, +2.05 (all CIs exclude zero).
10. [judgment] Supported: the loss grows with pressure and is largest at and above 10 bar; below 1 bar there is no loss for CH4 and one of 0.01 point for N2. Not supported as worded: "the loss is confined to pressures above 1 bar" (Conclusions) for CO2, and any reading in which the loss begins at 10 bar. For CO2 the cross-validation shows a small loss below 1 bar (7.2% against 6.5%; paired +0.28, CI +0.03 to +0.59), and between 1 and 10 bar the loss is present for CO2 and CH4 on the test set and for the three gases in the cross-validation.

## 2. Definitions

### 2.1 Stored model (routes.py, sat_predictions and the Widom-only part of build)

First stage. F2 has 12 columns in this order: PLD, LCD, ASA, void fraction, density, ln(VF) - ln(rho), ln K(0) - ln M of CO2, CH4, N2, and U_W of CO2, CH4, N2. With ln V_p = ln(VF) + ln M - ln(rho), the regressor mN is fitted on ln N_max - ln V_p, and nhat = mN.predict(F2) + ln V_p. The regressor mU is fitted on F3 = [F2, nhat - ln V_p] with the target U_sat - U_W, on the rows with a defined U_sat. Both are HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, random_state=0). The function models(train_idx) fits mN and mU on train_idx and returns their predictions for all 2,064 structures. It is called six times: on the whole training set (1,470 MOFs), which gives the values of the validation and test MOFs, and on the training set without each of five folds over the parent groups (numpy default_rng(7)), which gives the out-of-fold values of the training MOFs. The arrays NH (ln N_max) and UH (U_sat) are assembled from these.

The mismatch. Inside one call of models(train_idx), nhat is in sample for the rows on which mU is trained and out of sample for the rows that mU predicts.

Second stage. Thirteen regressors per gas (nodes 1 to 13 of ln K minus ln K(0)) on the 19 columns of design_widom, trained on the 1,470 training MOFs with the out-of-fold NH and UH. The MPD of a test MOF has max(3, round(exp(NH)) + 1) macrostates. The energy regressors are not needed at 298 K and were not retrained.

### 2.2 Variants (dlib.first_stage; everything else as stored, including the outer folds and the second stage)

- nested (D2): inside models(train_idx), the nhat column on which mU is trained holds out-of-fold predictions for the rows of train_idx: five inner folds over the parent groups of train_idx, numpy default_rng(11), one mN per inner fold. mU is applied to the other rows with nhat of mN fitted on all of train_idx, as in the stored model. NH is therefore identical to the stored NH; only UH changes. Inner seeds 12 and 13 were run in addition, to see how much the result depends on the inner folds.
- no chain (D3): mU is fitted on F2 alone.

### 2.3 Statistics

- RMSRE of a MOF: 100 sqrt(mean over the 47 pressures at or above 0.05 bar of [(q - q_ref)/max(q_ref, fl)]^2), P = geomspace(1e-5, 100, 100), fl = max(1e-8, 1e-6 max q_ref), isotherms from R.loading at 298 K (code of metrics_c.py).
- Median: mean over the MOFs of each parent group, then the median over the 172 groups. P90: np.quantile(., 0.9) of the group means. CI: 95% percentile bootstrap over groups, 10,000 resamples, default_rng(0).
- Paired median difference: per MOF the RMSRE of the variant minus that of the stored route, mean per group, median over groups, CI by the same bootstrap. It is not the difference of the two medians.
- Error of N_max (first stage, test set): median over the 201 MOFs of |exp(NH)/N_max - 1|, in percent. Error of U_sat: median over the test MOFs with a defined U_sat (201/197/199) of |UH - U_sat|, in kelvin. Both per MOF without group aggregation, as in tables/c_sat_models_test.csv. Paired difference of the U_sat error: |error of the variant| - |error of the stored model| per MOF, mean per group, median over groups, CI by the bootstrap.

### 2.4 Noise floor (D4), stored variant

- D4a, as requested: the rows of the training set are passed to every fit of both stages in a permuted order (default_rng(s), s = 1, 2, 3; also 4 and 5). Folds and all assignments are unchanged (asserted).
- D4b, additional: one expression is replaced by an algebraically identical one with another order of the floating-point operations. fp1: ln V_p = ln(VF) - ln(rho) + ln M. fp2: the nhat column of mU is mN.predict(F2) and not (mN.predict(F2) + ln V_p) - ln V_p. fp3: second stage, the column ln K(0) - ln N_max computed from the two columns per mass.
- D4c, additional: seed of the five outer folds of the first stage 8, 9, 10 instead of 7.
- Spread: largest minus smallest median, the stored median included. Largest change: largest |median - stored median|.

### 2.5 Pressure ranges (D5)

Evaluation window: the 47 pressures from 0.05 to 100 bar. "Below 1 bar": 18 pressures (0.05 <= P < 1). "At or above 10 bar": 15 pressures. Between them: 14 pressures.

- Pooled definition (pressure_split.py; main text and test-set sentence of the SI): median over all (MOF, pressure) pairs of the range of |q - q_ref|/q_ref, without aggregation over parent groups (201 x 18 or 201 x 15 values).
- Group definition (widom_only_cv.py; cross-validation sentence of the SI): per MOF the median over the pressures of the range of |q - q_ref|/max(q_ref, fl); mean over the MOFs of a parent group; median over the groups.
- Cross-validation of widom_only_cv.py: all 2,064 MOFs (1,633 parent groups), five folds over the parent groups (default_rng(2025)); for each fold both stages are trained on the other four folds, the first stage with its own five inner folds (seed 100 + fold). First stage as stored (chained, in sample). Route "b1" is the Widom-only model, "kx" the K(x) model.

## 3. Results
""")

text("### 3.1 D2 and D3: test set, 298 K (d_results.csv)")
rows = []
for v, lab in (("stored", "stored"), ("nested", "nested, inner seed 11"), ("nested_inner12", "nested, inner seed 12"), ("nested_inner13", "nested, inner seed 13"), ("nochain", "no chain")):
    for g in G:
        r = row(v, g)
        rows.append([lab, g, "%.2f (%.2f to %.2f)" % (F(r["rmsre_median"]), F(r["rmsre_lo"]), F(r["rmsre_hi"])), "%.2f" % F(r["rmsre_p90"]), "0" if v == "stored" else ci(r, "paired_diff_to_stored", "paired_lo", "paired_hi"),
                     "" if v == "stored" else "%.0f" % F(r["variant_better_pct"]), "%.2f" % F(r["nmax_abs_rel_err_median_pct"]), "%.1f" % F(r["usat_abs_err_median_K"]),
                     "0" if v == "stored" else ci(r, "usat_abs_err_paired_diff_K", "usat_abs_err_paired_lo_K", "usat_abs_err_paired_hi_K", 1), "%.2f" % F(r["abs_err_pct_below_1bar"]), "%.2f" % F(r["abs_err_pct_from_10bar"])])
table(["variant", "gas", "median RMSRE, % (95% CI)", "P90, %", "paired median difference to stored, points (95% CI)", "groups with lower error than stored, %", "N_max error, %", "U_sat error, K", "paired difference of the U_sat error, K (95% CI)", "error below 1 bar, % (pooled)", "error at or above 10 bar, % (pooled)"], rows)
text("The N_max error is the same in all rows because NH is identical in all variants (largest absolute difference 0). U_sat is defined for 201/197/199 test MOFs.")
text("### 3.2 Size of the mismatch and what the chained column adds (d_results.csv)")
rows = []
for g in G:
    s, n, c = row("stored", g), row("nested", g), row("nochain", g)
    rows.append([g, "%.3f" % F(s["train_absln_nhat_seen_by_mU"]), "%.3f" % F(n["train_absln_nhat_seen_by_mU"]), "%.3f" % F(s["train_absln_nhat_out_of_fold"]), "%.3f" % F(s["nmax_abs_ln_ratio_median"]),
                 "%.1f" % F(s["train_usat_abs_err_oof_median_K"]), "%.1f" % F(n["train_usat_abs_err_oof_median_K"]), "%.1f" % F(c["train_usat_abs_err_oof_median_K"])])
table(["gas", "N_max column of mU in training, stored (in sample)", "same, nested (out of fold)", "N_max passed to the second stage, training MOFs (out of fold)", "N_max, test MOFs", "U_sat error, training MOFs out of fold, K: stored", "nested", "no chain"], rows)
text("Columns 2 to 5: median |ln(predicted N_max) - ln(N_max)|; columns 2 and 3 for the regressor of the whole training set (1,470 MOFs). Columns 6 to 8: median |predicted U_sat - U_sat| of the out-of-fold values of the training MOFs that the second stage is trained on.")

text("### 3.3 D4: noise floor of the stored variant (d4_noise.csv)")
rows = []
for g in G:
    for n in N:
        if n["gas"] == g and n["kind"] == "noise floor": rows.append([g, n["name"], n["n_runs"], n["medians"], "%.3f" % F(n["spread_incl_stored"]), "%.3f" % F(n["max_abs_change_of_median"]), "%+.3f to %+.3f" % (F(n["paired_diff_min"]), F(n["paired_diff_max"]))])
table(["gas", "retrainings", "runs", "medians, %", "spread (stored included)", "largest change of the median", "range of the paired median differences to stored"], rows)
rows = []
for g in G:
    for n in N:
        if n["gas"] == g and n["kind"] == "variant": rows.append([g, n["name"], n["medians"], "%+.3f" % F(n["change_of_median"]), ci(n, "paired_diff", "paired_lo", "paired_hi", 3), "yes" if n["exceeds_row_permutation_1to3"] == "1" else "no", "yes" if n["exceeds_all_design_neutral"] == "1" else "no",
                                                         "yes" if n["paired_ci_excludes_zero"] == "1" else "no", "yes" if n["paired_outside_design_neutral_range"] == "1" else "no"])
table(["gas", "variant", "median, %", "change of the median", "paired median difference (95% CI)", "change exceeds the largest change of the row permutations 1 to 3", "change exceeds the largest change of all design-neutral retrainings", "paired CI excludes zero", "paired difference outside the design-neutral range"], rows)

text("### 3.4 D5: pressure ranges on the test set, stored routes (d5_pressure_test.csv)")
rows = []
for g in G:
    for rg, lab in (("below_1bar", "below 1 bar"), ("1_to_10bar", "1 to 10 bar"), ("from_10bar", "at or above 10 bar")):
        p = {r["route"]: r for r in PT if r["gas"] == g and r["pressure_range"] == rg}; gci = lambda r: "%.2f (%.2f to %.2f)" % (F(r["group_median_abs_err_pct"]), F(r["group_lo"]), F(r["group_hi"]))
        rows.append([g, lab, "%.2f" % F(p["kn3"]["pooled_median_abs_err_pct"]), "%.2f" % F(p["kn3_geow"]["pooled_median_abs_err_pct"]), "%.2f" % F(p["langmuir"]["pooled_median_abs_err_pct"]), gci(p["kn3"]), gci(p["kn3_geow"]), ci(p["kn3_geow"], "paired_diff_to_kn3", "paired_lo", "paired_hi")])
table(["gas", "range", "K(x), pooled, %", "Widom-only, pooled, %", "Langmuir, pooled, %", "K(x), group definition, % (95% CI)", "Widom-only, group definition, % (95% CI)", "paired median difference, Widom-only minus K(x), points (95% CI)"], rows)
text("The pooled columns for below 1 bar and at or above 10 bar are the values of tables/c_pressure_split.csv (reproduced exactly). The range 1 to 10 bar is not in that table.")

text("### 3.5 D5: nested cross-validation, 2,064 MOFs in 1,633 parent groups (d5_cv.csv)")
rows = []
for g in G:
    for rg, lab in (("all (RMSRE)", "RMSRE, 0.05 to 100 bar"), ("below_1bar", "below 1 bar"), ("1_to_10bar", "1 to 10 bar"), ("from_10bar", "at or above 10 bar")):
        r = [x for x in CV if x["gas"] == g and x["pressure_range"] == rg][0]
        rows.append([g, lab, "%.2f (%.2f to %.2f)" % (F(r["kx"]), F(r["kx_lo"]), F(r["kx_hi"])), "%.2f (%.2f to %.2f)" % (F(r["widom_only"]), F(r["widom_only_lo"]), F(r["widom_only_hi"])), ci(r, "paired_diff_widom_only_minus_kx", "paired_lo", "paired_hi"),
                     "%.0f" % F(r["widom_only_better_pct"]), "" if rg.startswith("all") else "%.2f" % F(r["kx_pooled"]), "" if rg.startswith("all") else "%.2f" % F(r["widom_only_pooled"])])
table(["gas", "quantity", "K(x), % (95% CI)", "Widom-only, % (95% CI)", "paired median difference, Widom-only minus K(x), points (95% CI)", "groups with lower error of the Widom-only model, %", "K(x), pooled, %", "Widom-only, pooled, %"], rows)
text("The values without CI in the rows RMSRE, below 1 bar, and at or above 10 bar are the 18 values of /home/claude/x/v37/widom_only_cv.csv (routes kx and b1), reproduced exactly. The SI prints them with one decimal: Widom-only 9.9/7.7/4.0 (RMSRE), 7.2/2.6/0.5 (below 1 bar), 7.9/8.1/5.4 (at or above 10 bar); K(x) 7.3/5.2/2.3, 6.5/2.8/0.5, 3.3/3.3/2.6. The third route of that table (kx-geometry: 11.5/8.7/4.6, 8.9/3.4/0.6, 8.5/8.5/6.2) was not recomputed. The pooled columns of this table use the denominator max(q_ref, fl) of widom_only_cv.py.")

text("### 3.6 D5: where the loss begins, paired median difference Widom-only minus K(x) by pressure band, group definition (d5_pressure_bands_test.csv, d5_cv_bands.csv)")
rows = []
for g in G:
    for b in [x for x in BT if x["gas"] == g]:
        c = [x for x in BC if x["gas"] == g and x["band"] == b["band"]][0]
        rows.append([g, b["band"].replace("_", " "), b["n_pressures"], ci(b, "paired_diff_geow_minus_kn3", "paired_lo", "paired_hi"), ci(c, "paired_diff_widom_only_minus_kx", "paired_lo", "paired_hi")])
table(["gas", "band", "pressures", "test set, points (95% CI)", "cross-validation, points (95% CI)"], rows)

text("""
## 4. Checks

- [computed] D1, first stage: the arrays geo, lnMc, lnVp, lnVg, SAc, and NH and UH of CO2, CH4, N2 (2,064 structures each) from the copied code against tables/sat_pred.pkl: largest absolute difference 0 in every array.
- [computed] D1, second stage: ln Pi of the 201 test MOFs from the retrained regressors against tables/routes_{gas}.pkl, route kn3_geow: largest absolute difference 0 for the three gases. Median, CI, and P90 against tables/c_summary.csv: 9.853 (7.829 to 11.738), P90 28.826; 8.103 (6.963 to 9.654), P90 21.829; 3.963 (3.251 to 4.893), P90 12.595; absolute differences 0 (d1_reproduction.csv).
- [computed] First stage on the test set against tables/c_sat_models_test.csv: median U_sat errors 92.378/48.800/28.657 K and median ratios of predicted to simulated N_max 0.9912/0.9938/0.9804; differences 0.
- [computed] tables/c_pressure_split.csv (three routes, three gases, two ranges): largest absolute difference 0.
- [computed] /home/claude/x/v37/widom_only_cv.csv, routes kx and b1 (18 values): largest absolute difference 0, with the copied functions run without multiprocessing.
- [computed] The scripts were run twice (d1_reproduce.py, d234_variants.py A and B); the CSV files of the two runs are identical byte for byte. The default path of the library after the switches for D4 were added still gives NH and UH identical to the stored ones (asserted in d234_variants.py C).
- [computed] Row permutation with seed 3 (d4_perm_check.py): NH and UH of the training MOFs differ from the stored values by at most 9e-13; UH of CO2 differs for all 411 validation and test MOFs (by up to 42.1 K); UH of CH4 and N2 are unchanged. One regressor (U_sat of CO2, whole training set) differs; the second-stage regressors receive the same training inputs. Seeds 1 and 2 reproduce the stored first stage to 2e-15 in ln N_max and 1e-12 K in U_sat; seeds 3, 4, and 5 give the same alternative outcome.
- [computed] random_state: a regressor fitted with random_state=1 gives predictions identical to those with random_state=0 (largest absolute difference 0; early stopping is off).
- [computed] Nested variant: on the training MOFs, the N_max column on which mU of the whole training set is trained has a median |ln error| of 0.082/0.092/0.080, the level of the out-of-fold values (0.080/0.090/0.078), as intended.

## 5. Caveats and points that look wrong in the existing analysis

1. [judgment] The row permutation requested for D4 is a weak probe of the numerical sensitivity. The regressor is deterministic, the bins do not depend on the row order, and the permutation changes a fit only where a split is tied to within rounding: 2 of 5 permutations change nothing, and 3 change one regressor. The spread of 0.07/0.01/0.01 is therefore a lower bound. The changes under a reordering of the floating-point arithmetic (up to 0.37 for CO2, fp2) agree with the movement of up to 0.3 points that the lead agent saw in an earlier re-implementation. The comparison in point 6 of Section 1 is given against both.
2. [judgment] The median over 172 group means is itself an unstable statistic at this resolution: its bootstrap CI spans about 4 points for CO2 (7.8 to 11.7), and design-neutral retrainings move it by up to 0.4 while the paired median difference stays within -0.05 to +0.15. Differences between variants of the Widom-only model below about 0.5 point (CO2) or 0.2 point (CH4, N2) in the median should not be interpreted; the paired median difference is the statistic to quote.
3. [computed] Only inner seed 11 of the nested variant was fixed in advance. Over the three inner seeds and the three gases, two of the nine paired CIs exclude zero, both by small margins and neither consistently across seeds: CO2 with seed 13, +0.17 (+0.005 to +0.25), and N2 with seed 12, +0.05 (+0.02 to +0.08). Both have the sign of a slightly larger error of the nested variant.
4. [judgment] Why the mismatch has no effect: nhat is a function of the same 12 inputs F2 that mU already has, so the column adds no information out of sample, and the out-of-fold U_sat error of the training MOFs is the same without it (114.1/63.6/31.9 K stored, 114.0/62.8/30.4 K no chain). The simplest consistent design is therefore the no-chain variant, which costs nothing in accuracy; the stored model does not need to be replaced.
5. [judgment] SI, Section "Widom-only Model": the sentence "The predicted inputs thus have the same errors in training as for a new MOF" holds for the inputs of the second stage. It does not hold for the predicted ln N_max - ln V_p that the U_sat regressor takes: in training this value is in sample (median |ln error| 0.02 to 0.03, against 0.08 to 0.09 for a new MOF). The text should say so and cite this control.
6. [computed] The SI gives the pressure-resolved errors of the test set and of the cross-validation in consecutive paragraphs with different definitions (pooled over MOF and pressure pairs without groups, against per-MOF medians aggregated over parent groups), and the text does not state the difference. On the test set the two definitions give different numbers, for example for the Langmuir model and N2 at and above 10 bar 6.88% (pooled) against 9.32% (groups), and for the K(x) model and CO2 below 1 bar 6.66% against 5.92%.
7. [judgment] Main text, Results: "below 1 bar, the median absolute errors of the uptake are 6.0%, 2.8%, and 0.6%, against 6.7%, 2.7%, and 0.6% for the K(x) model". The numbers are correct (pooled definition), but for CO2 they suggest that the Widom-only model is the more accurate one below 1 bar. The paired difference on the same MOFs is +0.82 points (CI -0.14 to +1.99) in the other direction, and the cross-validation gives 7.2% against 6.5% (paired +0.28, CI +0.03 to +0.59). The two medians are marginal medians of different error distributions; their order is not evidence of a gain.
8. [judgment] Conclusions: "the loss is confined to pressures above 1 bar" is supported for CH4 and N2 and not for CO2 (point 7 and Section 3.6: in the cross-validation the paired difference for CO2 is already +0.28 at 0.1 to 0.3 bar and +0.62 at 0.3 to 1 bar). Results: "A screening for a process that operates below 1 bar can therefore omit the saturation simulation; the uptake at 10 bar and above needs it" leaves the range from 1 to 10 bar open, where the loss is +1.5 and +1.6 points for CO2 and CH4 on the test set (CIs exclude zero) and +1.9, +0.8, and +0.2 points in the cross-validation. A wording that the data support: the loss grows with pressure; below 1 bar it is absent for CH4 and N2 (at most 0.03 point in either evaluation) and small for CO2 (0.3 point in the cross-validation, CI 0.03 to 0.59; 0.8 point on the test set, CI -0.14 to +1.99); it is 1 to 2 points between 1 and 10 bar for CO2 and CH4 and 2 to 5 points at and above 10 bar.
9. [computed] "Below 1 bar" covers 0.05 to 1 bar only (18 of the 47 pressures of the evaluation window); the text should name the lower limit.
10. [computed] The cross-validation of widom_only_cv.py uses the stored (chained, in-sample) first stage; the nested and no-chain variants were not cross-validated. Its recomputation here took 299 s of fitting for five folds (55, 63, 62, 76, and 43 s) on the shared machine, for the routes kx and b1 only.
11. [computed] pressure_split.py divides by q_ref without the floor used elsewhere. One CH4 test MOF has a reference uptake below the floor inside the evaluation window; no CO2 or N2 test MOF has. The medians are not sensitive to it.
12. [computed] The U_sat error of the stored model on the test set (92.4 K for CO2) is itself not stable to the last digits: the row permutations 3 to 5 and fp2 give 96.5 K, with the same test-set median RMSRE to within 0.07 and 0.37.

## 6. Files (all in /home/claude/x/v48/calc_D)

- dlib.py: copies of sat_predictions (first_stage, with the switches variant, perm_seed, inner_seed, outer_seed, fp), design_widom, the Widom-only part of build (second_stage), and the metrics of metrics_c.py and pressure_split.py.
- d1_reproduce.py -> d1_reproduction.csv, stage_stored.pkl, d1_reproduce.log.
- d234_variants.py A | B | C -> d234_A.csv (stored, nested with inner seeds 11, 12, 13, no chain), d234_B.csv (row permutations 1 to 5), d234_C.csv (fp1 to fp3, outer seeds 8 to 10), with logs and per-MOF errors (d234_*.pkl).
- d4_perm_check.py -> d4_perm_check.log.
- d5_pressure.py -> d5_pressure_test.csv, d5_pressure_bands_test.csv, d5_pressure.log.
- d5_cv.py 0 1 2 3 4 | agg -> d5_cv_fold*.pkl, d5_cv.csv, d5_cv_bands.csv, d5_cv_agg.log.
- d_assemble.py -> d_results.csv (one row per variant and gas, all quantities of D1 to D4), d4_noise.csv.
- d_report.py -> report.md.
- Run order: d1_reproduce.py; d234_variants.py A; B; C; d4_perm_check.py; d5_pressure.py; d5_cv.py 0 1 2 3 4; d5_cv.py agg; d_assemble.py; d_report.py. Each with OMP_NUM_THREADS=1; the longest run takes about 6 minutes on the shared machine.
""")
open("report.md", "w").write("\n".join(T) + "\n"); print("report.md written,", len(T), "lines")
