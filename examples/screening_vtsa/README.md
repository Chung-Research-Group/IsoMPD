# Screening for a vacuum-temperature swing

This example ranks the 201 test MOFs of the article by the CO2 working capacity of a vacuum-temperature swing. The cycle adsorbs CO2 at 298 K and 1 bar and desorbs it at 350 K and 0.1 bar. An isotherm at one temperature cannot describe this cycle. One predicted MPD for each MOF gives the uptake at the two temperatures.

## Source

The script reads the inputs and the reference isotherms of the test MOFs from [`../benchmark`](../benchmark/README.md). It uses the `kx-extended` models of the article (`model_set="article"`). These models were trained on the 1,470 training MOFs, without the test MOFs.

The article evaluates working capacities at 298 K only. It gives no values for this cycle.

## Files

| File | Contents | Columns and units |
| --- | --- | --- |
| `screening_vtsa.py` | The script | |
| `../benchmark/test_set_inputs.csv` | Inputs of the 201 test MOFs, one row for each MOF | See [benchmark](../benchmark/README.md). The script uses `name`, `cell_mass` (kg/mol), the descriptors and the inputs of the three gases. |
| `../benchmark/test_set_reference.npz` | Isotherms of the reference (TMMC) MPDs at 250, 298 and 350 K | See [benchmark](../benchmark/README.md). The script uses `pressures_bar`, `temperatures_K` and `loading_CO2` (molecules per simulation cell). |

## Run

From the repository root:

```sh
python examples/screening_vtsa/screening_vtsa.py
```

The script prints:

- The number of MOFs and the time of the predictions, in seconds.
- The Spearman rank correlation coefficient between the predicted and the reference working capacities.
- The median relative error of the predicted working capacities, in percent.
- How many of the 10 MOFs with the highest reference working capacity are among the 20 MOFs with the highest predicted working capacity.
- The five MOFs with the highest predicted working capacity, with the predicted and the reference values in mol/kg.

## Notes

**Working capacity.** The working capacity is the uptake at 298 K and 1 bar minus the uptake at 350 K and 0.1 bar, in mol/kg. The predicted uptakes use the first-order temperature extrapolation (the default of `uptake`).

**Reference values.** The script interpolates the reference isotherms at 298 and 350 K linearly in ln P, at 1 and 0.1 bar. It divides the loadings by `cell_mass` to get mol/kg.

**Higher desorption temperatures.** The models were evaluated between 250 and 350 K. Above 350 K, use the second-order extrapolation, `mpd.uptake(T, P, order=2)`. The article tested this form at 400 K against the reference MPDs, but not against GCMC.

**Other MOFs.** For MOFs that are not in the data set, use the default models (`full`). These models were trained on all 2,064 MOFs.
