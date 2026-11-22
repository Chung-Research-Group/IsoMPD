# Model card

Numbers are those of the article (manuscript of 22 Nov 2026) for its test set. Errors are measured against isotherms from the reference MPDs, not against GCMC.

## Purpose

First-stage screening of MOFs for separations of CO2, CH4, and N2 when isotherms at several temperatures are needed, for example as input to an isotherm-model fit for a swing-adsorption process model. The models are not meant to replace the simulation of a selected MOF.

## Training data

- 2,064 MOFs of the CoRE MOF 2024 database (all solvent removed) that passed four validity checks, have no open metal sites, and have a saturation loading below 200 molecules per simulation cell for each gas. Structures with Br were removed, because the force-field file had no parameters for Br.
- Reference MPDs of CO2, CH4, and N2 at 298 K and 0.1 bar from transition-matrix Monte Carlo at every fourth macrostate, with K(0) from a Widom insertion. For four benchmark MOFs, the isotherms of the reference MPDs agree with GCMC at 278, 298, and 318 K with a median RMSRE of 1.5%.
- Split 8:1:1 by parent group: 1,653 training, 205 validation, and 206 test MOFs. The models were trained on the training set only. The article evaluates 201 of the test MOFs in 172 parent groups.

## Inputs and outputs

Inputs: see [inputs.md](inputs.md). Outputs: ln K at 13 fractional loadings x = N/(N_max - 1) above zero, relative to ln K(0); the energy per molecule at 14 fractional loadings, relative to the Widom energy; and, for `kx` and `kx-extended`, the energy variance per molecule at the same loadings. ln K is interpolated linearly in N between the nodes, and the MPD follows from ln Pi(N+1) - ln Pi(N) = ln K(N) - ln(N+1).

## Errors at 298 K (201 test MOFs, 0.05 to 100 bar)

| Model | Median RMSRE (%) CO2 / CH4 / N2 | 90th percentile (%) | Mean absolute error (mol/kg) |
| --- | --- | --- | --- |
| `kx` | 6.9 / 4.7 / 2.2 | 15.2 / 13.3 / 7.7 | 0.21 / 0.11 / 0.04 |
| `kx-extended` | 5.0 / 4.0 / 1.7 | 11.8 / 10.2 / 5.7 | 0.15 / 0.09 / 0.03 |
| `kx-geometry` | 12.3 / 8.3 / 4.5 | | |
| Langmuir model with the same Henry coefficient and saturation loading | 17.6 / 12.2 / 6.4 | | |

In a five-fold cross-validation over the 2,064 MOFs, grouped by parent group, the median RMSREs at 298 K are 7.6 / 5.1 / 2.4 for `kx` and 5.6 / 4.0 / 1.8 for `kx-extended`.

Five of the 201 predicted CO2 MPDs of `kx` (four of `kx-extended`) give an isotherm with a spurious step in the evaluation window.

## Other temperatures

Between 250 and 350 K, with the first-order temperature extrapolation and the predicted macrostate energies, the median RMSREs are 5.9 to 7.1 (CO2), 4.2 to 5.0 (CH4), and 1.9 to 2.6 (N2) for `kx`, and 4.3 to 5.1, 3.7 to 4.2, and 1.6 to 1.9 for `kx-extended`. With the second-order term and the predicted energy variances (`order=2`), the errors of `kx` at 400 K are 6.3, 3.8, and 2.0.

The reference isotherms were compared with GCMC at 278 to 318 K only. The range of 250 to 350 K rests on the size of the second-order term for the reference MPDs.

## Process-relevant quantities

For the test MOFs, `kx` ranks the CO2 working capacities (1 to 0.1 bar and 5 to 1 bar) with Spearman coefficients of 0.96 and 0.95 and median errors of 11% and 13%, and the ideal CO2/N2 and CO2/CH4 selectivities with coefficients of 0.92 to 0.98. The 20% of the MOFs with the highest predicted values contain all of the 10% with the highest reference values for each of these quantities.

## Limits

- The models reproduce the reference simulations: generic force field, rigid frameworks, no open metal sites, no Br, saturation loading below 200 molecules per simulation cell.
- Single components. Mixture adsorption must be estimated with a mixing rule or computed from multicomponent MPDs.
- The MPD ends at N_max = floor(1.1 N_sat), with N_sat from a simulation at 273 K and 100 bar. At 250 K, the isotherms are reliable up to approximately 10 bar. Use `MPD.edge_probability` to check a state point.
- The models are specific to the gas. A model trained on two of the gases predicts the third with 1.7 to 2.1 times the error of the model trained on that gas, so a new adsorbate needs reference MPDs of its own.
- The errors grow with the distance to the training data. From the nearest to the farthest quartile of the test MOFs, the median RMSRE of `kx` rises from 6.3% to 8.0% (CO2), from 3.5% to 7.4% (CH4), and from 1.5% to 3.4% (N2). The test set does not reach far beyond the training data, so the errors for structures that differ strongly from the CoRE MOF 2024 structures, such as hypothetical MOFs, are not known.
- Frameworks with a small number of strong adsorption sites per simulation cell have K(N) that changes fast at low loading. The reference data sample every fourth macrostate and are less reliable for such frameworks.
- For one isotherm at one temperature, GCMC at eight pressures with a dual-site Langmuir fit is more accurate (median RMSRE of 1.9%, 1.9%, and 1.3%) at 1.3 times the cost of the inputs of `kx`.

## Distance to the training data

For `kx` and `kx-extended`, `mpd.info["distance"]` is the mean Euclidean distance of the MOF to its five nearest training MOFs, with each input standardized by the mean and standard deviation of the training set. `mpd.info["distance_reference"]` gives the median and the 95th and 99th percentiles of the same distance among the training MOFs. A saturation energy that is not defined is replaced by the Widom energy for this distance only.

## Cost of the inputs

In the article, the inputs of `kx` cost 8.4 core-hours per MOF for the three gases (3.3 for the saturation GCMC simulations and 5.1 for the Widom insertions at 100,000 cycles), against 262 core-hours for the reference MPDs. A prediction takes approximately 7 ms per MOF for the three gases on one core with this package.

## Model files

Nine files, `src/isompd/data/models/<model>_<gas>.npz`, trained on 22 Nov 2026 with scikit-learn 1.9.1 (`HistGradientBoostingRegressor`, 300 trees per target, learning rate 0.05) and exported to arrays. The package reads them with NumPy only; no pickle file is loaded.
