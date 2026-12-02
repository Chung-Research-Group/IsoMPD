# RASPA 2 input templates

These templates give the two simulations that supply the inputs of one gas in one MOF. Use the force field and the settings of the training data. [docs/guides/inputs.md](../../docs/guides/inputs.md) gives these settings and the definitions of the inputs.

## Files

| File | Simulation | Gives |
| --- | --- | --- |
| `widom.input` | Widom insertion at 298 K in the empty framework | `henry`, `u_widom` |
| `saturation_gcmc.input` | GCMC at 273 K and 100 bar | `n_sat`, `u_sat`, `cell_mass` |

`saturation_gcmc.input` has the settings of the input file of the data set of the article. Lines that only control the output were removed.

`widom.input` was written from the settings in the article. It is not the file of the data set. It has 100,000 cycles and one gas, like the insertions that gave K(0) of the reference MPDs. The inputs of the models came from insertions of 10,000 cycles, with the three gases in one simulation. To get inputs of this kind, set `NumberOfCycles` to 10000. Then add one component with `WidomProbability 1.0` for each of the other two gases.

## Use

1. Replace `STRUCTURE` with the name of the CIF file, without the extension.
2. Replace `NA NB NC` with the number of unit cells in each direction. The simulation cell must span at least twice the cutoff (20 angstrom) in each direction.
3. Use the same simulation cell in the two simulations.
4. For CH4, use the molecule name `methane`. This is the name in the force-field files of the article.

The force field named `TraPPE` in these files is the force-field directory of the article. It has framework parameters from DREIDING and UFF. The adsorbates are TraPPE CO2, a rigid three-site N2 and a one-site CH4, as in [docs/guides/inputs.md](../../docs/guides/inputs.md). The force-field files and the molecule definition files are part of the data record of the article.

## Read the output files

`isompd.raspa.read_saturation` and `isompd.raspa.read_widom` read the inputs from the RASPA output files. `read_widom` was not checked against the output file of a Widom run. Compare its values with the output file once before you use it.
