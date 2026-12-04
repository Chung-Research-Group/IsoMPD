# Quick start: CO2 in one MOF

Use this example to learn the inputs, the outputs and the units of IsoMPD. `quickstart.py` predicts the MPD of CO2 in one MOF from the four inputs of the gas. From the MPD, it calculates the isotherms at three temperatures. `example_inputs.csv` gives the same kind of inputs for six MOFs, for the commands `isompd batch` and `isompd fit`.

## Source

The MOF of `quickstart.py` is the CoRE MOF 2024 structure `2019[La][nan]3[ASR]4`. The six MOFs of `example_inputs.csv` are CoRE MOF 2024 structures. All seven MOFs are in the test set of the article.

The values come from the data record of the article. The values from the Widom insertions (`henry`, `u_widom`) come from the insertions with 100,000 cycles. The models were trained with values from the insertions with 10,000 cycles. Thus the Widom-insertion values of these MOFs in [`../benchmark/test_set_inputs.csv`](../benchmark/README.md) are slightly different. The other values are the same in the two files.

## Files

| File | Contents |
| --- | --- |
| `quickstart.py` | The script. The four inputs of CO2 and the molar mass of the simulation cell are numbers in the code. |
| `example_inputs.csv` | Input table, one row for each of six MOFs. Each row gives the inputs of CO2, CH4 and N2 and the geometric descriptors. |

The arguments of `isompd.predict` in `quickstart.py`:

| Argument | Unit | Simulation |
| --- | --- | --- |
| `henry` | mol/(kg Pa) | Henry coefficient, Widom insertion at 298 K |
| `u_widom` | K | Adsorption energy at infinite dilution, from the same Widom insertion |
| `n_sat` | molecules per simulation cell | Saturation loading, GCMC at 273 K and 100 bar |
| `u_sat` | K | Energy per molecule at saturation, from the same GCMC simulation |
| `cell_mass` | kg/mol | Mass of one mole of simulation cells |

The columns of `example_inputs.csv`. `<gas>` is `CO2`, `CH4` or `N2`.

| Column | Unit | Contents |
| --- | --- | --- |
| `name` | | CoRE MOF 2024 identifier |
| `cell_mass` | kg/mol | Mass of one mole of simulation cells |
| `pld`, `lcd` | angstrom | Pore-limiting diameter and largest-cavity diameter |
| `asa` | m2/g | Accessible surface area |
| `void_fraction` | dimensionless | Void fraction |
| `density` | g/cm3 | Density of the framework |
| `<gas>_henry` | mol/(kg Pa) | Henry coefficient, Widom insertion at 298 K |
| `<gas>_u_widom` | K | Adsorption energy at infinite dilution |
| `<gas>_n_max` | molecules per simulation cell | Largest macrostate, floor(1.1 N_sat) with a lower limit of 4. The table gives `n_max` in place of `n_sat`. |
| `<gas>_u_sat` | K | Energy per molecule at saturation. The cell is empty when the simulation cell holds fewer than one molecule at saturation. |

The MOF `0000[Co][nan]2[ASR]2` has empty `CH4_u_sat` and `N2_u_sat` cells. For the definitions of the inputs, see [docs/guides/inputs.md](../../docs/guides/inputs.md).

## Run

From the repository root:

```sh
python examples/quickstart/quickstart.py
```

The script prints these values for CO2:

- The maximum macrostate N_max.
- The distance of the MOF to the training data, and the distance that 99% of the training MOFs do not exceed.
- The uptake in mol/kg at 278, 298 and 318 K and at six pressures from 0.1 to 50 bar.
- The working capacity between 1 and 0.1 bar at 298 K, in mol/kg.
- The uptake of the Langmuir model at 298 K. This model has the same Henry coefficient and saturation loading.
- The probability of the maximum macrostate at 298 K and 100 bar.

To calculate the isotherms of the six MOFs in the table:

```sh
isompd batch examples/quickstart/example_inputs.csv --model kx -T 278 298 318 -P 0.1 1 10 -o isotherms.csv
```

The command writes `isotherms.csv`, with one row for each MOF, gas, temperature and pressure. The columns are:

- `name`, `gas`, `model`.
- `T_K` (temperature, K) and `P_bar` (fugacity, bar).
- `uptake_mol_kg` (absolute uptake, mol/kg).
- `edge_probability` (probability of the maximum macrostate).
- `distance` (distance to the training data).
- `far_from_training_data` (1 if the distance is above the 99th percentile of the training MOFs, else 0).

The model `widom-only` gives no distance, and these two columns are then empty.

The models `kx-extended` and `widom-only` also use the geometric descriptors and the inputs of the three gases. Add `--model-set article` to use the models of the article.

To fit an extended Langmuir model to the predicted isotherms of each MOF (this command needs `python -m pip install ".[fit]"`):

```sh
isompd fit examples/quickstart/example_inputs.csv --model kx --gases CO2 N2 -o isotherm_models
```

The command writes the parameter files for Aspen Adsorption, gPROMS and MATLAB, a JSON file for each MOF and `fit_summary.csv` into the folder `isotherm_models`. For the file formats, see [docs/guides/process-simulators.md](../../docs/guides/process-simulators.md).

## Notes

**Model set.** The script and the commands use the default models (`full`). These models were trained on all 2,064 MOFs, these seven MOFs included. Thus this example shows how to use the package. It does not test the models. For the errors on the test set, see [benchmark](../benchmark/README.md).

**Maximum macrostate.** The MPD has no macrostates above N_max. If the probability of the maximum macrostate is above approximately 0.01, the predicted uptake is too low.

**Distance to the training data.** The package gives a warning when the distance is above the 99th percentile of the training MOFs. `isompd batch` writes the column `far_from_training_data` in place of the warning.
