# Model card

Numbers are those of the article (manuscript of 1 Dec 2026) for its test set, or of the analyses in `analysis/`. Errors are measured against isotherms from the reference MPDs, not against GCMC.

## Purpose

First-stage screening of MOFs for separations of CO2, CH4, and N2 when isotherms at several temperatures are needed, for example as input to an isotherm-model fit for a swing-adsorption process model. The models are not meant to replace the simulation of a selected MOF.

## Training data

- 2,064 MOFs of the CoRE MOF 2024 database (all solvent removed) that passed four validity checks, have no open metal sites, and have a saturation loading below 200 molecules per simulation cell for each gas. Structures with an element for which the force field has no parameters were removed.
- Reference MPDs of CO2, CH4, and N2 at 298 K and 0.1 bar from transition-matrix Monte Carlo at every fourth macrostate, with K(0) from a Widom insertion with 100,000 cycles. The inputs of the models (Henry coefficient and Widom energy) come from Widom insertions with 10,000 cycles, for the training MOFs as for a new MOF. The isotherms of the reference MPDs agree with GCMC with a median RMSRE of 1.5% for four benchmark MOFs at 278, 298, and 318 K, and of 2.1% to 2.7% for 20 test MOFs at 250, 298, and 350 K.
- Related structures are joined into clusters (same parent group, or nearly equal pore geometry). The split has 1,470 training, 182 validation, and 206 test MOFs; 206 training and validation structures that share a cluster with a test structure are not used. Two sets of models are distributed, with the same settings. The default set (`full`) was trained on all 2,064 MOFs. The set of the article (`article`) was trained on the 1,470 training MOFs only; the article evaluates it on 201 of the test MOFs in 165 clusters.

## Inputs and outputs

Inputs: see [inputs.md](inputs.md). K(0) and N_max enter the regressors per mass of the simulation cell, as ln[K(0)/M] and ln(N_max/M), so that no input depends on the size of the cell. Outputs: ln K at 13 fractional loadings x = N/(N_max - 1) above zero, relative to ln K(0); the energy per molecule at 14 fractional loadings, relative to the Widom energy; and, for `kx` and `kx-extended`, the energy variance per molecule at the same loadings. ln K is interpolated linearly in N between the nodes, and the MPD follows from ln Pi(N+1) - ln Pi(N) = ln K(N) - ln(N+1).

## Errors of the default models (cross-validation, 2,064 MOFs, 0.05 to 100 bar)

The default models (`full`) were trained on all 2,064 MOFs. Their error for a new MOF is estimated by the five-fold cross-validation over the clusters of related structures (1,315 clusters), with the same settings; each structure is predicted by models that were not trained on its cluster. RMSRE, % (CO2 / CH4 / N2):

| Model | Median, 298 K | 90th percentile, 298 K | Median, 250 K | Median, 350 K |
| --- | --- | --- | --- | --- |
| `kx-extended` | 6.4 / 4.8 / 2.3 | 14.7 / 10.9 / 6.0 | 5.2 / 5.1 / 2.6 | 6.2 / 4.3 / 2.0 |
| `kx` | 8.1 / 5.7 / 2.6 | 18.2 / 14.1 / 7.6 | 6.6 / 5.9 / 3.0 | 7.7 / 5.1 / 2.3 |
| `widom-only` (nested) | 11.2 / 8.9 / 4.8 | not computed | not computed | not computed |
| Langmuir model | 20.0 / 12.0 / 6.6 | not computed | not computed | not computed |

## Errors at 298 K (201 test MOFs, models of the article, 0.05 to 100 bar)

| Model | Median RMSRE (%) CO2 / CH4 / N2 | 90th percentile (%) | Mean absolute error (mol/kg) |
| --- | --- | --- | --- |
| `kx` | 6.9 / 5.6 / 2.6 | 17.3 / 14.4 / 7.7 | 0.22 / 0.12 / 0.04 |
| `kx-extended` | 5.7 / 4.9 / 2.2 | 13.1 / 10.5 / 6.1 | 0.16 / 0.09 / 0.03 |
| `widom-only` | 10.1 / 9.3 / 5.1 | 29.0 / 25.1 / 14.0 | 0.37 / 0.23 / 0.08 |
| Langmuir model with the same Henry coefficient and saturation loading | 17.3 / 12.5 / 6.8 | 44.7 / 27.2 / 14.4 | 0.62 / 0.29 / 0.09 |

In a five-fold cross-validation over the 2,064 MOFs, grouped by cluster, the median RMSREs at 298 K are 8.1 / 5.7 / 2.6 for `kx` and 6.4 / 4.8 / 2.3 for `kx-extended`. For CO2, the test set is a favorable draw (its median lies below the central 95% of random test sets drawn from the cross-validation), so the cross-validation is the better estimate of the error for a new MOF. It is also the estimate for the default models, which were trained on all 2,064 MOFs; their errors on the test MOFs are not a measure of accuracy, because these MOFs were part of their training data.

Four of the 201 predicted CO2 MPDs, four CH4 MPDs, and one N2 MPD of `kx` (five CO2 MPDs and one CH4 MPD of `kx-extended`) give an isotherm with a spurious step in the evaluation window.

In a test that doubles K(0), N_max, and the cell mass, which leaves the inputs per mass unchanged, the isotherms predicted by `kx` change by a median of 0.4% (CO2), 0.4% (CH4), and 0.3% (N2), because the same g(x) is laid on twice as many macrostates (0.8%, 0.8%, and 0.6% when the three quantities are halved; a cell of half the size of those of the data set is smaller than twice the cutoff and is not a valid simulation cell). The test does not show that g(x) is independent of the cell size, because no reference MPD was computed in a larger cell. For CH4 and N2 systems whose N_max was set to 4, N_max per mass is not independent of the cell.

