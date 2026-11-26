<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo/isompd_logo_dark.svg">
    <img src="docs/logo/isompd_logo.svg" alt="IsoMPD" width="520">
  </picture>
</p>

IsoMPD predicts the macrostate probability distribution (MPD) of CO2, CH4, or N2 in a metal-organic framework (MOF) from four numbers that two short molecular simulations give: the Henry coefficient and the adsorption energy at infinite dilution from a Widom insertion, and the loading and the energy per molecule at saturation from one grand canonical Monte Carlo (GCMC) simulation. One predicted MPD gives the adsorption isotherm at any pressure and, with the predicted macrostate energies, at other temperatures.

The package contains the trained models, the code that turns an MPD into isotherms, a fit of isotherm models with export to process simulators, a command-line tool for single MOFs and for tables of MOFs, and the script that trained the models. Predictions need only NumPy; the isotherm-model fit also needs SciPy.

> **Status.** Version 0.5.0. The article that describes the models is in preparation. The errors quoted below are those of the article for its test set and are reproduced by `examples/benchmark/reproduce_test_set.py`.

## Installation

```bash
pip install git+https://github.com/mtap-research/IsoMPD.git
```

or, from a clone of the repository, `pip install .` Python 3.10 or later; tested with Python 3.11 to 3.13.

## Quick start

```python
import isompd

mpd = isompd.predict(
    "CO2",
    henry=1.07089e-3,     # Henry coefficient at 298 K, mol/(kg Pa)       (Widom insertion)
    u_widom=-4781.5,      # adsorption energy at infinite dilution, K     (Widom insertion)
    n_sat=107.88,         # saturation loading, molecules per cell        (GCMC at 273 K, 100 bar)
    u_sat=-4232.8,        # energy per molecule at saturation, K          (same GCMC run)
    cell_mass=16.89791,   # mass of the simulation cell, kg/mol
)

mpd.uptake(298.0, [0.1, 1.0, 10.0])    # mol/kg at 298 K: 2.703, 3.938, 4.944
mpd.uptake(318.0, [0.1, 1.0, 10.0])    # mol/kg at 318 K: 1.737, 3.429, 4.584
mpd.lnpi                               # ln Pi(N) at 298 K and 0.1 bar, N = 0 to N_max
mpd.energy                             # mean energy of macrostate N relative to N = 0, K
```

The same from the command line:

```bash
isompd predict --gas CO2 --henry 1.07089e-3 --u-widom -4781.5 --n-sat 107.88 --u-sat -4232.8 \
               --cell-mass 16.89791 -T 278 298 318 -P 0.1 1 10
```

For a table of MOFs (one row per MOF, columns in [docs/inputs.md](docs/inputs.md)):

```bash
isompd batch examples/example_inputs.csv --model kx -T 278 298 318 -P 0.1 1 10 -o isotherms.csv
```

`examples/quickstart.py` shows the working capacity, the comparison with the Langmuir model, and the check of the high-pressure limit.

## Isotherm models for process simulators

A process simulator takes an isotherm model, not an MPD. `isompd fit` fits an extended Langmuir model with one or two sites to the predicted isotherms at 278, 298, and 318 K and writes its parameters for Aspen Adsorption, gPROMS, and MATLAB:

```bash
pip install "isompd[fit]"
isompd fit examples/example_inputs.csv --model kx --gases CO2 N2 -o isotherm_models
```

For each MOF this writes the isotherm parameters IP1, IP2, ... of Aspen Adsorption in its base units, a parameter section and the equilibrium equations in the gPROMS language, a MATLAB script, and a JSON file in SI units. The exported files were not tested inside Aspen Adsorption or gPROMS; each states the equation that its numbers belong to. See [docs/process_simulators.md](docs/process_simulators.md).

## Inputs

| Input | Symbol | Unit | Source |
| --- | --- | --- | --- |
| Henry coefficient at 298 K | $K_\mathrm{H}$ | mol/(kg Pa) | Widom insertion in the empty framework |
| Adsorption energy at infinite dilution | $U_\mathrm{W}$ | K | same Widom insertion |
| Saturation loading | $N_\mathrm{sat}$ | molecules per simulation cell | GCMC at 273 K and 100 bar |
| Energy per molecule at saturation | $U_\mathrm{sat}$ | K | same GCMC run: (host-adsorbate + adsorbate-adsorbate energy) / $\langle N \rangle$ |
| Mass of the simulation cell | $M$ | kg per mole of cells | structure |

