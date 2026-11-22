import json
import warnings
from pathlib import Path

import numpy as np
import pytest

import isompd
from isompd import cli, core, models

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = json.loads((Path(__file__).parent / "data" / "expected.json").read_text())


@pytest.fixture(scope="module")
def rows():
    all_rows = {r["name"]: r for r in cli.read_inputs(ROOT / "examples" / "benchmark" / "test_set_inputs.csv")}
    return [all_rows[n] for n in EXPECTED["names"]]


@pytest.mark.parametrize("model", isompd.MODELS)
def test_stored_predictions(rows, model):
    """The models reproduce uptakes stored when the model files were written."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", isompd.ApplicabilityWarning)
        res = cli.predict_table(rows, model)
    P = EXPECTED["pressures_bar"]
    for g in isompd.GASES:
        for k, mpd in enumerate(res[g]):
            for t, T in enumerate(EXPECTED["temperatures_K"]):
                assert np.allclose(mpd.uptake(T, P), EXPECTED["uptake_mol_kg"][model][g][k][t], rtol=1e-8, atol=1e-12)
            if model == "kx":
                assert np.allclose(mpd.uptake(400.0, P, order=2), EXPECTED["second_order_400K"][g][k], rtol=1e-8, atol=1e-12)
                assert np.isclose(mpd.info["distance"], EXPECTED["distance_kx"][g][k], rtol=1e-5)


def test_single_and_table_agree(rows):
    r = rows[2]
    one = isompd.predict("CO2", cell_mass=float(r["cell_mass"]), henry=float(r["CO2_henry"]), u_widom=float(r["CO2_u_widom"]),
                         n_max=int(r["CO2_n_max"]), u_sat=float(r["CO2_u_sat"]))
    many = cli.predict_table(rows, "kx", ["CO2"])["CO2"][2]
    assert np.array_equal(one.lnpi, many.lnpi) and np.array_equal(one.energy, many.energy)
    assert one.n_max == int(r["CO2_n_max"]) and one.variance is not None and one.model == "kx"
    # the first step of the MPD is the Henry coefficient
    assert np.isclose(one.henry(), float(r["CO2_henry"]))
    # n_sat instead of n_max
    again = isompd.predict("CO2", cell_mass=float(r["cell_mass"]), henry=float(r["CO2_henry"]), u_widom=float(r["CO2_u_widom"]),
                           n_sat=int(r["CO2_n_max"]) / 1.1 + 0.3, u_sat=float(r["CO2_u_sat"]))
    assert again.n_max == one.n_max


def test_extended_and_widom_only(rows):
    r = rows[1]
    inputs = {g: dict(henry=float(r[f"{g}_henry"]), u_widom=float(r[f"{g}_u_widom"]), n_max=int(r[f"{g}_n_max"]),
                      u_sat=float(r[f"{g}_u_sat"]) if r[f"{g}_u_sat"] else None) for g in isompd.GASES}
    geometry = {k: float(r[k]) for k in isompd.GEOMETRY}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", isompd.ApplicabilityWarning)
        out = isompd.predict_extended(inputs, geometry, float(r["cell_mass"]))
        w = isompd.predict_widom_only("N2", cell_mass=float(r["cell_mass"]), henry=float(r["N2_henry"]), u_widom=float(r["N2_u_widom"]), geometry=geometry)
    assert set(out) == set(isompd.GASES) and all(m.model == "kx-extended" for m in out.values())
    assert w.model == "kx-geometry" and w.variance is None and "n_max_predicted" in w.info


def test_input_checks():
    kw = dict(cell_mass=15.0, henry=1e-5, u_widom=-2500.0)
    with pytest.raises(ValueError):
        isompd.predict("CO2", n_sat=80.0, **kw)                       # u_sat missing
    with pytest.raises(ValueError):
        isompd.predict("CO2", u_sat=-2800.0, **kw)                    # neither n_sat nor n_max
    with pytest.raises(ValueError):
        isompd.predict("H2", n_sat=80.0, u_sat=-2800.0, **kw)         # no model for this gas
    with pytest.raises(ValueError):
        isompd.predict("CO2", n_sat=80.0, u_sat=-2800.0, lnk0=1.0, **kw)   # both henry and lnk0
    with pytest.warns(isompd.ApplicabilityWarning):
        isompd.predict("CO2", n_sat=250.0, u_sat=-2800.0, **kw)       # outside the data set
    # fewer than one molecule in the cell at saturation: U_sat is not defined and not needed
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", isompd.ApplicabilityWarning)
        m = isompd.predict("CH4", cell_mass=3.0, henry=2e-7, u_widom=-900.0, n_sat=0.4)
    assert m.n_max == 4 and np.isnan(m.info["u_sat"])


def test_model_files():
    info = isompd.model_info()
    assert len(info) == 9
    for (name, gas), meta in info.items():
        assert meta["model"] == name and meta["gas"] == gas and meta["n_training"] == 1653
        m = models.load_model(name, gas)
        assert m.K.n_regressors == 13 and m.U.n_regressors == 14 and m.K.n_trees == 300
        assert (m.S is not None) == (name != "kx-geometry") and (m.Nmax is not None) == (name == "kx-geometry")
    assert np.allclose(meta["nodes"], core.XN)
