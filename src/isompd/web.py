"""Functions of the browser app (``isompd app``).

The page runs this module in Pyodide. ``call(method, args)`` takes the arguments as JSON text and
returns the result as JSON text. The methods use the functions of the package, so the app gives the
same numbers as the Python API and the command line.

Methods:

    example    the inputs of one MOF of examples/quickstart
    needed     the model files that a calculation needs
    raspa      inputs from RASPA 2 output files (Widom insertion, saturation GCMC)
    run        MPDs, isotherms, the fitted isotherm model, and the files to download
"""
from __future__ import annotations

import csv
import io
import json
import math
import os
import tempfile
import warnings

import numpy as np

from . import __version__, core, models, raspa

# The first row of examples/quickstart/example_inputs.csv. This MOF is also the example of Aspen Adsorption
# in the article (Section S7.4 of the Supporting Information).
EXAMPLE = dict(
    name="0000[Co][dia]3[ASR]1",
    cell_mass=18.10757256,
    geometry=dict(pld=4.07816, lcd=5.40673, asa=1190.03, void_fraction=0.5246, density=1.14342),
    inputs={
        "CO2": dict(henry=0.000613955, u_widom=-3763.9733037001, n_max=150, u_sat=-3844.964157818535),
        "CH4": dict(henry=3.64715e-05, u_widom=-2386.8706246285, n_max=111, u_sat=-2360.9626391990987),
        "N2": dict(henry=5.89681e-06, u_widom=-1815.2055081981, n_max=103, u_sat=-1839.952824963757),
    },
)

EDGE_LIMIT = 0.01          # probability of the maximum macrostate above which the uptake is too low (core.MPD.edge_probability)
MAX_PRESSURES = 400
MAX_TEMPERATURES = 12


def example():
    """Inputs of the example MOF."""
    return EXAMPLE


# ------------------------------------------------------------------ inputs
def _number(d, key):
    v = d.get(key)
    if v is None or (isinstance(v, str) and v.strip() == ""):
        return None
    v = float(v)
    if not math.isfinite(v):
        raise ValueError(f"{key} is not a finite number")
    return v


def _gas_kwargs(gas, d, saturation=True):
    """Keyword arguments of models.predict for one gas from the fields of the page."""
    k = {}
    henry, lnk0 = _number(d, "henry"), _number(d, "lnk0")
    if henry is None and lnk0 is None:
        raise ValueError(f"{gas}: give the Henry coefficient")
    if henry is not None:
        if henry <= 0:
            raise ValueError(f"{gas}: the Henry coefficient must be positive")
        k["henry"] = henry
    else:
        k["lnk0"] = lnk0
    u = _number(d, "u_widom")
    if u is None:
        raise ValueError(f"{gas}: give the adsorption energy at infinite dilution (U_W)")
    k["u_widom"] = u
    if not saturation:
        return k
    n_sat, n_max = _number(d, "n_sat"), _number(d, "n_max")
    if n_sat is None and n_max is None:
        raise ValueError(f"{gas}: give the saturation loading N_sat (or the maximum macrostate N_max)")
    if n_sat is not None:
        if n_sat <= 0:
            raise ValueError(f"{gas}: the saturation loading must be positive")
        k["n_sat"] = n_sat
    else:
        if n_max != int(n_max):
            raise ValueError(f"{gas}: N_max must be a whole number")
        k["n_max"] = int(n_max)
    k["u_sat"] = _number(d, "u_sat")
    return k


def _geometry(spec):
    g = spec.get("geometry") or {}
    out = {}
    for key in models.GEOMETRY:
        v = _number(g, key)
        if v is None:
            raise ValueError(f"this model needs the geometric descriptor {key}")
        out[key] = v
    return out


def _states(spec):
    T = [float(t) for t in (spec["temperatures"] if spec.get("temperatures") is not None else [298.0])]
    if not T or len(T) > MAX_TEMPERATURES:
        raise ValueError(f"give one to {MAX_TEMPERATURES} temperatures")
    if any(not (t > 0) for t in T):
        raise ValueError("temperatures must be positive")
    p = spec.get("pressures") or {}
    if "values" in p:
        P = np.array([float(v) for v in p["values"]])
    else:
        lo, hi, n = float(p.get("min", 0.05)), float(p.get("max", 100.0)), int(p.get("n", 47))
        if not (0 < lo < hi):
            raise ValueError("the pressure range needs 0 < minimum < maximum")
        if not 2 <= n <= MAX_PRESSURES:
            raise ValueError(f"give 2 to {MAX_PRESSURES} pressures")
        P = np.geomspace(lo, hi, n)
    if len(P) == 0 or np.any(~(P > 0)):
        raise ValueError("pressures must be positive")
    return T, P