$K(0) = K_\mathrm{H} P_0 M$ and $N_\mathrm{sat}$ are quantities of the simulation cell. They enter the models per mass of the cell, so that the predictions do not depend on the size of the cell: with a cell of twice the size, the predicted isotherms of the test MOFs change by a median of 0.3% to 0.4%.

The models learned from simulations with one set of settings (force field, cutoff, simulation cell, charges). The inputs must be computed with the same settings; [docs/inputs.md](docs/inputs.md) lists them, gives RASPA input templates, and describes `isompd.raspa`, which reads the inputs from RASPA output files.

## Models

Each model is trained separately for CO2, CH4, and N2 on the reference MPDs of 1,470 MOFs from transition-matrix Monte Carlo.

| Model | Function | Inputs | Simulations for a new MOF |
| --- | --- | --- | --- |
| `kx` | `isompd.predict` | 4, of one gas | Widom insertion and saturation GCMC of that gas |
| `kx-extended` | `isompd.predict_extended` | 17: the four inputs of each of the three gases and five geometric descriptors | the same for the three gases |
| `widom-only` | `isompd.predict_widom_only` | 11: Henry coefficient and Widom energy of each of the three gases and five geometric descriptors | Widom insertions of the three gases only |

Median root-mean-square relative error (RMSRE, %) of the isotherms between 0.05 and 100 bar against the isotherms of the reference MPDs, for 201 test MOFs in 165 clusters of related structures (output of `examples/benchmark/reproduce_test_set.py`):

| Model | CO2, 250 K | 298 K | 350 K | CH4, 250 K | 298 K | 350 K | N2, 250 K | 298 K | 350 K |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `kx` | 6.3 | 6.9 | 7.0 | 5.9 | 5.6 | 5.1 | 2.9 | 2.6 | 2.3 |
| `kx-extended` | 5.3 | 5.7 | 5.4 | 5.1 | 4.9 | 4.5 | 2.5 | 2.2 | 2.0 |
| `widom-only` | 11.5 | 10.1 | 8.2 | 11.4 | 9.3 | 7.2 | 7.0 | 5.1 | 3.5 |
| Langmuir model, same $K_\mathrm{H}$ and $N_\mathrm{sat}$ | 14.7 | 17.3 | 20.0 | 12.4 | 12.5 | 13.0 | 6.9 | 6.8 | 6.3 |

Which model to use:

- `kx-extended` when CO2, CH4, and N2 are all computed for each MOF, as in a screening for CO2/N2 and CO2/CH4 separations.
- `kx` when one gas is of interest or the geometric descriptors are not available.
- `widom-only` for a first ranking of a large set of candidates. It needs no saturation simulation: a first stage predicts the saturation loading and the saturation energy of each gas from the Widom results and the geometric descriptors. Its errors at 298 K are 1.5 to 1.8 times those of `kx`; below 1 bar the two models are similar, and the difference lies at high pressure.

## How it works

The MPD, $\Pi(N)$, is the probability of finding $N$ adsorbed molecules in the simulation cell at a reference state (298 K, 0.1 bar). The package writes it through the ratio of successive probabilities,

$$K(N) = (N+1)\,\frac{\Pi(N+1)}{\Pi(N)},$$

which is the Widom insertion factor at loading $N$. Its first value is known from the Henry coefficient, $K(0) = K_\mathrm{H} P_0 M$, and it falls toward zero as the loading approaches saturation. The models are gradient-boosted regression trees that predict $\ln K$ at 13 fractional loadings between these two limits, the energy per molecule at 14 fractional loadings, and the energy variance per molecule. Their inputs are $\ln[K(0)/M]$, $\ln(N_\mathrm{max}/M)$, and the energies, none of which depends on the size of the simulation cell. The relations between the MPD, the Widom insertion, and the isotherm are exact and are kept; only the shape of $K$ between the two limits is learned.

