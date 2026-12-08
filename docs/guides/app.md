# App

The IsoMPD app is a page in your browser. You enter the Widom and saturation results of a MOF. The app shows the isotherms, fits an isotherm model, and gives files for Aspen Adsorption and MATLAB. The app runs the Python package in the browser with Pyodide. Your inputs stay on your computer.

## Start the app

Open [chung-research-group.github.io/IsoMPD](https://chung-research-group.github.io/IsoMPD/). The page needs no installation. GitHub Pages publishes it from the `main` branch (workflow `.github/workflows/pages.yml`).

To run the app from your computer, install IsoMPD (see the [README](../../README.md)). Then run:

```sh
isompd app
```

The command starts a web server on your computer (127.0.0.1) and opens the page. Press Ctrl+C to stop the server. The first start downloads Pyodide, numpy, and scipy from the internet (approximately 30 MB). The page downloads each model file when a calculation needs it.

| Option | Use |
| --- | --- |
| `--port N` | Use port N. Default: a free port. |
| `--no-browser` | Do not open the page. Open the address that the command prints. |
| `--pyodide-url URL` | Load Pyodide from a different address, for example a mirror on your network. |
| `--model-set full` | Offer only the model set `full`. |
| `--write DIR` | Write the page and the model files into DIR, for a static web server. A page that you open as a file cannot load the model files. |

## Use the app

1. Select the model: `K(x)`, `Extended`, or `Widom-only` (see [Models](../../README.md#models)). Select the gases.
2. Enter the inputs. Or select **RASPA files** and select the RASPA 2 output files of the Widom insertion and of the saturation GCMC simulations. You can also drop the files on the inputs. **Example** loads the inputs of one MOF of the test set.

   | Input | Unit | Simulation |
   | --- | --- | --- |
   | Cell mass | kg/mol | Framework mass of the simulation cell (RASPA, g/mol) divided by 1000 |
   | K<sub>H</sub> | mol/(kg Pa) | Widom insertion at 298 K |
   | U<sub>W</sub> | K | Widom insertion at 298 K |
   | N<sub>sat</sub> or N<sub>max</sub> | molecules per cell | GCMC at 273 K and 100 bar |
   | U<sub>sat</sub> | K per molecule | GCMC at 273 K and 100 bar |
   | PLD, LCD, ASA, void fraction, density | Å, Å, m²/g, -, g/cm³ | Extended and Widom-only models only |

3. Enter the temperatures and the pressure range of the isotherms. The models were tested from 250 to 350 K.
4. Select **Predict**.

**Settings** holds the model set, the order of the temperature extrapolation, and the settings of the fit. The defaults are those of the article.

## Results

| Result | Content |
| --- | --- |
| Chart | Isotherms of the predicted MPD (solid lines) and of the fitted model (dashed lines). Select the gas and the pressure axis above the chart. |
| Tags | N<sub>max</sub> of the MPD and the distance to the training MOFs. "far from training data": the inputs lie outside the range of 99% of the training MOFs. |
| Isotherm model | Number of sites, saturation capacities, affinities at the reference temperature, ΔH, and the median deviation of the fit. The Aspen Adsorption parameters are below the table. |
| Files | Isotherms (CSV), MPD (CSV), Aspen Adsorption parameters (TXT), MATLAB function (M), fitted model (JSON), and the inputs (CSV, the format of `isompd batch`). **ZIP** downloads all files. |
| Table | Uptakes at all temperatures and pressures. A grey value: the largest macrostate holds more than 1% of the probability, and the uptake is too low. |

The fit and the files are the same as those of `isompd fit` ([Isotherm models for process simulators](process-simulators.md)).

## Problems

| Problem | Cause and remedy |
| --- | --- |
| "Python did not start" | The browser could not download Pyodide. Connect to the internet or use `--pyodide-url`. |
| The message names an input | The input is empty or is not a number. Correct it. |
| "far from training data" | The errors can be larger than those of the article. Compare with GCMC at some pressures. |
