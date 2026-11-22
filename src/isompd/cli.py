"""Command-line interface.

    isompd predict   one gas in one MOF: isotherm table from the four inputs
    isompd batch     many MOFs from a CSV file of inputs
    isompd models    the distributed models and their training data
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
    """Rows of a CSV file of inputs as a list of dicts (see docs/inputs.md for the columns)."""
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


def predict_table(rows, model="kx", gases=core.GASES):
    """MPDs for the rows of an input table. Returns {gas: [MPD, ...]} in the order of the rows."""
    cm = _column(rows, "cell_mass")
    if any(x is None for x in cm):
        raise ValueError("column cell_mass has empty cells")
    as_list = lambda r: r if isinstance(r, list) else [r]
    if model == "kx":
        return {g: as_list(models.predict(g, cell_mass=cm, **_gas_columns(rows, g))) for g in gases}
    geometry = {k: _column(rows, k) for k in models.GEOMETRY}
    if model == "kx-extended":
        out = models.predict_extended({g: _gas_columns(rows, g) for g in core.GASES}, geometry, cm)
        return {g: as_list(out[g]) for g in gases}
    if model == "kx-geometry":
        return {g: as_list(models.predict_widom_only(g, cell_mass=cm, geometry=geometry, **_gas_columns(rows, g, saturation=False))) for g in gases}
    raise ValueError(f"unknown model {model!r}")


def _cmd_predict(a):
    mpd = models.predict(a.gas, cell_mass=a.cell_mass, henry=a.henry, lnk0=a.lnk0, u_widom=a.u_widom, n_sat=a.n_sat, n_max=a.n_max, u_sat=a.u_sat)
    print(f"# IsoMPD {__version__}, model kx, {a.gas}; N_max = {mpd.n_max}; distance to the training data {mpd.info['distance']:.3f} "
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
        res = predict_table(rows, a.model, a.gases)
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


def _cmd_models(a):
    for (m, g), meta in models.model_info().items():
        print(f"{m:12s} {g:4s} inputs: {meta['n_inputs']:2d}   training MOFs: {meta['n_training']}   trained: {meta['trained']}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="isompd", description="Predicted macrostate probability distributions and isotherms of CO2, CH4, and N2 in MOFs.")
    ap.add_argument("--version", action="version", version=f"isompd {__version__}")
    sub = ap.add_subparsers(dest="command", required=True)

    def state(p):
        p.add_argument("-T", "--temperature", type=float, nargs="+", default=DEFAULT_T, help="temperatures in K (default 298)")
        p.add_argument("-P", "--pressure", type=float, nargs="+", default=DEFAULT_P, help="pressures (fugacities) in bar")
        p.add_argument("--order", type=int, choices=(1, 2), default=1, help="order of the temperature extrapolation (2 uses the predicted energy variances)")

    p = sub.add_parser("predict", help="isotherms of one gas in one MOF from the K(x) model")
    p.add_argument("--gas", required=True, choices=core.GASES)
    p.add_argument("--cell-mass", type=float, required=True, help="kg per mole of simulation cells")
    p.add_argument("--henry", type=float, help="Henry coefficient at 298 K, mol/(kg Pa)")
    p.add_argument("--lnk0", type=float, help="ln K(0), alternative to --henry")
    p.add_argument("--u-widom", type=float, required=True, help="adsorption energy at infinite dilution, K")
    p.add_argument("--n-sat", type=float, help="saturation loading, molecules per simulation cell")
    p.add_argument("--n-max", type=int, help="largest macrostate, alternative to --n-sat")
    p.add_argument("--u-sat", type=float, help="energy per molecule at saturation, K")
    p.add_argument("--mpd", help="write the MPD to this JSON file")
    state(p)
    p.set_defaults(func=_cmd_predict)

    p = sub.add_parser("batch", help="isotherms of many MOFs from a CSV file of inputs")
    p.add_argument("input", help="CSV file; columns in docs/inputs.md")
    p.add_argument("-o", "--output", help="CSV file to write (default: standard output)")
    p.add_argument("--model", choices=models.MODELS, default="kx")
    p.add_argument("--gases", nargs="+", choices=core.GASES, default=list(core.GASES))
    state(p)
    p.set_defaults(func=_cmd_batch)

    p = sub.add_parser("models", help="list the distributed models")
    p.set_defaults(func=_cmd_models)

    a = ap.parse_args(argv)
    try:
        a.func(a)
    except (ValueError, FileNotFoundError) as e:
        ap.exit(2, f"isompd: error: {e}\n")
    except BrokenPipeError:                      # output piped into a program that stopped reading
        sys.stderr.close()


if __name__ == "__main__":
    main()