A change of pressure multiplies $\Pi(N)$ by $(P/P_0)^N$, which is exact. A change of temperature uses the predicted macrostate energies (first order) and, with `order=2`, the predicted energy variances.

## Range of validity

The predictions reproduce the reference simulations and inherit their settings. Details are in [docs/model_card.md](docs/model_card.md).

- **Gases and frameworks.** CO2, CH4, and N2 as single components in rigid MOFs without open metal sites, with a generic force field. Structures with an element for which the force field has no parameters were not part of the training data. Mixtures are not covered.
- **Size of the simulation cell.** The inputs of the models do not depend on the size of the cell. The saturation loading of the training MOFs is below 200 molecules per simulation cell, and the package warns above this value.
- **Temperature.** 250 to 350 K with the first-order form. The reference isotherms were compared with GCMC at 278, 298, and 318 K only. With `order=2`, the article reports errors at 400 K similar to those at 298 K, against reference MPDs and not against GCMC.
- **Pressure.** The errors refer to 0.05 to 100 bar. The MPD ends at $N_\mathrm{max} = 1.1\,N_\mathrm{sat}$; at low temperature and high pressure the largest macrostate becomes populated and the uptake is underestimated. `mpd.edge_probability(T, P)` returns the probability of the largest macrostate, and `mpd.pressure_limit(T)` the pressure at which it reaches 1%.
- **Distance to the training data.** The errors grow with the distance of a MOF to the training MOFs in the space of the inputs. Each prediction of `kx` and `kx-extended` reports this distance in `mpd.info["distance"]` together with its distribution for the training MOFs, and the package warns beyond the 99th percentile. `widom-only` reports no distance.
- **Comparison with GCMC.** The inputs of `kx` cost as much as GCMC at approximately six pressures at one temperature. The accuracy of GCMC at a few pressures followed by an isotherm-model fit has not been compared with that of the models. The predicted MPD is meant for the first stage of a screening that needs isotherms at several temperatures, not for the final evaluation of a selected MOF.

## Reproducing the numbers of the article

```bash
python examples/benchmark/reproduce_test_set.py
```

The script predicts the MPDs of the 201 test MOFs from `examples/benchmark/test_set_inputs.csv`, compares the isotherms with those of the reference MPDs in `test_set_reference.npz`, and prints the table above. The model files give the same MPDs as the scikit-learn models of the article: for the 201 test MOFs and the three models, ln Π agrees within 2 × 10⁻¹³ and the macrostate energies are identical.

## Training

`training/train.py` trains all models from the data record of the article and writes the model files of `src/isompd/data/models`. It needs scikit-learn. See [training/README.md](training/README.md).

## Repository layout

```
src/isompd/          package: core.py (MPD and isotherms), models.py (the three models), trees.py (tree ensembles as arrays),
                     fit.py and export.py (isotherm models for process simulators), raspa.py (inputs from RASPA output files),
                     cli.py, data/models/*.npz (trained models)
examples/            quickstart.py, example_inputs.csv, raspa/ (input templates), benchmark/ (test set of the article)
training/            train.py, make_benchmark.py
tests/               pytest
docs/                inputs.md, process_simulators.md, model_card.md, logo/
analysis/            scripts and CSV tables behind the numbers, tables, and figures of the article (see analysis/README.md)
manuscript/          LaTeX sources and PDFs of the article and its Supporting Information (see manuscript/README.md)
```

The data of the article are kept on two branches that are not merged into `main`, so that a clone of the package stays small:
`derived-data` (reference MPDs reassembled with the Widom K(0), macrostate energies and variances, Widom inputs, clusters and
split, test-set predictions; approximately 40 MB) and `delivered-data` (the simulation results and process files delivered by
the students, unchanged; approximately 430 MB). Fetch one of them with, for example,
`git clone --single-branch --branch derived-data https://github.com/mtap-research/IsoMPD`.

## Citation

Thong Siah, Muhammad Hassan, and Yongchul G. Chung, "IsoMPD: Predicting Macrostate Probability Distributions of Gas Adsorption in Metal-Organic Frameworks", manuscript in preparation (2026). See `CITATION.cff`.

## License

The license has not been decided. Until a license file is added, all rights are reserved by the authors.
