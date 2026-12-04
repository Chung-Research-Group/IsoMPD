"""The functions of the browser app (isompd.web) and the page builder (isompd.app)."""
import json
import re
import threading
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import pytest

from isompd import app, models, web

pytest.importorskip("scipy")
DATA = Path(__file__).parent / "data"


def spec(model="kx", **kw):
    ex = web.example()
    s = dict(name=ex["name"], model=model, model_set="full", gases=["CO2", "CH4", "N2"], cell_mass=ex["cell_mass"], inputs=ex["inputs"],
             geometry=ex["geometry"], temperatures=[278, 298, 318], pressures=dict(min=0.05, max=100, n=20), fit=dict(enabled=True))
    s.update(kw)
    return s


def run(s):
    return json.loads(web.call("run", json.dumps(s)))


@pytest.mark.parametrize("model", models.MODELS)
def test_run_gives_isotherms_fit_and_files(model):
    r = run(spec(model))
    assert "error" not in r
    assert r["gases"] == ["CO2", "CH4", "N2"]
    for g in r["gases"]:
        for row in r["isotherms"][g]:
            assert len(row["q"]) == 20 and np.all(np.diff(row["q"]) > 0)
    assert r["fit"]["n_sites"] in (1, 2)
    kinds = [f["kind"] for f in r["files"]]
    assert kinds == ["isotherms", "mpd", "aspen", "matlab", "json", "inputs"]
    assert all("gproms" not in f["name"] for f in r["files"])


def test_run_agrees_with_the_api():
    ex = web.example()
    r = run(spec(gases=["CO2"]))
    mpd = models.predict("CO2", cell_mass=ex["cell_mass"], **ex["inputs"]["CO2"])
    P = np.geomspace(0.05, 100, 20)
    np.testing.assert_allclose(r["isotherms"]["CO2"][1]["q"], mpd.uptake(298, P), rtol=1e-7)
    assert r["mpd"]["CO2"]["n_max"] == mpd.n_max


def test_needed_files():
    assert web.needed(spec(gases=["N2"])) == ["full/kx_N2.npz"]
    assert web.needed(spec("widom-only", gases=["N2"], model_set="article")) == [f"article/widom_only_{g}.npz" for g in ("CO2", "CH4", "N2")]


@pytest.mark.parametrize("change, message", [
    (dict(cell_mass=None), "mass of the simulation cell"),
    (dict(inputs={"CO2": dict(u_widom=-3000, n_sat=10, u_sat=-3000)}), "Henry coefficient"),
    (dict(inputs={"CO2": dict(henry=-1, u_widom=-3000, n_sat=10, u_sat=-3000)}), "must be positive"),
    (dict(model="widom-only", geometry={}), "geometric descriptor"),
    (dict(temperatures=[]), "temperatures"),
    (dict(pressures=dict(min=10, max=1, n=5)), "pressure range"),
    (dict(gases=[]), "select one gas"),
])
def test_errors_are_messages(change, message):
    s = spec(gases=["CO2"])
    s.update(change)
    r = run(s)
    assert message in r["error"]


def test_fit_can_be_off():
    r = run(spec(gases=["CO2"], fit=dict(enabled=False)))
    assert r["fit"] is None
    assert [f["kind"] for f in r["files"]] == ["isotherms", "mpd", "inputs"]


WIDOM = """Framework Mass:  {mass} [g/mol]
        [CO2] Average Henry coefficient: 6.13955e-04 +/- 1.0e-06 [mol/kg/Pa]
        [CO2] Average  <U_gh>_1-<U_h>_0:  -3763.97 +/- 5.0 [K]
Simulation finished
"""


def test_read_raspa_files():
    sat = (DATA / "saturation_gcmc_CO2.data").read_text(errors="replace")
    mass = float(re.findall(r"^Framework Mass:\s+(\S+)", sat, re.M)[-1])
    r = json.loads(web.call("raspa", json.dumps(dict(files=[dict(name="w.data", text=WIDOM.format(mass=mass)), dict(name="s.data", text=sat),
                                                         dict(name="other.txt", text="nothing")]))))
    assert set(r["inputs"]["CO2"]) == {"henry", "u_widom", "n_sat", "u_sat"}
    assert r["cell_mass"] == pytest.approx(mass / 1000)
    assert any(n.startswith("other.txt: not read") for n in r["notes"])
    r = json.loads(web.call("raspa", json.dumps(dict(files=[dict(name="w.data", text=WIDOM.format(mass=2 * mass)), dict(name="s.data", text=sat)]))))
    assert any("different mass" in n for n in r["notes"])


def test_page_holds_the_configuration():
    html = app.page("https://example.org/pyodide/")
    assert app.PLACEHOLDER not in html
    cfg = json.loads(re.search(r'<script id="isompd-config" type="application/json">(.*?)</script>', html, re.S).group(1))
    assert cfg["pyodide"] == "https://example.org/pyodide/"
    assert "isompd/web.py" in cfg["package"] and "isompd/app.py" not in cfg["package"]


def test_server_gives_the_page_and_the_models_only():
    srv = app.make_server(port=0, model_sets=("full",))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        assert b"isompd-config" in urllib.request.urlopen(base + "/").read()
        assert urllib.request.urlopen(base + "/models/full/kx_CO2.npz").read()[:2] == b"PK"
        for path in ("/models/article/kx_CO2.npz", "/models/full/../../web.py", "/web.py", "/models/full/meta.npz"):
            with pytest.raises(urllib.error.HTTPError):
                urllib.request.urlopen(base + path)
    finally:
        srv.shutdown()
        srv.server_close()


def test_write_site(tmp_path):
    index = app.write_site(tmp_path / "site", model_sets=("article",))
    assert index.read_text().count('id="isompd-config"') == 1
    assert sorted(p.name for p in (tmp_path / "site" / "models" / "article").iterdir()) == sorted(
        f"{m.replace('-', '_')}_{g}.npz" for m in models.MODELS for g in ("CO2", "CH4", "N2"))
