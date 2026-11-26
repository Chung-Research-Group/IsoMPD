"""TOC graphic (3.25 in x 1.75 in).
Upper band: the IsoMPD logo (no frame) and the cost of the model inputs per MOF, with the cost of TMMC as run in this work (no ratio: it omits the training cost).
Lower band, below a thin rule: two simulations (a MOF, and the two inputs that each simulation gives) -> K(x) model (ln K against the loading, TMMC and model)
-> isotherms at three temperatures. The TMMC reference and the model have the same two line styles in both plots, named in one boxed legend.
Lengths on the background axes are in inches. The numbers are read from the tables of the manuscript.
Earlier versions: fig_toc_v40.py.bak, fig_toc_v41_onerow.py.bak, fig_toc_v42.py.bak, fig_toc_v44.py.bak (logo and cost in two tiles below the panels)."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
import itertools, re
import numpy as np
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.lines import Line2D
import matplotlib.image as mpimg
setup(); plt.rcParams.update({"axes.grid": False}); g = "CO2"; b = R.build(g); m = open(OUT + "fig_route_example.txt").read().strip(); n = b["n"][m]
l0, e0, _ = b["ref"][m]; lk, ek = b["routes"]["kn3"][m]; lnK = lambda l: np.diff(l) + np.log(np.arange(1, len(l)))
# --- numbers ---------------------------------------------------------------------------------------------------------------------------
C = {}
for line in open(TAB / "c_cost.csv"):
    if line.startswith('"'): name, rest = line[1:].split('",', 1); C[name] = float(rest.split(",")[0])
c_ref, c_in = C["TMMC, every fourth macrostate (reference MPDs)"], C["Widom (10,000 cycles) + saturation GCMC"]; ratio = c_ref / c_in   # version 88: Widom insertions of 10,000 cycles
assert round(c_ref) == 262 and round(c_in, 1) == 3.8 and 68 < ratio < 70, (c_ref, c_in, ratio)   # 31.2 per MOF, 32.2 with the inputs counted for TMMC; shown as ">30"
row = [l for l in open("/home/claude/paper/tables_v14/tab_accuracy.tex") if l.startswith("$K(x)$\\tn{b}")]; assert len(row) == 1
err = [re.match(r"\s*(?:\\textbf\{)?([0-9.]+)", c).group(1) for c in row[0].rstrip("\\\n ").split("&")[-3:]]; print("K(x) model, median RMSRE of Table 1:", err)
# --- canvas ----------------------------------------------------------------------------------------------------------------------------
W, H = 3.25, 1.75; TS = 6.6; MG = 0.08                           # size (in), lettering (pt), outer margin (in)
NAVY, ACC, SLATE, RULE = "#12355B", "#2C69A5", "#3E4C5E", "#C9D3E0"   # colors of the logo; rule between the two bands
fig = plt.figure(figsize=(W, H)); bg = fig.add_axes([0, 0, 1, 1]); bg.set_axis_off(); bg.set_xlim(0, W); bg.set_ylim(0, H)
ax_in = lambda x, y, w, h: fig.add_axes([x / W, y / H, w / W, h / H])
def arrow(p, q): bg.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=7, lw=0.9, color=fs.INK, shrinkA=0, shrinkB=0))
def logo(xl, yc, hh):
    """IsoMPD logo (mark and wordmark, without the tagline), left edge at xl, centered at height yc, with a mark of height hh (inches).
    Geometry, colors, and font are those of docs/logo/make_logo.py of the package; all elements are vector shapes."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import PathPatch, Circle
    from matplotlib.transforms import Affine2D
    NAVY, LBLUE, ORANGE, LIGHT, PALE = "#12355B", "#2C69A5", "#F08A24", "#8FBFEA", "#DCEBFA"; s = hh / 120.0
    fp = FontProperties(fname="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf")
    t1 = TextPath((0, 0), "Iso", size=86, prop=fp); w1 = float(t1.get_extents().x1); t2 = TextPath((0, 0), "MPD", size=86, prop=fp); w2 = float(t2.get_extents().x1)
    x0 = xl; y0 = yc - hh / 2          # lower left corner of the mark
    Pt = lambda x, y: (x0 + x * s, y0 + (120.0 - y) * s)                 # logo coordinates have y downward
    bg.add_patch(FancyBboxPatch((x0, y0), hh, hh, boxstyle=f"round,pad=0,rounding_size={26 * s}", fc=NAVY, ec="none", zorder=8))
    h = np.array([0.20, 0.42, 0.70, 0.92, 1.0, 0.84, 0.56, 0.28]); nb, wb, gap, base, top = len(h), 7.0, 3.4, 98.0, 47.0; left = 65.0 - (nb * wb + (nb - 1) * gap) / 2.0
    for i, hi in enumerate(h):
        bg.add_patch(FancyBboxPatch(Pt(left + i * (wb + gap), base), wb * s, hi * (base - top) * s, boxstyle=f"round,pad=0,rounding_size={2.2 * s}", fc=PALE if i == int(np.argmax(h)) else LIGHT, ec="none", zorder=9))
    tt = np.linspace(0.0, 1.0, 60); q = 6.0 * tt / (1.0 + 5.0 * tt); pts = np.array([Pt(15.0 + 89.0 * a_, 98.0 - 77.0 * b_) for a_, b_ in zip(tt, q)]); lw = lambda u: u * s * 72.0
    bg.plot(pts[:, 0], pts[:, 1], color=NAVY, lw=lw(10.5), solid_capstyle="round", solid_joinstyle="round", zorder=10)
    bg.plot(pts[:, 0], pts[:, 1], color=ORANGE, lw=lw(5.2), solid_capstyle="round", solid_joinstyle="round", zorder=11)
    bg.add_patch(Circle(tuple(pts[-1]), 6.3 * s, fc=ORANGE, ec=NAVY, lw=lw(2.6), zorder=12))
    for tp, dx, col in ((t1, 150.0, NAVY), (t2, 150.0 + w1 + 2.0, LBLUE)):
        bg.add_patch(PathPatch(tp, fc=col, ec="none", lw=0, transform=Affine2D().scale(s).translate(x0 + dx * s, y0 + 36.0 * s) + bg.transData, zorder=9))
    return x0, y0, (150.0 + w1 + 2.0 + w2) * s, hh
