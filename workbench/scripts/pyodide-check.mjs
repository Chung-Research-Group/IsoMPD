// Run the calculations of the app in Pyodide without a browser, as the web worker does, and write the results.
// Compare them with CPython: python tests/check_pyodide.py <this output>.
//
//   node scripts/pyodide-check.mjs --pyodide <folder with pyodide.mjs and the packages> --out pyodide.json
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { modelsDir, pythonConfig } from "./python-config.mjs";

const args = Object.fromEntries(process.argv.slice(2).reduce((acc, v, i, a) => (i % 2 ? acc : [...acc, [a[i].replace(/^--/, ""), a[i + 1]]]), []));
if (!args.pyodide || !args.out) throw new Error("Give --pyodide <folder> and --out <file>");
const folder = path.resolve(args.pyodide);
const { loadPyodide } = await import(pathToFileURL(path.join(folder, "pyodide.mjs")).href);
const started = Date.now();
const py = await loadPyodide({ indexURL: folder + path.sep });
await py.loadPackage(["numpy", "scipy"]);
const config = pythonConfig();
for (const [name, text] of Object.entries(config.package)) {
  const target = "/isompd/" + name;
  py.FS.mkdirTree(target.slice(0, target.lastIndexOf("/")));
  py.FS.writeFile(target, text);
}
py.runPython('import sys\nsys.path.insert(0, "/isompd")\nfrom isompd import web as _web');
const call = (method, a) => JSON.parse(py.runPython("_web.call").call(null, method, JSON.stringify(a)));
const ex = call("example", {});
const out = { versions: py.runPython("import numpy, scipy; f'Python {sys.version.split()[0]}, numpy {numpy.__version__}, scipy {scipy.__version__}'"), cases: {} };
for (const model of ["kx", "kx-extended", "widom-only"]) {
  const spec = {
    name: ex.name, model, model_set: "full", gases: ["CO2", "CH4", "N2"], cell_mass: ex.cell_mass, inputs: ex.inputs, geometry: ex.geometry,
    temperatures: [250, 298, 350], pressures: { min: 0.05, max: 100, n: 47 }, fit: { enabled: true },
  };
  for (const name of call("needed", spec)) {
    const target = "/isompd/isompd/data/models/" + name;
    py.FS.mkdirTree(target.slice(0, target.lastIndexOf("/")));
    py.FS.writeFile(target, fs.readFileSync(path.join(modelsDir, ...name.split("/"))));
  }
  const t = Date.now();
  out.cases[model] = { spec, result: call("run", spec), seconds: (Date.now() - t) / 1000 };
}
out.seconds = (Date.now() - started) / 1000;
fs.writeFileSync(args.out, JSON.stringify(out));
console.log(`${out.versions}; ${Object.entries(out.cases).map(([k, v]) => `${k} ${v.seconds.toFixed(1)} s${v.result.error ? " ERROR " + v.result.error : ""}`).join(", ")}; total ${out.seconds.toFixed(0)} s`);
