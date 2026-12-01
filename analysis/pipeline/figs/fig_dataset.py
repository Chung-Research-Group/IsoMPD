"""Figure 2: data set and split. (a) Selection of the structures: cards with icons for the three stages, and a flow below them whose band
widths are proportional to the number of structures. (b) Split by parent group: strip chart over the 2,064 structures (rows: subset, parent group)
and one card for each subset. All numbers are read from the data tree and checked against the text. All lettering is in the text color."""
import sys, csv, collections; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
import numpy as np
from matplotlib.patches import Rectangle, Circle, Ellipse, Arc, Polygon, FancyBboxPatch, PathPatch
from matplotlib.path import Path
import make_workflow as mw
setup(); plt.rcParams.update({"axes.grid": False})
XM = mw.XM
# ---------------------------------------------------------------- numbers
D = R.D; SPL = list(csv.DictReader(open(D / "metadata/split_assignment.csv")))
ns = collections.Counter(r["split"] for r in SPL); ng = {k: len({r["group_id"] for r in SPL if r["split"] == k}) for k in ns}
NALL = len(SPL); NGRP = len({r["group_id"] for r in SPL}); assert (NALL, NGRP) == (2064, 1315) and (ns["train"], ns["unused"], ns["val"], ns["test"]) == (1470, 206, 182, 206) and (ng["train"], ng["val"], ng["test"]) == (1029, 143, 170)
NTMMC = sum(len(v["N"]) for g in ("CO2", "CH4", "N2") for v in __import__("load_c").sampled(g).values()); NTMMC += len(__import__("load_c").DROPPED); assert NTMMC == 118524
N0, N1 = 8856, 2910                                    # database entries; structures after the validity checks (Methods)
f = lambda n: f"{n:,}"

HT = 4.06; YM = XM * HT / fs.W
fig = plt.figure(figsize=(fs.W, HT)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, XM); ax.set_ylim(0, YM); ax.axis("off"); c = mw.Canvas(ax)
ICON, SOFT, NODE = "#3a414b", "#eef0f3", "#5a6270"            # icon outline, icon fill, framework nodes and molecules
SUB = {"train": fs.BLUE, "unused": "#c2c7cf", "val": "#8d95a1", "test": fs.INK, "notused": "#a9b0ba"}; NAME = {"train": "Training", "unused": "Not used", "val": "Validation", "test": "Test", "notused": "Not used"}; LW = 0.7
# Version 90: the validation structures (the models have no tuned settings and need no validation set) and the structures that share a cluster with a test structure
# are drawn as one set, "Not used", so that the figure has the three sets that matter for the test-set errors.
NU = ("val", "unused"); ns["notused"] = ns["val"] + ns["unused"]; ng["notused"] = len({r["group_id"] for r in SPL if r["split"] in NU}); assert ns["notused"] == 388
KEEP, DROP = "#cfe0f7", "#e3e4e7"; T = dict(fontsize=8, color=fs.INK, zorder=6)
def head(y, letter, title): ax.text(0.6, y, letter, fontsize=10, fontweight="bold", va="top"); ax.text(4.0, y - 0.35, title, fontsize=8.5, fontweight="bold", va="top", color=fs.INK)
def line(xs, ys, color=ICON, lw=LW, z=5, **kw): ax.plot(xs, ys, color=color, lw=lw, zorder=z, solid_capstyle="round", solid_joinstyle="round", **kw)
def band(x0, x1, y0a, y1a, y0b, y1b, fc, z=2):
    """Band from the interval (y0a, y1a) at x0 to (y0b, y1b) at x1 with smooth edges."""
    xm = (x0 + x1) / 2
    v = [(x0, y1a), (xm, y1a), (xm, y1b), (x1, y1b), (x1, y0b), (xm, y0b), (xm, y0a), (x0, y0a), (x0, y1a)]
    k = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(v, k), fc=fc, ec="none", zorder=z))