def txt(x, y, s, size=TS, **k): return bg.text(x, y, s, ha=k.pop("ha", "center"), va=k.pop("va", "center"), fontsize=size, color=k.pop("color", fs.INK), **k)
# --- upper band: the logo, and the cost of the inputs relative to TMMC -------------------------------------------------------------------
YL, HL = 1.495, 0.35; x0l, y0l, wl, _ = logo(MG, YL, HL)
X = chr(215); xr = W - MG
big = txt(xr, YL + 0.052, f"Inputs: {c_in:.1f} core-h per MOF", TS + 1.0, ha="right", fontweight="bold", color=ACC)
fig.canvas.draw(); xb = bg.transData.inverted().transform(big.get_window_extent(fig.canvas.get_renderer()))[0][0] - 0.07
txt(xr, YL - 0.062, f"TMMC as run here: {c_ref:.0f} core-h", TS + 0.2, ha="right", color=SLATE)
YR = 1.262; bg.plot([MG, W - MG], [YR, YR], color=RULE, lw=0.6, solid_capstyle="butt")
# --- lower band: two simulations -> K(x) model -> isotherms -----------------------------------------------------------------------------
YH = 1.155; YT = 1.055; YA = 0.245                              # baseline of the heads; top of the panels; bottom of the two plots
cx, WM, HM = MG + 0.42, 0.84, 0.535; ai = ax_in(cx - WM / 2, YT - HM, WM, HM); ai.set_axis_off()
img = mpimg.imread("/home/claude/x/v14/c/figs/struct_work/uio66.png"); cxp = 150; cyp = int(round((img.shape[0] - (img.shape[1] - 2 * cxp) * HM / WM) / 2)); assert cyp >= 0; img = img[cyp:img.shape[0] - cyp, cxp:img.shape[1] - cxp]
im = ai.imshow(img, extent=(0, WM, 0, HM), interpolation="lanczos"); ai.set_xlim(0, WM); ai.set_ylim(0, HM)
clip = FancyBboxPatch((0.006, 0.006), WM - 0.012, HM - 0.012, boxstyle="round,pad=0,rounding_size=0.05", transform=ai.transData, fc="none", ec=NAVY, lw=0.8); ai.add_patch(clip); im.set_clip_path(clip)
txt(cx, YH, "Two simulations", TS + 0.4, fontweight="bold")
HB = 0.135
for k_, (name, s1, s2) in enumerate((("Widom", "$K_\\mathrm{H}$", "$U_\\mathrm{W}$"), ("GCMC", "$N_\\mathrm{sat}$", "$U_\\mathrm{sat}$"))):
    yb = YT - HM - 0.035 - (k_ + 1) * HB - k_ * 0.028
    bg.add_patch(FancyBboxPatch((cx - WM / 2 + 0.006, yb), WM - 0.012, HB, boxstyle="round,pad=0,rounding_size=0.035", fc="#EEF3FA", ec=ACC, lw=0.6))
    txt(cx - WM / 2 + 0.05, yb + HB / 2 - 0.004, name, TS - 0.6, ha="left", color=NAVY); x1 = cx - WM / 2 + 0.385
    bg.plot([x1, x1], [yb + 0.024, yb + HB - 0.024], color=ACC, lw=0.5, solid_capstyle="butt")
    txt(x1 + 0.12, yb + HB / 2 - 0.004, s1, TS - 0.6); txt(x1 + 0.33, yb + HB / 2 - 0.004, s2, TS - 0.6)
