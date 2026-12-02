# Training

These scripts make the model files, the benchmark files, and the stored test values from the data record of the article. The package does not need these scripts to make predictions.

| Script | What it does | What it writes |
| --- | --- | --- |
| `train.py` | Trains the three models for CO2, CH4, and N2 and exports them to arrays | Nine model files in the folder of `--out`: `kx_<gas>.npz`, `kx_extended_<gas>.npz`, and `widom_only_<gas>.npz` |
| `make_benchmark.py` | Writes the inputs and the reference isotherms of the 201 test MOFs that the article evaluates | `test_set_inputs.csv` and `test_set_reference.npz` in the folder of `--out` |
| `make_expected.py` | Predicts with the model files for the test MOFs that `tests/data/expected.json` lists | `tests/data/expected.json` (`--model-set article`) or `tests/data/expected_full.json` (`--model-set full`) |

## Install

`train.py` needs scikit-learn. Install the package in editable mode. Then `make_expected.py` and the tests read the new model files in `src/isompd/data/models`.

```sh
python -m pip install -e ".[train]"
```

## Commands

Run the commands from the repository root, in this order. Replace `/path/to/data` with the root of the data record.

```sh
python training/train.py --data-root /path/to/data --out src/isompd/data/models/article --training-set train
python training/train.py --data-root /path/to/data --out src/isompd/data/models/full --training-set all
python training/make_benchmark.py --data-root /path/to/data --out examples/benchmark
python training/make_expected.py --model-set article
python training/make_expected.py --model-set full
```

| Argument | Value |
| --- | --- |
| `--training-set train` | The 1,470 training MOFs. This gives the model set `article`. It is the default. |
| `--training-set all` | All 2,064 MOFs of the data set. This gives the default model set `full`. |

`make_benchmark.py` imports `train.py` and reads the same data record. `make_expected.py` needs no data record. It reads `examples/benchmark/test_set_inputs.csv` and the model files of the installed package. `tests/test_models.py` compares the model files with `tests/data/expected.json` and `tests/data/expected_full.json`. Run `make_expected.py` again each time that the model files change.

## Data

The data record holds these data for each gas:

- The reference MPDs from transition-matrix Monte Carlo
- The macrostate energies and their variances
- The Widom results and the saturation energies
- The descriptors and the data split

The DOI of the record will be added here when the article is submitted. Until then, the folder `data/` of the branch `derived-data` holds these files.

`train.py` and `make_benchmark.py` read these files below the data root:

| File | Content |
| --- | --- |
| `metadata/MOF_metadata.txt` | Molar mass of the unit cell and number of unit cells in each direction |
| `metadata/split_assignment.csv` | Cluster of related structures of each structure (`group_id`). The folds of the Widom-only model use these clusters. |
| `ml_package/data/<gas>/feature_values.npz` | Descriptors. `train.py` uses `PLD`, `LCD`, `ASA`, `void_fraction`, and `density`. |
| `ml_package/data/<gas>/mpd_values.npz` | ln Pi(N) at 298 K and 0.1 bar |
| `ml_package/data/<gas>/mpd_masks.npz` | Valid macrostates |
| `ml_package/data/<gas>/mof_ids.csv` | Identifiers and split (`train`, `val`, `test`, `unused`) |
| `ml_package/data/widom_<gas>.npz` | ln K(0) and U_W. `lnK0` and `energy_K` come from the insertions with 10,000 cycles and are the inputs of the models. `lnK0_100k` comes from the insertions with 100,000 cycles and is the first step of the reference MPDs. |
| `ml_package/data/saturation_energy_<gas>.npz` | U_sat |
| `ml_package/data/reweighting_energy_<gas>.npz` | Macrostate energies |
| `ml_package/data/reweighting_variance_<gas>.npz` | Variances of the macrostate energies |

## Models

- **Training set.** The data set has 2,064 MOFs, joined into clusters of related structures. The split marks 1,470 training, 182 validation, and 206 test structures. It marks as unused the 206 training and validation structures that share a cluster with a test structure. The models of the article do not use the validation set. The cross-validation of the article estimates the error of the set `full`.
- **Test set.** `make_benchmark.py` leaves out five test structures that the article does not evaluate. The remaining 201 test MOFs are the test set of the article.
- **Regressor.** Each regressor is a `HistGradientBoostingRegressor` of scikit-learn with `max_iter=300`, `learning_rate=0.05`, and `random_state=0`. The other settings are at their defaults. The settings were fixed in advance and not tuned.
- **Inputs.** K(0) and N_max enter per mass of the simulation cell, as ln[K(0)/M] and ln(N_max/M). Thus no input depends on the size of the cell. The functions are `isompd.models.features_kx`, `features_extended`, and `features_widom_only`.
- **Targets.** One regressor predicts each of these targets:
  - ln K(x) - ln K(0) at 13 fractional loadings
  - u(x) - U_W at 14 fractional loadings
  - For `kx` and `kx-extended` only, ln of the energy variance per molecule at 14 fractional loadings
- **Widom-only model.** `widom-only` has two stages. For each gas, the first stage predicts ln(N_max / pore volume of the cell) and U_sat - U_W. Its inputs are the five geometric descriptors, the pore volume per mass, and ln[K(0)/M] and U_W of the three gases. The K and U regressors of the second stage take the predicted values of the three gases. For the training MOFs, these regressors are trained on out-of-fold predictions of the first stage (five folds over the clusters, seed 7). The packaged first stage is trained on the whole training set.
- **Export.** `isompd.trees.export_sklearn` exports the regressors to arrays. Thus the package predicts without scikit-learn. The arrays give the same predictions as scikit-learn, bit for bit.

`isompd.model_info()` gives the metadata of each model file, with the training date (`trained`) and the scikit-learn version (`scikit_learn`). The distributed model files were trained with scikit-learn 1.9.1. For one scikit-learn version, the training is deterministic. Another version can give slightly different trees.
