<h1>
  <img src="docs/assets/isompd-logo.svg" alt="IsoMPD" width="420">
</h1>

<p align="center">
  <a href="docs/guides/app.md"><img src="docs/assets/app-screenshot.png" alt="IsoMPD app with one MOF: inputs of three gases, isotherms of CO2 at 278, 298, and 318 K with the fitted isotherm model, and the fitted parameters" width="860"></a>
  <br>
  <sub>The IsoMPD app with the example MOF. Open it at <a href="https://chung-research-group.github.io/IsoMPD/">chung-research-group.github.io/IsoMPD</a> or run <code>isompd app</code>. See the <a href="docs/guides/app.md">app guide</a>.</sub>
</p>

IsoMPD predicts the macrostate probability distribution (MPD) of CO2, CH4, or N2 in a rigid metal-organic framework (MOF). The MPD gives the adsorption isotherm at any pressure between 250 and 350 K. Transition-matrix Monte Carlo (TMMC) computes the MPD with one simulation per sampled macrostate. IsoMPD predicts the MPD from two short simulations per gas. These are a Widom insertion at 298 K and a grand canonical Monte Carlo (GCMC) simulation at 273 K and 100 bar. IsoMPD is for researchers who screen MOFs and need isotherms at more than one temperature.

## Install

IsoMPD needs Python 3.10 or later. Clone the repository and install the package:

```sh
git clone https://github.com/Chung-Research-Group/IsoMPD.git
cd IsoMPD
python -m pip install ".[fit]"
```

The option `fit` adds SciPy for the isotherm-model fit. The installation adds the command `isompd`.

## Quick start

```python
import isompd

mpd = isompd.predict("CO2", henry=1.07089e-3,   # mol/(kg Pa), Widom insertion at 298 K
                     u_widom=-4781.5,           # K, same Widom insertion
                     n_sat=107.88,              # molecules per cell, GCMC at 273 K and 100 bar
                     u_sat=-4232.8,             # K, same GCMC simulation
                     cell_mass=16.89791)        # kg/mol, mass of the simulation cell

mpd.uptake(298.0, [0.1, 1.0, 10.0])   # mol/kg: 2.768, 4.237, 5.295
mpd.uptake(318.0, [0.1, 1.0, 10.0])   # mol/kg: 1.988, 3.737, 4.923
```

[quickstart.py](examples/quickstart/quickstart.py) runs this example with more output. For a table of MOFs, run this command from the repository root:

```sh
isompd batch examples/quickstart/example_inputs.csv --model kx -T 278 298 318 -P 0.1 1 10 -o isotherms.csv
```

[Inputs](docs/guides/inputs.md) gives the columns of the table. `isompd fit` fits a one- or two-site extended Langmuir model to the predicted isotherms. It writes the parameters for Aspen Adsorption, gPROMS, and MATLAB.

## App

```sh
isompd app
```

