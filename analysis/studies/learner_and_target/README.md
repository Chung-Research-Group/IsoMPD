# Learner and target of the K(x) model

This study tests if another learner or another target changes the errors of the K(x) model. It compares polynomial ridge regression with the gradient-boosted trees (GBT). It tests two other targets: ln K per mass instead of ln K relative to K(0), and the isotherm itself. A baseline without a regression applies the mean curve of the training MOFs.

## Use in the article

- SI, Section S5.3 (Test-Set Errors at 298 K): the mean-curve baseline and its row in Table S9.
- The polynomial ridge models and the other targets are not in the article.

## Scripts

| File | What it does | Former path |
| --- | --- | --- |
| `b1_test.py` | B1: polynomial ridge of degree 1, 2, and 3 in the four inputs of the K(x) model against the GBT (route "kn3"). Test set (201 MOFs, 165 clusters), 298 K. | `/home/claude/x/v48/calc_B/b1_test.py` |
| `b1b_alpha.py` | B1, sensitivity to the regularization (degree 2 and 3). Grids: that of B1 (13 values, 1e-4 to 1e2) and a wider one (29 values, 1e-8 to 1e6). Also one fixed strength, and ordinary least squares. | `/home/claude/x/v48/calc_B/b1b_alpha.py` |
| `b2_temperature.py` | B2, temperatures: degree-2 polynomial ridge for the 13 K nodes and the 14 energy nodes against the GBT K(x) model (route "kn3"), test set. | `/home/claude/x/v48/calc_B/b2_temperature.py` |
| `b3_cv.py` | B3: grouped five-fold cross-validation over all 2,064 MOFs (1,315 clusters), folds of `ext_cv/run2_cv.py` (seed 2025). Polynomial ridge against the GBT K(x) model of record. | `/home/claude/x/v48/calc_B/b3_cv.py` |
| `b3b_tail.py` | B3, tail: number of the 2,064 MOFs above 50% and 100% RMSRE (298 K) for each model. Also the inputs of the worst MOFs of the degree-2 polynomial. | `/home/claude/x/v48/calc_B/b3b_tail.py` |
| `b4_learning.py` | B4: learning curve at 298 K (test set, 201 MOFs, 165 clusters). Polynomial ridge of degree 1 and 2 and the GBT K(x) model on the random subsets of `learning_curve.py`. | `/home/claude/x/v48/calc_B/b4_learning.py` |
| `b5_target.py` | B5: the GBT of the K(x) model with the target ln[K(x)/M] instead of ln K(x) - ln K(0). A second control also predicts the node at x = 0. Test set, 298 K. | `/home/claude/x/v48/calc_B/b5_target.py` |
| `b5b_target_cv.py` | B5, cross-validated: the GBT with the target ln[K(x)/M] in the five folds of `ext_cv/run2_cv.py` (seed 2025), against the K(x) model of record. | `/home/claude/x/v48/calc_B/b5b_target_cv.py` |
| `b6_coefficients.py` | B6: coefficients of the degree-2 polynomial ridge model of each gas (four inputs; a missing U_sat replaced by U_W), trained on the 1,470 training MOFs. | `/home/claude/x/v48/calc_B/b6_coefficients.py` |
| `b6_verify.py` | B6, verification: predictions from the coefficient files alone (NumPy, no scikit-learn object), compared with the scikit-learn pipelines and the medians of B1 and B2. | `/home/claude/x/v48/calc_B/b6_verify.py` |
| `b7_extended.py` | B7: polynomial ridge of degree 1 and 2 in the 17 inputs of the extended K(x) model against its GBT. Test set and cross-validation. | `/home/claude/x/v48/calc_B/b7_extended.py` |
| `blib.py` | Shared functions of task B (controls for the learner and the target of the K(x) model). | `/home/claude/x/v48/calc_B/blib.py` |
| `iso_control.py` | Control for the representation: the isotherm itself as the target, with the inputs and the regressor of the K(x) model. Test set and cross-validation. | `/home/claude/x/v59/calc_iso/iso_control.py` |
| `make_report.py` | Writes `report.md` (not in this repository) from the CSV files of this study. | `/home/claude/x/v48/calc_B/make_report.py` |
| `mean_shape.py` | Baseline without regression: the mean curve of ln K(x) - ln K(0) over the training MOFs of each gas. It uses the K(0) and N_max of each test MOF. | `/home/claude/x/v36/mean_shape.py` |

