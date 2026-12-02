# Inputs

## The four numbers of a gas

| Quantity | Argument | Unit | Definition |
| --- | --- | --- | --- |
| Henry coefficient | `henry` | mol/(kg Pa) | From a Widom insertion in the empty framework at 298 K. |
| Adsorption energy at infinite dilution | `u_widom` | K | Boltzmann-weighted mean energy of one molecule in the framework, from the same Widom insertion (RASPA: `<U_gh>_1-<U_h>_0`). |
| Saturation loading | `n_sat` | molecules per simulation cell | Mean number of molecules in a GCMC simulation at 273 K and 100 bar. |
| Energy per molecule at saturation | `u_sat` | K | (Mean host-adsorbate energy + mean adsorbate-adsorbate energy) / mean number of molecules, from the same GCMC simulation. Not defined, and not needed, when the cell holds fewer than one molecule. |

and one property of the structure:

| Quantity | Argument | Unit | Definition |
| --- | --- | --- | --- |
| Mass of the simulation cell | `cell_mass` | kg/mol | Molar mass of the framework atoms in the unit cell (g/mol) times the number of unit cells in the simulation cell, divided by 1000. RASPA prints it as `Framework Mass` in g/mol. |

Energies are in kelvin, that is, divided by the Boltzmann constant, as RASPA prints them. Pressures are fugacities.

Instead of `henry`, the value `lnk0` = ln(K_H P0 M) with P0 = 10^4 Pa can be given. Instead of `n_sat`, the largest macrostate `n_max` can be given; the package uses N_max = floor(1.1 N_sat), with a lower limit of 4.

## Geometric descriptors (models `kx-extended` and `widom-only`)

| Descriptor | Argument | Unit |
| --- | --- | --- |
| Pore-limiting diameter | `pld` | angstrom |
| Largest-cavity diameter | `lcd` | angstrom |
| Accessible surface area | `asa` | m2/g |
| Void fraction | `void_fraction` | - |
| Density | `density` | g/cm3 |

The training values are those tabulated in the CoRE MOF 2024 database. For other structures, compute them in the same way as that database does.

## Simulation settings of the training data

The models reproduce simulations with the settings below. Inputs from other settings (another force field, cutoff, or charge scheme) are outside the tested range.

- Rigid framework; structures of the CoRE MOF 2024 database (all solvent removed), without open metal sites.
- Lennard-Jones parameters of the framework: DREIDING for N, O, C, H, S, F, B, Al, Si, P, Cl, Ca, Zn, and Fe, and UFF for the other elements. Lorentz-Berthelot mixing rules. Cutoff of 10 angstrom with analytical tail corrections.
- Framework charges: PACMAN charges of the CoRE MOF 2024 structure files. Ewald summation.
- Adsorbates: TraPPE CO2; N2 with Lennard-Jones sites of 36.0 K and 3.31 angstrom on the atoms and charges of -0.4048 e on the atoms and +0.8096 e at the center of mass; CH4 as one Lennard-Jones site of 158.5 K and 3.72 angstrom. All rigid.
- Simulation cell: a supercell that spans at least twice the cutoff in each direction. The saturation loading and K(0) refer to this cell and enter the models per mass of the cell, so that the predictions do not depend on its size. `cell_mass` must be the mass of the cell of the simulations that gave the inputs.
- Widom insertion: 298 K, 10,000 cycles, with the three gases in one simulation. The models were trained with inputs from insertions of this length; the reference MPDs take K(0) from insertions with 100,000 cycles.
- Saturation GCMC: 273 K, 100 bar, 10,000 initialization and 20,000 production cycles, fugacity coefficient of one.
- Software: RASPA 2.

`examples/raspa/` has input templates for the two simulations.

## Reading RASPA output files

```python
from isompd import raspa

sat = raspa.read_saturation("Output/System_0/output_MOF_2.2.2_273.000000_1e+07.data")
# {'gas': 'CO2', 'n_sat': 118.3297, 'u_sat': -3008.195, 'cell_mass': 32.4291}

wid = raspa.read_widom("Output/System_0/output_MOF_2.2.2_298.000000_0.data")
# {'CO2': {'henry': ..., 'henry_error': ..., 'u_widom': ..., 'cell_mass': ...}}
```

`read_saturation` was checked against an output file of the data set. In `read_widom`, the pattern of the energy line follows the RASPA 2 source code and has not been checked against an output file of a Widom run; compare its values with the output file once before use.

## Input table for `isompd batch`

A CSV file with one row per MOF. Columns:

| Column | Needed by |
| --- | --- |
| `name` | optional label |
| `cell_mass` | all models |
| `<gas>_henry` (or `<gas>_lnk0`), `<gas>_u_widom` | all models, for each gas that is predicted; `kx-extended` and `widom-only` need the three gases |
| `<gas>_n_sat` (or `<gas>_n_max`), `<gas>_u_sat` | `kx`, `kx-extended` |
| `pld`, `lcd`, `asa`, `void_fraction`, `density` | `kx-extended`, `widom-only` |

`<gas>` is `CO2`, `CH4`, or `N2`. The models `kx-extended` and `widom-only` need the columns of the three gases; `widom-only` needs no saturation columns. An empty `<gas>_u_sat` cell is allowed when the cell holds fewer than one molecule at saturation. `examples/example_inputs.csv` is an example.

The output has one row per MOF, gas, temperature, and pressure, with the uptake in mol/kg, the probability of the largest macrostate, and the distance to the training data.
