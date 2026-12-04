// The configuration that `isompd app` (src/isompd/app.py) puts into the page: version, Pyodide address,
// repository, the source files of the package, and the model sets. The dev server uses the same configuration.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const PLACEHOLDER = "__ISOMPD_CONFIG__";
const here = path.dirname(fileURLToPath(import.meta.url));
export const packageDir = path.resolve(here, "../../src/isompd");
export const modelsDir = path.join(packageDir, "data", "models");

export function pythonConfig() {
  const read = (...parts) => fs.readFileSync(path.join(packageDir, ...parts), "utf8");
  const builder = read("app.py");
  const pick = (name) => builder.match(new RegExp(`^${name} = "([^"]+)"`, "m"))[1];
  const files = {};
  for (const name of fs.readdirSync(packageDir).sort())
    if (name.endsWith(".py") && name !== "app.py") files[`isompd/${name}`] = read(name);
  return {
    version: read("__init__.py").match(/__version__ = "([^"]+)"/)[1],
    pyodide: pick("PYODIDE_URL"),
    repository: pick("REPOSITORY"),
    package: files,
    modelSets: ["full", "article"],
    models: "models/",
  };
}
