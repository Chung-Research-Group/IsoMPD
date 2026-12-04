# App source

This folder holds the source of the IsoMPD app. The app is one HTML page. It runs the Python package `isompd` in the browser with [Pyodide](https://pyodide.org), so it gives the same numbers as the Python API and the command line. For the use of the app, see the [app guide](../docs/guides/app.md).

## Folders

```text
workbench/
├── index.html          Page template with the placeholder __ISOMPD_CONFIG__ for the configuration.
├── vite.config.js      Vite settings: React, one-file output, and the dev server.
├── scripts/            Configuration of the page, installation of the built page, and the Pyodide check.
└── src/
    ├── main.jsx        Entry point. Reads the configuration and starts App.
    ├── App.jsx         Inputs, results, chart, fitted isotherm model, and downloads.
    ├── python/         engine.js starts Pyodide in a web worker (worker.js) and downloads the model files.
    ├── charts/         SVG line chart (from MixIsoBench).
    ├── shared/         Number formats and downloads (one file or a ZIP archive).
    └── styles/         base.css and charts.css (from MixIsoBench), app.css.
```

## How the page loads the package

1. `isompd app` reads the built page `src/isompd/app/isompd_app.html`. It puts a JSON configuration into the page: the version, the Pyodide address, and the `.py` files of the package (`src/isompd/app.py`).
2. The web worker loads Pyodide, numpy, and scipy. Then it writes the package files into the Pyodide file system and imports `isompd.web`.
3. Before a calculation, the page asks `isompd.web.needed` for the model files. The worker downloads them from `models/<set>/<file>.npz` next to the page.
4. `isompd app` serves the page and the model files on 127.0.0.1. `isompd app --write DIR` writes them into a folder for a static web server.

## Develop and build

Node.js 22 is necessary. From the repository root:

```sh
cd workbench
npm ci
npm run dev      # development server; it reads the package source each time that the page loads
npm run build    # writes dist/index.html and copies it to src/isompd/app/isompd_app.html
```

## Check

```sh
node workbench/scripts/pyodide-check.mjs --pyodide <Pyodide folder> --out pyodide.json
python tests/check_pyodide.py pyodide.json
ISOMPD_PYODIDE_DIR=<Pyodide folder> python -m pytest tests/test_app_browser.py
```

The first two commands compare the results in Pyodide with CPython. The last command opens the app in Chrome, runs the example, and compares the Aspen Adsorption file with that of CPython.
