<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo/isompd_logo_dark.svg">
    <img src="docs/logo/isompd_logo.svg" alt="IsoMPD" width="520">
  </picture>
</p>

IsoMPD predicts the macrostate probability distribution (MPD) of CO2, CH4, or N2 in a metal-organic framework (MOF). The MPD gives the adsorption isotherm at any pressure between 250 and 350 K. Transition-matrix Monte Carlo (TMMC) computes the MPD with one simulation per sampled macrostate. IsoMPD predicts it from two short simulations per gas.

> **Status.** Version 0.5.0. The article that describes the models is in preparation. The numbers below are those of the article.

## What you compute

<p align="center"><img src="docs/figures/workflow.svg" alt="Inputs and outputs of IsoMPD" width="820"></p>

For each gas, a Widom insertion at 298 K gives the Henry coefficient and the adsorption energy at infinite dilution. One GCMC simulation at 273 K and 100 bar gives the loading and the energy per molecule at saturation. The settings (force field, charges, cutoff) must be those of the training data: see [docs/inputs.md](docs/inputs.md), which also has RASPA templates and a reader for RASPA output files.

## Computational cost

<p align="center"><img src="docs/figures/speedup.svg" alt="Core-hours of TMMC, GCMC, and the inputs of IsoMPD" width="820"></p>

The inputs need 3.8 core-hours per MOF for the three gases. TMMC needs 262 core-hours (approximately 70 times more). GCMC at eight pressures and three temperatures gives the isotherms of a non-isothermal process model. For 20 test MOFs, this GCMC needed 51.6 core-hours per MOF (measured). This is approximately 14 times the 3.69 core-hours of the inputs of the same MOFs. The GCMC runs used the slower nodes of the cluster. On the same nodes, the factor is approximately 12 to 13. A prediction takes approximately 8 ms per MOF on one core. The figure script is [docs/figures/make_figures.py](docs/figures/make_figures.py).

## Installation

```bash
pip install git+https://github.com/mtap-research/IsoMPD.git      # Python 3.10 or later
pip install "isompd[fit] @ git+https://github.com/mtap-research/IsoMPD.git"   # with the isotherm-model fit (SciPy)
```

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

For a table of MOFs (columns in [docs/inputs.md](docs/inputs.md)):

```bash
isompd batch examples/example_inputs.csv --model kx -T 278 298 318 -P 0.1 1 10 -o isotherms.csv
```

The functions and the commands `predict`, `batch`, and `fit` use the models trained on all 2,064 MOFs. Add `model_set="article"` (Python) or `--model-set article` (command line) for the models of the article.

## Example: screening for a vacuum-temperature swing

[examples/screening_vtsa.py](examples/screening_vtsa.py) predicts the CO2 MPDs of the 201 test MOFs of the article with the models of the article, which were trained without these MOFs, and computes the working capacity of a cycle that adsorbs at 298 K and 1 bar and desorbs at 350 K and 0.1 bar. One MPD per MOF gives both temperatures. The script compares the result with the working capacity from the TMMC MPDs:

```
$ python examples/screening_vtsa.py
201 MOFs predicted in 2.9 s
CO2 working capacity, 298 K and 1 bar to 350 K and 0.1 bar
  Spearman coefficient with the TMMC values: 0.98
  median relative error: 7%
  10 best MOFs by TMMC found among the 20 best by prediction: 10 of 10
```

## Models

Each model is trained for each gas on TMMC MPDs of MOFs of the CoRE MOF 2024 database. Two sets of trained models are distributed, with the same settings:

- `model_set="full"` (default): trained on all 2,064 MOFs of the data set. Use these models for new MOFs.
- `model_set="article"`: trained on the 1,470 training MOFs of the article. They give the test-set results of the article and are used by `examples/benchmark/reproduce_test_set.py` and the screening example.

| Model | Function | Inputs |
| --- | --- | --- |
| `kx-extended` | `isompd.predict_extended` | the four inputs of each of the three gases and five geometric descriptors |
| `kx` | `isompd.predict` | the four inputs of one gas |
| `widom-only` | `isompd.predict_widom_only` | Widom results of the three gases and five geometric descriptors (no GCMC) |
| Langmuir model (for comparison) | `isompd.langmuir_mpd` | Henry coefficient and saturation loading |

