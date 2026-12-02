# Benchmark: test set of the article

This example reproduces the test-set errors of the article with the packaged models of the article. The script predicts the MPDs of the 201 test MOFs. It compares the predicted isotherms with the isotherms of the reference (TMMC) MPDs at 250, 298 and 350 K.

## Source

The data record of the article. `training/make_benchmark.py` writes the two data files from it (see [training/README.md](../../training/README.md)):

```sh
python training/make_benchmark.py --data-root DATA --out examples/benchmark
```

The split of the data record marks 206 test structures. The article excludes five of them, and `make_benchmark.py` lists these five. The 201 test MOFs form 165 clusters of related structures. No cluster has structures in the training set.

## Files

| File | Contents |
| --- | --- |
| `reproduce_test_set.py` | The script |
| `test_set_inputs.csv` | Inputs of the 201 test MOFs, one row for each MOF |
| `test_set_reference.npz` | Isotherms of the reference MPDs of the 201 test MOFs at 250, 298 and 350 K |

The columns of `test_set_inputs.csv`. `<gas>` is `CO2`, `CH4` or `N2`.

| Column | Unit | Contents |
| --- | --- | --- |
| `name` | | CoRE MOF 2024 identifier |
| `group` | | Cluster of related structures, for example `c11` |
| `cell_mass` | kg/mol | Mass of one mole of simulation cells |
| `pld`, `lcd` | angstrom | Pore-limiting diameter and largest-cavity diameter |
| `asa` | m2/g | Accessible surface area |
| `void_fraction` | dimensionless | Void fraction |
| `density` | g/cm3 | Density of the framework |
| `<gas>_henry` | mol/(kg Pa) | Henry coefficient, Widom insertion of 10,000 cycles at 298 K |
| `<gas>_u_widom` | K | Adsorption energy at infinite dilution, from the same Widom insertion |
| `<gas>_n_max` | molecules per simulation cell | Largest macrostate, floor(1.1 N_sat) with a lower limit of 4 |
| `<gas>_u_sat` | K | Energy per molecule at saturation, GCMC at 273 K and 100 bar. The cell is empty when the simulation cell holds fewer than one molecule at saturation. |

These are the inputs of the models in the article. For the definitions, see [docs/guides/inputs.md](../../docs/guides/inputs.md).

The arrays of `test_set_reference.npz`:

| Array | Shape | Contents and units |
| --- | --- | --- |
| `names` | (201,) | CoRE MOF 2024 identifiers, in the order of the rows of `test_set_inputs.csv` |
| `temperatures_K` | (3,) | 250, 298 and 350 K |
| `pressures_bar` | (47,) | Fugacities in bar, spaced logarithmically from 0.0559 to 100 bar |
| `loading_CO2`, `loading_CH4`, `loading_N2` | (201, 3, 47) | Loading of the reference MPD, molecules per simulation cell. The axes are MOF, temperature and pressure. Divide by `cell_mass` to get mol/kg. |

The reference MPDs come from TMMC at 298 K, with K(0) from Widom insertions of 100,000 cycles. At 250 and 350 K, the reference isotherms come from the reweighting of the reference MPD with its simulated macrostate energies.

## Run

From the repository root:

```sh
python examples/benchmark/reproduce_test_set.py
```

The script prints:

- A table of the median RMSRE (%) for each model and for each gas and temperature. The models are `kx`, `kx-extended`, `widom-only` and `langmuir` (the Langmuir model).
- The largest difference from Table 1 of the article at 298 K, in percentage points.

The exit status is 1 if this difference is 0.06 percentage points or more. The test workflow (`.github/workflows/tests.yml`) runs the script.

## Notes

**Error.** The error of a MOF is the root-mean-square relative error (RMSRE) of its isotherm at the 47 pressures. The error of a cluster is the mean error of its MOFs. The table gives the median over the 165 clusters, as in the article.

**Langmuir model.** The Langmuir model has the same K(0), N_max and adsorption energy at infinite dilution as the `kx` prediction. Its energy per molecule is constant.

**Model set.** The script uses the models of the article (`model_set="article"`). The default models (`full`) were also trained on the test MOFs. Thus this test set cannot test them. For their error estimate from the cross-validation, see [docs/model-card.md](../../docs/model-card.md).

**Other users of the files.** `tests/test_models.py`, `tests/test_fit_export.py` and `training/make_expected.py` read `test_set_inputs.csv`. `tools/make_figures.py` reads the two data files.