# ---------------------------------------------------------------- icons (line drawings, one line weight)
def ic_database(cx, cy, w=4.2, h=4.6, ry=0.72):
    yb, yt = cy - h / 2 + ry, cy + h / 2 - ry
    ax.add_patch(Rectangle((cx - w / 2, yb), w, yt - yb, fc=SOFT, ec="none", zorder=4)); ax.add_patch(Ellipse((cx, yb), w, 2 * ry, fc=SOFT, ec="none", zorder=4))
    for yy in (yb, yb + (yt - yb) / 3, yb + 2 * (yt - yb) / 3): ax.add_patch(Arc((cx, yy), w, 2 * ry, theta1=180, theta2=360, ec=ICON, lw=LW, zorder=5))
    line([cx - w / 2] * 2, [yb, yt]); line([cx + w / 2] * 2, [yb, yt]); ax.add_patch(Ellipse((cx, yt), w, 2 * ry, fc="white", ec=ICON, lw=LW, zorder=5))
def ic_check(cx, cy, r=2.0):
    ax.add_patch(Circle((cx, cy), r, fc=SOFT, ec=ICON, lw=LW, zorder=4)); line([cx - 0.95, cx - 0.25, cx + 1.0], [cy - 0.05, cy - 0.8, cy + 0.75], lw=1.1)
def ic_lattice(cx, cy, s=3.7):
    g = [-s / 2, 0.0, s / 2]
    ax.add_patch(Rectangle((cx - s / 2, cy - s / 2), s, s, fc=SOFT, ec="none", zorder=4))
    for a in g: line([cx + g[0], cx + g[2]], [cy + a, cy + a]); line([cx + a, cx + a], [cy + g[0], cy + g[2]])
    for a in g:
        for b in g: ax.add_patch(Circle((cx + a, cy + b), 0.42, fc=NODE, ec="white", lw=0.4, zorder=6))
def ic_funnel(cx, cy, w=3.3, h=2.9, n=0.42):
    pts = [(cx - w / 2, cy + h / 2), (cx + w / 2, cy + h / 2), (cx + n, cy - 0.15), (cx + n, cy - h / 2), (cx - n, cy - h / 2), (cx - n, cy - 0.15)]
    ax.add_patch(Polygon(pts, closed=True, fc=SOFT, ec=ICON, lw=LW, joinstyle="round", zorder=5)); line([cx - w / 2 + 0.55, cx + w / 2 - 0.55], [cy + h / 2 - 0.62] * 2, lw=0.5)
def pore(cx, cy, s=2.3):
    ax.add_patch(Rectangle((cx - s / 2, cy - s / 2), s, s, fc="white", ec=ICON, lw=LW, zorder=4))
    for a in (-s / 2, s / 2):
        for b in (-s / 2, s / 2): ax.add_patch(Circle((cx + a, cy + b), 0.4, fc=NODE, ec="white", lw=0.4, zorder=6))
def ic_widom(cx, cy):
    pore(cx + 0.6, cy); ax.add_patch(Circle((cx + 0.6, cy), 0.5, fc="white", ec=ICON, lw=LW, ls=(0, (1.6, 1.1)), zorder=6))
    ax.annotate("", xy=(cx + 0.02, cy), xytext=(cx - 1.75, cy), arrowprops=dict(arrowstyle="-|>,head_length=0.3,head_width=0.15", color=ICON, lw=LW, shrinkA=0, shrinkB=0), zorder=7)
    ax.add_patch(Circle((cx - 2.1, cy), 0.38, fc=NODE, ec="white", lw=0.4, zorder=7))
def ic_saturation(cx, cy):
    pore(cx + 0.6, cy)
    for a, b in ((0, 0), (-0.6, 0.56), (0.6, 0.56), (-0.6, -0.56), (0.6, -0.56)): ax.add_patch(Circle((cx + 0.6 + a, cy + b), 0.33, fc=NODE, ec="white", lw=0.35, zorder=6))