### Errors of the default models (`full`)

The default models were trained on all 2,064 MOFs, so no MOF of the data set can test them. The five-fold cross-validation over the clusters of related structures of the 2,064 MOFs, with the same settings (nested for `widom-only`), estimates their error for a new MOF. RMSRE of the isotherms between 0.05 and 100 bar against TMMC, % (CO2 / CH4 / N2):

| Model | Median, 298 K | 90th percentile, 298 K | Median, 250 K | Median, 350 K |
| --- | --- | --- | --- | --- |
| `kx-extended` | 6.4 / 4.8 / 2.3 | 14.7 / 10.9 / 6.0 | 5.2 / 5.1 / 2.6 | 6.2 / 4.3 / 2.0 |
| `kx` | 8.1 / 5.7 / 2.6 | 18.2 / 14.1 / 7.6 | 6.6 / 5.9 / 3.0 | 7.7 / 5.1 / 2.3 |
| `widom-only` | 11.2 / 8.9 / 4.8 | not computed | not computed | not computed |
| Langmuir model | 20.0 / 12.0 / 6.6 | not computed | not computed | not computed |

### Errors of the models of the article (`article`)

Median RMSRE, % (CO2 / CH4 / N2), for the 201 test MOFs against TMMC at 298 K and for 20 test MOFs against GCMC at 250, 298, and 350 K (pooled). `examples/benchmark/reproduce_test_set.py` reproduces the test-set values.

| Model | Test set, 298 K | Against GCMC, 20 test MOFs |
| --- | --- | --- |
| `kx-extended` | 5.7 / 4.9 / 2.2 | 6.2 / 5.7 / 3.1 |
| `kx` | 6.9 / 5.6 / 2.6 | 7.4 / 6.6 / 4.1 |
| `widom-only` | 10.1 / 9.3 / 5.1 | 11.9 / 11.4 / 6.7 |
| Langmuir model | 17.3 / 12.5 / 6.8 | 14.8 / 9.3 / 7.2 |

Do not evaluate the default models on the test MOFs or on the 20 GCMC MOFs: these MOFs were part of their training data. More errors (other temperatures, 90th percentiles, mean absolute errors) are in [docs/model_card.md](docs/model_card.md).

## Limits

- Single components in rigid MOFs without open metal sites, with the generic force field of the training data.
- 250 to 350 K, 0.05 to 100 bar. At low temperature and high pressure, check `mpd.edge_probability(T, P)`.
- Each prediction reports its distance to the training MOFs in `mpd.info["distance"]` and warns beyond the 99th percentile.
- For one selected MOF, GCMC followed by an isotherm fit is more accurate. IsoMPD is meant for screening.

## Process simulators

`isompd fit` fits a one- or two-site extended Langmuir model to the predicted isotherms and writes its parameters for Aspen Adsorption, gPROMS, and MATLAB. See [docs/process_simulators.md](docs/process_simulators.md).

## Repository

| Folder | Contents |
| --- | --- |
| `src/isompd/` | package and the two sets of trained models, `full` and `article` (NumPy arrays, no pickle files) |
| `examples/` | quick start, screening example, RASPA templates, test set of the article |
| `docs/` | inputs, model card, process simulators, figures |
| `training/` | script that trains the models (needs scikit-learn) |
| `analysis/` | evaluation chain of the article (`pipeline/`) and one folder per study (`studies/`), with the tables behind the figures and tables of the article |
| `tests/` | pytest |

The simulation data are on the branches `derived-data` (approximately 40 MB) and `delivered-data` (approximately 430 MB), which are not merged into `main`.

## Citation

Thong Siah, Muhammad Hassan, and Yongchul G. Chung, "IsoMPD: Predicting Macrostate Probability Distributions of Gas Adsorption in Metal-Organic Frameworks", manuscript in preparation (2026). See `CITATION.cff`.

## License

Code and trained models: MIT License, see [LICENSE](LICENSE). Data on the branches `derived-data` and `delivered-data`: CC BY 4.0, see the LICENSE file of each branch.
