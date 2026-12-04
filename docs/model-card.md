# Model card

This card gives the purpose, the training data, the form, the errors, the limits, and the computational cost of the IsoMPD models. The numbers are those of the article (manuscript of 1 Dec 2026).

RMSRE is the root-mean-square relative error of the isotherm between 0.05 and 100 bar. All errors are in %.

## Purpose

Use the models to screen MOFs for separations of CO2, CH4, and N2 when you need isotherms at several temperatures. An example is the isotherm model of a swing-adsorption process. Do not use the models in place of a simulation of one selected MOF.

## Training data

| Item | Description |
| --- | --- |
| Structures | 2,064 MOFs of the CoRE MOF 2024 database. They have no open metal sites and fewer than 200 molecules per simulation cell at saturation. |
| Reference MPDs | TMMC at every fourth macrostate, with K(0) from Widom insertions of 100,000 cycles |
| Widom inputs of the models | Widom insertions of 10,000 cycles |
| Check of the reference MPDs | Their isotherms agree with GCMC. The median RMSREs are 1.5% for four benchmark MOFs and 2.1% to 2.7% for 20 test MOFs. |
| Clusters | The 2,064 MOFs form 1,315 clusters of related structures. |

IsoMPD has two model sets with the same settings:

| Model set | Training MOFs | Error estimate |
| --- | --- | --- |
| `full` (default) | All 2,064 MOFs | Cross-validation over the clusters of the 2,064 MOFs |
| `article` | 1,470 MOFs | Test set of 201 MOFs in 165 clusters |

## Model

Gradient-boosted trees (scikit-learn, 300 iterations, learning rate 0.05) predict ln K and the energy per molecule at 14 fractional loadings x = N/(N_max - 1) (grid points). Between the grid points, ln K is interpolated linearly in N. The maximum macrostate is N_max = floor(1.1 N_sat). [Inputs](guides/inputs.md) describes the inputs.

## Errors at 298 K

Median RMSRE, % (CO2 / CH4 / N2). For a new MOF, the cross-validation over the clusters of the 2,064 MOFs is the better estimate.

| Model | Cross-validation | Test set (201 MOFs) | 90th percentile, test set |
| --- | --- | --- | --- |
| `kx-extended` | 6.4 / 4.8 / 2.3 | 5.7 / 4.9 / 2.2 | 13.1 / 10.5 / 6.1 |
| `kx` | 8.1 / 5.7 / 2.6 | 6.9 / 5.6 / 2.6 | 17.3 / 14.4 / 7.7 |
| `widom-only` | 11.2 / 8.9 / 4.8 | 10.1 / 9.3 / 5.1 | 29.0 / 25.1 / 14.0 |
| Langmuir model | 20.0 / 12.0 / 6.6 | 17.3 / 12.5 / 6.8 | 44.7 / 27.2 / 14.4 |

For CO2, the test set is a favorable draw. For `kx`, the central 95% of the medians of random test sets from the cross-validation is 7.1% to 9.2%.

[reproduce_test_set.py](../examples/benchmark/reproduce_test_set.py) reproduces the test-set medians with the model set `article`.

## Other temperatures

Range of the median RMSREs at 250, 298, and 350 K, test set, %:

| Model | CO2 | CH4 | N2 |
| --- | --- | --- | --- |
| `kx-extended` | 5.3 to 6.1 | 4.5 to 5.1 | 2.0 to 2.5 |
| `kx` | 6.3 to 7.1 | 5.1 to 6.0 | 2.3 to 2.9 |
| `widom-only` | 8.2 to 11.7 | 7.2 to 11.4 | 3.5 to 7.0 |

Median RMSRE at 400 K, test set, %:

| Model | Temperature form | CO2 | CH4 | N2 |
| --- | --- | --- | --- | --- |
| `kx-extended` | Second order (`order=2`) | 5.2 | 4.1 | 2.0 |
| `kx` | Second order (`order=2`) | 6.8 | 4.7 | 2.3 |
| `kx` | First order | 9.7 | 5.7 | 4.0 |

Median RMSRE against GCMC, 20 test MOFs at 250, 298, and 350 K, %:

| Model | CO2 | CH4 | N2 |
| --- | --- | --- | --- |
| `kx-extended` | 6.2 | 5.7 | 3.1 |
| `kx` | 7.4 | 6.6 | 4.1 |

## Process-relevant quantities

Spearman coefficients between the predicted and the reference values, 201 test MOFs at 298 K:

| Quantity | `kx-extended` | `kx` |
| --- | --- | --- |
| CO2 working capacity, 1 to 0.1 bar | 0.97 | 0.94 |
| CO2 working capacity, 5 to 1 bar | 0.96 | 0.95 |
| Ideal CO2/N2 and CO2/CH4 selectivities at 1 and 0.1 bar | 0.96 to 0.98 | 0.91 to 0.97 |

For each quantity, the 20% of the MOFs with the highest predicted values contain all of the 10% with the highest reference values.

## Limits

- The models apply to single components in rigid MOFs without open metal sites, with the generic force field of the training data.
- Frameworks with a few strong adsorption sites per simulation cell have less reliable reference MPDs. An example is MFU-5 for CO2.
- With `kx`, four of the 201 predicted CO2 MPDs, four CH4 MPDs, and one N2 MPD give an isotherm with a spurious step.
- Each model applies to one gas. A new adsorbate needs new reference MPDs.
- For one MOF, GCMC followed by an isotherm-model fit is more accurate. For 20 test MOFs, the errors against GCMC are 4.4 / 3.6 / 1.9 for this route and 7.2 / 6.4 / 4.3 for `kx`. Each error is pooled over the three temperatures for each MOF.

## Computational cost

Core-hours per MOF for the three gases:

| Simulations | Core-hours per MOF |
| --- | --- |
| Inputs: saturation GCMC | 3.3 |
| Inputs: Widom insertions | 0.5 |
| Inputs: total | 3.8 |
| TMMC | 262 |
| GCMC at eight pressures and three temperatures, 20 test MOFs | 51.6 |
| Inputs of the same 20 test MOFs | 3.69 |

For the 20 test MOFs, the inputs need 7.2% of the core-hours of the GCMC route. The GCMC simulations ran on slower compute nodes. On these nodes, the inputs would need 7.9% to 8.2%.

## Distance to the training data

`mpd.info["distance"]` gives the mean distance of the MOF to its nearest training MOFs in the standardized inputs. `mpd.info["distance_reference"]` gives the same distance for the training MOFs. The package gives a warning when the distance is above the 99th percentile of the training MOFs. `widom-only` gives no distance.

## Model files

The model files are `src/isompd/data/models/<set>/<model>_<gas>.npz`:

| Placeholder | Values |
| --- | --- |
| `<set>` | `full`, `article` |
| `<model>` | `kx`, `kx_extended`, `widom_only` |
| `<gas>` | `CO2`, `CH4`, `N2` |

The package reads the arrays with NumPy only. It loads no pickle file. [Training](../training/README.md) gives the commands that make the files again.
