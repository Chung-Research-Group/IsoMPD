# Widom-only model

Cross-validation of the Widom-only model, its first stage (predicted N_max and U_sat), and controls of the first stage (nested, without chain, noise floor, pressure bands).

Used in: Main text: Contributions of the Inputs. SI: Widom-only Model.

## Scripts

| File | Content | Ran in the workspace as |
| --- | --- | --- |
| `d1_reproduce.py` | D1: reproduction of routes.sat_predictions() and of the stored route kn3_geow with the copied code (dlib.first_stage, dlib.second_stage). | `/home/claude/x/v48/calc_D/d1_reproduce.py` |
| `d234_variants.py` | D2 (nested), D3 (no chain), D4 (noise floor: stored variant retrained with the rows of the training set permuted). | `/home/claude/x/v48/calc_D/d234_variants.py` |
| `d4_perm_check.py` | D4, check: where the first stage differs after a row permutation (seed 3) from the stored first stage. | `/home/claude/x/v48/calc_D/d4_perm_check.py` |
| `d5_cv.py` | D5: nested grouped five-fold cross-validation of the Widom-only model (route "b1") and of the K(x) model ("kx") over all 2,064 MOFs at 298 K. | `/home/claude/x/v48/calc_D/d5_cv.py` |
| `d5_pressure.py` | D5, test set (201 MOFs, 172 parent groups), 298 K, stored routes kn3 (K(x) model), kn3_geow (Widom-only model), langmuir. | `/home/claude/x/v48/calc_D/d5_pressure.py` |
| `d_assemble.py` | Assembles d_results.csv (D1 to D4: one row per variant and gas) and d4_noise.csv (spread of the test-set medians of the stored variant under design-neutral changes, and the comparison with the changes of D2 and D3) from d234_A.csv, ... | `/home/claude/x/v48/calc_D/d_assemble.py` |
| `d_report.py` | Writes report.md from the CSV tables of this directory (no model is trained; all numbers in the tables of the report are read from the CSV files). | `/home/claude/x/v48/calc_D/d_report.py` |
| `dlib.py` | Task D (v47): library for the controls of the first stage of the Widom-only model (stored route "kn3_geow"). | `/home/claude/x/v48/calc_D/dlib.py` |
| `sat_models_test.py` | First stage of the Widom-only model on the test set: ratio of the predicted to the simulated N_max and error of the predicted U_sat. | `/home/claude/x/v37/sat_models_test.py` |
| `widom_only_cv.py` | Widom-only model (version 37, inputs per mass of the simulation cell): nested grouped five-fold cross-validation over all MOFs at 298 K, against the simpler route (kx-geometry: N_max from geometry and own-gas Widom results, regressors ... | `/home/claude/x/v37/widom_only_cv.py` |

## Results

| File | Former location |
| --- | --- |
| `results/d1_reproduction.csv` | `v48/calc_D/d1_reproduction.csv` |
| `results/d234_A.csv` | `v48/calc_D/d234_A.csv` |
| `results/d234_B.csv` | `v48/calc_D/d234_B.csv` |
| `results/d234_C.csv` | `v48/calc_D/d234_C.csv` |
| `results/d4_noise.csv` | `v48/calc_D/d4_noise.csv` |
| `results/d5_cv.csv` | `v48/calc_D/d5_cv.csv` |
| `results/d5_cv_bands.csv` | `v48/calc_D/d5_cv_bands.csv` |
| `results/d5_pressure_bands_test.csv` | `v48/calc_D/d5_pressure_bands_test.csv` |
| `results/d5_pressure_test.csv` | `v48/calc_D/d5_pressure_test.csv` |
| `results/d_results.csv` | `v48/calc_D/d_results.csv` |
| `results/widom_only_cv.csv` | `v37/widom_only_cv.csv` |

The scripts read and write absolute paths of the workspace in which they ran (see `../../README.md`).
