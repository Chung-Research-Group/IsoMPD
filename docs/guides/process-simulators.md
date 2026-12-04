# Isotherm models for process simulators

A process simulator takes an isotherm model with parameters, not an MPD or an isotherm table. `isompd.fit` fits an extended Langmuir model to the isotherms of the predicted MPDs. `isompd.export` writes its parameters for Aspen Adsorption, gPROMS, and MATLAB.

The dual-site parameters for Aspen Adsorption were tested in Aspen Adsorption V14 (see [Aspen Adsorption](#aspen-adsorption)). The single-site form for Aspen Adsorption and the gPROMS file were not tested. Each file states the equation of its parameters. Before use, compare this equation with the documentation of your simulator version.

## Fitted model

The fit uses a Langmuir model with one or two sites for each gas, at several temperatures:

$$q(P,T) = \sum_{k=1}^{n} \frac{q_{\mathrm{s},k}\,b_k(T)\,P}{1 + b_k(T)\,P}, \qquad b_k(T) = b_k(T_\mathrm{ref})\exp\left[-\frac{\Delta H}{R}\left(\frac{1}{T}-\frac{1}{T_\mathrm{ref}}\right)\right]$$

The first gas (CO2 by default) sets the number of sites and the saturation capacities. The other gases use these capacities. The fits thus form an extended Langmuir model for mixtures:

$$q_i = \sum_k \frac{q_{\mathrm{s},k}\,b_{k,i}\,p_i}{1 + \sum_j b_{k,j}\,p_j}$$

| Parameter | Meaning | Unit in the package |
| --- | --- | --- |
| `qs` | saturation capacity of each site, common to all gases | mol/kg |
| `b_ref[gas]` | affinity of each site at the reference temperature | 1/Pa |
| `dH[gas]` | heat of adsorption, one value per gas for both sites | J/mol (negative) |
| `T_ref` | reference temperature, the first temperature of the fit | K |

The fit follows the isotherm-fitting procedure of the article:

1. The package calculates the isotherms at 278, 298, and 318 K at 50 pressures from 10^-5 to 100 bar (default).
2. It fits the single-site and the dual-site model at the reference temperature. It keeps the model with the smaller root-mean-square error.
3. For each other temperature, it fits one factor that scales the pressure, with the same weighting.
4. It fits the heat of adsorption to these factors.
5. It fits the parameters again to all isotherms, with the pressures multiplied by these factors.

### Weighting

- `weighting="relative"` (default) multiplies each residual by the mean loading divided by the loading, in every step of the fit. The low-pressure region thus counts.
- `weighting="uniform"` fits the loadings themselves. The high loadings then set the fit.

The article compares the fits to the MPDs of the `kx` model with the fits to the reference MPDs (201 test MOFs, 298 K). The median differences are:

- Henry coefficients of the fitted models: 0.9% to 1.3% with the relative weighting.
- Heats of adsorption: 0.03 to 0.11 kJ/mol with the relative weighting.
- CO2 working capacities (1 to 0.1 bar and 5 to 1 bar): 10% to 13% with either weighting.
- Competitive selectivities at 0.1 and 1 bar (15% CO2 in N2, equimolar CO2/CH4): 2% to 5% (relative weighting), 16% to 21% (uniform weighting).
- Competitive selectivities at 5 and 10 bar: 4% to 12% with the relative weighting. The largest differences are those of CO2/CH4 at 10 bar.

Use the relative weighting when selectivities are important.

## Fit in Python

The fit needs SciPy. Install the package with the `fit` extra:

```bash
pip install "isompd[fit] @ git+https://github.com/Chung-Research-Group/IsoMPD.git"
```

```python
import isompd
from isompd import fit, export

mpds = isompd.predict_extended(inputs, geometry, cell_mass)        # or isompd.predict for each gas
model = fit.fit_extended_langmuir({g: mpds[g] for g in ("CO2", "N2")})

model.n_sites, model.qs, model.b_ref["CO2"], model.dH["CO2"]
model.mixture({"CO2": 0.15, "N2": 0.85}, T=298.0)                  # loadings in mol/kg, partial pressures in bar
model.info["fit"]                                                  # deviation of the fit from the isotherms

export.write(model, "isotherm_models", name="my_mof", formats=["json", "aspen", "gproms", "matlab"])
```

`inputs` holds the four inputs of each gas, and `geometry` holds the five geometric descriptors. [Inputs](inputs.md) defines them and `cell_mass`.

## Fit from the command line

```bash
isompd fit examples/quickstart/example_inputs.csv --model kx --gases CO2 N2 -o isotherm_models
```

The input table has one row per MOF. [Inputs](inputs.md) gives its columns.

| Python argument | Command-line option | Default | Use |
| --- | --- | --- | --- |
| `temperatures` | `-T` | 278 298 318 | Temperatures of the fitted isotherms in K. The first is `T_ref`. |
| `weighting` | `--weighting` | `relative` | `relative` or `uniform`. |
| `n_sites` | `--sites` | set by the fit | Number of sites, 1 or 2. |
| `ordered` | `--ordered` | off | Site 1 is the stronger site of the first gas. For the other gases, b1 >= b2. |
| `first` | first gas of `--gases` | CO2 | Gas that sets the sites and the saturation capacities. |
| `formats` (of `export.write`) | `--format` | all four | `json`, `aspen`, `gproms`, `matlab`. |
| - | `--model` | `kx` | Model that predicts the MPDs. |
| - | `--model-set` | `full` | Set of trained models, `full` or `article`. |
| - | `-o` | `isotherm_models` | Output folder. |

The command writes these files to the output folder. `export.write` writes the first four.

| File | Content |
| --- | --- |
| `<name>.json` | All parameters in SI units, the equations, and the Aspen Adsorption parameters. |
| `<name>_aspen.txt` | Parameters for Aspen Adsorption. |
| `<name>_gproms.txt` | Parameters and equations for gPROMS. |
| `<name>.m` | MATLAB script. |
| `fit_summary.csv` | One row per MOF: the parameters and, for each gas, the median deviation of the fitted model from the isotherms. Affinities are in 1/bar and heats of adsorption in kJ/mol. |

- `<name>` is the `name` column with `_` in place of characters other than letters and digits. A name that does not start with a letter gets the prefix `mof_`.
- A large deviation in `fit_summary.csv` means that the Langmuir form does not describe that isotherm. This occurs mostly for a weakly adsorbing gas that takes the saturation capacities of CO2.
- The column `note` of `fit_summary.csv` reports a failed fit or a gas with a large deviation.

## Aspen Adsorption

The file `<name>_aspen.txt` has one row of isotherm parameters IP1, IP2, ... for each component. The units are the base units of Aspen Adsorption: loading in kmol/kg, partial pressure in bar, temperature in K. The file also gives the heat of adsorption in kJ/mol for the energy balance.

A dual-site fit uses the form **Dual-Site Langmuir 2** of Aspen Adsorption V14, with eight parameters per component:

```
w_i = q1 b1_i P_i / (1 + sum_k b1_k P_k) + q2 b2_i P_i / (1 + sum_k b2_k P_k)
q1 = IP1,  q2 = IP5          (IP2 = IP6 = 0: the saturation capacities do not depend on temperature)
b1_i = IP3_i exp(IP4_i/Ts),  b2_i = IP7_i exp(IP8_i/Ts)
```

with IP1 = qs1/1000, IP3 = b0_1 in 1/bar, IP4 = -dH/R, IP5 = qs2/1000, IP7 = b0_2 in 1/bar, IP8 = -dH/R, where b0 = b_ref exp[dH/(R T_ref)].

This form was tested in Aspen Adsorption V14 for one MOF of `examples/quickstart/example_inputs.csv`, `0000[Co][dia]3[ASR]1`, with the default `full` models and relative weighting. The equilibrium loadings of a 15/85 CO2/N2 mixture in Aspen Adsorption agreed with those of the fitted model at 278 K and 0.1 bar, 298 K and 1 bar, and 318 K and 5 bar. Breakthrough simulations of this mixture ran to completion at these states with an isothermal bed and at 298 K and 1 bar with an adiabatic bed.

A single-site fit uses the form **Extended Langmuir 2**:

```
w_i = IP1_i exp(IP2_i/Ts) P_i / (1 + sum_k IP3_k exp(IP4_k/Ts) P_k)
```

with IP1 = (qs/1000) b0 in kmol/(kg bar), IP2 = -dH/R, IP3 = b0 in 1/bar, IP4 = -dH/R.

1. In the bed model, select the isotherm form that the file states.
2. Set the isotherm dependency to partial pressure.
3. Enter the IP values of each component.

The single-site form is that of the Aspen Adsim reference guide and was not tested. The list of forms depends on the version. If your version has no Dual-Site Langmuir 2 form, the dual-site model needs a user isotherm submodel. As an alternative, use `--sites 1` (or `n_sites=1`) to get a single-site model with the form Extended Langmuir 2. Then check its deviation in `fit_summary.csv`.

## gPROMS

The file `<name>_gproms.txt` has the parameter values as a `SET` section and the equilibrium equations in the gPROMS language. The units are SI units (mol/kg, Pa, K, J/mol).

- The file is a template for a custom isotherm. Adapt the names to your model.
- The adsorption library of gPROMS has its own dual-site Langmuir isotherm. Its parameter definition was not available when this format was written. Check its definition and units before you enter the values.
- The file gives the affinities at the reference temperature and as pre-exponential factors, b(T) = b0 exp[-dH/(R T)].

## MATLAB

The file `<name>.m` is a script. It defines a struct `iso` with the parameters and two function handles:

- `iso.b(T)`: affinities, gases by sites.
- `iso.q(p, T)`: loadings in mol/kg for a column of partial pressures in Pa.

## Limits

- The fit uses single-component isotherms. The extended Langmuir model for mixtures is an assumption. It was not compared with mixture simulations.
- One heat of adsorption per gas applies to both sites, and all gases share the saturation capacities. This keeps the extended model thermodynamically consistent. It also limits the quality of the fit for the weaker gases.
- The parameters describe the range of the fitted isotherms: 278 to 318 K and up to 100 bar by default.
- Pressures are fugacities with a fugacity coefficient of one, and loadings are absolute. For CO2 below 304 K, the upper part of the default range is above the fugacity of the saturated vapor. At 298 K, this fugacity is approximately 43 bar. The upper part thus corresponds to the liquid.
- `isompd fit` does not check the probability of the maximum macrostate. At 278 K and 100 bar, this probability is above 1% for 11.1%, 21.0%, and 46.7% of the reference MPDs of CO2, CH4, and N2. For these MPDs, the fitted isotherms are lower bounds. Check this probability with `isompd predict`, `isompd batch`, or `MPD.edge_probability`.
- The agreement above is between fits to predicted MPDs and fits to reference MPDs. The article does not test the fitted models in a cyclic process simulation.
