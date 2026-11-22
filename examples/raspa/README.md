# RASPA 2 input templates

Replace `STRUCTURE` with the name of the CIF file (without extension) and `NA NB NC` with the number of unit cells, chosen so that the simulation cell spans at least twice the cutoff (20 angstrom) in each direction. The two simulations must use the same simulation cell. For CH4 the molecule name in the force-field files of the article is `methane`.

| File | Simulation | Gives |
| --- | --- | --- |
| `saturation_gcmc.input` | GCMC at 273 K and 100 bar | `n_sat`, `u_sat`, `cell_mass` |
| `widom.input` | Widom insertion at 298 K in the empty framework | `henry`, `u_widom` |

`saturation_gcmc.input` has the settings of the input file of the data set of the article (lines that only control output were removed). `widom.input` was written from the settings stated in the article (298 K, 100,000 cycles); it is not the file that was used for the data set.

The force field named `TraPPE` in these files is the force-field directory of the article (framework parameters from DREIDING and UFF, adsorbates from TraPPE; see `docs/inputs.md`). The force-field and molecule definition files are part of the data record of the article.

`isompd.raspa.read_saturation` and `isompd.raspa.read_widom` read the inputs from the output files.