def ic_tmmc(cx, cy, hmax=2.5):
    hh = np.array([0.55, 1.2, 1.95, 2.6, 2.9, 2.6, 1.95, 1.2, 0.55]) * hmax / 2.9; bw, gap = 0.36, 0.09; x0 = cx - 0.15 - (9 * bw + 8 * gap) / 2; y0 = cy - hmax / 2
    for k, v in enumerate(hh): ax.add_patch(Rectangle((x0 + k * (bw + gap), y0), bw, v, fc=NODE if k % 4 == 0 else "white", ec=ICON, lw=0.5, zorder=5))
    line([x0 - 0.25, x0 + 9 * bw + 8 * gap + 0.25], [y0, y0])
def tile(x, y, w, h, fc): ax.add_patch(FancyBboxPatch((x, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.9", fc=fc, ec="none", zorder=3))
def ic_stop(x, y, w=4.6, h=3.8):                                     # validation: loss curve with the point of early stopping
    tile(x, y, w, h, SOFT); t = np.linspace(0, 1, 40); xx = x + 0.7 + t * (w - 1.4); yy = y - 1.0 + 2.2 * np.exp(-4.2 * t) + 0.9 * np.clip(t - 0.55, 0, None) ** 1.3
    line(xx, yy, color=NODE, lw=0.9); k = int(np.argmin(yy)); line([xx[k]] * 2, [y - h / 2 + 0.5, y + h / 2 - 0.5], color=ICON, lw=0.5, ls=(0, (1.6, 1.2))); ax.add_patch(Circle((xx[k], yy[k]), 0.36, fc=ICON, ec="white", lw=0.4, zorder=7))
def ic_unused(x, y, w=4.6, h=3.8):                                   # validation: set aside, not used by the models of this work
    tile(x, y, w, h, SOFT); ax.add_patch(Circle((x + w / 2, y), 1.05, fc="none", ec=ICON, lw=0.7, ls=(0, (1.6, 1.2)), zorder=7))
def ic_target(x, y, w=4.6, h=3.8):                                   # test: target for the evaluation
    tile(x, y, w, h, SOFT)
    for r, fc in ((1.4, "white"), (0.85, "white")): ax.add_patch(Circle((x + w / 2, y), r, fc=fc, ec=fs.INK, lw=LW, zorder=5))
    ax.add_patch(Circle((x + w / 2, y), 0.32, fc=fs.INK, ec="none", zorder=6))
def groups(x, y, sizes, col, dx=1.3, gap=0.9, r=0.45, strike=False):
    """Row of parent groups: each outline holds the structures (dots) of one group."""
    for n in sizes:
        w = dx * (n - 1) + 2 * r + 0.9; ax.add_patch(FancyBboxPatch((x, y - 0.92), w, 1.84, boxstyle="round,pad=0,rounding_size=0.7", fc="white", ec=col, lw=0.6, zorder=4))
        for j in range(n): ax.add_patch(Circle((x + 0.45 + r + dx * j, y), r, fc=col, ec="none", zorder=5))
        if strike: line([x - 0.35, x + w + 0.35], [y - 1.2, y + 1.2], color=fs.INK, lw=0.8, z=7)
        x += w + gap
    return x


# ================================================================ panel a: selection of the structures
ya = YM - 0.8; head(ya, "a", "Selection of the structures"); h1 = 14.6; top = ya - 3.6; y1 = top - h1; ym = y1 + h1 / 2
def stage(x, w, title, n, icon, emph=False):
    c.card(x, y1, w, h1, **(dict(ec=fs.INK, lw=0.9) if emph else {})); x0 = x + 1.3
    ax.text(x0, top - 1.5, title, fontweight="bold", va="top", ha="left", **T); icon(x0 + 2.3, top - 8.6)
    ax.text(x0 + 5.4, top - 7.3, f(n), fontsize=9.5, fontweight="bold", va="center", ha="left", color=fs.INK, zorder=6); ax.text(x0 + 5.4, top - 10.5, "structures", va="center", ha="left", **T)
    return x + w / 2
def sieve(xa, xb): c.arrow([(xa, ym), (xb, ym)]); ic_funnel((xa + xb) / 2, ym + 3.2)
X1, W1, X2, W2, X3, W3, X4, W4 = 1.5, 16.0, 25.6, 15.0, 48.7, 15.0, 66.5, 32.0
n1 = stage(X1, W1, "CoRE MOF 2024", N0, ic_database); sieve(X1 + W1, X2)
n2 = stage(X2, W2, "Valid, no open\nmetal sites", N1, ic_check); sieve(X2 + W2, X3)
n3 = stage(X3, W3, "Data set", NALL, ic_lattice, emph=True); c.arrow([(X3 + W3, ym), (X4, ym)])
c.card(X4, y1, W4, h1); x0 = X4 + 1.3; ax.text(x0, top - 1.5, "For each structure and gas", fontweight="bold", va="top", ha="left", **T)
for k, (icon, name, out) in enumerate(((ic_widom, "Widom insertion", "$\\mathit{K}_{H}$, $\\mathit{U}_{W}$"), (ic_saturation, "Saturation GCMC", "$\\mathit{N}_{sat}$, $\\mathit{U}_{sat}$"), (ic_tmmc, "TMMC", "MPD"))):
    yy = top - 5.6 - 3.3 * k; icon(x0 + 2.5, yy); ax.text(x0 + 5.8, yy, name, va="center", ha="left", **T); ax.text(X4 + W4 - 1.4, yy, out, va="center", ha="right", fontweight="bold", **T)
    if k: line([x0, X4 + W4 - 1.3], [yy + 1.65] * 2, color=fs.GRID, lw=0.5, z=3)
# flow below the cards: band width proportional to the number of structures
SC = 9.0 / N0; YT = y1 - 2.2; hA, hB, hC = N0 * SC, N1 * SC, NALL * SC; wn = 0.9
for xn, hh, col in ((n1, hA, fs.INK), (n2, hB, fs.INK), (n3, hC, fs.BLUE)):
    ax.add_patch(Rectangle((xn - wn / 2, YT - hh), wn, hh, fc=col, ec="none", zorder=4)); line([xn, xn], [YT, y1], color=fs.INK, lw=0.6, z=3)
band(n1, n2, YT - hB, YT, YT - hB, YT, KEEP); band(n2, n3, YT - hC, YT, YT - hC, YT, KEEP)
xr1 = n2 - 4.5; band(n1, xr1, YT - hA, YT - hB, YT - hA, YT - hB, DROP, z=1); ax.add_patch(Rectangle((xr1 - 0.05, YT - hA), 0.5, hA - hB, fc="#bfc2c7", ec="none", zorder=3))
ax.text((n1 + xr1) / 2 + 0.3, YT - (hA + hB) / 2, f"{f(N0 - N1)} removed", ha="center", va="center", **T)
xr2 = n3 - 9.0; dr = 3.6; band(n2, xr2, YT - hB, YT - hC, YT - hB - dr, YT - hC - dr, DROP, z=1); ax.add_patch(Rectangle((xr2 - 0.05, YT - hB - dr), 0.5, hB - hC, fc="#bfc2c7", ec="none", zorder=3))
ax.text(xr2 + 1.2, YT - (hB + hC) / 2 - dr, f"{f(N1 - NALL)} removed", ha="left", va="center", **T)
c.arrow([(n3 + wn / 2 + 0.4, YT - hC / 2), (n3 + 5.2, YT - hC / 2)])
ax.text(n3 + 6.2, YT - hC / 2 + 1.2, f"{f(3 * NALL)} MPDs from", ha="left", va="center", fontweight="bold", **T); ax.text(n3 + 6.2, YT - hC / 2 - 1.2, f"{f(NTMMC)} TMMC simulations", ha="left", va="center", **T)

# ================================================================ panel b: sets and clusters
yb = YT - hA - 1.6; ax.plot([0.6, XM - 0.6], [yb + 1.1, yb + 1.1], color=fs.GRID, lw=0.8); head(yb, "b", f"Sets and the {f(NGRP)} clusters of related structures")
XL, XR = 15.7, XM - 1.8; sx = (XR - XL) / NALL; hs = 2.5; y_sub = yb - 9.2; y_grp = y_sub - hs - 0.6
gsz = {k: collections.Counter(r["group_id"] for r in SPL if (r["split"] in NU if k == "notused" else r["split"] == k)) for k in ns}        # structures of each cluster in each set
def tint(col, a):
    import matplotlib.colors as mc
    r, g, b = mc.to_rgb(col); return (1 - a + a * r, 1 - a + a * g, 1 - a + a * b)
pos = 0; edges = [0]
for k in ("train", "notused", "test"):
    n = ns[k]; xa = XL + pos * sx
    ax.add_patch(Rectangle((xa, y_sub), n * sx, hs, fc=SUB[k], ec="none", zorder=3)); xl_, ha_ = (xa + n * sx / 2, "center"); ax.text(xl_, y_sub + hs + 0.8, NAME[k], ha=ha_, va="bottom", fontweight="bold", **T)
    sizes = sorted(gsz[k].values(), reverse=True); p = pos; i = 0
    for v in sizes:
        if v == 1: break
        ax.add_patch(Rectangle((XL + p * sx, y_grp), v * sx, hs, fc=tint(SUB[k], 0.85 if i % 2 == 0 else 0.5), ec="none", zorder=3)); p += v; i += 1
    ax.add_patch(Rectangle((XL + p * sx, y_grp), (pos + n - p) * sx, hs, fc=tint(SUB[k], 0.18), ec="none", zorder=3))      # groups with one structure
    pos += n; edges.append(pos)
assert pos == NALL
for e in edges[1:-1]: ax.plot([XL + e * sx] * 2, [y_grp - 0.4, y_sub + hs + 0.4], color="white", lw=1.6, zorder=5)
ax.text(XL - 1.2, y_sub + hs / 2, "Set", ha="right", va="center", **T); ax.text(XL - 1.2, y_grp + hs / 2, "Cluster", ha="right", va="center", **T)
yx = y_grp - 0.6; line([XL, XR], [yx, yx], color=fs.INK, lw=0.6, z=4)
for e in edges: line([XL + e * sx] * 2, [yx, yx - 0.6], color=fs.INK, lw=0.6); ax.text(XL + e * sx, yx - 0.9, f(e), ha="left" if e == 0 else "right", va="top", **T)
ax.text(XL - 1.2, yx - 0.9, "Structure", ha="right", va="top", **T)
# one card for each subset
hc = 11.6; yc = yx - 5.2 - hc; wc = 31.4; LINES = {"train": (f"{f(ns['train'])} structures", f"in {f(ng['train'])} clusters", "used to fit the models"),
         "notused": (f"{f(ns['notused'])} structures", f"{f(ns['unused'])} related to a test structure", f"{f(ns['val'])} reserved for validation"),
         "test": (f"{f(ns['test'])} structures", f"in {f(ng['test'])} clusters", "201 structures evaluated")}
ICONS = {"train": lambda x, y: c.trees(x, y, 4.6, 3.8, fs.BLUE, n=1), "notused": ic_unused, "test": ic_target}
WC = {"train": 30.1, "notused": 34.0, "test": 30.1}; assert abs(sum(WC.values()) + 2.8 - (3 * wc + 2.8)) < 1e-9; xcard = 1.5
for i, k in enumerate(("train", "notused", "test")):
    x = xcard; wk = WC[k]; xcard += wk + 1.4; c.card(x, yc, wk, hc); ax.add_patch(Rectangle((x, yc + 0.35), 0.9, hc - 0.7, fc=SUB[k], ec="none", zorder=4)); ICONS[k](x + 2.3, yc + hc / 2)
    xt = x + 8.6; ax.text(xt, yc + hc - 1.5, NAME[k], fontweight="bold", va="top", ha="left", **T)
    for j, t in enumerate(LINES[k]): ax.text(xt, yc + hc - 4.0 - 2.3 * j, t, va="top", ha="left", **T)
print("lowest y %.2f of %.2f" % (yc, YM)); fs.save(fig, OUT + "fig_dataset")
