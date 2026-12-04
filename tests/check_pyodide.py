"""Compare the results of the app in Pyodide (workbench/scripts/pyodide-check.mjs) with CPython.

    python tests/check_pyodide.py pyodide.json

Isotherms and MPDs must agree to a relative difference of 1e-9; fitted parameters to 1e-6 (the least-squares
solver of SciPy can stop at slightly different points on different platforms).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from isompd import web  # noqa: E402


def rel(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-300)))


def main(path):
    data = json.loads(Path(path).read_text())
    print(data["versions"])
    worst = {"isotherm": 0.0, "mpd": 0.0, "fit": 0.0}
    for model, case in data["cases"].items():
        py = json.loads(web.call("run", json.dumps(case["spec"])))
        wa = case["result"]
        assert "error" not in py and "error" not in wa, (model, py.get("error"), wa.get("error"))
        for g in py["gases"]:
            for a, b in zip(wa["isotherms"][g], py["isotherms"][g]):
                worst["isotherm"] = max(worst["isotherm"], rel(a["q"], b["q"]))
            worst["mpd"] = max(worst["mpd"], rel(np.exp(wa["mpd"][g]["lnpi"]), np.exp(py["mpd"][g]["lnpi"])))
        f1, f2 = wa["fit"], py["fit"]
        assert f1["n_sites"] == f2["n_sites"], model
        vals = lambda f: [*f["qs"][: f["n_sites"]], *[v for g in f["gases"] for v in f["b_ref_per_bar"][g][: f["n_sites"]]], *f["dH_kJ_mol"].values()]
        worst["fit"] = max(worst["fit"], rel(vals(f1), vals(f2)))
        names = [f["name"] for f in wa["files"]]
        assert names == [f["name"] for f in py["files"]], model
        print(f"{model:12s} sites {f1['n_sites']}  files {len(names)}  Pyodide {case['seconds']:.1f} s")
    print("largest relative differences:", {k: f"{v:.1e}" for k, v in worst.items()})
    assert worst["isotherm"] < 1e-9 and worst["mpd"] < 1e-9 and worst["fit"] < 1e-6, worst
    print("OK")


if __name__ == "__main__":
    main(sys.argv[1])
