import { useEffect, useMemo, useRef, useState } from "react";
import LineChart from "./charts/LineChart.jsx";
import { createEngine } from "./python/engine.js";
import { download, downloadBlob, zip } from "./shared/files.js";
import { fin, num } from "./shared/format.js";
import iconSvg from "../../docs/assets/isompd-icon.svg?raw";

const GASES = ["CO2", "CH4", "N2"];
const SUB = {
  CO2: <span className="chem">CO<sub>2</sub></span>,
  CH4: <span className="chem">CH<sub>4</sub></span>,
  N2: <span className="chem">N<sub>2</sub></span>,
};
const MODELS = [
  { id: "kx", label: "K(x)" },
  { id: "kx-extended", label: "Extended" },
  { id: "widom-only", label: "Widom-only" },
];
const GEOMETRY = [
  { key: "pld", label: "PLD (Å)" },
  { key: "lcd", label: "LCD (Å)" },
  { key: "asa", label: "ASA (m²/g)" },
  { key: "void_fraction", label: "Void fraction" },
  { key: "density", label: "Density (g/cm³)" },
];
const T_COLORS = ["#1f7fd6", "#c47a00", "#12a46f", "#c0264e", "#6a3d9a", "#56b4e9", "#8f8f1f", "#3f3fa0", "#e07b1f", "#4e5967", "#b3323c", "#0b6e4a"];

const emptyGas = () => ({ henry: "", u_widom: "", n_sat: "", n_max: "", u_sat: "" });
const initialForm = () => ({
  name: "",
  cellMass: "",
  model: "kx",
  modelSet: "full",
  gases: { CO2: true, CH4: true, N2: true },
  satKind: "n_sat",
  inputs: { CO2: emptyGas(), CH4: emptyGas(), N2: emptyGas() },
  geometry: { pld: "", lcd: "", asa: "", void_fraction: "", density: "" },
  temperatures: "278, 298, 318",
  pmin: "0.05",
  pmax: "100",
  npts: "47",
  order: "1",
  fit: { enabled: true, temperatures: "278, 298, 318", weighting: "relative", sites: "auto", first: "CO2" },
});

const toNumber = (s) => {
  const t = String(s ?? "").trim();
  if (t === "") return null;
  const v = Number(t);
  return Number.isFinite(v) ? v : NaN;
};
const toList = (s) =>
  String(s)
    .split(/[\s,;]+/)
    .filter(Boolean)
    .map(Number);
const asText = (v) => (v == null ? "" : String(v));

// The arguments of web.run from the form, or the list of fields to correct.
function buildSpec(form) {
  const errors = [];
  const number = (label, s, required = true) => {
    const v = toNumber(s);
    if (v === null && required) errors.push(`${label}: empty`);
    if (Number.isNaN(v)) errors.push(`${label}: not a number`);
    return Number.isNaN(v) ? null : v;
  };
  const sat = form.model !== "widom-only";
  const used = form.model === "kx" ? GASES.filter((g) => form.gases[g]) : GASES;
  const shown = GASES.filter((g) => form.gases[g]);
  if (!shown.length) errors.push("Select a gas");
  const inputs = {};
  for (const g of used) {
    const d = form.inputs[g];
    inputs[g] = { henry: number(`${g} K_H`, d.henry), u_widom: number(`${g} U_W`, d.u_widom) };
    if (sat) {
      inputs[g][form.satKind] = number(`${g} ${form.satKind === "n_sat" ? "N_sat" : "N_max"}`, d[form.satKind]);
      inputs[g].u_sat = number(`${g} U_sat`, d.u_sat, false);
    }
  }
  const geometry = {};
  if (form.model !== "kx") for (const f of GEOMETRY) geometry[f.key] = number(f.label, form.geometry[f.key]);
  const temperatures = toList(form.temperatures);
  if (!temperatures.length || temperatures.some((t) => !(t > 0))) errors.push("T: positive numbers, for example 278, 298, 318");
  const fitT = toList(form.fit.temperatures);
  if (form.fit.enabled && (fitT.length < 2 || fitT.some((t) => !(t > 0)))) errors.push("Fit: two temperatures or more");
  const spec = {
    name: form.name.trim() || "mof",
    model: form.model,
    model_set: form.modelSet,
    gases: shown,
    cell_mass: number("Cell mass", form.cellMass),
    inputs,
    geometry,
    temperatures,
    pressures: { min: number("P min", form.pmin), max: number("P max", form.pmax), n: number("Points", form.npts) },
    order: Number(form.order),
    fit: {
      enabled: form.fit.enabled,
      temperatures: fitT,
      weighting: form.fit.weighting,
      sites: form.fit.sites === "auto" ? null : Number(form.fit.sites),
      first: form.fit.first,
    },
  };
  return { spec, errors };
}

