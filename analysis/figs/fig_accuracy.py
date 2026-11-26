"""Figure 2: error of the predicted isotherms at 298 K (median over parent groups, 95% bootstrap interval), with the inputs of each predictor
as a matrix of filled and open squares. Rows in the order of the text (features.MAIN). The dotted gray line is the agreement of the reference MPDs
with GCMC for the four benchmark MOFs (median over the twelve cases of each gas)."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
import numpy as np
from matplotlib.patches import Rectangle
from matplotlib.legend_handler import HandlerTuple
import features as F
setup(); plt.rcParams.update({"axes.grid": False})
S = {(r["gas"], r["route"]): r for r in read("c_summary.csv")}
G20 = {r["gas"]: r for r in read("v64/gcmc20_summary.csv") if r["T"] == "298.0"}; assert all(int(G20[g]["n"]) == 20 for g in fs.GASES)   # version 102: 20 test MOFs, 298 K, eight pressures
BG = {g: float(G20[g]["ref"]) for g in fs.GASES}; GC = ("langmuir", "kn3", "kn3x", "kn3_geow"); print("reference MPDs against GCMC (20 test MOFs, 298 K):", BG)
val = lambda g, key: tuple(float(S[(g, key)][k]) for k in ("rmsre_median", "rmsre_lo", "rmsre_hi"))
NAVY = "#1d3f72"; KEYS = list(F.MAIN); MODELS = ("kn3", "kn3x", "kn3_geow")                        # the three models of the package are shaded
# one color and marker per model in all figures: Langmuir orange square, K(x) blue circle (open for the variants with fewer inputs), extended navy diamond, Widom-only green triangle
STYLE = lambda k: {"kn3": (fs.BLUE, "o", True), "kn2": (fs.BLUE, "o", False), "kn3_nousat": (fs.BLUE, "o", False), "langmuir": (fs.ORANGE, "s", True), "kn3x": (NAVY, "D", True), "kn3_geow": (fs.AQUA, "^", True)}.get(k, (fs.MUTED, "o", True))
COLS = ["$K_\\mathrm{H}$", "$U_\\mathrm{W}$", "$N_\\mathrm{sat}$", "$U_\\mathrm{sat}$", "geometry", "energy histograms", "$K_\\mathrm{H}$, $U_\\mathrm{W}$", "$N_\\mathrm{sat}$, $U_\\mathrm{sat}$"]
GROUPS = (("This gas", 0, 4), ("Structure", 4, 6), ("Other gases", 6, 8))
nrow = len(KEYS); PIT = 0.235; HEAD = 1.34; BOT = 0.80; W = fs.W; H = BOT + nrow * PIT + HEAD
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
        ax.plot([lo, hi], [yy, yy], color=col, lw=1.3, zorder=2, solid_capstyle="butt"); ax.plot([v], [yy], marker=mk, ms=5.2 if k in MODELS else 4.6, mfc=col if filled else "white", mec="white" if filled else col, mew=0.6 if filled else 1.0, ls="none", zorder=3)
        ax.annotate(f"{v:.1f}", xy=(hi, yy), xytext=(5, 0), textcoords="offset points", fontsize=8, color=fs.INK, va="center", ha="left")
        if k in GC: ax.plot([float(G20[g][k])], [yy - 0.34], marker=mk, ms=3.6, mfc="white", mec=fs.INK, mew=0.8, ls="none", zorder=3)   # against GCMC, 20 test MOFs
    ax.set_xscale("log"); ax.set_xlim(0.9, 60); fs.log_ticks(ax, "x", [1, 3, 10, 30], ["1", "3", "10", "30"]); ax.grid(axis="x", visible=True); ax.set_yticks([]); ax.spines["left"].set_visible(True)
    ax.set_xlabel("Median RMSRE (%)" if i == 1 else " "); fs.gas_title(ax, g); fs.letter(ax, let, dx=-2)
mk = lambda **kw: fs.line(fs.INK, ls="none", **kw)
h = [mk(marker="s", ms=5.2, mfc=fs.INK, mec=fs.INK, mew=0.7), mk(marker="s", ms=5.2, mfc="white", mec="#9aa0a8", mew=0.7), (mk(marker="s", ms=5.2, mfc="white", mec=fs.INK, mew=0.7), mk(marker="s", ms=2.4, mfc=fs.INK, mec=fs.INK, mew=0.0)),
     mk(marker="o", ms=3.6, mfc="white", mec=fs.INK, mew=0.8), fs.line(fs.MUTED, ls=fs.DOT, lw=0.9)]
boxed(fig.legend(h, ["input", "not an input", "predicted from the inputs", "model against GCMC", "reference MPDs against GCMC"], loc="lower center", bbox_to_anchor=(0.5, 0.005), ncol=5, handlelength=1.2, fontsize=8, columnspacing=0.9, handletextpad=0.4,
                 handler_map={tuple: HandlerTuple(ndivide=1)}))
print("rows:", [(k, [round(val(g, k)[0], 1) for g in fs.GASES]) for k in KEYS]); print("against GCMC:", {k: [round(float(G20[g][k]), 1) for g in fs.GASES] for k in GC}); fs.save(fig, OUT + "fig_accuracy")
