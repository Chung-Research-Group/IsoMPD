"""The browser app: build the page and serve it (``isompd app``).

The page is one HTML file (src/isompd/app/isompd_app.html, built from the folder workbench/). It runs
this package in the browser with Pyodide. This module puts a configuration into the page: the package
version, the Pyodide address, the source files of the package, and the model sets. The page
downloads the model files that a calculation needs from the address models/<set>/<file>.npz next to it.

``serve`` starts a web server on this computer (127.0.0.1) that gives the page and the model files.
``write_site`` writes the page and the model files into a folder, for a static web server.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import resources
from pathlib import Path
from urllib.parse import urlsplit

from . import __version__, models

PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.29.5/full/"
PLACEHOLDER = "__ISOMPD_CONFIG__"
REPOSITORY = "https://github.com/Chung-Research-Group/IsoMPD"
_MODEL_FILE = re.compile(r"^/models/(full|article)/((?:kx|kx_extended|widom_only)_(?:CO2|CH4|N2)\.npz)$")


def _package_dir():
    return resources.files("isompd")


def package_files():
    """The .py files of the package as {"isompd/<name>": text}. The page writes them into Pyodide."""
    out = {}
    for f in sorted(_package_dir().iterdir(), key=lambda p: p.name):
        if f.name.endswith(".py") and f.name != "app.py":
            out[f"isompd/{f.name}"] = f.read_text(encoding="utf-8")
    return out


def model_path(model_set, name):
    return _package_dir() / "data" / "models" / model_set / name


def config(pyodide_url=PYODIDE_URL, model_sets=models.MODEL_SETS):
    """The configuration of the page."""
    url = pyodide_url if pyodide_url.endswith("/") else pyodide_url + "/"
    return dict(version=__version__, pyodide=url, repository=REPOSITORY, package=package_files(), modelSets=list(model_sets), models="models/")


def template():
    f = _package_dir() / "app" / "isompd_app.html"
    if not f.is_file():
        raise FileNotFoundError("the page template src/isompd/app/isompd_app.html is missing; build it in workbench/ (npm run build)")
    return f.read_text(encoding="utf-8")


def page(pyodide_url=PYODIDE_URL, model_sets=models.MODEL_SETS):
    """The page with its configuration, as HTML text."""
    html = template()
    if html.count(PLACEHOLDER) != 1:
        raise ValueError("the page template must hold the placeholder for the configuration one time")
    data = json.dumps(config(pyodide_url, model_sets)).replace("<", "\\u003c")      # the text cannot close the script element
    return html.replace(PLACEHOLDER, data)


def write_site(directory, pyodide_url=PYODIDE_URL, model_sets=models.MODEL_SETS):
    """Write index.html and the model files into a folder. Returns the path of index.html."""
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page(pyodide_url, model_sets), encoding="utf-8")
    for ms in model_sets:
        target = d / "models" / ms
        target.mkdir(parents=True, exist_ok=True)
        for f in (_package_dir() / "data" / "models" / ms).iterdir():
            if f.name.endswith(".npz"):
                with f.open("rb") as src, open(target / f.name, "wb") as dst:
                    shutil.copyfileobj(src, dst)
    return d / "index.html"


def make_server(host="127.0.0.1", port=0, pyodide_url=PYODIDE_URL, model_sets=models.MODEL_SETS):
    """A web server that gives the page at / and the model files at /models/<set>/<file>.npz. Nothing else."""
    body = page(pyodide_url, model_sets).encode("utf-8")
    sets = set(model_sets)

    class Handler(BaseHTTPRequestHandler):
        def _send(self, code, data, ctype, head_only=False):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if not head_only:
                self.wfile.write(data)

        def _answer(self, head_only):
            path = urlsplit(self.path).path
            if path in ("/", "/index.html"):
                return self._send(200, body, "text/html; charset=utf-8", head_only)
            m = _MODEL_FILE.match(path)
            if m and m.group(1) in sets:
                f = model_path(m.group(1), m.group(2))
                if f.is_file():
                    return self._send(200, f.read_bytes(), "application/octet-stream", head_only)
            return self._send(404, b"not found\n", "text/plain; charset=utf-8", head_only)

        def do_GET(self):
            self._answer(False)

        def do_HEAD(self):
            self._answer(True)

        def log_message(self, fmt, *args):
            pass

    return ThreadingHTTPServer((host, port), Handler)


def serve(host="127.0.0.1", port=0, open_browser=True, pyodide_url=PYODIDE_URL, model_sets=models.MODEL_SETS):
    """Serve the page until Ctrl+C. port 0 takes a free port."""
    server = make_server(host, port, pyodide_url, model_sets)
    url = f"http://{host}:{server.server_address[1]}/"
    print(f"IsoMPD app: {url}  (Ctrl+C stops the server)", file=sys.stderr)
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
