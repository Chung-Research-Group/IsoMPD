"""End-to-end test of the browser app in Chrome: start `isompd app`, load the example, predict, and download.

Needs Playwright and a Pyodide distribution on this computer (the app loads Pyodide from the internet otherwise):

    ISOMPD_PYODIDE_DIR=/path/to/pyodide python -m pytest tests/test_app_browser.py

The test is skipped without these.
"""
import functools
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

PYODIDE_DIR = os.environ.get("ISOMPD_PYODIDE_DIR")
pw = pytest.importorskip("playwright.sync_api")
pytestmark = pytest.mark.skipif(not PYODIDE_DIR or not Path(PYODIDE_DIR, "pyodide.js").is_file(), reason="set ISOMPD_PYODIDE_DIR to a Pyodide distribution")


class _CORS(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

    def log_message(self, *a):
        pass


@pytest.fixture(scope="module")
def servers():
    from isompd import app
    pyo = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_CORS, directory=PYODIDE_DIR))
    threading.Thread(target=pyo.serve_forever, daemon=True).start()
    srv = app.make_server(port=0, pyodide_url=f"http://127.0.0.1:{pyo.server_address[1]}/")
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/"
    srv.shutdown()
    pyo.shutdown()


def _browser(p):
    for kw in (dict(channel="chrome"), dict(executable_path="/usr/bin/google-chrome"), {}):
        try:
            return p.chromium.launch(**kw)
        except Exception:
            continue
    pytest.skip("no Chromium browser")


def test_example_end_to_end(servers, tmp_path):
    from isompd import export, fit, models, web
    with pw.sync_playwright() as p:
        browser = _browser(p)
        page = browser.new_page(accept_downloads=True, viewport={"width": 1280, "height": 900})
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(servers)
        page.locator(".engine-ready").wait_for(timeout=180_000)                    # Pyodide and the package are loaded
        page.get_by_role("button", name="Example", exact=True).click()
        page.wait_for_function("document.querySelector('#cell-mass').value !== ''")
        page.get_by_role("button", name="Predict").click()
        page.get_by_role("heading", name="Files").wait_for(timeout=120_000)
        page.screenshot(path=str(tmp_path / "app.png"), full_page=True)
        assert page.locator(".files .file").count() == 6
        with page.expect_download() as d:
            page.get_by_role("button", name="mof_0000_Co_dia_3_ASR_1_aspen.txt").click()
        text = Path(d.value.path()).read_text()
        # the same file from CPython
        ex = web.example()
        mpds = {g: models.predict(g, cell_mass=ex["cell_mass"], **ex["inputs"][g]) for g in ("CO2", "CH4", "N2")}
        m = fit.fit_extended_langmuir(mpds, temperatures=[278, 298, 318])
        ref = export.aspen_text(m, ex["name"])
        rows = lambda t: [line for line in t.splitlines() if line[:3] in ("CO2", "CH4", "N2,")]
        got, want = rows(text), rows(ref)
        assert len(got) == len(want) == 6
        for a, b in zip(got, want):
            va, vb = [float(x) for x in a.split(",")[1:]], [float(x) for x in b.split(",")[1:]]
            assert all(abs(x - y) <= 1e-6 * max(abs(y), 1e-30) for x, y in zip(va, vb)), (a, b)
        # the other two models
        for label in ("Extended", "Widom-only"):
            page.get_by_role("button", name=label, exact=True).click()
            page.get_by_role("button", name="Predict").click()
            page.locator(".busy").wait_for(state="detached", timeout=120_000)
            assert page.locator(".results .error").count() == 0 and page.locator(".inputs .error").count() == 0
        page.screenshot(path=str(tmp_path / "app_widom_only.png"), full_page=True)
        # the logo goes back to the first page: empty inputs, no results, Python still loaded
        page.get_by_role("link", name="IsoMPD: back to the first page").click()
        page.wait_for_function("document.querySelector('#cell-mass').value === ''")
        assert page.locator(".files").count() == 0 and page.locator(".error").count() == 0
        assert page.locator(".engine-ready").count() == 1
        page.get_by_role("button", name="Example", exact=True).click()
        page.wait_for_function("document.querySelector('#cell-mass').value !== ''")
        browser.close()
    assert not errors, errors
