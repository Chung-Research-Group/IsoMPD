# Widom-only model

This study measures the accuracy of the Widom-only model in a nested cross-validation. It also tests the first stage of the model, which predicts N_max and U_sat. The controls of the first stage are a nested first stage, a first stage without the chain, the noise floor, and errors in pressure bands. Without the chain, the regressor of U_sat does not use the predicted N_max.

## Use in the article

- Main text: Table 1, cross-validation of the Widom-only model (`results/widom_only_cv.csv`, read by `pipeline/make_tables.py`); Contributions of the Inputs.
- SI: Widom-only Model.

## Scripts

| File | What it does | Former path |
| --- | --- | --- |
| `d1_reproduce.py` | D1: reproduces `routes.sat_predictions()` and the stored route kn3_geow with the copied code (`dlib.first_stage`, `dlib.second_stage`). | `/home/claude/x/v48/calc_D/d1_reproduce.py` |
| `d234_variants.py` | D2 (nested), D3 (no chain), D4 (noise floor: the stored variant retrained with the rows of the training set permuted). | `/home/claude/x/v48/calc_D/d234_variants.py` |
| `d4_perm_check.py` | D4, check: finds where the first stage changes after a row permutation (seed 3). Prints only. | `/home/claude/x/v48/calc_D/d4_perm_check.py` |
| `d5_cv.py` | D5: nested grouped five-fold cross-validation of the Widom-only model (route "b1") and the K(x) model ("kx") over all 2,064 MOFs at 298 K. | `/home/claude/x/v48/calc_D/d5_cv.py` |
| `d5_pressure.py` | D5: errors by pressure range for the routes kn3 (K(x) model), kn3_geow (Widom-only model), and langmuir. Test set (201 MOFs, 165 clusters), 298 K. | `/home/claude/x/v48/calc_D/d5_pressure.py` |
| `d_assemble.py` | Assembles `d_results.csv` (D1 to D4) and `d4_noise.csv` (spread of the medians under design-neutral changes) from `d234_A.csv`, `d234_B.csv`, and `d234_C.csv`. | `/home/claude/x/v48/calc_D/d_assemble.py` |
| `d_report.py` | Writes `report.md` (not in this repository) from the CSV files of this study. It trains no model. | `/home/claude/x/v48/calc_D/d_report.py` |
| `dlib.py` | Task D (v47): library for the controls of the first stage of the Widom-only model (stored route "kn3_geow"). | `/home/claude/x/v48/calc_D/dlib.py` |
| `sat_models_test.py` | First stage on the test set: ratio of the predicted to the simulated N_max, and error of the predicted U_sat. | `/home/claude/x/v37/sat_models_test.py` |
| `widom_only_cv.py` | Version 37: nested grouped five-fold cross-validation of the Widom-only model over all MOFs at 298 K, against the kx-geometry route and the K(x) model. | `/home/claude/x/v37/widom_only_cv.py` |

## Results

| File | Contents | Former path |
| --- | --- | --- |
| `results/d1_reproduction.csv` | Differences between the reproduced and the stored stages (D1) | `v48/calc_D/d1_reproduction.csv` |
| `results/d234_A.csv` | Nested first stage and first stage without the chain (D2, D3) | `v48/calc_D/d234_A.csv` |
| `results/d234_B.csv` | Stored variant retrained with permuted rows (D4) | `v48/calc_D/d234_B.csv` |
| `results/d234_C.csv` | Stored variant with other design-neutral changes: order of the floating-point operations, seed of the outer folds | `v48/calc_D/d234_C.csv` |
| `results/d4_noise.csv` | Spread of the test-set medians under design-neutral changes, compared with the changes of D2 and D3 | `v48/calc_D/d4_noise.csv` |
| `results/d5_cv.csv` | Cross-validated errors by pressure range, Widom-only model against K(x) model, with paired differences (D5) | `v48/calc_D/d5_cv.csv` |
| `results/d5_cv_bands.csv` | The same in seven pressure bands (D5) | `v48/calc_D/d5_cv_bands.csv` |
| `results/d5_pressure_bands_test.csv` | Test-set errors in seven pressure bands (D5) | `v48/calc_D/d5_pressure_bands_test.csv` |
| `results/d5_pressure_test.csv` | Test-set errors by pressure range for the three routes (D5) | `v48/calc_D/d5_pressure_test.csv` |
| `results/d_results.csv` | D1 to D4: one row for each variant and gas | `v48/calc_D/d_results.csv` |
| `results/widom_only_cv.csv` | Cross-validation of the Widom-only model, the kx-geometry route, and the K(x) model: RMSRE, and errors below 1 bar and at or above 10 bar | `v37/widom_only_cv.csv` |

The scripts read and write absolute paths of the workspace. See [Workspace paths](../../README.md#workspace-paths).
