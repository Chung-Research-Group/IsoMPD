import csv
import json
import warnings
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("scipy")

import isompd
from isompd import cli, export, fit

ROOT = Path(__file__).resolve().parents[1]


class Langmuir:
    """Stand-in for an MPD: isotherms of a known Langmuir model."""

    def __init__(self, qs, b_ref, dH, T_ref=278.0):
        self.qs, self.b_ref, self.dH, self.T_ref = np.array(qs), np.array(b_ref), dH, T_ref

    def uptake(self, T, P):
        b = self.b_ref * np.exp(-self.dH / fit.R_GAS * (1 / T - 1 / self.T_ref))
        p = np.asarray(P) * 1e5
        return sum(q * bk * p / (1 + bk * p) for q, bk in zip(self.qs, b))


def test_fit_recovers_a_dual_site_model():
    qs = [3.0, 2.0]
    truth = {"CO2": Langmuir(qs, [2e-4, 3e-6], -32000.0), "N2": Langmuir(qs, [4e-6, 2e-7], -15000.0)}
    m = fit.fit_extended_langmuir(truth)
    assert m.n_sites == 2 and m.gases == ("CO2", "N2") and m.T_ref == 278.0
    assert np.allclose(m.qs, qs, rtol=1e-4)
    for g, t in truth.items():
        assert np.allclose(m.b_ref[g], t.b_ref, rtol=1e-3) and np.isclose(m.dH[g], t.dH, rtol=1e-3)
        assert np.allclose(m.pure(g, 308.0, [0.1, 1.0, 10.0]), t.uptake(308.0, [0.1, 1.0, 10.0]), rtol=1e-3)
        assert m.info["fit"][g]["median_deviation_pct"] < 0.1
        assert np.isclose(m.henry(g, 298.0), sum(t.qs * t.b_ref * np.exp(-t.dH / fit.R_GAS * (1 / 298.0 - 1 / 278.0))), rtol=1e-3)
    # in a mixture the stronger gas displaces the weaker one
    mix = m.mixture({"CO2": 0.15, "N2": 0.85}, 298.0)
    assert mix["N2"] < m.pure("N2", 298.0, 0.85) and mix["CO2"] < m.pure("CO2", 298.0, 0.15)


def test_fit_keeps_a_single_site_model():
    m = fit.fit_extended_langmuir({"CO2": Langmuir([4.0], [5e-5], -28000.0)}, weighting="uniform")
    assert m.n_sites == 1 and m.qs[1] == 0.0
    assert np.isclose(m.qs[0], 4.0, rtol=1e-4) and np.isclose(m.b_ref["CO2"][0], 5e-5, rtol=1e-3) and np.isclose(m.dH["CO2"], -28000.0, rtol=1e-3)


def aspen_loading(a, gases, p_bar, T):
    """Loadings in kmol/kg from the IP parameters with the equations of the Aspen forms."""
    IP = a["IP"]
    if a["form"] == "Dual-Site Langmuir 2":
        assert all(IP[k][1] == 0.0 and IP[k][5] == 0.0 for k in gases)    # Dual-Site Langmuir 2: no temperature coefficient of the capacities
        b1 = {k: IP[k][2] * np.exp(IP[k][3] / T) for k in gases}; b2 = {k: IP[k][6] * np.exp(IP[k][7] / T) for k in gases}
        d1 = 1 + sum(b1[k] * p_bar[k] for k in gases); d2 = 1 + sum(b2[k] * p_bar[k] for k in gases)
        return {g: IP[g][0] * b1[g] * p_bar[g] / d1 + IP[g][4] * b2[g] * p_bar[g] / d2 for g in gases}
    d = 1 + sum(IP[k][2] * np.exp(IP[k][3] / T) * p_bar[k] for k in gases)
    return {g: IP[g][0] * np.exp(IP[g][1] / T) * p_bar[g] / d for g in gases}


