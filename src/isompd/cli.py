"""Command-line interface.

    isompd predict   one gas in one MOF: isotherm table from the four inputs
    isompd batch     many MOFs from a CSV file of inputs
    isompd fit       isotherm models for process simulators from a CSV file of inputs
    isompd models    the distributed models and their training data
    isompd app       the browser app on this computer
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import json
import sys
import warnings

import numpy as np

from . import __version__, core, models

DEFAULT_T = [298.0]
DEFAULT_P = [0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0]


def _float(v):
    v = (v or "").strip()
    return None if v == "" or v.lower() in ("nan", "none", "na") else float(v)


def read_inputs(path):
    """Rows of a CSV file of inputs as a list of dicts (see docs/guides/inputs.md for the columns)."""
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise ValueError(f"{path} has no rows")
    return rows


def _column(rows, key, required=True):
    if key not in rows[0]:
        if required:
            raise ValueError(f"column {key!r} is missing")
        return None
    return [_float(r[key]) for r in rows]


def _gas_columns(rows, gas, saturation=True):
    d = dict(henry=_column(rows, f"{gas}_henry", False), lnk0=_column(rows, f"{gas}_lnk0", False), u_widom=_column(rows, f"{gas}_u_widom"))
    if d["henry"] is None and d["lnk0"] is None:
        raise ValueError(f"column {gas}_henry (or {gas}_lnk0) is missing")
    if d["henry"] is not None:
        d["lnk0"] = None
    if saturation:
        d["n_sat"] = _column(rows, f"{gas}_n_sat", False)
        d["n_max"] = _column(rows, f"{gas}_n_max", False)
        if d["n_sat"] is None and d["n_max"] is None:
            raise ValueError(f"column {gas}_n_sat (or {gas}_n_max) is missing")
        if d["n_sat"] is not None:
            d["n_max"] = None
        d["u_sat"] = _column(rows, f"{gas}_u_sat")
    for k, v in d.items():
        if v is not None and k != "u_sat" and any(x is None for x in v):
            raise ValueError(f"column {gas}_{k} has empty cells")
    return {k: v for k, v in d.items() if v is not None}


def predict_table(rows, model="kx", gases=core.GASES, model_set=models.DEFAULT_MODEL_SET):
    """MPDs for the rows of an input table. Returns {gas: [MPD, ...]} in the order of the rows.
    model_set: "full" (trained on all 2,064 MOFs; default) or "article" (the 1,470 training MOFs of the article)."""
    cm = _column(rows, "cell_mass")
    if any(x is None for x in cm):
        raise ValueError("column cell_mass has empty cells")
    as_list = lambda r: r if isinstance(r, list) else [r]
    if model == "kx":
        return {g: as_list(models.predict(g, cell_mass=cm, model_set=model_set, **_gas_columns(rows, g))) for g in gases}
    geometry = {k: _column(rows, k) for k in models.GEOMETRY}
    if model == "kx-extended":
        out = models.predict_extended({g: _gas_columns(rows, g) for g in core.GASES}, geometry, cm, model_set)
        return {g: as_list(out[g]) for g in gases}
    if model == "widom-only":
        out = models.predict_widom_only({g: _gas_columns(rows, g, saturation=False) for g in core.GASES}, geometry, cm, model_set)
        return {g: as_list(out[g]) for g in gases}
    raise ValueError(f"unknown model {model!r}")


def _cmd_predict(a):
    mpd = models.predict(a.gas, cell_mass=a.cell_mass, henry=a.henry, lnk0=a.lnk0, u_widom=a.u_widom, n_sat=a.n_sat, n_max=a.n_max, u_sat=a.u_sat,
                         model_set=a.model_set)
    print(f"# IsoMPD {__version__}, model kx ({a.model_set}), {a.gas}; N_max = {mpd.n_max}; distance to the training data {mpd.info['distance']:.3f} "
          f"(training MOFs: median {mpd.info['distance_reference']['train_median']:.3f}, 99th percentile {mpd.info['distance_reference']['train_p99']:.3f})")
    print("T_K,P_bar,uptake_mol_kg,edge_probability")
    for T in a.temperature:
        q = mpd.uptake(T, a.pressure, a.order)
        e = mpd.edge_probability(T, a.pressure, a.order)
        for p, qq, ee in zip(a.pressure, q, e):
            print(f"{T:g},{p:g},{qq:.6g},{ee:.3g}")
    if a.mpd:
        with open(a.mpd, "w") as fh:
            json.dump(mpd.to_dict(), fh)


def _cmd_batch(a):
    rows = read_inputs(a.input)
    names = [r.get("name", str(i)) for i, r in enumerate(rows)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", models.ApplicabilityWarning)     # reported per row in the output instead
        res = predict_table(rows, a.model, a.gases, a.model_set)
    with (open(a.output, "w", newline="") if a.output else contextlib.nullcontext(sys.stdout)) as fh:
        w = csv.writer(fh)
        w.writerow(["name", "gas", "model", "T_K", "P_bar", "uptake_mol_kg", "edge_probability", "distance", "far_from_training_data"])
        for g in a.gases:
            for name, mpd in zip(names, res[g]):
                d = mpd.info.get("distance")
                far = mpd.info.get("far_from_training_data")
                for T in a.temperature:
                    q = mpd.uptake(T, a.pressure, a.order)
                    e = mpd.edge_probability(T, a.pressure, a.order)
                    for p, qq, ee in zip(a.pressure, q, e):
                        w.writerow([name, g, a.model, f"{T:g}", f"{p:g}", f"{qq:.6g}", f"{ee:.3g}", "" if d is None else f"{d:.3f}", "" if far is None else int(far)])
    if a.output:
        print(f"{len(rows)} MOFs, {len(a.gases)} gases, {len(a.temperature)} temperatures, {len(a.pressure)} pressures -> {a.output}", file=sys.stderr)


def _cmd_fit(a):
    from . import export, fit
    fit._least_squares()                                          # fails here, with a clear message, if SciPy is missing
    rows = read_inputs(a.input)
    names = [r.get("name", str(i)) for i, r in enumerate(rows)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", models.ApplicabilityWarning)
        res = predict_table(rows, a.model, a.gases, a.model_set)
    head = ["name", "model", "n_sites", "qs1_mol_kg", "qs2_mol_kg"]
    for g in a.gases:
        head += [f"{g}_b1_per_bar", f"{g}_b2_per_bar", f"{g}_dH_kJ_mol", f"{g}_fit_deviation_pct"]
    head += ["far_from_training_data", "note"]
    out, failed = [head], 0
    for i, name in enumerate(names):
        far = int(any(res[g][i].info.get("far_from_training_data", False) for g in a.gases))
        try:
            m = fit.fit_extended_langmuir({g: res[g][i] for g in a.gases}, temperatures=a.temperature, weighting=a.weighting, ordered=a.ordered, n_sites=a.sites)
            export.write(m, a.outdir, name, a.format)
        except Exception as e:                                    # one structure must not stop the table
            failed += 1
            out.append([name, a.model] + [""] * (len(head) - 4) + [far, f"fit failed: {e}"])
            continue
        row = [name, a.model, m.n_sites, f"{m.qs[0]:.6g}", f"{m.qs[1]:.6g}"]
        for g in a.gases:
            b = m.b_ref[g] * 1e5
            row += [f"{b[0]:.6g}", f"{b[1]:.6g}", f"{m.dH[g] / 1e3:.4f}", f"{m.info['fit'][g]['median_deviation_pct']:.2f}"]
        poor = [g for g in a.gases if m.info["fit"][g]["median_deviation_pct"] > 20.0]
        out.append(row + [far, ("fit deviates by more than 20% for " + " ".join(poor)) if poor else ""])
    import pathlib
    pathlib.Path(a.outdir).mkdir(parents=True, exist_ok=True)
    with open(pathlib.Path(a.outdir) / "fit_summary.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(out)
    print(f"{len(rows) - failed} of {len(rows)} MOFs fitted ({a.model}; affinities at {a.temperature[0]:g} K); files in {a.outdir}", file=sys.stderr)


def _cmd_models(a):
    for ms in models.MODEL_SETS:
        for (m, g), meta in models.model_info(model_set=ms).items():
            print(f"{ms:8s} {m:12s} {g:4s} inputs: {meta['n_inputs']:2d}   training MOFs: {meta['n_training']}   trained: {meta['trained']}")


def _cmd_app(a):
    from . import app
    if a.pyodide_url is None:
        a.pyodide_url = app.PYODIDE_URL
    sets = tuple(a.model_set) if a.model_set else models.MODEL_SETS
    if a.write:
        path = app.write_site(a.write, a.pyodide_url, sets)
        print(f"IsoMPD app written to {path} (with the model files). Serve the folder with a web server; a page opened as a file cannot load the models.",
              file=sys.stderr)
        return
    app.serve(a.host, a.port, not a.no_browser, a.pyodide_url, sets)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="isompd", description="Predicted macrostate probability distributions and isotherms of CO2, CH4, and N2 in MOFs.")
    ap.add_argument("--version", action="version", version=f"isompd {__version__}")
    sub = ap.add_subparsers(dest="command", required=True)

    def state(p):
        p.add_argument("-T", "--temperature", type=float, nargs="+", default=DEFAULT_T, help="temperatures in K (default 298)")
        p.add_argument("-P", "--pressure", type=float, nargs="+", default=DEFAULT_P, help="pressures (fugacities) in bar")
        p.add_argument("--order", type=int, choices=(1, 2), default=1, help="order of the temperature extrapolation (2 uses the predicted energy variances)")

    def model_set(p):
        p.add_argument("--model-set", choices=models.MODEL_SETS, default=models.DEFAULT_MODEL_SET,
                       help="full: trained on all 2,064 MOFs (default); article: trained on the 1,470 training MOFs of the article")

    p = sub.add_parser("predict", help="isotherms of one gas in one MOF from the K(x) model")
    p.add_argument("--gas", required=True, choices=core.GASES)
    p.add_argument("--cell-mass", type=float, required=True, help="kg per mole of simulation cells")
    p.add_argument("--henry", type=float, help="Henry coefficient at 298 K, mol/(kg Pa)")
    p.add_argument("--lnk0", type=float, help="ln K(0), alternative to --henry")
    p.add_argument("--u-widom", type=float, required=True, help="adsorption energy at infinite dilution, K")
    p.add_argument("--n-sat", type=float, help="saturation loading, molecules per simulation cell")
    p.add_argument("--n-max", type=int, help="maximum macrostate, alternative to --n-sat")
    p.add_argument("--u-sat", type=float, help="energy per molecule at saturation, K")
    p.add_argument("--mpd", help="write the MPD to this JSON file")
    model_set(p)
    state(p)
    p.set_defaults(func=_cmd_predict)

    p = sub.add_parser("batch", help="isotherms of many MOFs from a CSV file of inputs")
    p.add_argument("input", help="CSV file; columns in docs/guides/inputs.md")
    p.add_argument("-o", "--output", help="CSV file to write (default: standard output)")
    p.add_argument("--model", choices=models.MODELS, default="kx")
    p.add_argument("--gases", nargs="+", choices=core.GASES, default=list(core.GASES))
    model_set(p)
    state(p)
    p.set_defaults(func=_cmd_batch)

    p = sub.add_parser("fit", help="extended Langmuir models for process simulators (Aspen Adsorption, gPROMS, MATLAB) from a CSV file of inputs")
    p.add_argument("input", help="CSV file; columns in docs/guides/inputs.md")
    p.add_argument("-o", "--outdir", default="isotherm_models", help="directory for the files (default: isotherm_models)")
    p.add_argument("--model", choices=models.MODELS, default="kx")
    p.add_argument("--gases", nargs="+", choices=core.GASES, default=["CO2", "N2", "CH4"], help="the first gas sets the sites and the saturation capacities")
    p.add_argument("-T", "--temperature", type=float, nargs="+", default=[278.0, 298.0, 318.0], help="temperatures of the fitted isotherms in K; the first is the reference temperature")
    p.add_argument("--weighting", choices=("relative", "uniform"), default="relative", help="relative: residuals divided by the loading (default); uniform: residuals of the loading")
    p.add_argument("--ordered", action="store_true", help="site 1 is the stronger site of every gas")
    p.add_argument("--sites", type=int, choices=(1, 2), help="number of sites (default: chosen by the fit at the reference temperature)")
    p.add_argument("--format", nargs="+", choices=("json", "aspen", "gproms", "matlab"), default=["json", "aspen", "gproms", "matlab"])
    model_set(p)
    p.set_defaults(func=_cmd_fit)

    p = sub.add_parser("app", help="the browser app: inputs, isotherms, fitted isotherm models, and files for process simulators")
    p.add_argument("--port", type=int, default=0, help="port of the web server (default: a free port)")
    p.add_argument("--host", default="127.0.0.1", help="address of the web server (default 127.0.0.1: this computer only)")
    p.add_argument("--no-browser", action="store_true", help="do not open the page in the browser")
    p.add_argument("--pyodide-url", default=None, help="address of the Pyodide distribution (default: the jsDelivr CDN)")
    p.add_argument("--model-set", nargs="+", choices=models.MODEL_SETS, help="model sets that the page offers (default: all)")
    p.add_argument("--write", metavar="DIR", help="write the page and the model files into DIR and stop (for a static web server)")
    p.set_defaults(func=_cmd_app)

    p = sub.add_parser("models", help="list the distributed models")
    p.set_defaults(func=_cmd_models)

    a = ap.parse_args(argv)
    try:
        a.func(a)
    except (ValueError, FileNotFoundError, ImportError) as e:
        ap.exit(2, f"isompd: error: {e}\n")
    except BrokenPipeError:                      # output piped into a program that stopped reading
        sys.stderr.close()


if __name__ == "__main__":
    main()