def needed(spec):
    """Model files ("set/file.npz") that run(spec) loads."""
    model, ms = spec.get("model", "kx"), spec.get("model_set", models.DEFAULT_MODEL_SET)
    if model not in models.MODELS:
        raise ValueError(f"unknown model {model!r}")
    if ms not in models.MODEL_SETS:
        raise ValueError(f"unknown model set {ms!r}")
    gases = _gases(spec) if model == "kx" else core.GASES
    return [f"{ms}/{model.replace('-', '_')}_{g}.npz" for g in gases]


def _gases(spec):
    gases = [g for g in core.GASES if g in (spec["gases"] if spec.get("gases") is not None else core.GASES)]
    if not gases:
        raise ValueError("select one gas or more")
    return gases


# ------------------------------------------------------------------ RASPA files
def read_raspa(files):
    """Inputs from RASPA 2 output files. files: list of {name, text}. Widom runs give the Henry coefficients
    and U_W; single-component GCMC runs give N_sat and U_sat. Returns the inputs, the cell mass, and notes."""
    inputs, notes, masses = {}, [], []
    with tempfile.TemporaryDirectory() as d:
        for i, f in enumerate(files):
            name = str(f.get("name", f"file {i + 1}"))
            path = os.path.join(d, f"output_{i}.data")
            with open(path, "w") as fh:
                fh.write(str(f.get("text", "")))
            try:
                for gas, v in raspa.read_widom(path).items():
                    if gas not in core.GASES:
                        notes.append(f"{name}: {gas} is not one of the gases of the models")
                        continue
                    inputs.setdefault(gas, {}).update(henry=v["henry"], u_widom=v["u_widom"])
                    masses.append(v["cell_mass"])
                    notes.append(f"{name}: Widom insertion of {gas}")
                continue
            except ValueError as e:
                widom_error = str(e)
            try:
                v = raspa.read_saturation(path)
            except ValueError as e:
                notes.append(f"{name}: not read ({widom_error.split(': ', 1)[-1]}; {str(e).split(': ', 1)[-1]})")
                continue
            if v["gas"] not in core.GASES:
                notes.append(f"{name}: {v['gas']} is not one of the gases of the models")
                continue
            inputs.setdefault(v["gas"], {}).update(n_sat=v["n_sat"], u_sat=v["u_sat"])
            masses.append(v["cell_mass"])
            notes.append(f"{name}: saturation GCMC of {v['gas']}")
    cell_mass = None
    if masses:
        cell_mass = masses[0]
        if max(masses) > 1.0001 * min(masses):
            notes.append("The files use simulation cells of different mass. All inputs of one MOF must come from the same cell.")
    return dict(inputs=inputs, cell_mass=cell_mass, notes=notes)


# ------------------------------------------------------------------ calculation
def _predict(spec, gases):
    model, ms = spec.get("model", "kx"), spec.get("model_set", models.DEFAULT_MODEL_SET)
    cm = _number(spec, "cell_mass")
    if cm is None or cm <= 0:
        raise ValueError("give the mass of the simulation cell (kg per mole of cells)")
    inputs = spec.get("inputs") or {}
    if model == "kx":
        return {g: models.predict(g, cell_mass=cm, model_set=ms, **_gas_kwargs(g, inputs.get(g) or {})) for g in gases}
    if model == "kx-extended":
        out = models.predict_extended({g: _gas_kwargs(g, inputs.get(g) or {}) for g in core.GASES}, _geometry(spec), cm, ms)
    elif model == "widom-only":
        out = models.predict_widom_only({g: _gas_kwargs(g, inputs.get(g) or {}, saturation=False) for g in core.GASES}, _geometry(spec), cm, ms)
    else:
        raise ValueError(f"unknown model {model!r}")
    return {g: out[g] for g in gases}


