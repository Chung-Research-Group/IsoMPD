# Inputs

The models `kx` and `kx-extended` take four simulation results for each gas and the mass of the simulation cell. A Widom insertion at 298 K and a GCMC simulation at 273 K and 100 bar give the four results. `kx-extended` and `widom-only` also take five geometric descriptors. `widom-only` needs no GCMC simulation.

## Inputs of one gas

| Quantity | Argument | Unit | Source and definition |
| --- | --- | --- | --- |
| Henry coefficient | `henry` | mol/(kg Pa) | Widom insertion in the empty framework at 298 K. |
| Adsorption energy at infinite dilution | `u_widom` | K | Same Widom insertion. Boltzmann-weighted mean energy of one molecule in the framework (RASPA: `<U_gh>_1-<U_h>_0`). |
| Saturation loading | `n_sat` | molecules per simulation cell | GCMC simulation at 273 K and 100 bar. Mean number of molecules. |
| Energy per molecule at saturation | `u_sat` | K | Same GCMC simulation. (Mean host-adsorbate energy + mean adsorbate-adsorbate energy) / mean number of molecules. |

The inputs also include one property of the MOF:

| Quantity | Argument | Unit | Definition |
| --- | --- | --- | --- |
| Mass of the simulation cell | `cell_mass` | kg/mol | Molar mass of the framework atoms in the unit cell (g/mol) times the number of unit cells in the simulation cell, divided by 1000. RASPA prints this mass in g/mol as `Framework Mass`. |

- Energies are in kelvin, that is, divided by the Boltzmann constant, as RASPA prints them.
- Pressures are fugacities.
- `u_sat` is not defined, and not necessary, when the simulation cell holds fewer than one molecule.
- Instead of `henry`, you can give `lnk0` = ln(`henry` × P0 × `cell_mass`), with P0 = 10^4 Pa.
- Instead of `n_sat`, you can give the largest macrostate `n_max`. From `n_sat`, the package calculates N_max = floor(1.1 N_sat), with a lower limit of 4.

## Geometric descriptors

The models `kx-extended` and `widom-only` also need five geometric descriptors of the MOF.

| Descriptor | Argument | Unit |
| --- | --- | --- |
| Pore-limiting diameter | `pld` | angstrom |
| Largest-cavity diameter | `lcd` | angstrom |
| Accessible surface area | `asa` | m2/g |
| Void fraction | `void_fraction` | - |
| Density | `density` | g/cm3 |

The training values are those of the CoRE MOF 2024 database. For other MOFs, calculate the descriptors with the method of that database.

## Simulation settings

The models reproduce simulations with the settings below. Inputs from other settings (another force field, cutoff, or charge scheme) are outside the tested range.

| Setting | Value |
| --- | --- |
| Framework | Rigid. Structures of the CoRE MOF 2024 database (all solvent removed), without open metal sites. |
| Lennard-Jones parameters of the framework | DREIDING for N, O, C, H, S, F, B, Al, Si, P, Cl, Ca, Zn, and Fe. UFF for the other elements. Lorentz-Berthelot mixing rules. |
| Lennard-Jones cutoff | 10 angstrom, with analytical tail corrections. |
| Framework charges | PACMAN charges of the CoRE MOF 2024 structure files. |
| Electrostatic interactions | Ewald summation. |
| CO2 | TraPPE. Rigid. |
| N2 | Rigid. Lennard-Jones sites of 36.0 K and 3.31 angstrom on the atoms. Charges of -0.4048 e on the atoms and +0.8096 e at the center of mass. |
| CH4 | One Lennard-Jones site of 158.5 K and 3.72 angstrom. |
| Simulation cell | Supercell that spans at least twice the cutoff in each direction. |
| Widom insertion | 298 K, 10,000 cycles, the three gases in one simulation. |
| Saturation GCMC | 273 K, 100 bar, 10,000 initialization and 20,000 production cycles, fugacity coefficient of one. |
| Software | RASPA 2. |

- The saturation loading and K(0) = exp(`lnk0`) refer to the simulation cell. The models take them per mass of the cell. The predictions thus do not depend on the size of the cell, except where N_max is set to 4 or `u_sat` is not defined.
- Set `cell_mass` to the mass of the cell of the simulations that gave the inputs.
- Use the same simulation cell for all simulations of a MOF.
- The models were trained with inputs from Widom insertions of 10,000 cycles. The reference MPDs take K(0) from insertions of 100,000 cycles.

The folder [examples/raspa](../../examples/raspa/README.md) has RASPA 2 input templates for the Widom insertion and the saturation GCMC simulation.

## Read the RASPA output files

```python
from isompd import raspa

sat = raspa.read_saturation("Output/System_0/output_MOF_2.2.2_273.000000_1e+07.data")
# {'gas': 'CO2', 'n_sat': 118.3297, 'u_sat': -3008.195, 'cell_mass': 32.4291}

wid = raspa.read_widom("Output/System_0/output_MOF_2.2.2_298.000000_0.data")
# {'CO2': {'henry': ..., 'henry_error': ..., 'u_widom': ..., 'cell_mass': ...}}
```

- `read_saturation` reads one gas. It returns `u_sat` = `None` when the simulation cell holds fewer than one molecule.
- `read_widom` reads all gases of the file. `henry_error` is the uncertainty of `henry` that RASPA prints.
- Both functions stop with an error when the simulation did not finish or a value is missing.
- A test compares `read_saturation` with an output file of the data set.
- The pattern of the energy line in `read_widom` follows the RASPA 2 source code. It has no check against an output file of a Widom run. Before you use `read_widom`, compare its values with one output file.

## Input table

`isompd batch` and `isompd fit` read a CSV file with one row per MOF. `<gas>` is `CO2`, `CH4`, or `N2`.

| Column | Needed by |
| --- | --- |
| `name` | optional label |
| `cell_mass` | all models |
| `<gas>_henry` (or `<gas>_lnk0`), `<gas>_u_widom` | all models |
| `<gas>_n_sat` (or `<gas>_n_max`), `<gas>_u_sat` | `kx`, `kx-extended` |
| `pld`, `lcd`, `asa`, `void_fraction`, `density` | `kx-extended`, `widom-only` |

- `kx` needs the columns of each gas that it predicts (option `--gases`).
- `kx-extended` and `widom-only` need the columns of the three gases.
- `widom-only` needs no saturation columns.
- An empty `<gas>_u_sat` entry is allowed when the simulation cell holds fewer than one molecule at saturation.

The file [example_inputs.csv](../../examples/quickstart/example_inputs.csv) is an example with `<gas>_n_max` columns.

```bash
isompd batch examples/quickstart/example_inputs.csv --model kx -T 278 298 318 -P 0.1 1 10 -o isotherms.csv
```

The output has one row for each MOF, gas, temperature, and pressure.

| Column | Content |
| --- | --- |
| `name`, `gas`, `model` | MOF, gas, and model |
| `T_K`, `P_bar` | temperature in K and pressure (fugacity) in bar |
| `uptake_mol_kg` | absolute loading in mol/kg |
| `edge_probability` | probability of the largest macrostate |
| `distance` | distance to the training data |
| `far_from_training_data` | 1 when the MOF is far from the training data |

The [model card](../model-card.md) explains the distance to the training data.
