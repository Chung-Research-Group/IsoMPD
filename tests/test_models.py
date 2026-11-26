import json
import warnings
from pathlib import Path

import numpy as np
import pytest

import isompd
from isompd import cli, core, models

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = json.loads((Path(__file__).parent / "data" / "expected.json").read_text())            # models of the article
EXPECTED_SET = {"article": EXPECTED, "full": json.loads((Path(__file__).parent / "data" / "expected_full.json").read_text())}


@pytest.fixture(scope="module")
def rows():
    all_rows = {r["name"]: r for r in cli.read_inputs(ROOT / "examples" / "benchmark" / "test_set_inputs.csv")}
    return [all_rows[n] for n in EXPECTED["names"]]


@pytest.mark.parametrize("model_set", isompd.MODEL_SETS)
@pytest.mark.parametrize("model", isompd.MODELS)
def test_stored_predictions(rows, model, model_set):
    """The models reproduce uptakes stored when the model files were written."""
    EXPECTED = EXPECTED_SET[model_set]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", isompd.ApplicabilityWarning)
        res = cli.predict_table(rows, model, model_set=model_set)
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
        out = isompd.predict_extended(inputs, geometry, float(r["cell_mass"]), model_set="article")
        widom = {g: dict(henry=inputs[g]["henry"], u_widom=inputs[g]["u_widom"]) for g in isompd.GASES}
        w = isompd.predict_widom_only(widom, geometry, float(r["cell_mass"]), model_set="article")
    assert set(out) == set(isompd.GASES) and all(m.model == "kx-extended" for m in out.values())
    assert set(w) == set(isompd.GASES)
    for g in isompd.GASES:
        assert w[g].model == "widom-only" and w[g].variance is None
        assert np.isclose(w[g].info["n_max_predicted"], EXPECTED["widom_only_n_max_predicted"][g][1], rtol=1e-8)
        # the predicted saturation loading lies within a factor of two of the simulated value for this MOF
        assert 0.5 < w[g].info["n_max_predicted"] / int(r[f"{g}_n_max"]) < 2.0
    with pytest.raises(ValueError):
        isompd.predict_widom_only({"CO2": widom["CO2"]}, geometry, float(r["cell_mass"]))      # the three gases are needed


def test_inputs_do_not_depend_on_the_simulation_cell(rows):
    """K(0) and N_max enter per mass: a cell of twice the size gives the same regressor inputs."""
    z1 = models.features_kx(1.0, 50, -2000.0, 10.0, -2100.0)
    z2 = models.features_kx(1.0 + np.log(2.0), 100, -2000.0, 20.0, -2100.0)
    assert np.allclose(z1, z2, rtol=0, atol=1e-12)
    P = np.geomspace(0.05, 100.0, 30)
    for g in isompd.GASES:
        for r in rows:
            kw = dict(henry=float(r[f"{g}_henry"]), u_widom=float(r[f"{g}_u_widom"]), u_sat=float(r[f"{g}_u_sat"]) if r[f"{g}_u_sat"] else None)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", isompd.ApplicabilityWarning)
                a = isompd.predict(g, cell_mass=float(r["cell_mass"]), n_max=int(r[f"{g}_n_max"]), **kw)
                b = isompd.predict(g, cell_mass=2 * float(r["cell_mass"]), n_max=2 * int(r[f"{g}_n_max"]), **kw)
            assert b.n_max == 2 * a.n_max and np.isclose(a.info["distance"], b.info["distance"], rtol=1e-9)
            # same K(x) on twice the macrostates: the uptake per mass changes only through the discrete N
            assert np.allclose(b.uptake(298.0, P), a.uptake(298.0, P), rtol=0.02)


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


@pytest.mark.parametrize("model_set, n_training", [("article", 1470), ("full", 2064)])
def test_model_files(model_set, n_training):
    info = isompd.model_info(model_set=model_set)
    assert len(info) == 9
    for (name, gas), meta in info.items():
        assert meta["model"] == name and meta["gas"] == gas and meta["n_training"] == n_training
        m = models.load_model(name, gas, model_set)
        assert m.K.n_regressors == 13 and m.U.n_regressors == 14 and m.K.n_trees == 300
        assert (m.S is not None) == (name != "widom-only")
        assert (m.Nsat is not None) == (m.Usat is not None) == (name == "widom-only")
        assert meta["n_inputs"] == {"kx": 4, "kx-extended": 17, "widom-only": 11}[name]
    assert np.allclose(meta["nodes"], core.XN)


def test_default_model_set(rows):
    """The models trained on all MOFs are the default; the models of the article remain selectable and differ from them."""
    assert isompd.DEFAULT_MODEL_SET == "full"
    r = rows[0]
    kw = dict(cell_mass=float(r["cell_mass"]), henry=float(r["CO2_henry"]), u_widom=float(r["CO2_u_widom"]), n_max=int(r["CO2_n_max"]), u_sat=float(r["CO2_u_sat"]))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", isompd.ApplicabilityWarning)
        full, default, art = isompd.predict("CO2", model_set="full", **kw), isompd.predict("CO2", **kw), isompd.predict("CO2", model_set="article", **kw)
    assert np.array_equal(full.lnpi, default.lnpi) and not np.array_equal(full.lnpi, art.lnpi)
    with pytest.raises(ValueError):
        isompd.predict("CO2", model_set="other", **kw)
