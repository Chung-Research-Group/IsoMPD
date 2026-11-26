# Training

`train.py` trains the three models for CO2, CH4, and N2 from the data record of the article and writes nine model files: the set of the article (`src/isompd/data/models/article`, 1,470 training MOFs) or the default set (`src/isompd/data/models/full`, all 2,064 MOFs).

```bash
pip install ".[train]"
python training/train.py --data-root /path/to/data --out src/isompd/data/models/article --training-set train
python training/train.py --data-root /path/to/data --out src/isompd/data/models/full --training-set all
python training/make_benchmark.py --data-root /path/to/data --out examples/benchmark
python training/make_expected.py --model-set article   # values that tests/test_models.py compares with the model files
python training/make_expected.py --model-set full
```

Training takes approximately 3 minutes on two cores.

## Data

The data record holds, for each gas, the reference MPDs from transition-matrix Monte Carlo, the macrostate energies and their variances, the Widom results, the saturation energies, the descriptors, and the data split. The DOI of the record will be added here when the article is submitted. `train.py` reads these files below the data root:

```
metadata/MOF_metadata.txt                           unit-cell mass and number of unit cells
metadata/split_assignment.csv                       cluster of related structures of each structure (folds of the Widom-only model)
ml_package/data/<gas>/feature_values.npz            descriptors (PLD, LCD, ASA, void_fraction, density, ...)
ml_package/data/<gas>/mpd_values.npz                ln Pi(N) at 298 K and 0.1 bar
ml_package/data/<gas>/mpd_masks.npz                 valid macrostates
ml_package/data/<gas>/mof_ids.csv                   identifiers and split (train, val, test)
ml_package/data/widom_<gas>.npz                     ln K(0) and U_W: lnK0, energy_K from the insertions with 10,000 cycles (inputs of the models);
                                                    lnK0_100k from the insertions with 100,000 cycles (first step of the reference MPDs)
ml_package/data/saturation_energy_<gas>.npz         U_sat
ml_package/data/reweighting_energy_<gas>.npz        macrostate energies
ml_package/data/reweighting_variance_<gas>.npz      variances of the macrostate energies
```

## Models

- Training set: 1,470 MOFs for the set of the article (`--training-set train`); all 2,064 MOFs for the default set (`--training-set all`), whose error the cross-validation of the article estimates. The data set has 2,064 MOFs. Related structures are joined into clusters, and the split file marks 1,470 training, 182 validation, and 206 test structures; the 206 training and validation structures that share a cluster with a test structure are marked as unused. The validation set was not used for the models of the article.
- Regressor: `HistGradientBoostingRegressor` of scikit-learn with `max_iter=300`, `learning_rate=0.05`, `random_state=0`, other settings at their defaults. The settings were fixed in advance and not tuned.
- Inputs: K(0) and N_max enter per mass of the simulation cell, as ln[K(0)/M] and ln(N_max/M), so that no input depends on the size of the cell (`isompd.models.features_kx`, `features_extended`, `features_widom_only`).
- One regressor per target: ln K(x) - ln K(0) at 13 fractional loadings, u(x) - U_W at 14 fractional loadings, and, for `kx` and `kx-extended`, ln of the energy variance per molecule at 14 fractional loadings.
- `widom-only` has two stages. The first stage predicts, for each gas, ln(N_max / pore volume of the cell) and U_sat - U_W from the five geometric descriptors, the pore volume per mass, and ln[K(0)/M] and U_W of the three gases. The K and U regressors of the second stage take the predicted values of the three gases. They are trained on first-stage predictions that are out of fold for the training MOFs (five folds over the clusters, seed 7); the packaged first stage is trained on the whole training set.
- The regressors are exported to arrays (`isompd.trees.export_sklearn`), so that the package predicts without scikit-learn. The array form gives the same predictions as scikit-learn bit for bit.

The distributed model files were trained on 24 Nov 2026 with scikit-learn 1.9.1. Training is deterministic for a given scikit-learn version; another version can give slightly different trees.
