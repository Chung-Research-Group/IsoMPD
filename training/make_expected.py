"""Write tests/data/expected.json (models of the article) and expected_full.json (models trained on all MOFs): predictions of the
model files for four test MOFs, which tests/test_models.py compares with the models.

Run it after training/train.py and training/make_benchmark.py, whenever the model files change:

    python training/make_expected.py --model-set article
    python training/make_expected.py --model-set full
"""
import argparse
import json
import warnings
from pathlib import Path

import isompd
from isompd import cli

ROOT = Path(__file__).resolve().parents[1]
OUT = {"article": ROOT / "tests" / "data" / "expected.json", "full": ROOT / "tests" / "data" / "expected_full.json"}
PRESSURES = [0.05, 1.0, 10.0, 100.0]
TEMPERATURES = [250.0, 298.0, 350.0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-set", choices=isompd.MODEL_SETS, required=True)
    ms = ap.parse_args().model_set
    old = json.loads(OUT["article"].read_text())
    all_rows = {r["name"]: r for r in cli.read_inputs(ROOT / "examples" / "benchmark" / "test_set_inputs.csv")}
    rows = [all_rows[n] for n in old["names"]]
    exp = dict(names=old["names"], pressures_bar=PRESSURES, temperatures_K=TEMPERATURES, uptake_mol_kg={}, second_order_400K={}, distance_kx={},
               widom_only_n_max_predicted={})
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", isompd.ApplicabilityWarning)
        for model in isompd.MODELS:
            res = cli.predict_table(rows, model, model_set=ms)
            exp["uptake_mol_kg"][model] = {g: [[[float(x) for x in mpd.uptake(T, PRESSURES)] for T in TEMPERATURES] for mpd in res[g]] for g in isompd.GASES}
            if model == "kx":
                exp["second_order_400K"] = {g: [[float(x) for x in mpd.uptake(400.0, PRESSURES, order=2)] for mpd in res[g]] for g in isompd.GASES}
                exp["distance_kx"] = {g: [float(mpd.info["distance"]) for mpd in res[g]] for g in isompd.GASES}
            if model == "widom-only":
                exp["widom_only_n_max_predicted"] = {g: [float(mpd.info["n_max_predicted"]) for mpd in res[g]] for g in isompd.GASES}
    assert set(exp) == set(old), (sorted(exp), sorted(old))
    OUT[ms].write_text(json.dumps(exp))
    print("wrote", OUT[ms], "for", len(rows), "MOFs")


if __name__ == "__main__":
    main()
