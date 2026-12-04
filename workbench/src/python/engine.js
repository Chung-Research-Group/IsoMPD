import workerSource from "./worker.js?raw";

const message = (err) => String((err && err.message) || err);

// Python in a web worker, so the page stays responsive during a calculation.
// Returns call(method, args, onProgress) and the boot promise. If the browser blocks the worker or Pyodide
// does not load, the boot promise rejects with the reason; the page shows it.
export function createEngine(config, onStatus) {
  const base = new URL(config.pyodide, window.location.href).href;
  const models = new URL(config.models || "models/", window.location.href).href;
  const pending = new Map();
  let seq = 0;
  let worker;
  try {
    worker = new Worker(URL.createObjectURL(new Blob([workerSource], { type: "text/javascript" })));
  } catch (err) {
    const ready = Promise.reject(new Error(`the browser blocked the web worker (${message(err)})`));
    ready.catch(() => {});
    return { ready, call: () => ready };
  }
  worker.onmessage = (event) => {
    const data = event.data;
    const entry = pending.get(data.id);
    if (!entry) return;
    if (data.progress) {
      if (entry.onProgress) entry.onProgress(data.progress);
      return;
    }
    pending.delete(data.id);
    if (data.error) entry.reject(new Error(data.error));
    else entry.resolve(data.result);
  };
  worker.onerror = (event) => {
    if (event && event.preventDefault) event.preventDefault();
    const reason = new Error((event && event.message) || "the web worker stopped");
    for (const entry of pending.values()) entry.reject(reason);
    pending.clear();
  };
  const send = (method, args, onProgress) =>
    new Promise((resolve, reject) => {
      const id = ++seq;
      pending.set(id, { resolve, reject, onProgress });
      worker.postMessage({ id, method, args });
    });
  const ready = send("boot", { pyodide: base, files: config.package }, (p) => onStatus(p.label));
  ready.catch(() => {});
  // A calculation first asks Python which model files it needs, then downloads the missing ones.
  const call = async (method, args, onProgress) => {
    await ready;
    if (method === "run") {
      const files = await send("needed", args);
      await send("models", { files, base: models }, onProgress);
    }
    return send(method, args, onProgress);
  };
  return { ready, call };
}
