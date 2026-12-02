# Examples

Each folder holds one example. The README of each folder gives the source of the data, the files with their columns and units, and the commands.

Install IsoMPD with `python -m pip install .`. The command `isompd fit` also needs SciPy: install it with `python -m pip install ".[fit]"`. Run the commands from the repository root. The scripts print their results and write no files. The commands `isompd batch` and `isompd fit` write their output files in the current directory.

The data of the examples are for MOFs of the test set of the article. Two sets of trained models are distributed:

- `full` (default): trained on all 2,064 MOFs, the test MOFs included. Use these models for new MOFs.
- `article`: trained on the 1,470 training MOFs of the article. Use these models to reproduce the results for the 201 test MOFs.

| Folder | What it shows | Models and model set | Used by |
| --- | --- | --- | --- |
| [quickstart](quickstart/README.md) | The MPD and the isotherms of CO2 in one MOF from the four inputs of the gas. `example_inputs.csv` is an input table of six MOFs for `isompd batch` and `isompd fit`. | `kx` and the Langmuir model; `full` | `tests/test_cli.py` (`isompd batch`), `tests/test_fit_export.py` (`isompd fit`) |
| [screening_vtsa](screening_vtsa/README.md) | The CO2 working capacity of the 201 test MOFs in a vacuum-temperature swing, from 298 K and 1 bar to 350 K and 0.1 bar. The script compares it with the reference (TMMC) values. | `kx-extended`; `article` | No test. The script reads the files of `benchmark`. |
| [benchmark](benchmark/README.md) | The median RMSRE of the isotherms of the 201 test MOFs at 250, 298 and 350 K against the reference (TMMC) MPDs. The script compares the values at 298 K with Table 1 of the article. | `kx`, `kx-extended`, `widom-only` and the Langmuir model; `article` | The test workflow (`.github/workflows/tests.yml`), `tests/test_models.py`, `tests/test_fit_export.py`, `training/make_expected.py`, `tools/make_figures.py`. `training/make_benchmark.py` writes the data files. |
| [raspa](raspa/README.md) | RASPA 2 input templates for the Widom insertion and the saturation GCMC simulation that give the inputs of a gas | All models (inputs) | [docs/guides/inputs.md](../docs/guides/inputs.md) |

The tests, the test workflow and the scripts in `training/` and `tools/` read or write these files by their paths. Do not move or rename a folder or a data file.

For the inputs and their units, see [docs/guides/inputs.md](../docs/guides/inputs.md). For the errors of the models, see [docs/model-card.md](../docs/model-card.md). [docs/README.md](../docs/README.md) lists all documents.
