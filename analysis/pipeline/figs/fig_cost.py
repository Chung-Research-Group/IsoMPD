"""Figure 5: (a) cost of the simulations per MOF for the three gases, by route (bars); (b) cost of TMMC for all MOFs divided by the cost of the K(x) route
with the TMMC simulations of its training set included, against the number of MOFs (as panel b of the earlier fig_scaling.py; the bars for the sizes of the
ToBaCCo and hMOF databases are in fig_scaling_si.py, Supporting Information)."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
from matplotlib.patches import Patch
setup(); plt.rcParams.update({"axes.grid": False}); KG = 8
C = {}
for line in open(TAB / "c_cost.csv"):
    if line.startswith('"'): name, rest = line[1:].split('",', 1); C[name] = float(rest.split(",")[0])
tmmc = C["TMMC, every fourth macrostate (reference MPDs)"]; c22 = C["GCMC, 22 pressures, one temperature"]; GS = read("c_gcmc20_summary.csv")[0]; c8, c8_3T = float(GS["gcmc_298_mean"]), float(GS["gcmc_3T_mean"])   # version 137: GCMC at 8 pressures measured for the 20 test MOFs
w100 = C["Widom (100,000 cycles), N_sat from geometry"]; w10 = C["Widom (10,000 cycles), N_sat from geometry"]; sat = C["Widom (100,000 cycles) + saturation GCMC"] - w100; c_in = w10 + sat   # version 88: inputs with Widom insertions of 10,000 cycles
DARK, LIGHT = "#39424e", "#b9bec6"                     # neutral tones: the hues of the models (Figures 3 to 5) are not used for kinds of simulations
# label, segments [(value, kind)], cost at three temperatures (or None), estimated?
ROWS = [("head", "Simulation"),
        ("TMMC, every fourth macrostate", [(tmmc, "iso")], None, False),
        ("GCMC, 22 pressures", [(c22, "iso")], None, True),
        ("GCMC, 8 pressures", [(c8, "iso")], c8_3T, False),
        ("head", "Predicted MPD"),
        ("$K(x)$ and extended $K(x)$ models", [(w10, "widom"), (sat, "sat")], None, False),
        ("Widom-only model", [(w10, "widom")], None, False)]
COL = {"iso": fs.MUTED, "widom": DARK, "sat": LIGHT}; X0, XMAX = 0.1, 3000.0   # version 102: logarithmic axis
fig = plt.figure(figsize=(fs.W, 3.05)); ax = fig.add_axes([0.305, 0.275, 0.265, 0.635]); bx = fig.add_axes([0.685, 0.275, 0.295, 0.635])
ypos = [-i for i in range(len(ROWS))]
for r, y in zip(ROWS, ypos):
    if r[0] == "head": continue
    lab, segs, three, est = r; left = X0; total = sum(v for v, k in segs)
    for v, k in segs:                                   # stacked segments on the logarithmic axis: each ends at the cumulative value
        ax.barh(y, (left if left > X0 else 0.0) + v - left, left=left, height=0.62, color=COL[k], edgecolor="white", linewidth=0.8, zorder=3); left = total if left == X0 and len(segs) == 1 else (v if left == X0 else left + v)
    if three: ax.barh(y, three - total, left=total, height=0.62, facecolor="none", edgecolor=fs.MUTED, linewidth=0.8, linestyle=(0, (2.5, 1.5)), zorder=2)
    ax.text((three or total) * 1.18, y, (f"{total:.0f}" if total >= 100 else f"{total:.1f}") + (f" ({three:.0f})" if three else "") + ("*" if est else ""), va="center", ha="left", fontsize=8, clip_on=False)
ax.tick_params(axis="y", length=0); ax.set_ylim(min(ypos) - 0.7, 0.55)
for r, y in zip(ROWS, ypos):
    if r[0] == "head" and y != 0: ax.axhline(y + 0.25, color=fs.GRID, lw=0.6, zorder=0)
ax.set_xscale("log"); ax.set_xlim(X0, XMAX); ax.set_xticks([0.1, 1, 10, 100, 1000]); ax.set_xticklabels(["0.1", "1", "10", "100", "1000"]); ax.minorticks_off(); ax.set_xlabel("Core-hours per MOF (logarithmic axis)"); ax.grid(axis="x", visible=True)
ax.set_yticks(ypos); ax.set_yticklabels([r[1] if r[0] == "head" else r[0] for r in ROWS])
for t, r in zip(ax.get_yticklabels(), ROWS): t.set_fontweight("bold" if r[0] == "head" else "normal"); t.set_fontsize(8)
ax.text(-1.14, 1.065, "a", transform=ax.transAxes, fontsize=10, fontweight="bold", va="center")
h = [Patch(fc=fs.MUTED, ec="white"), Patch(fc=DARK, ec="white"), Patch(fc=LIGHT, ec="white")]
boxed(fig.legend(h, ["TMMC or GCMC", "Widom insertion", "saturation GCMC"], loc="lower left", bbox_to_anchor=(0.012, 0.012), ncol=3, fontsize=8, handlelength=1.3, borderpad=0.4, columnspacing=1.2))
# (b) cost of TMMC for all MOFs divided by the cost of the K(x) route with its training set
LC = {(r["sampling"], int(r["n_train"])): r for r in read("c_learning_cost.csv")}; FULL, R200 = LC[("full", 1470)], LC[("random", 200)]; T_full = float(FULL["tmmc_train_core_hours"]); T_200 = float(R200["tmmc_train_core_hours"]); NTR = int(FULL["n_train"])
DB = [("This work", 2064), ("ToBaCCo", 13512), ("hMOF", 137953), ("ARC-MOF", 280000)]; N = np.geomspace(1e3, 1e6, 300); lim = (tmmc + c_in) / c_in; gain = lambda Ct, n_=N: n_ * (tmmc + c_in) / (Ct + n_ * c_in)
l1, = bx.plot(N, gain(T_full), color=fs.BLUE, lw=1.3); l2, = bx.plot(N, gain(T_200), color=fs.BLUE, lw=1.3, ls=fs.DASH); bx.axhline(lim, color=fs.BLUE, lw=1.0, ls=fs.DOT); bx.axhline(1.0, color=fs.INK, lw=0.6, zorder=0)
fmt = lambda v: f"{v:.1f}" if v < 10 else f"{v:.0f}"
bx.set_xscale("log"); bx.set_yscale("log"); bx.set_xlim(1e3, 1e6)
for lab, n_ in DB: bx.axvline(n_, color=fs.MUTED, lw=0.6, ls=fs.DOT, zorder=0)
top = bx.secondary_xaxis("top"); top.set_xticks([n for _, n in DB]); top.set_xticklabels([lab if lab != "ARC-MOF" else "" for lab, _ in DB]); top.tick_params(axis="x", length=0, pad=2); top.minorticks_off(); [t.set_ha({"hMOF": "right"}.get(t.get_text(), "center")) for t in top.get_xticklabels()]
bx.annotate("ARC-MOF", xy=(280000, 1.0), xycoords=bx.get_xaxis_transform(), xytext=(-5, 2), textcoords="offset points", ha="left", va="bottom", fontsize=8, color=fs.INK, annotation_clip=False)   # the label ends at the right edge of the figure
for Ct, mk, row in ((T_full, "o", FULL), (T_200, "s", R200)):
    for j, (lab, n_) in enumerate(DB):
        v = gain(Ct, float(n_)); assert f"ratio_N{n_}" not in row or abs(v - float(row[f"ratio_N{n_}"])) < 0.01, (lab, v); bx.plot([n_], [v], marker=mk, ms=4.6, mfc="white", mec=fs.BLUE, mew=1.0, ls="none", zorder=4)
        if mk == "o" and v < 2: bx.text(n_ * 1.5, v * 0.98, fmt(v), ha="left", va="center", fontsize=8, color=fs.INK)        # above the line of equal cost
        elif mk == "o": bx.text(n_ * 1.2, v * 0.93, fmt(v), ha="left", va="top", fontsize=8, color=fs.INK)
        elif j == 0: bx.text(n_ * 1.2, v * 0.93, fmt(v), ha="left", va="top", fontsize=8, color=fs.INK)
        elif j < 2: bx.text(n_ * 0.84, v * 1.08, fmt(v), ha="right", va="bottom", fontsize=8, color=fs.INK)
        elif j == 2: bx.text(n_ * 0.9, lim * 1.1, fmt(v), ha="right", va="bottom", fontsize=8, color=fs.INK)
        else: bx.text(n_ * 1.12, lim * 1.1, fmt(v), ha="left", va="bottom", fontsize=8, color=fs.INK)
bx.text(2.6e3, lim * 1.1, f"limit, {lim:.0f}", ha="left", va="bottom", fontsize=8, color=fs.INK); bx.text(8.6e5, 1.12, "equal computational cost", ha="right", va="bottom", fontsize=8, color=fs.INK, zorder=6)   # version 108: no white box, so that the dotted lines stay visible
bx.set_ylim(0.5, 160); bx.set_yticks([1, 2, 5, 10, 20, 50, 100]); bx.set_yticklabels(["1", "2", "5", "10", "20", "50", "100"]); bx.minorticks_off()
bx.set_xlabel("Number of MOFs"); bx.set_ylabel("Computational cost of TMMC /\nthat of the $K(x)$ route"); bx.text(-0.27, 1.065, "b", transform=bx.transAxes, fontsize=10, fontweight="bold", va="center")
boxed(fig.legend([l1, l2], [f"{NTR:,} training MOFs", "200 training MOFs"], loc="lower right", bbox_to_anchor=(0.988, 0.012), ncol=2, fontsize=8, handlelength=2.1, borderpad=0.4, columnspacing=1.2))
print("costs:", dict(tmmc=round(tmmc, 2), gcmc22=round(c22, 2), gcmc8=round(c8, 2), inputs=round(c_in, 3), short=round(w10 + sat, 3), widom=round(w100, 3), widom_short=round(w10, 3), limit=round(lim, 1)))
fs.save(fig, OUT + "fig_cost")