def _floats(a, digits=8):
    return [float(f"{v:.{digits}g}") if math.isfinite(v) else None for v in np.asarray(a, float)]


def run(spec):
    """MPDs, isotherms, the fitted isotherm model, and the files to download."""
    gases = _gases(spec) if spec.get("model", "kx") == "kx" else list(core.GASES)
    show = [g for g in gases if g in (spec["gases"] if spec.get("gases") is not None else gases)]
    if not show:
        raise ValueError("select one gas or more")
    T, P = _states(spec)
    order = int(spec.get("order", 1))
    name = str(spec.get("name") or "mof").strip() or "mof"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", models.ApplicabilityWarning)
        mpds = _predict(spec, gases)
    notes = [str(w.message) for w in caught if issubclass(w.category, models.ApplicabilityWarning)]
    if order == 2 and any(m.variance is None for m in mpds.values()):
        raise ValueError("these MPDs have no energy variances; use the first-order extrapolation")

    out = dict(version=__version__, model=spec.get("model", "kx"), model_set=spec.get("model_set", models.DEFAULT_MODEL_SET), name=name,
               gases=show, temperatures=T, pressures=_floats(P), order=order, mpd={}, isotherms={}, notes=notes)
    for g in show:
        m = mpds[g]
        info = {k: v for k, v in m.info.items() if k != "distance_reference"}
        ref = m.info.get("distance_reference") or {}
        info.update(train_median=ref.get("train_median"), train_p99=ref.get("train_p99"))
        out["mpd"][g] = dict(n_max=m.n_max, henry=m.henry(), N=m.N.tolist(), lnpi=_floats(m.lnpi, 10), energy=_floats(m.energy, 10), info=info)
        rows = []
        for t in T:
            q = m.uptake(t, P, order)
            e = m.edge_probability(t, P, order)
            rows.append(dict(T=t, q=_floats(q), edge=_floats(e, 3), pressure_limit=m.pressure_limit(t, EDGE_LIMIT, order)))
            if np.any(e > EDGE_LIMIT):
                out["notes"].append(f"{g} at {t:g} K: above {rows[-1]['pressure_limit']:.3g} bar the largest macrostate holds more than 1% of "
                                    "the probability, and the uptake is too low there.")
        out["isotherms"][g] = rows

    fs = spec.get("fit") or {}
    out["fit"] = _fit(mpds, show, fs, T, P) if fs.get("enabled", True) else None
    out["files"] = _files(out, mpds, spec, P, order)
    return out


def _fit(mpds, gases, fs, T_show, P_show):
    from . import export, fit
    try:
        fit._least_squares()
    except ImportError as e:
        return dict(error=str(e))
    T = [float(t) for t in fs.get("temperatures") or fit.DEFAULT_T]
    sites = fs.get("sites")
    first = fs.get("first") if fs.get("first") in gases else None
    try:
        m = fit.fit_extended_langmuir({g: mpds[g] for g in gases}, temperatures=T, weighting=fs.get("weighting", "relative"),
                                      ordered=bool(fs.get("ordered", False)), first=first, n_sites=int(sites) if sites else None)
    except Exception as e:                                    # a failed fit must not hide the isotherms
        return dict(error=f"the fit failed: {e}")
    a = export.aspen_parameters(m)
    curves = {g: [dict(T=t, q=_floats(m.pure(g, t, P_show))) for t in T_show] for g in m.gases}
    return dict(model=m, n_sites=m.n_sites, gases=list(m.gases), T_ref=m.T_ref, qs=_floats(m.qs),
                b_ref_per_bar={g: _floats(m.b_ref[g] * 1e5) for g in m.gases}, dH_kJ_mol={g: m.dH[g] / 1e3 for g in m.gases},
                deviation_pct={g: m.info["fit"][g]["median_deviation_pct"] for g in m.gases}, temperatures=T, weighting=m.info["weighting"],
                first_gas=m.info["first_gas"], aspen=dict(form=a["form"], columns=a["columns"], IP={g: _floats(a["IP"][g]) for g in m.gases}),
                curves=curves)


