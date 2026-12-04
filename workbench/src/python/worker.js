// Web worker: runs the IsoMPD package with Pyodide. The page loads this file as text and starts it from a
// blob URL, so the page is one file. Messages: {id, method, args} in; {id, progress | result | error} out.
let py = null;
let pyCall = null;
let booting = 0;
const MODEL_DIR = "/isompd/isompd/data/models/";
function post(id, body) {
  self.postMessage(Object.assign({ id }, body));
}
// Pyodide does not settle if WebAssembly or a download is blocked, so test both before it starts.
async function reach(base) {
  try {
    new WebAssembly.Module(new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0]));
  } catch (err) {
    throw new Error("WebAssembly is blocked here");
  }
  let response;
  try {
    response = await fetch(base + "pyodide-lock.json");
  } catch (err) {
    throw new Error("no download from " + base + " (" + String((err && err.message) || err) + ")");
  }
  if (!response.ok) throw new Error(base + "pyodide-lock.json answered " + response.status);
}
self.addEventListener("unhandledrejection", (event) => {
  if (booting) post(booting, { error: String((event.reason && event.reason.message) || event.reason) });
});
async function boot(args, id) {
  const note = (label) => post(id, { progress: { label } });
  booting = id;
  note("Loading Python");
  importScripts(args.pyodide + "pyodide.js");
  await reach(args.pyodide);
  py = await loadPyodide({ indexURL: args.pyodide });
  note("Loading numpy and scipy");
  await py.loadPackage(["numpy", "scipy"]);
  note("Loading IsoMPD");
  for (const name of Object.keys(args.files)) {
    const path = "/isompd/" + name;
    py.FS.mkdirTree(path.slice(0, path.lastIndexOf("/")));
    py.FS.writeFile(path, args.files[name]);
  }
  py.runPython('import sys\nsys.path.insert(0, "/isompd")\nfrom isompd import web as _web');
  pyCall = py.runPython("_web.call");
  booting = 0;
  return { python: py.runPython("sys.version.split()[0]"), version: py.runPython("_web.__version__") };
}
// Download the model files that are not yet in the Pyodide file system.
async function models(args, id) {
  for (const name of args.files) {
    const path = MODEL_DIR + name;
    if (py.FS.analyzePath(path).exists) continue;
    post(id, { progress: { label: "Downloading the model " + name } });
    const response = await fetch(args.base + name);
    if (!response.ok) throw new Error("the model file " + name + " answered " + response.status);
    const data = new Uint8Array(await response.arrayBuffer());
    py.FS.mkdirTree(path.slice(0, path.lastIndexOf("/")));
    py.FS.writeFile(path, data);
  }
  return { files: args.files };
}
self.onmessage = async (event) => {
  const { id, method, args } = event.data;
  try {
    if (method === "boot") return post(id, { result: await boot(args, id) });
    if (method === "models") return post(id, { result: await models(args, id) });
    const result = JSON.parse(pyCall(method, JSON.stringify(args || {})));
    if (result && result.error) post(id, { error: result.error });
    else post(id, { result });
  } catch (err) {
    post(id, { error: String((err && err.message) || err) });
  }
};