## Results

| File | Contents | Former path |
| --- | --- | --- |
| `results/b1_alpha.csv` | Regularization strength of each node (B1) | `v48/calc_B/b1_alpha.csv` |
| `results/b1_alpha_sensitivity.csv` | Medians for each grid and fixed strength (B1) | `v48/calc_B/b1_alpha_sensitivity.csv` |
| `results/b1_by_mof.csv` | RMSRE, MAE, and steps of each test MOF and model (B1) | `v48/calc_B/b1_by_mof.csv` |
| `results/b1_test.csv` | Test-set medians, CIs, 90th percentiles, and paired differences to the GBT (B1) | `v48/calc_B/b1_test.csv` |
| `results/b2_temperature.csv` | Medians at other temperatures, polynomial against GBT (B2) | `v48/calc_B/b2_temperature.csv` |
| `results/b3_cv.csv` | Cross-validation medians and paired differences to the GBT (B3) | `v48/calc_B/b3_cv.csv` |
| `results/b3_cv_per_structure.csv` | Cross-validated RMSRE of each MOF and model (B3) | `v48/calc_B/b3_cv_per_structure.csv` |
| `results/b3_cv_tail.csv` | Number of MOFs above 25%, 50%, and 100% RMSRE (B3) | `v48/calc_B/b3_cv_tail.csv` |
| `results/b4_learning.csv` | Learning curve: mean, minimum, and maximum of the medians for each size of the training set (B4) | `v48/calc_B/b4_learning.csv` |
| `results/b4_learning_runs.csv` | Each run of the learning curve (B4) | `v48/calc_B/b4_learning_runs.csv` |
| `results/b5_by_mof.csv` | RMSRE, MAE, and steps of each test MOF (B5) | `v48/calc_B/b5_by_mof.csv` |
| `results/b5_target.csv` | Test-set medians with the target ln[K(x)/M], and paired differences to the K(x) model (B5) | `v48/calc_B/b5_target.csv` |
| `results/b5_target_cv.csv` | Cross-validation medians with the target ln[K(x)/M] (B5) | `v48/calc_B/b5_target_cv.csv` |
| `results/b6_coefficients_CH4.csv` | Scaler, regularization strengths, intercepts, and coefficients of the degree-2 polynomial model, CH4 (B6) | `v48/calc_B/b6_coefficients_CH4.csv` |
| `results/b6_coefficients_CO2.csv` | The same, CO2 (B6) | `v48/calc_B/b6_coefficients_CO2.csv` |
| `results/b6_coefficients_N2.csv` | The same, N2 (B6) | `v48/calc_B/b6_coefficients_N2.csv` |
| `results/b6_verification.csv` | Largest differences between the predictions from the coefficient files and the pipelines (B6) | `v48/calc_B/b6_verification.csv` |
| `results/b7_extended.csv` | Medians of the polynomial models of the extended K(x) model, test set and cross-validation (B7) | `v48/calc_B/b7_extended.csv` |
| `results/iso_control.csv` | Medians with the isotherm as the target, test set and cross-validation | `v59/calc_iso/iso_control.csv` |

In the B3 files, the letter after the degree in a polynomial model label (for example, `poly2b`) gives the treatment of a missing U_sat. U_sat is not defined when the cell holds fewer than one molecule at saturation.

- `a`: four inputs. U_W replaces a missing U_sat.
- `b`: as `a`, with an indicator of a missing U_sat as a fifth input of the polynomial.
- `c`: as `a`, with the indicator as one additional linear term.

For CO2, no MOF lacks U_sat (CH4: 56 MOFs, N2: 32 MOFs). The indicator is then zero for all MOFs, and the variants `b` and `c` give the predictions of variant `a`. In `results/b3_cv_per_structure.csv` (six significant digits), the CO2 columns of the variants `b` and `c` are equal to the columns of variant `a` in all 2,064 rows. In `results/b3_cv.csv` (full precision), the CO2 rows of these variants agree with the rows of variant `a` to a relative difference smaller than 1e-9 (floating-point round-off).

The scripts read and write absolute paths of the workspace. See [Workspace paths](../../README.md#workspace-paths).

The docstrings of `b1_test.py`, `b3_cv.py`, and `b4_learning.py` give 172 and 1,633 "parent groups". The result files use the clusters of the article: 165 test clusters and 1,315 clusters of all MOFs (columns `n_group` and `n_groups`).