REF = dict(color=fs.INK, lw=1.6, solid_capstyle="round"); MOD = dict(color=fs.BLUE, lw=1.3, ls=(0, (3.2, 1.6)))
XK, WK = 1.36, 0.72; a1 = ax_in(XK, YA, WK, YT - YA); x0 = np.arange(n - 1) / (n - 2); xk = np.arange(len(lk) - 1) / (len(lk) - 2)
a1.plot(x0, lnK(l0), **REF); a1.plot(xk, lnK(lk), **MOD)
a1.plot([0], [b["k0"][m]], marker="o", ms=4.2, mfc="white", mec=fs.INK, mew=0.9, ls="none", zorder=5, clip_on=False)
a1.set_ylim(lnK(l0).min() - 2.6, b["k0"][m] + 1.2); a1.set_xlim(0, 1); a1.set_yticks([]); a1.set_ylabel("ln $K$", fontsize=TS, labelpad=1.5)
a1.set_xticks([0, 1]); a1.set_xticklabels(["0", "$N_\\mathrm{sat}$"], fontsize=TS); a1.tick_params(axis="x", length=2, width=0.6, pad=1.5); a1.set_xlabel("loading", fontsize=TS, labelpad=-6.8)
a1.annotate("$K_\\mathrm{H}$", (0, b["k0"][m]), xytext=(4.5, 2.0), textcoords="offset points", fontsize=TS, color=fs.INK, ha="left", va="bottom")
leg = a1.legend([Line2D([], [], **REF), Line2D([], [], **MOD)], ["TMMC", "Model"], loc="lower left", fontsize=TS - 0.6, handlelength=1.45, handletextpad=0.45,
                borderpad=0.35, labelspacing=0.2, borderaxespad=0.4); boxed(leg)
txt(XK + WK / 2, YH, "$K(x)$ model", TS + 0.4, fontweight="bold")
XI, WI = 2.47, 0.70; a2 = ax_in(XI, YA, WI, YT - YA); P = np.geomspace(3e-3, 100, 100); Mc = b["Mc"][m]
for T in (250.0, 298.0, 350.0):
    a2.plot(P, R.loading(l0, e0, T, P) / Mc, **REF); a2.plot(P, R.loading(lk, ek, T, P) / Mc, **MOD)
a2.set_xscale("log"); a2.set_yscale("log"); a2.set_xlim(3e-3, 100); a2.set_ylim(a2.get_ylim()[0], a2.get_ylim()[1] * 2.3); a2.set_xticks([]); a2.set_yticks([]); a2.minorticks_off()
a2.set_xlabel("pressure", fontsize=TS, labelpad=2.5); a2.set_ylabel("uptake", fontsize=TS, labelpad=1.5)
a2.text(0.05, 0.965, "250 K", transform=a2.transAxes, ha="left", va="top", fontsize=TS - 0.6, color=fs.INK)
a2.text(0.965, 0.04, "350 K", transform=a2.transAxes, ha="right", va="bottom", fontsize=TS - 0.6, color=fs.INK)
a2.annotate("", xy=(0.80, 0.20), xytext=(0.215, 0.815), xycoords="axes fraction", arrowprops=dict(arrowstyle="-|>", mutation_scale=5, lw=0.6, color=fs.INK, shrinkA=0, shrinkB=0), zorder=6)
txt(XI + WI / 2, YH, "Isotherms", TS + 0.4, fontweight="bold")
ym = (YT + YA) / 2; arrow((cx + WM / 2 + 0.045, ym), (XK - 0.20, ym)); arrow((XK + WK + 0.055, ym), (XI - 0.19, ym))
# --- checks: nothing outside the figure, no overlapping text ---------------------------------------------------------------------------
fig.canvas.draw(); RD = fig.canvas.get_renderer()
tx = list(bg.texts) + list(a1.texts) + list(a2.texts) + leg.get_texts() + [a1.xaxis.label, a1.yaxis.label, a2.xaxis.label, a2.yaxis.label] + list(a1.get_xticklabels())
items = [(t_.get_text(), t_.get_window_extent(RD)) for t_ in tx if t_.get_text().strip()]
for (a_, ba), (c_, bb) in itertools.combinations(items, 2):
    if ba.overlaps(bb): print("TEXT OVERLAP:", repr(a_), "|", repr(c_))
for a_, ba in items:
    if ba.x0 < 0 or ba.y0 < 0 or ba.x1 > fig.bbox.x1 or ba.y1 > fig.bbox.y1: print("OUTSIDE FIGURE:", repr(a_))
(lx0, ly0), (lx1, ly1) = bg.transData.transform([(x0l, y0l), (x0l + wl + 0.05, y0l + HL)])      # the logo with a clear space of 0.05 in to its right
for a_, ba in items:
    if ba.x0 < lx1 and ba.x1 > lx0 and ba.y0 < ly1 and ba.y1 > ly0: print("TEXT OVER THE LOGO:", repr(a_))
print("logo: x %.2f to %.2f in; smallest lettering (pt): %.1f" % (x0l, x0l + wl, min(t_.get_fontsize() for t_ in tx if t_.get_text().strip())))
fig.savefig(OUT + "fig_toc.pdf", dpi=600); fig.savefig(OUT + "fig_toc.png", dpi=600); plt.close(fig); print("saved; ratio", round(ratio, 2))
