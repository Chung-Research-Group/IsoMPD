import csv
from pathlib import Path

import numpy as np

from isompd import cli, raspa

ROOT = Path(__file__).resolve().parents[1]


def test_predict_command(capsys):
    cli.main(["predict", "--gas", "CO2", "--cell-mass", "16.89791", "--henry", "1.07089e-3", "--u-widom", "-4781.5",
              "--n-sat", "107.88", "--u-sat", "-4232.8", "-T", "298", "-P", "0.1", "1", "--model-set", "article"])
    lines = [l for l in capsys.readouterr().out.splitlines() if l and not l.startswith("#")]
    assert lines[0] == "T_K,P_bar,uptake_mol_kg,edge_probability" and len(lines) == 3
    assert np.isclose(float(lines[2].split(",")[2]), 3.938, atol=2e-3)       # value of the model of the article
    cli.main(["predict", "--gas", "CO2", "--cell-mass", "16.89791", "--henry", "1.07089e-3", "--u-widom", "-4781.5",
              "--n-sat", "107.88", "--u-sat", "-4232.8", "-T", "298", "-P", "1"])
    out = capsys.readouterr().out
    assert "model kx (full)" in out and np.isclose(float(out.splitlines()[-1].split(",")[2]), 3.938, rtol=0.1)   # default: model trained on all MOFs


def test_batch_command(tmp_path):
    out = tmp_path / "isotherms.csv"
    for model in ("kx", "kx-extended", "widom-only"):
        cli.main(["batch", str(ROOT / "examples" / "quickstart" / "example_inputs.csv"), "-o", str(out), "--model", model, "--gases", "CO2", "N2", "-T", "278", "318", "-P", "0.1", "1", "10"])
        with out.open() as fh:
            rows = list(csv.DictReader(fh))
        assert len(rows) == 6 * 2 * 2 * 3 and {r["model"] for r in rows} == {model}
        assert all(float(r["uptake_mol_kg"]) > 0 for r in rows)


def test_read_saturation_output():
    r = raspa.read_saturation(Path(__file__).parent / "data" / "saturation_gcmc_CO2.data")
    assert r["gas"] == "CO2" and np.isclose(r["n_sat"], 118.3297) and np.isclose(r["cell_mass"], 32.429128063612010)
    assert np.isclose(r["u_sat"], (-276896.05450 - 79062.78246) / 118.3297)
