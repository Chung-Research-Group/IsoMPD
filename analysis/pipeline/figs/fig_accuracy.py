"""Figure 3 (version 105): distribution of the errors of the predicted isotherms at 298 K over the clusters of the test MOFs (half violins, interquartile range, median), with the inputs of each predictor
as a matrix of filled and open squares. Rows in the order of the text (features.MAIN). The dotted gray line is the agreement of the reference MPDs
with GCMC for the four benchmark MOFs (median over the twelve cases of each gas)."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
import numpy as np
from matplotlib.patches import Rectangle
from matplotlib.legend_handler import HandlerTuple
import features as F, collections
from scipy.stats import gaussian_kde
setup(); plt.rcParams.update({"axes.grid": False})
S = {(r["gas"], r["route"]): r for r in read("c_summary.csv")}
G20 = {r["gas"]: r for r in read("v64/gcmc20_summary.csv") if r["T"] == "298.0"}; assert all(int(G20[g]["n"]) == 20 for g in fs.GASES)   # version 102: 20 test MOFs, 298 K, eight pressures
BG = {g: float(G20[g]["ref"]) for g in fs.GASES}; GC = ("langmuir", "kn3", "kn3x", "kn3_geow"); print("reference MPDs against GCMC (20 test MOFs, 298 K):", BG)
val = lambda g, key: tuple(float(S[(g, key)][k]) for k in ("rmsre_median", "rmsre_lo", "rmsre_hi"))
_by = collections.defaultdict(lambda: collections.defaultdict(list))
for r in read("c_metrics_by_mof.csv"): _by[(r["gas"], r["route"])][r["group"]].append(float(r["rmsre"]))
CL = {k: np.array([np.mean(v[q]) for q in sorted(v)]) for k, v in _by.items()}   # mean error of each cluster of test MOFs, as in metrics_c.py
XLO, XHI = 0.3, 200.0
NAVY = "#1d3f72"; KEYS = list(F.MAIN); MODELS = ("kn3", "kn3x", "kn3_geow")                        # the three models of the package are shaded
# one color and marker per model in all figures: Langmuir orange square, K(x) blue circle (open for the variants with fewer inputs), extended navy diamond, Widom-only green triangle
STYLE = lambda k: {"kn3": (fs.BLUE, "o", True), "kn2": (fs.BLUE, "o", False), "kn3_nousat": (fs.BLUE, "o", False), "langmuir": (fs.ORANGE, "s", True), "kn3x": (NAVY, "D", True), "kn3_geow": (fs.AQUA, "^", True)}.get(k, (fs.MUTED, "o", True))
COLS = ["$K_\\mathrm{H}$", "$U_\\mathrm{W}$", "$N_\\mathrm{sat}$", "$U_\\mathrm{sat}$", "geometry", "energy histograms", "$K_\\mathrm{H}$, $U_\\mathrm{W}$", "$N_\\mathrm{sat}$, $U_\\mathrm{sat}$"]
GROUPS = (("This gas", 0, 4), ("Structure", 4, 6), ("Other gases", 6, 8))
nrow = len(KEYS); PIT = 0.30; HEAD = 1.34; BOT = 1.00; W = fs.W; H = BOT + nrow * PIT + HEAD
fig = plt.figure(figsize=(W, H)); y0 = BOT / H; hh = nrow * PIT / H
XLAB, XN, XM, CW, NC, GAP = 0.04, 1.78, 1.84, 0.185, 8, 0.07; XP = XM + NC * CW + 2 * GAP + 0.14; xcol = lambda j: XM + j * CW + GAP * ((j > 3.99) + (j > 5.99)); PW = (W - XP - 0.08 - 2 * 0.1) / 3
YL = (-(nrow - 1) - 0.5, 0.5)                                            # rows at y = 0, -1, ...
ypos = [-i for i in range(len(KEYS))]
am = fig.add_axes([0, y0, XP / W - 0.01, hh]); am.set_xlim(0, XP - 0.01 * W); am.set_ylim(*YL); am.axis("off")
sq = 0.092; ry = sq / PIT                                               # side of a square (in); height of a square in row units
for k, yy in zip(KEYS, ypos):
    if k in MODELS: am.add_patch(Rectangle((0.0, yy - 0.5), XP, 1.0, fc="#e8f0fb", ec="none", zorder=0))
    am.text(XLAB, yy, F.MAIN_NAME[k], ha="left", va="center", fontsize=8, color=fs.INK, fontweight="bold" if k in MODELS else "normal")
    am.text(XN, yy, F.NFEAT[k][1].replace(" to ", "–"), ha="right", va="center", fontsize=8, color=fs.INK)
    for j, v in enumerate(F.main_inputs(k)):
        x = xcol(j + 0.5)
        am.add_patch(Rectangle((x - sq / 2, yy - ry / 2), sq, ry, fc=fs.INK if v == 1 else "white", ec=fs.INK if v else "#9aa0a8", lw=0.7, zorder=3))
        if v == 2: am.add_patch(Rectangle((x - sq / 4, yy - ry / 4), sq / 2, ry / 2, fc=fs.INK, ec="none", zorder=4))
ytop = 0.5 + 0.15
for j, c in enumerate(COLS): am.text(xcol(j + 0.5), ytop, c, rotation=90, ha="center", va="bottom", fontsize=8, color=fs.INK, clip_on=False)
yb = ytop + 0.98 / PIT                                                  # brackets above the rotated labels
for lab, a, b in GROUPS:
    am.plot([xcol(a + 0.01) + 0.03, xcol(b - 0.01) - 0.03], [yb, yb], color=fs.INK, lw=0.6, clip_on=False); am.text((xcol(a + 0.01) + xcol(b - 0.01)) / 2, yb + 0.25, lab.replace(" ", "\n") if lab != "This gas" else lab, ha="center", va="bottom", fontsize=8, color=fs.INK, linespacing=1.0, clip_on=False)
am.text(XLAB, ytop, "Model", ha="left", va="bottom", fontsize=8, fontweight="bold", clip_on=False); am.text(XN, ytop, "Inputs", ha="right", va="bottom", fontsize=8, fontweight="bold", clip_on=False)
for i, (g, let) in enumerate(zip(fs.GASES, "abc")):
    ax = fig.add_axes([(XP + i * (PW + 0.1)) / W, y0, PW / W, hh]); ax.set_ylim(*YL)
    ax.axvline(BG[g], color=fs.MUTED, lw=0.8, ls=fs.DOT, zorder=1)
    for k, yy in zip(KEYS, ypos):
        v, lo, hi = val(g, k); col, mk, filled = STYLE(k)
        if k in MODELS: ax.add_patch(Rectangle((0.01, yy - 0.5), 1e4, 1.0, fc="#e8f0fb", ec="none", zorder=0))
        if k == "kn3": ax.axvline(v, color=fs.BLUE, lw=0.6, ls=fs.DASH, zorder=1)
        c = CL[(g, k)]; assert len(c) == 165 and abs(np.median(c) - v) < 1e-6, (g, k)
        q1, q3 = np.percentile(c, [25, 75]); base = yy - 0.06
        lx = np.linspace(np.log10(XLO), np.log10(XHI), 400); d = gaussian_kde(np.log10(c))(lx); d = 0.44 * d / d.max()          # half violin, cut at the axis limits
        ax.fill_between(10 ** lx, base, base + d, color=col, alpha=0.30 if filled else 0.16, lw=0, zorder=2); ax.plot(10 ** lx, base + d, color=col, lw=0.6, zorder=2)
        ax.plot([q1, q3], [base, base], color=col, lw=2.2, zorder=3, solid_capstyle="butt")
        ax.plot([v], [base], marker=mk, ms=5.2 if k in MODELS else 4.6, mfc=col if filled else "white", mec="white" if filled else col, mew=0.6 if filled else 1.0, ls="none", zorder=4)
        ax.text(q3 * 1.12, yy - 0.30, f"{v:.1f}", fontsize=8, color=fs.INK, va="center", ha="left", zorder=4)       # below the half violin, right of the interquartile range
        if k in GC: ax.plot([float(G20[g][k])], [yy - 0.30], marker=mk, ms=3.6, mfc="white", mec=fs.INK, mew=0.8, ls="none", zorder=4)   # against GCMC, 20 test MOFs
        assert k not in GC or float(G20[g][k]) < q3, (g, k)
    ax.set_xscale("log"); ax.set_xlim(XLO, XHI); fs.log_ticks(ax, "x", [1, 10, 100], ["1", "10", "100"]); ax.grid(axis="x", visible=True); ax.set_yticks([]); ax.spines["left"].set_visible(True)
    ax.set_xlabel("RMSRE (%)" if i == 1 else " "); fs.gas_title(ax, g); fs.letter(ax, let, dx=-2)
mk = lambda **kw: fs.line(fs.INK, ls="none", **kw)
h = [mk(marker="s", ms=5.2, mfc=fs.INK, mec=fs.INK, mew=0.7), mk(marker="s", ms=5.2, mfc="white", mec="#9aa0a8", mew=0.7), (mk(marker="s", ms=5.2, mfc="white", mec=fs.INK, mew=0.7), mk(marker="s", ms=2.4, mfc=fs.INK, mec=fs.INK, mew=0.0)),
     mk(marker="o", ms=3.6, mfc="white", mec=fs.INK, mew=0.8), fs.line(fs.MUTED, ls=fs.DOT, lw=0.9), Rectangle((0, 0), 1, 1, fc=fs.BLUE, alpha=0.30, ec=fs.BLUE, lw=0.6), fs.line(fs.BLUE, lw=2.2), mk(marker="o", ms=4.6, mfc=fs.BLUE, mec="white", mew=0.6)]
boxed(fig.legend(h, ["input", "not an input", "predicted from the inputs", "model against GCMC (median)", "reference MPDs against GCMC", "distribution over clusters", "interquartile range", "median"], loc="lower center", bbox_to_anchor=(0.5, 0.005), ncol=4, handlelength=1.2, fontsize=8, columnspacing=0.9, handletextpad=0.4,
                 handler_map={tuple: HandlerTuple(ndivide=1)}))
print("rows:", [(k, [round(val(g, k)[0], 1) for g in fs.GASES]) for k in KEYS]); print("against GCMC:", {k: [round(float(G20[g][k]), 1) for g in fs.GASES] for k in GC}); fs.save(fig, OUT + "fig_accuracy")