The command opens the IsoMPD app in your browser. The same app is on the web at [chung-research-group.github.io/IsoMPD](https://chung-research-group.github.io/IsoMPD/), with no installation. Enter the Widom and saturation results, or read RASPA output files. The app shows the isotherms and gives the fitted isotherm model for Aspen Adsorption and MATLAB. See the [app guide](docs/guides/app.md).

## Inputs and cost

<p align="center"><img src="docs/assets/workflow.svg" alt="Inputs and outputs of IsoMPD" width="820"></p>

The Widom insertion gives the Henry coefficient and the adsorption energy at infinite dilution. The GCMC simulation gives the loading and the energy per molecule at saturation. The force field, charges, and cutoff must be those of the training data ([Inputs](docs/guides/inputs.md)).

<p align="center"><img src="docs/assets/speedup.svg" alt="Core-hours of TMMC, GCMC, and the inputs of IsoMPD" width="820"></p>

The inputs need 3.8 core-hours per MOF for the three gases. TMMC needs 262 core-hours, approximately 70 times more. For 20 test MOFs, GCMC for a non-isothermal process model (eight pressures, three temperatures) needed 51.6 core-hours per MOF. This is approximately 14 times the 3.69 core-hours of their inputs.

## Models

Each model is trained for each gas on TMMC MPDs of MOFs of the CoRE MOF 2024 database.

| Model | Function | Inputs |
| --- | --- | --- |
| `kx-extended` | `isompd.predict_extended` | Four inputs of CO2, CH4, and N2 and five geometric descriptors |
| `kx` | `isompd.predict` | Four inputs of one gas |
| `widom-only` | `isompd.predict_widom_only` | Widom results of CO2, CH4, and N2 and five geometric descriptors (no GCMC) |
| Langmuir model (for comparison) | `isompd.langmuir_mpd` | Henry coefficient and saturation loading |

The package contains two model sets with the same settings. The default set `full` is trained on all 2,064 MOFs. Use it for new MOFs. The set `article` is trained on the 1,470 training MOFs of the article and gives its test-set results. To use it, add `model_set="article"` in Python or `--model-set article` to a command.

Median root-mean-square relative error (RMSRE) of the isotherms between 0.05 and 100 bar in the article, % (CO2 / CH4 / N2):

| Model | `full`, cross-validation, 298 K | `article`, 201 test MOFs, 298 K | `article`, 20 test MOFs against GCMC |
| --- | --- | --- | --- |
| `kx-extended` | 6.4 / 4.8 / 2.3 | 5.7 / 4.9 / 2.2 | 6.2 / 5.7 / 3.1 |
| `kx` | 8.1 / 5.7 / 2.6 | 6.9 / 5.6 / 2.6 | 7.4 / 6.6 / 4.1 |
| `widom-only` | 11.2 / 8.9 / 4.8 | 10.1 / 9.3 / 5.1 | 11.9 / 11.4 / 6.7 |
| Langmuir model | 20.0 / 12.0 / 6.6 | 17.3 / 12.5 / 6.8 | 14.8 / 9.3 / 7.2 |

A five-fold cross-validation over the clusters of related structures estimates the error of the `full` models for a new MOF. The `article` models are compared with TMMC at 298 K and with GCMC at 250, 298, and 350 K (pooled). [reproduce_test_set.py](examples/benchmark/reproduce_test_set.py) reproduces the test-set values.

## Limits

- Single components in rigid MOFs without open metal sites, with the generic force field of the training data.
- 250 to 350 K and 0.05 to 100 bar. At low temperature and high pressure, check the probability of the maximum macrostate with `mpd.edge_probability(T, P)`.
- Each prediction gives its distance to the training MOFs in `mpd.info["distance"]`. IsoMPD warns when the distance is above the 99th percentile of the training MOFs.
- For one selected MOF, GCMC with an isotherm fit is more accurate. Use IsoMPD for screening.

## Documentation

| Document | Content |
| --- | --- |
| [Documentation index](docs/README.md) | All documents |
| [Model card](docs/model-card.md) | Training data, errors, limits, and cost of the models |
| [Inputs](docs/guides/inputs.md) | The four inputs per gas, simulation settings, RASPA reader, and CSV columns |
| [Process simulators](docs/guides/process-simulators.md) | Isotherm-model fit and export for Aspen Adsorption, gPROMS, and MATLAB |
| [App](docs/guides/app.md) | The browser app (`isompd app`, or on the web) |
| [Examples](examples/README.md) | All examples and their commands |

## Repository

```text
IsoMPD/
├── src/isompd/    Package and the model sets full/ and article/ (NumPy .npz, no pickle)
├── tests/         Tests (pytest)
├── docs/          Documentation, logo, and figures
├── examples/      Examples and RASPA templates
├── tools/         Scripts that draw the logo and figures
├── workbench/     Source of the app (React and Pyodide)
├── training/      Scripts that train the models (need scikit-learn)
└── analysis/      Evaluation chain (pipeline/) and studies (studies/) of the article
```

The simulation data are on the branches `derived-data` (approximately 40 MB) and `delivered-data` (approximately 430 MB). These branches are not merged into `main`.

## Citation

Thong Siah, Muhammad Hassan, Mingyu Baek, and Yongchul G. Chung, "IsoMPD: Predicting Macrostate Probability Distributions of Gas Adsorption in Metal-Organic Frameworks", manuscript in preparation (2026). See [CITATION.cff](CITATION.cff).

## License

Code and trained models: MIT License, see [LICENSE](LICENSE). Data on the branches `derived-data` and `delivered-data`: CC BY 4.0, see the LICENSE file of each branch.