`widom-only`: the first stage predicts the saturation loading and the saturation energy from the Widom results of the three gases and the five geometric descriptors. The loss of accuracy relative to `kx` grows with the pressure: on the test set, the median paired difference of the absolute error of the uptake is at most 0.5 percentage points below 1 bar and 4.1 to 6.5 percentage points at and above 10 bar.

## Other temperatures

With the first-order temperature extrapolation and the predicted macrostate energies, the median RMSREs at 250, 298, and 350 K are 6.3 to 7.1 (CO2), 5.1 to 6.0 (CH4), and 2.3 to 2.9 (N2) for `kx`, 5.3 to 6.1, 4.5 to 5.1, and 2.0 to 2.5 for `kx-extended`, and 8.2 to 11.7, 7.2 to 11.4, and 3.5 to 7.0 for `widom-only`. With the second-order term and the predicted energy variances (`order=2`), the errors at 400 K are 6.8, 4.7, and 2.3 for `kx` and 5.2, 4.1, and 2.0 for `kx-extended`. With the first-order form, `kx` gives 9.7, 5.7, and 4.0 at 400 K.

Against GCMC for 20 test MOFs at 250 and 350 K, the median RMSREs are 1.5% to 3.1% for the reference MPDs, 3.1% to 6.9% for `kx-extended`, and 3.9% to 7.6% for `kx`.

## Process-relevant quantities

For the test MOFs at 298 K, `kx` ranks the CO2 working capacities (1 to 0.1 bar and 5 to 1 bar) with Spearman coefficients of 0.94 and 0.95 and median errors of 12% and 14%. `kx-extended` gives 0.97 and 0.96 and median errors of 9% and 13%. For the ideal CO2/N2 and CO2/CH4 selectivities at 1 and 0.1 bar, the coefficients are 0.91 to 0.97 for `kx` and 0.96 to 0.98 for `kx-extended`. The 20% of the MOFs with the highest predicted values contain all of the 10% with the highest reference values for each of these quantities.

## Limits

- The models reproduce the reference simulations: generic force field, rigid frameworks, no open metal sites, only elements for which the force field has parameters, saturation loading below 200 molecules per simulation cell.
- Single components. Mixture adsorption must be estimated with a mixing rule or computed from multicomponent MPDs.
- The MPD ends at N_max = floor(1.1 N_sat), with N_sat from a simulation at 273 K and 100 bar. At 250 K, the isotherms are reliable up to approximately 10 bar. Use `MPD.edge_probability` to check a state point.
- The models are specific to the gas. A model trained on two of the gases predicts the third with 1.3 to 2.1 times the error of the model trained on that gas, so a new adsorbate needs reference MPDs of its own.
- The distance to the training data is a weak indicator of the error. For CO2, the median RMSRE of `kx` is 7.0% in the nearest quartile of the test MOFs and 9.0% in the farthest, and the errors do not grow steadily from quartile to quartile. The test set does not reach far beyond the training data, so the errors for structures that differ strongly from the CoRE MOF 2024 structures, such as hypothetical MOFs, are not known.
- Frameworks with a small number of strong adsorption sites per simulation cell have K(N) that changes fast at low loading. The reference data sample every fourth macrostate and are less reliable for such frameworks.
- For a single MOF, GCMC followed by an isotherm-model fit is more accurate than the models. For 20 test MOFs, a fit to GCMC at eight pressures and three temperatures, tested out of sample, has median errors of 4.4% (CO2), 3.6% (CH4), and 1.9% (N2) against GCMC, compared with 7.2%, 6.4%, and 4.3% for `kx`. For these MOFs, this GCMC route needed 51.6 core-hours per MOF, approximately 14 times the 3.69 core-hours of the inputs of `kx` (measured).

## Distance to the training data

For `kx` and `kx-extended`, `mpd.info["distance"]` is the mean Euclidean distance of the MOF to its five nearest training MOFs, with each input (per mass of the simulation cell) standardized by the mean and standard deviation of the training set. `widom-only` reports no distance, because the relation between this distance and the error was not tested for it. `mpd.info["distance_reference"]` gives the median and the 95th and 99th percentiles of the same distance among the training MOFs. Each model set has its own training MOFs and therefore its own reference (`kx`, CO2: 99th percentile 1.26 for `article`, 1.20 for `full`). The relation between this distance and the error was tested with the models of the article. A saturation energy that is not defined is replaced by the Widom energy for this distance only.

## Cost of the inputs

In the article, the inputs of `kx` cost 3.8 core-hours per MOF for the three gases (3.3 for the saturation GCMC simulations and 0.5 for the Widom insertions with 10,000 cycles, the three gases in one simulation), against 262 core-hours for the reference MPDs. A prediction takes approximately 8 ms per MOF for the three gases on one core with this package.

## Model files

Eighteen files, `src/isompd/data/models/<set>/<model>_<gas>.npz` with the sets `full` (trained on 26 Nov 2026 on all 2,064 MOFs) and `article` (trained on 24 Nov 2026 on the 1,470 training MOFs), with scikit-learn 1.9.1 (`HistGradientBoostingRegressor`, 300 trees per target, learning rate 0.05) and exported to arrays. The package reads them with NumPy only; no pickle file is loaded.
