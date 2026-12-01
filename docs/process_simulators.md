# Isotherm models for process simulators

A process simulator does not take an MPD or an isotherm table. It takes an isotherm model with parameters. `isompd.fit` fits an extended Langmuir model to the isotherms of the predicted MPDs, and `isompd.export` writes its parameters for Aspen Adsorption, gPROMS, and MATLAB.

The exported files were not tested inside Aspen Adsorption or gPROMS. Each file states the equation that its numbers belong to. Compare that equation with the documentation of your version before use.

## The fitted model

Langmuir model with one or two sites, fitted to the isotherms of each gas at several temperatures:

$$q(P,T) = \sum_{k=1}^{n} \frac{q_{\mathrm{s},k}\,b_k(T)\,P}{1 + b_k(T)\,P}, \qquad b_k(T) = b_k(T_\mathrm{ref})\exp\left[-\frac{\Delta H}{R}\left(\frac{1}{T}-\frac{1}{T_\mathrm{ref}}\right)\right]$$

The first gas (CO2 by default) is fitted first and sets the number of sites and the saturation capacities. The other gases take these capacities, so that the fits form an extended Langmuir model for mixtures:

$$q_i = \sum_k \frac{q_{\mathrm{s},k}\,b_{k,i}\,p_i}{1 + \sum_j b_{k,j}\,p_j}$$

| Parameter | Meaning | Unit in the package |
| --- | --- | --- |
| `qs` | saturation capacity of each site, common to all gases | mol/kg |
| `b_ref[gas]` | affinity of each site at the reference temperature | 1/Pa |
| `dH[gas]` | heat of adsorption, one value per gas for both sites | J/mol (negative) |
| `T_ref` | reference temperature, the first temperature of the fit | K |

The procedure is the isotherm-fitting procedure of the article: isotherms at 278, 298, and 318 K on 50 pressures from 10^-5 to 100 bar; single-site and dual-site models are compared at the reference temperature; the heat of adsorption follows from one pressure-scaling factor per temperature, fitted with the same weighting; the parameters are then fitted again to all isotherms with the pressures multiplied by these factors.

### Weighting

- `weighting="relative"` (default) divides each residual by the loading in every step of the fit, so that the low-pressure region counts. The Henry coefficients of the fits to predicted and to reference MPDs differ by a median of 0.9% to 1.3% at 298 K, and their enthalpies of adsorption by 0.03 to 0.11 kJ/mol.
- `weighting="uniform"` fits the loadings themselves. The fit is then determined by the high loadings.

In the article, the fits to the MPDs predicted by the K(x) model were compared with the fits to the reference MPDs (201 test MOFs, 298 K). The CO2 working capacities agree within 10% to 13% with either weighting. The competitive CO2/N2 and CO2/CH4 selectivities agree within 2% to 5% with the relative weighting and within 16% to 21% with the uniform weighting. At 5 and 10 bar, the selectivities agree within 4% to 12% with the relative weighting. The largest errors are those of CO2/CH4 at 10 bar. Use the relative weighting when selectivities matter.

## Use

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

From a table of inputs (one row per MOF, columns in [inputs.md](inputs.md)):

```bash
pip install "isompd[fit]"
isompd fit examples/example_inputs.csv --model kx --gases CO2 N2 -o isotherm_models
```

This writes four files per MOF and `fit_summary.csv`, which lists the parameters and, for each gas, the median deviation of the fitted model from the isotherms. A large deviation means that the Langmuir form does not describe that isotherm; this happens mostly for a weakly adsorbing gas that takes the saturation capacities of CO2.

## Aspen Adsorption

File `<name>_aspen.txt`: one row of isotherm parameters IP1, IP2, ... per component, in the base units of Aspen Adsorption (loading in kmol/kg, partial pressure in bar, temperature in K), and the heat of adsorption for the energy balance.

For a dual-site fit the file uses the form **Extended Dual-Site Langmuir 2**:

```
w_i = IP1_i IP2_i exp(IP3_i/Ts) P_i / (1 + sum_k IP2_k exp(IP3_k/Ts) P_k)
    + IP4_i IP5_i exp(IP6_i/Ts) P_i / (1 + sum_k IP5_k exp(IP6_k/Ts) P_k)
```

with IP1 = qs1/1000, IP2 = b0_1 in 1/bar, IP3 = -dH/R, IP4 = qs2/1000, IP5 = b0_2 in 1/bar, IP6 = -dH/R, where b0 = b_ref exp[dH/(R T_ref)].

For a single-site fit it uses the form **Extended Langmuir 2**:

```
w_i = IP1_i exp(IP2_i/Ts) P_i / (1 + sum_k IP3_k exp(IP4_k/Ts) P_k)
```

with IP1 = (qs/1000) b0 in kmol/(kg bar), IP2 = -dH/R, IP3 = b0 in 1/bar, IP4 = -dH/R.

In the bed model, select this isotherm form with the partial pressure as isotherm dependency, and enter the IP values of each component. The forms are those of the Aspen Adsim reference guide. The list of forms depends on the version; if yours has no dual-site form with temperature dependence, the dual-site model needs a user isotherm submodel. Alternatively, `--sites 1` (or `n_sites=1`) forces a single-site model, which uses the form Extended Langmuir 2; check its deviation in `fit_summary.csv`.

## gPROMS

File `<name>_gproms.txt`: the parameter values as a `SET` section and the equilibrium equations in the gPROMS language, in SI units (mol/kg, Pa, K, J/mol). It is a template for a custom isotherm; adapt the names to your model. The adsorption library of gPROMS has a dual-site Langmuir isotherm of its own; its parameter definition was not available when this format was written, so check its definition and units before you enter the values. The file gives the affinities both at the reference temperature and as pre-exponential factors, b(T) = b0 exp[-dH/(R T)].

## MATLAB

File `<name>.m`: a script that defines a struct `iso` with the parameters and two function handles, `iso.b(T)` (affinities, gases by sites) and `iso.q(p, T)` (loadings in mol/kg for a column of partial pressures in Pa).

## Limits

- The model is fitted to single-component isotherms. The extended Langmuir model for mixtures is an assumption; it was not compared with mixture simulations.
- One heat of adsorption per gas is used for both sites, and all gases share the saturation capacities. This keeps the extended model thermodynamically consistent and limits the quality of the fit for the weaker gases.
- The parameters describe the range of the fitted isotherms (278 to 318 K, up to 100 bar, by default).
- Pressures are fugacities with a fugacity coefficient of one, and loadings are absolute. For CO2 below 304 K, the upper part of the default range lies above the fugacity of the saturated vapor (about 43 bar at 298 K) and corresponds to the liquid.
- `isompd fit` does not check the probability of the largest macrostate. At 278 K and 100 bar it exceeds 1% for a part of the MOFs (11%, 21%, and 47% of the reference MPDs of CO2, CH4, and N2), where the fitted isotherms are lower bounds; check it with `isompd predict` or `MPD.edge_probability`.
- The agreement quoted above is between fits to predicted MPDs and fits to reference MPDs. A test of the fitted models in a cyclic process simulation is in progress and is not part of this version.
