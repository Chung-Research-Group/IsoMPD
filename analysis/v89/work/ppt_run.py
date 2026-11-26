"""Version 89: figures for slides. Runs a figure script with (1) the panel letters hidden and (2) every saved file redirected to /home/claude/x/v89/ppt/raw
(PDF, SVG with text as outlines, PNG at 600 dpi). The figure files of the manuscript are not touched. Usage: python3 -I ppt_run.py <script> [arguments of the script]"""
import os, sys, runpy
sys.path.insert(0, "/home/claude/paper/scripts"); sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/x/v14/c/figs")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.text as mtext
from matplotlib.figure import Figure
OUT = "/home/claude/x/v89/ppt/raw"; _orig = Figure.savefig; LET = set("abcdefgh")
def _hide(fig):
    n = 0
    for t in fig.findobj(mtext.Text):
        s = t.get_text().strip()
        if s in LET and str(t.get_fontweight()) in ("bold", "700", "heavy") and t.get_visible(): t.set_visible(False); n += 1
        elif " (panel " in t.get_text(): t.set_text(t.get_text().split(" (panel ")[0]); n += 1      # a reference to a panel letter inside a label
    return n
def savefig(self, fname, *a, **kw):
    n = _hide(self); base, ext = os.path.splitext(os.path.basename(str(fname))); ext = ext.lower() or ".png"
    if ext == ".png": kw["dpi"] = 600
    out = os.path.join(OUT, base + ext); r = _orig(self, out, *a, **kw)
    if ext == ".pdf":
        with matplotlib.rc_context({"svg.fonttype": "path"}): _orig(self, os.path.join(OUT, base + ".svg"), **{k: v for k, v in kw.items() if k != "dpi"})
    print(f"[slides] {base}{ext}: {n} panel letters hidden", flush=True); return r
Figure.savefig = savefig; plt.savefig = lambda fname, *a, **kw: plt.gcf().savefig(fname, *a, **kw)
script = sys.argv[1]; sys.argv = [script] + sys.argv[2:]; runpy.run_path(script, run_name="__main__")
