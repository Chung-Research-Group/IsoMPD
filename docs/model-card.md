# Model card

The numbers are those of the article (manuscript of 1 Dec 2026). RMSRE is the root-mean-square relative error of the isotherm between 0.05 and 100 bar.

## Purpose

Use the models to screen MOFs for separations of CO2, CH4, and N2 when isotherms at several temperatures are necessary, for example for the isotherm model of a swing-adsorption process. Do not use the models in place of a simulation of one selected MOF.

## Training data

- 2,064 MOFs of the CoRE MOF 2024 database without open metal sites and with fewer than 200 molecules per simulation cell at saturation.
- Reference MPDs from TMMC at every fourth macrostate, with K(0) from Widom insertions of 100,000 cycles. The inputs come from Widom insertions of 10,000 cycles.
- The isotherms of the reference MPDs agree with GCMC with median RMSREs of 1.5% for four benchmark MOFs and 2.1% to 2.7% for 20 test MOFs.
- The 2,064 MOFs form 1,315 clusters of related structures. The models of the article (`article`) were trained on 1,470 MOFs and tested on 201 MOFs in 165 clusters. The default models (`full`) were trained on all 2,064 MOFs.

## Model

Gradient-boosted trees (scikit-learn, 300 iterations, learning rate 0.05) predict ln K at 14 fractional loadings x = N/(N_max - 1) and the energy per molecule. ln K is interpolated linearly in N between the nodes. N_max = floor(1.1 N_sat). For the inputs, see [inputs.md](inputs.md).

## Errors at 298 K

Median RMSRE, % (CO2 / CH4 / N2). The cross-validation over the clusters of the 2,064 MOFs is the better estimate for a new MOF.

| Model | Cross-validation | Test set (201 MOFs) | 90th percentile, test set |
| --- | --- | --- | --- |
| `kx-extended` | 6.4 / 4.8 / 2.3 | 5.7 / 4.9 / 2.2 | 13.1 / 10.5 / 6.1 |
| `kx` | 8.1 / 5.7 / 2.6 | 6.9 / 5.6 / 2.6 | 17.3 / 14.4 / 7.7 |
| `widom-only` | 11.2 / 8.9 / 4.8 | 10.1 / 9.3 / 5.1 | 29.0 / 25.1 / 14.0 |
| Langmuir model | 20.0 / 12.0 / 6.6 | 17.3 / 12.5 / 6.8 | 44.7 / 27.2 / 14.4 |

For CO2, the test set is a favorable draw. For `kx`, the central 95% of the medians of random test sets from the cross-validation is 7.1% to 9.2%.

## Other temperatures

Median RMSRE over 250, 298, and 350 K on the test set, % (CO2 / CH4 / N2):

| Model | 250 to 350 K |
| --- | --- |
| `kx-extended` | 5.3–6.1 / 4.5–5.1 / 2.0–2.5 |
| `kx` | 6.3–7.1 / 5.1–6.0 / 2.3–2.9 |
| `widom-only` | 8.2–11.7 / 7.2–11.4 / 3.5–7.0 |

At 400 K, the second-order form (`order=2`) gives 5.2 / 4.1 / 2.0 with `kx-extended` and 6.8 / 4.7 / 2.3 with `kx`. The first-order form gives 9.7 / 5.7 / 4.0 with `kx`.

Against GCMC for 20 test MOFs at 250, 298, and 350 K, the median RMSREs are 6.2 / 5.7 / 3.1 with `kx-extended` and 7.4 / 6.6 / 4.1 with `kx`.

## Process-relevant quantities

For the 201 test MOFs at 298 K:

- CO2 working capacity (1 to 0.1 bar and 5 to 1 bar): Spearman coefficients 0.97 and 0.96 with `kx-extended` and 0.94 and 0.95 with `kx`.
- Ideal CO2/N2 and CO2/CH4 selectivities at 1 and 0.1 bar: Spearman coefficients 0.96 to 0.98 with `kx-extended` and 0.91 to 0.97 with `kx`.
- For each quantity, the 20% of the MOFs with the highest predicted values contain all of the 10% with the highest reference values.

## Limits

- Single components in rigid MOFs without open metal sites, with the generic force field of the training data.
- Frameworks with a few strong adsorption sites per simulation cell (for example MFU-5 for CO2) have less reliable reference MPDs.
- Four of the 201 predicted CO2 MPDs of `kx`, four CH4 MPDs, and one N2 MPD give an isotherm with a spurious step.
- The models are specific to the gas. A new adsorbate needs reference MPDs.
- For one MOF, GCMC followed by an isotherm-model fit is more accurate. For 20 test MOFs, this route gives 4.4 / 3.6 / 1.9 against GCMC, and `kx` gives 7.2 / 6.4 / 4.3.

## Computational cost

The inputs need 3.8 core-hours per MOF for the three gases: 3.3 for the saturation GCMC simulations and 0.5 for the Widom insertions. TMMC needs 262 core-hours. For 20 test MOFs, GCMC at eight pressures and three temperatures needed 51.6 core-hours per MOF. The inputs of the same MOFs needed 3.69 core-hours (7.2%; 7.9% to 8.2% on the same nodes).

## Distance to the training data

`mpd.info["distance"]` gives the mean distance of the MOF to its nearest training MOFs in the standardized inputs. `mpd.info["distance_reference"]` gives the same distance for the training MOFs. The package gives a warning when the distance is above the 99th percentile of the training MOFs. `widom-only` gives no distance.

## Model files

`src/isompd/data/models/<set>/<model>_<gas>.npz`, with the sets `full` and `article`. The package reads the arrays with NumPy only and loads no pickle file.