def _comment_lines(out, spec):
    s = [f"IsoMPD {out['version']}, model {out['model']} ({out['model_set']}), structure {out['name']}",
         f"simulation cell: {float(spec['cell_mass']):.8g} kg per mole of cells"]
    for g in out["gases"]:
        d = (spec.get("inputs") or {}).get(g) or {}
        s.append(g + ": " + ", ".join(f"{k} = {d[k]}" for k in ("henry", "lnk0", "u_widom", "n_sat", "n_max", "u_sat") if d.get(k) not in (None, "")))
    return s


def _files(out, mpds, spec, P, order):
    from . import export
    base = export.safe_name(out["name"])
    head = "".join("# " + line + "\n" for line in _comment_lines(out, spec))
    files = []

    buf = io.StringIO()
    buf.write(head + f"# temperature extrapolation of order {order}; edge_probability: probability of the largest macrostate (above 0.01 the uptake is too low)\n")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["gas", "T_K", "P_bar", "uptake_mol_kg", "edge_probability"])
    for g in out["gases"]:
        for row in out["isotherms"][g]:
            for p, q, e in zip(P, row["q"], row["edge"]):
                w.writerow([g, f"{row['T']:g}", f"{p:.6g}", f"{q:.6g}", f"{e:.3g}"])
    files.append(dict(name=f"{base}_isotherms.csv", kind="isotherms", mime="text/csv", text=buf.getvalue()))

    buf = io.StringIO()
    buf.write(head + f"# MPD at the reference state {core.T0:g} K and {core.P0:g} bar; energy_K: mean potential energy of macrostate N relative to N = 0\n")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["gas", "N", "ln_Pi", "energy_K", "variance_K2"])
    for g in out["gases"]:
        m = mpds[g]
        var = m.variance if m.variance is not None else [None] * len(m.lnpi)
        for n, lp, en, va in zip(m.N, m.lnpi, m.energy, var):
            w.writerow([g, int(n), f"{lp:.10g}", f"{en:.10g}", "" if va is None else f"{va:.10g}"])
    files.append(dict(name=f"{base}_mpd.csv", kind="mpd", mime="text/csv", text=buf.getvalue()))

    fit = out.get("fit")
    if fit and "model" in fit:
        m = fit.pop("model")
        files.append(dict(name=f"{base}_aspen.txt", kind="aspen", mime="text/plain", text=export.aspen_text(m, out["name"])))
        files.append(dict(name=f"{base}.m", kind="matlab", mime="text/plain", text=export.matlab_text(m, out["name"])))
        files.append(dict(name=f"{base}.json", kind="json", mime="application/json", text=export.json_text(m, out["name"])))

    buf = io.StringIO()
    cols = ["name", "cell_mass"] + list(models.GEOMETRY) + [f"{g}_{k}" for g in core.GASES for k in ("henry", "u_widom", "n_sat", "n_max", "u_sat")]
    geo = spec.get("geometry") or {}
    inp = spec.get("inputs") or {}
    row = [out["name"], spec.get("cell_mass")] + [geo.get(k) for k in models.GEOMETRY]
    row += [(inp.get(g) or {}).get(k) for g in core.GASES for k in ("henry", "u_widom", "n_sat", "n_max", "u_sat")]
    keep = [i for i, v in enumerate(row) if v not in (None, "") or i < 2]
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([cols[i] for i in keep])
    w.writerow([row[i] for i in keep])
    files.append(dict(name=f"{base}_inputs.csv", kind="inputs", mime="text/csv", text=buf.getvalue()))
    return files


# ------------------------------------------------------------------ entry point of the page
_METHODS = dict(example=lambda a: example(), needed=needed, raspa=lambda a: read_raspa(a.get("files") or []), run=run)


def call(method, args="{}"):
    """Run one method. args and the result are JSON text. An error gives {"error": message}."""
    try:
        if method not in _METHODS:
            raise ValueError(f"unknown method {method!r}")
        result = _clean(_METHODS[method](json.loads(args) if isinstance(args, str) else (args or {})))
    except (ValueError, KeyError, TypeError) as e:
        result = dict(error=str(e))
    return json.dumps(result, allow_nan=False, default=_default)


def _clean(o):
    """The result with None in place of NaN and infinite numbers, which JSON does not have."""
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return float(o) if math.isfinite(o) else None
    return o


def _default(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(f"{type(o).__name__} is not JSON serializable")