function Field({ label, value, onChange, id, wide }) {
  return (
    <label className={`field${wide ? " wide" : ""}`} htmlFor={id}>
      <span>{label}</span>
      <input id={id} value={value} inputMode="decimal" onChange={(e) => onChange(e.target.value)} />
    </label>
  );
}

function Select({ label, value, onChange, options }) {
  return (
    <label className="field">
      <span>{label}</span>
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        {options.map(([v, t]) => (
          <option key={v} value={v}>
            {t}
          </option>
        ))}
      </select>
    </label>
  );
}

function Segmented({ value, options, onChange, label }) {
  return (
    <div className="segmented" role="group" aria-label={label}>
      {options.map((o) => (
        <button key={o.id} type="button" className={o.id === value ? "is-on" : ""} aria-pressed={o.id === value} onClick={() => onChange(o.id)}>
          {o.label}
        </button>
      ))}
    </div>
  );
}

export default function App({ config }) {
  const [form, setForm] = useState(initialForm);
  const [status, setStatus] = useState({ state: "boot", label: "Loading Python" });
  const [busy, setBusy] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [notes, setNotes] = useState([]);
  const [chartGas, setChartGas] = useState("CO2");
  const [xlog, setXlog] = useState(true);
  const [dragging, setDragging] = useState(false);
  const engine = useRef(null);
  const fileInput = useRef(null);
  const run = useRef(0);   // goHome() starts a new run; answers of an older run are dropped

  useEffect(() => {
    const e = createEngine(config, (label) => setStatus({ state: "boot", label }));
    engine.current = e;
    e.ready.then(
      () => setStatus({ state: "ready", label: "Ready" }),
      (err) => setStatus({ state: "error", label: String(err.message || err) }),
    );
  }, [config]);

  const set = (patch) => setForm((f) => ({ ...f, ...patch }));
  const setGas = (gas, key, value) => setForm((f) => ({ ...f, inputs: { ...f.inputs, [gas]: { ...f.inputs[gas], [key]: value } } }));
  const setGeo = (key, value) => setForm((f) => ({ ...f, geometry: { ...f.geometry, [key]: value } }));
  const setFit = (patch) => setForm((f) => ({ ...f, fit: { ...f.fit, ...patch } }));

  const ready = status.state === "ready";
  const call = async (method, args, label) => {
    setBusy(label);
    setError("");
    try {
      return await engine.current.call(method, args, (p) => p.label && setBusy(p.label));
    } finally {
      setBusy("");
    }
  };
  const fail = (err) => setError(String(err.message || err));
  const current = () => {
    const n = run.current;
    return () => n === run.current;
  };

  // The logo: back to the first page, with empty inputs and no results. Python stays loaded.
  const goHome = (event) => {
    if (event && (event.metaKey || event.ctrlKey || event.shiftKey || event.button === 1)) return;   // a new tab or window opens the page
    if (event) event.preventDefault();
    run.current += 1;
    setForm(initialForm());
    setResult(null);
    setError("");
    setNotes([]);
    setChartGas("CO2");
    setXlog(true);
    setDragging(false);
    if (fileInput.current) fileInput.current.value = "";
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const loadExample = () => {
    const live = current();
    return call("example", {}, "Loading").then((ex) => {
      if (!live()) return;
      setForm((f) => ({
        ...f,
        name: ex.name,
        cellMass: asText(ex.cell_mass),
        satKind: "n_max",
        inputs: Object.fromEntries(GASES.map((g) => [g, { ...emptyGas(), ...Object.fromEntries(Object.entries(ex.inputs[g]).map(([k, v]) => [k, asText(v)])) }])),
        geometry: Object.fromEntries(Object.entries(ex.geometry).map(([k, v]) => [k, asText(v)])),
      }));
      setNotes([]);
    }, (err) => live() && fail(err));
  };

  const readRaspa = async (fileList) => {
    const files = await Promise.all([...fileList].map(async (f) => ({ name: f.name, text: await f.text() })));
    if (!files.length) return;
    const live = current();
    call("raspa", { files }, "Reading files").then((r) => {
      if (!live()) return;
      setForm((f) => {
        const inputs = { ...f.inputs };
        let satKind = f.satKind;
        for (const [g, v] of Object.entries(r.inputs)) {
          inputs[g] = { ...inputs[g], ...Object.fromEntries(Object.entries(v).map(([k, x]) => [k, asText(x)])) };
          if ("n_sat" in v) satKind = "n_sat";
        }
        return { ...f, inputs, satKind, cellMass: r.cell_mass != null ? asText(r.cell_mass) : f.cellMass };
      });
      setNotes(r.notes);
    }, (err) => live() && fail(err));
  };

  const predict = () => {
    const { spec, errors } = buildSpec(form);
    if (errors.length) return setError(errors.join("\n"));
    const live = current();
    call("run", spec, "Calculating").then((r) => {
      if (!live()) return;
      setResult(r);
      if (!r.gases.includes(chartGas)) setChartGas(r.gases[0]);
      if (window.innerWidth < 920) setTimeout(() => document.getElementById("results")?.scrollIntoView({ behavior: "smooth", block: "start" }), 50);
    }, (err) => live() && fail(err));
  };

  const sat = form.model !== "widom-only";
  const cols = form.model === "kx" ? GASES.filter((g) => form.gases[g]) : GASES;
  const outOfRange = toList(form.temperatures).filter((t) => t < 250 || t > 350);

  return (
    <div className="app">
      <header className="masthead">
        <div className="masthead-inner">
          <a className="home" href="./" onClick={goHome} title="Back to the first page" aria-label="IsoMPD: back to the first page">
            <span className="logo" aria-hidden="true" dangerouslySetInnerHTML={{ __html: iconSvg }} />
            <h1>IsoMPD</h1>
          </a>
          <p className={`engine engine-${status.state}`} role="status" title={status.state === "error" ? status.label : undefined}>
            {status.state === "boot" ? <span className="spinner" aria-hidden="true" /> : null}
            {status.state === "error" ? "Python did not start" : status.label}
          </p>
        </div>
      </header>

      <main className="content layout">
        <section className="inputs" aria-label="Inputs">
          <div
            className={`card${dragging ? " is-dragging" : ""}`}
            onDragOver={(e) => {
              e.preventDefault();
              setDragging(true);
            }}
            onDragLeave={() => setDragging(false)}
            onDrop={(e) => {
              e.preventDefault();
              setDragging(false);
              if (ready) readRaspa(e.dataTransfer.files);
            }}
          >
            <div className="toolbar">
              <Segmented label="Model" value={form.model} options={MODELS} onChange={(v) => set({ model: v })} />
              <div className="gases" role="group" aria-label="Gases">
                {GASES.map((g) => (
                  <label key={g} className="check">
                    <input type="checkbox" checked={form.gases[g]} onChange={(e) => set({ gases: { ...form.gases, [g]: e.target.checked } })} />
                    {SUB[g]}
                  </label>
                ))}
              </div>
            </div>
            <div className="pair">
              <Field id="name" label="Name" value={form.name} onChange={(v) => set({ name: v })} wide />
              <Field id="cell-mass" label="Cell mass (kg/mol)" value={form.cellMass} onChange={(v) => set({ cellMass: v })} />
            </div>
            <table className="input-table">
              <thead>
                <tr>
                  <th scope="col" />
                  {cols.map((g) => (
                    <th key={g} scope="col">
                      {SUB[g]}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                <tr>
                  <th scope="row" title="Henry coefficient, Widom insertion at 298 K, mol/(kg Pa)">
                    <i>K</i>
                    <sub>H</sub>
                  </th>
                  {cols.map((g) => (
                    <td key={g}>
                      <input aria-label={`${g} K_H`} inputMode="decimal" value={form.inputs[g].henry} onChange={(e) => setGas(g, "henry", e.target.value)} />
                    </td>
                  ))}
                </tr>
                <tr>
                  <th scope="row" title="Adsorption energy at infinite dilution, Widom insertion, K">
                    <i>U</i>
                    <sub>W</sub>
                  </th>
                  {cols.map((g) => (
                    <td key={g}>
                      <input aria-label={`${g} U_W`} inputMode="decimal" value={form.inputs[g].u_widom} onChange={(e) => setGas(g, "u_widom", e.target.value)} />
                    </td>
                  ))}
                </tr>
                {sat ? (
                  <>
                    <tr>
                      <th scope="row">
                        <select className="inline-select" aria-label="Saturation input" value={form.satKind} onChange={(e) => set({ satKind: e.target.value })}>
                          <option value="n_sat">N_sat</option>
                          <option value="n_max">N_max</option>
                        </select>
                      </th>
                      {cols.map((g) => (
                        <td key={g}>
                          <input aria-label={`${g} ${form.satKind}`} inputMode="decimal" value={form.inputs[g][form.satKind]} onChange={(e) => setGas(g, form.satKind, e.target.value)} />
                        </td>
                      ))}
                    </tr>
                    <tr>
                      <th scope="row" title="Energy per molecule at saturation, GCMC at 273 K and 100 bar, K">
                        <i>U</i>
                        <sub>sat</sub>
                      </th>
                      {cols.map((g) => (
                        <td key={g}>
                          <input aria-label={`${g} U_sat`} inputMode="decimal" value={form.inputs[g].u_sat} onChange={(e) => setGas(g, "u_sat", e.target.value)} />
                        </td>
                      ))}
                    </tr>
                  </>
                ) : null}
              </tbody>
            </table>
            <p className="units">
              <i>K</i>
              <sub>H</sub> mol/(kg Pa) · <i>U</i> K · <i>N</i> molecules/cell
            </p>
            {form.model !== "kx" ? (
              <div className="geo">
                {GEOMETRY.map((f) => (
                  <Field key={f.key} id={`geo-${f.key}`} label={f.label} value={form.geometry[f.key]} onChange={(v) => setGeo(f.key, v)} />
                ))}
              </div>
            ) : null}
            <div className="buttons">
              <button type="button" className="button" disabled={!ready || !!busy} onClick={loadExample}>
                Example
              </button>
              <button type="button" className="button" disabled={!ready || !!busy} onClick={() => fileInput.current.click()} title="Widom and saturation GCMC outputs of RASPA 2; you can also drop them here">
                RASPA files
              </button>
              <input ref={fileInput} type="file" multiple hidden onChange={(e) => readRaspa(e.target.files).then(() => (e.target.value = ""))} />
              <button
                type="button"
                className="text-button"
                onClick={() => {
                  setForm(initialForm());
                  setResult(null);
                  setNotes([]);
                  setError("");
                }}
              >
                Clear
              </button>
            </div>
            {notes.length ? (
              <ul className="notes">
                {notes.map((n, i) => (
                  <li key={i}>{n}</li>
                ))}
              </ul>
            ) : null}
          </div>

          <div className="card">
            <div className="conditions">
              <Field id="temps" label="T (K)" value={form.temperatures} onChange={(v) => set({ temperatures: v })} wide />
              <Field id="pmin" label="P min (bar)" value={form.pmin} onChange={(v) => set({ pmin: v })} />
              <Field id="pmax" label="P max (bar)" value={form.pmax} onChange={(v) => set({ pmax: v })} />
              <Field id="npts" label="Points" value={form.npts} onChange={(v) => set({ npts: v })} />
            </div>
            {outOfRange.length ? <p className="notice">Tested range: 250 to 350 K.</p> : null}
            <details className="settings">
              <summary>Settings</summary>
              <div className="grid-fields">
                <Select label="Model set" value={form.modelSet} onChange={(v) => set({ modelSet: v })} options={(config.modelSets || ["full"]).map((s) => [s, s])} />
                <Select label="T extrapolation" value={form.order} onChange={(v) => set({ order: v })} options={[["1", "first order"], ["2", "second order"]]} />
                <label className="check fit-check">
                  <input type="checkbox" checked={form.fit.enabled} onChange={(e) => setFit({ enabled: e.target.checked })} /> Fit isotherm model
                </label>
                {form.fit.enabled ? (
                  <>
                    <Field id="fit-temps" label="Fit T (K)" value={form.fit.temperatures} onChange={(v) => setFit({ temperatures: v })} />
                    <Select label="Weighting" value={form.fit.weighting} onChange={(v) => setFit({ weighting: v })} options={[["relative", "relative"], ["uniform", "uniform"]]} />
                    <Select label="Sites" value={form.fit.sites} onChange={(v) => setFit({ sites: v })} options={[["auto", "auto"], ["1", "1"], ["2", "2"]]} />
                    <Select label="First gas" value={form.fit.first} onChange={(v) => setFit({ first: v })} options={GASES.map((g) => [g, g])} />
                  </>
                ) : null}
              </div>
            </details>
          </div>

          <div className="run-bar">
            <button type="button" className="button primary" disabled={!ready || !!busy} onClick={predict}>
              Predict
            </button>
            {busy ? (
              <span className="busy" role="status">
                <span className="spinner" aria-hidden="true" />
                {busy}
              </span>
            ) : null}
          </div>
          {error ? <p className="error">{error}</p> : null}
          {status.state === "error" ? <p className="error">Pyodide did not load from {config.pyodide}: {status.label}</p> : null}
        </section>

        <section className="results" id="results" aria-label="Results">
          {result ? (
            <Results result={result} chartGas={chartGas} setChartGas={setChartGas} xlog={xlog} setXlog={setXlog} />
          ) : (
            <div className="card empty">
              <p>
                Enter the inputs or load the <b>Example</b>, then <b>Predict</b>.
              </p>
            </div>
          )}
        </section>
      </main>
      <footer className="foot">
        IsoMPD {config.version} ·{" "}
        <a href={config.repository} target="_blank" rel="noreferrer">
          GitHub
        </a>
      </footer>
    </div>
  );
}

function Results({ result, chartGas, setChartGas, xlog, setXlog }) {
  const gas = result.gases.includes(chartGas) ? chartGas : result.gases[0];
  const fit = result.fit && !result.fit.error ? result.fit : null;
  const series = useMemo(() => {
    const s = [];
    result.isotherms[gas].forEach((row, i) => {
      const color = T_COLORS[i % T_COLORS.length];
      s.push({ label: `${row.T} K`, color, x: result.pressures, y: row.q, width: 2 });
      const curve = fit && fit.curves[gas] ? fit.curves[gas][i] : null;
      if (curve) s.push({ label: `${row.T} K fit`, color, x: result.pressures, y: curve.q, width: 1.5, dash: "5 4", legend: false });
    });
    if (fit && fit.curves[gas]) s.push({ label: "fit", color: "#4e5967", x: [], y: [], width: 1.5, dash: "5 4" });
    return s;
  }, [result, gas, fit]);
  const m = result.mpd[gas];
  const far = result.gases.filter((g) => result.mpd[g].info.far_from_training_data);

  return (
    <div className="stack">
      {result.notes.length ? (
        <div className="notice" role="note">
          <ul>
            {result.notes.map((n, i) => (
              <li key={i}>{n}</li>
            ))}
          </ul>
        </div>
      ) : null}

      <div className="card">
        <div className="card-head">
          <Segmented label="Gas" value={gas} options={result.gases.map((g) => ({ id: g, label: SUB[g] }))} onChange={setChartGas} />
          <Segmented label="Pressure axis" value={xlog ? "log" : "lin"} options={[{ id: "log", label: "log" }, { id: "lin", label: "linear" }]} onChange={(v) => setXlog(v === "log")} />
        </div>
        <LineChart series={series} xlabel="Pressure (bar)" ylabel="Uptake (mol/kg)" xlog={xlog} height={330} legendAt="tl" />
        <p className="chips">
          <span className="tag">
            <i>N</i>
            <sub>max</sub> {m.n_max}
          </span>
          {fin(m.info.distance) ? (
            <span className={`tag ${m.info.far_from_training_data ? "tag-out" : "tag-ok"}`} title={`distance ${num(m.info.distance, 3)}, limit ${num(m.info.train_p99, 3)}`}>
              {m.info.far_from_training_data ? "far from training data" : "within training data"}
            </span>
          ) : null}
          {far.length && !far.includes(gas) ? <span className="tag tag-out">far: {far.join(", ")}</span> : null}
        </p>
      </div>

      {result.fit ? (
        <div className="card">
          <h2>Isotherm model</h2>
          {result.fit.error ? <p className="error">{result.fit.error}</p> : <FitTables fit={fit} />}
        </div>
      ) : null}

      <div className="card">
        <div className="card-head">
          <h2>Files</h2>
          <button type="button" className="button" onClick={() => downloadBlob(`${result.files[0].name.replace(/_isotherms\.csv$/, "")}_isompd.zip`, zip(result.files))}>
            ZIP
          </button>
        </div>
        <div className="files">
          {result.files.map((f) => (
            <button key={f.name} type="button" className="file" onClick={() => download(f.name, f.text, f.mime)}>
              {f.name}
            </button>
          ))}
        </div>
      </div>

      <details className="card">
        <summary>Table</summary>
        <IsothermTable result={result} />
      </details>
    </div>
  );
}

function FitTables({ fit }) {
  const two = fit.n_sites === 2;
  return (
    <>
      <p className="meta">
        {fit.n_sites} site{two ? "s" : ""} · {fit.temperatures.join(", ")} K · <i>q</i>
        <sub>s</sub> {num(fit.qs[0], 4)}
        {two ? ` / ${num(fit.qs[1], 4)}` : ""} mol/kg
      </p>
      <div className="scroll">
        <table className="data">
          <thead>
            <tr>
              <th scope="col" />
              <th scope="col">
                <i>b</i>
                <sub>1</sub> (1/bar)
              </th>
              {two ? (
                <th scope="col">
                  <i>b</i>
                  <sub>2</sub> (1/bar)
                </th>
              ) : null}
              <th scope="col">
                Δ<i>H</i> (kJ/mol)
              </th>
              <th scope="col">Dev.</th>
            </tr>
          </thead>
          <tbody>
            {fit.gases.map((g) => (
              <tr key={g}>
                <th scope="row">{SUB[g]}</th>
                <td>{num(fit.b_ref_per_bar[g][0], 4)}</td>
                {two ? <td>{num(fit.b_ref_per_bar[g][1], 4)}</td> : null}
                <td>{num(fit.dH_kJ_mol[g], 4)}</td>
                <td>{num(fit.deviation_pct[g], 2)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <details className="aspen">
        <summary>Aspen Adsorption ({fit.aspen.form})</summary>
        <div className="scroll">
          <table className="data mono">
            <thead>
              <tr>
                <th scope="col" />
                {fit.aspen.columns.map((c) => (
                  <th key={c} scope="col">
                    {c.split(" ")[0]}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {fit.gases.map((g) => (
                <tr key={g}>
                  <th scope="row">{g}</th>
                  {fit.aspen.IP[g].map((v, i) => (
                    <td key={i}>{v === 0 ? "0" : v.toExponential(5)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </>
  );
}

function IsothermTable({ result }) {
  const cols = result.gases.flatMap((g) => result.isotherms[g].map((row) => ({ g, row })));
  return (
    <div className="scroll">
      <table className="data mono">
        <thead>
          <tr>
            <th scope="col">P (bar)</th>
            {cols.map(({ g, row }) => (
              <th key={`${g}${row.T}`} scope="col">
                {g} {row.T} K
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {result.pressures.map((p, j) => (
            <tr key={j}>
              <th scope="row">{num(p, 4)}</th>
              {cols.map(({ g, row }) => (
                <td key={`${g}${row.T}`} className={row.edge[j] > 0.01 ? "edge" : ""}>
                  {num(row.q[j], 4)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