@pytest.mark.parametrize("sites", [1, 2])
def test_aspen_parameters_give_the_same_loadings(sites):
    qs, b = ([3.0, 2.0], {"CO2": [2e-4, 3e-6], "N2": [4e-6, 2e-7]}) if sites == 2 else ([4.0, 0.0], {"CO2": [5e-5, 0.0], "N2": [2e-6, 0.0]})
    m = fit.ExtendedLangmuir(("CO2", "N2"), sites, np.array(qs), {g: np.array(v) for g, v in b.items()}, {"CO2": -30000.0, "N2": -14000.0}, 278.0)
    a = export.aspen_parameters(m)
    assert a["form"] == ("Dual-Site Langmuir 2" if sites == 2 else "Extended Langmuir 2")
    for T in (278.0, 298.0, 340.0):
        p = {"CO2": 0.15, "N2": 0.85}
        w = aspen_loading(a, m.gases, p, T)
        q = m.mixture(p, T)
        for g in m.gases:
            assert np.isclose(1000.0 * w[g], q[g], rtol=1e-10)
    # b0 form used by the gPROMS file
    for g in m.gases:
        assert np.allclose(m.b0(g) * np.exp(-m.dH[g] / (fit.R_GAS * 300.0)), m.b(g, 300.0))


def test_files(tmp_path):
    m = fit.ExtendedLangmuir(("CO2", "N2"), 2, np.array([3.0, 2.0]), {"CO2": np.array([2e-4, 3e-6]), "N2": np.array([4e-6, 2e-7])}, {"CO2": -30000.0, "N2": -14000.0}, 278.0)
    paths = export.write(m, tmp_path, "2019[La][nan]3[ASR]4")
    assert [p.name for p in paths] == ["mof_2019_La_nan_3_ASR_4.json", "mof_2019_La_nan_3_ASR_4_aspen.txt", "mof_2019_La_nan_3_ASR_4_gproms.txt", "mof_2019_La_nan_3_ASR_4.m"]
    d = json.loads(paths[0].read_text())
    assert d["n_sites"] == 2 and d["qs_mol_per_kg"] == [3.0, 2.0] and d["aspen_adsorption"]["form"] == "Dual-Site Langmuir 2"
    assert "Dual-Site Langmuir 2" in paths[1].read_text() and "q_eq(i)" in paths[2].read_text() and "iso.q = @(p, T)" in paths[3].read_text()
    assert export.safe_name("UiO-66") == "UiO_66"
    with pytest.raises(ValueError):
        export.write(m, tmp_path, "x", ["excel"])


def test_fit_of_predicted_mpds_and_command(tmp_path):
    """Fit of the MPDs of a test MOF; the stored values are those of the fit of the article for this MOF."""
    rows = {r["name"]: r for r in cli.read_inputs(ROOT / "examples" / "benchmark" / "test_set_inputs.csv")}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", isompd.ApplicabilityWarning)
        res = cli.predict_table([rows["2019[Nd][nan]3[ASR]2"]], "kx", model_set="article")   # the fit of the article used this model
    m = fit.fit_extended_langmuir({g: res[g][0] for g in ("CO2", "N2", "CH4")})
    assert m.n_sites == 2
    assert np.allclose(m.qs, [1.3024657, 3.9586541], rtol=1e-2)      # fit of the article with the weights also in step 2 (version 121)
    assert np.allclose(m.b_ref["CO2"] * 1e5, [869.2633, 25.3044], rtol=2e-2) and np.isclose(m.dH["CO2"] / 1e3, -45.03, atol=0.3)
    cli.main(["fit", str(ROOT / "examples" / "quickstart" / "example_inputs.csv"), "-o", str(tmp_path), "--gases", "CO2", "N2", "--format", "aspen", "json"])
    with (tmp_path / "fit_summary.csv").open() as fh:
        summary = list(csv.DictReader(fh))
    assert len(summary) == 6 and all(r["n_sites"] in ("1", "2") for r in summary)
    assert len(list(tmp_path.glob("*_aspen.txt"))) == 6 and len(list(tmp_path.glob("*.json"))) == 6
    # a single-site model can be forced; it fits the dual-site isotherms of this MOF less closely
    m1 = fit.fit_extended_langmuir({g: res[g][0] for g in ("CO2", "N2")}, n_sites=1)
    assert m1.n_sites == 1 and export.aspen_parameters(m1)["form"] == "Extended Langmuir 2"
    assert m1.info["fit"]["CO2"]["median_deviation_pct"] > m.info["fit"]["CO2"]["median_deviation_pct"]
