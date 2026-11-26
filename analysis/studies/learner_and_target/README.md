# Learner and target of the K(x) model

Controls for the regression: polynomial ridge regression against the gradient-boosted trees, the choice of the target (ln K relative to K(0) or ln K per mass), the isotherm itself as the target, and the mean curve of the training MOFs without a regression.

Used in: SI: Representation and Models (median and 90th-percentile table, mean curve), learning curve with the polynomial model (Computational Cost of the Training Set).

## Scripts

| File | Content | Ran in the workspace as |
| --- | --- | --- |
| `b1_test.py` | B1. Test set (201 MOFs, 172 parent groups), 298 K: polynomial ridge regression of degree 1, 2, 3 in the four inputs of the K(x) model against the gradient-boosted trees (stored route "kn3"). | `/home/claude/x/v48/calc_B/b1_test.py` |
| `b1b_alpha.py` | B1, sensitivity to the regularization: degree 2 and 3 (variant a), test set, 298 K, with (i) the grid of the lead agent (13 values, 1e-4 to 1e2), (ii) a wider grid (29 values, 1e-8 to 1e6), (iii) one fixed strength for all nodes, (iv) ... | `/home/claude/x/v48/calc_B/b1b_alpha.py` |
| `b2_temperature.py` | B2. Temperatures. Degree-2 polynomial ridge for the 13 K nodes (targets ln K(x_j) - ln K(0)) and for the 14 energy nodes (targets u(x_j) - U_W), test set, against the GBT K(x) model (stored route "kn3"). | `/home/claude/x/v48/calc_B/b2_temperature.py` |
| `b3_cv.py` | B3. Grouped five-fold cross-validation over all 2,064 MOFs (1,633 parent groups) with the folds of ext_cv/run2_cv.py (seed 2025): polynomial ridge against the record of the GBT K(x) model ("baseline" of ext_cv/cv_per_structure.csv and ... | `/home/claude/x/v48/calc_B/b3_cv.py` |
| `b3b_tail.py` | B3, tail of the cross-validated errors: number of the 2,064 structures above 50% and 100% RMSRE (298 K) for the polynomial models and the record of the GBT, and the standardized inputs of the worst structures of the degree-2 polynomial. | `/home/claude/x/v48/calc_B/b3b_tail.py` |
| `b4_learning.py` | B4. Learning curve at 298 K (test set, 201 MOFs, 172 parent groups): polynomial ridge of degree 1 and 2 (variant a) and the GBT K(x) model trained on the random subsets of learning_curve.py (np.random.default_rng(1000 + ... | `/home/claude/x/v48/calc_B/b4_learning.py` |
| `b5_target.py` | B5. Target of the GBT. Same inputs and settings as the K(x) model (routes.build, Z3: ln[K(0)/M], ln[N_max/M], ln[K(0)/N_max], U_W, U_sat with NaN kept), but the 13 regressors are trained on ln[K(x_j)/M] = ln K(x_j) - ln M instead of ln ... | `/home/claude/x/v48/calc_B/b5_target.py` |
| `b5b_target_cv.py` | B5, cross-validated: the GBT with the unanchored target ln[K(x)/M] (node x = 0 at the Widom value) in the five folds of ext_cv/run2_cv.py (seed 2025) against the record of the K(x) model ("baseline" of ext_cv/cv_per_structure.csv). | `/home/claude/x/v48/calc_B/b5b_target_cv.py` |
| `b6_coefficients.py` | B6. Coefficients of the degree-2 polynomial ridge model (variant a: four inputs, a missing U_sat replaced by U_W) of each gas, trained on the 1,470 training MOFs. | `/home/claude/x/v48/calc_B/b6_coefficients.py` |
| `b6_verify.py` | B6, verification. The predictions are computed from b6_coefficients_<gas>.csv alone (numpy; no scikit-learn object) and compared with (1) the scikit-learn pipelines for the first five test MOFs (13 K nodes and 14 energy nodes) and for ... | `/home/claude/x/v48/calc_B/b6_verify.py` |
| `b7_extended.py` | B7 (not requested; added because the extended K(x) model is the most accurate model of the manuscript). | `/home/claude/x/v48/calc_B/b7_extended.py` |
| `blib.py` | Shared functions of the calculations of task B (controls for the learner and for the target of the K(x) model). | `/home/claude/x/v48/calc_B/blib.py` |
| `iso_control.py` | Control for the representation: the isotherm itself as the regression target, with the inputs and the regressor of the K(x) model. | `/home/claude/x/v59/calc_iso/iso_control.py` |
| `make_report.py` | Builds report.md from the CSV files of this directory (tables are generated from the files, so that the report cannot differ from them). | `/home/claude/x/v48/calc_B/make_report.py` |
| `mean_shape.py` | Baseline without regression: mean curve of g(x) = ln K(x) - ln K(0) over the training MOFs of each gas, applied with the K(0) and N_max of each test MOF (energies: mean of u(x) - U_W over the training MOFs). | `/home/claude/x/v36/mean_shape.py` |

## Results

| File | Former location |
| --- | --- |
| `results/b1_alpha.csv` | `v48/calc_B/b1_alpha.csv` |
| `results/b1_alpha_sensitivity.csv` | `v48/calc_B/b1_alpha_sensitivity.csv` |
| `results/b1_by_mof.csv` | `v48/calc_B/b1_by_mof.csv` |
| `results/b1_test.csv` | `v48/calc_B/b1_test.csv` |
| `results/b2_temperature.csv` | `v48/calc_B/b2_temperature.csv` |
| `results/b3_cv.csv` | `v48/calc_B/b3_cv.csv` |
| `results/b3_cv_per_structure.csv` | `v48/calc_B/b3_cv_per_structure.csv` |
| `results/b3_cv_tail.csv` | `v48/calc_B/b3_cv_tail.csv` |
| `results/b4_learning.csv` | `v48/calc_B/b4_learning.csv` |
| `results/b4_learning_runs.csv` | `v48/calc_B/b4_learning_runs.csv` |
| `results/b5_by_mof.csv` | `v48/calc_B/b5_by_mof.csv` |
| `results/b5_target.csv` | `v48/calc_B/b5_target.csv` |
| `results/b5_target_cv.csv` | `v48/calc_B/b5_target_cv.csv` |
| `results/b6_coefficients_CH4.csv` | `v48/calc_B/b6_coefficients_CH4.csv` |
| `results/b6_coefficients_CO2.csv` | `v48/calc_B/b6_coefficients_CO2.csv` |
| `results/b6_coefficients_N2.csv` | `v48/calc_B/b6_coefficients_N2.csv` |
| `results/b6_verification.csv` | `v48/calc_B/b6_verification.csv` |
| `results/b7_extended.csv` | `v48/calc_B/b7_extended.csv` |
| `results/iso_control.csv` | `v59/calc_iso/iso_control.csv` |

The scripts read and write absolute paths of the workspace in which they ran (see `../../README.md`).
