"""Cost of the isotherm data of N MOFs (three gases) with the training set included, with the mean costs per MOF of this data set.
(a) Total cost against the number of MOFs. (b) Cost of TMMC for all MOFs divided by the cost of the K(x) route with its training set; the numbers of MOFs
of this data set, of the ToBaCCo database, and of the hMOF database are marked with the value of the ratio (logarithmic axis). (c, d) Costs for the sizes of the ToBaCCo database (13,512) and of the hMOF database (137,953), as bars.
Routes: TMMC for all MOFs (with the inputs that it uses); GCMC at eight pressures and three temperatures or at 298 K (measured for the 20 test MOFs); K(x) model with the
TMMC cost of its training set (the training MOFs of this work, or 200 MOFs drawn at random) added to the inputs of all MOFs; K(x) model, inputs only (trained model reused).
The costs assume MOFs of the kind of this data set; the transfer of the model to these databases was not tested."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
import numpy as np, matplotlib
from matplotlib.lines import Line2D
setup(); plt.rcParams.update({"axes.grid": False})
C = {}
for line in open(TAB / "c_cost.csv"):
    if line.startswith('"'): name, rest = line[1:].split('",', 1); C[name] = float(rest.split(",")[0])
c_tm, c_in = C["TMMC, every fourth macrostate (reference MPDs)"], C["Widom (10,000 cycles) + saturation GCMC"]; g8 = None; GS = read("c_gcmc20_summary.csv")[0]; g3T, g1T = float(GS["gcmc_3T_mean"]), float(GS["gcmc_298_mean"])   # version 137: measured, 20 test MOFs
LC = {(r["sampling"], int(r["n_train"])): r for r in read("c_learning_cost.csv")}; FULL, R200 = LC[("full", 1470)], LC[("random", 200)]; T_full = float(FULL["tmmc_train_core_hours"]); T_200 = float(R200["tmmc_train_core_hours"])
NTR = int(FULL["n_train"]); print("c_TMMC %.2f c_in %.3f GCMC8 (3T) %.2f C_train %.0f C_train(200) %.0f, training MOFs %d" % (c_tm, c_in, g3T, T_full, T_200, NTR))
tint = lambda c, f: tuple(1 - f + f * v for v in matplotlib.colors.to_rgb(c))
ROUTES = [  # label, cost(N), color, line style, fill of the bar, drawn as a line in panel a
    ("TMMC, all MOFs", lambda N: N * (c_tm + c_in), fs.INK, "-", fs.INK, True),
    ("GCMC, 8 pressures, 3 temperatures", lambda N: g3T * N, fs.ORANGE, "-", fs.ORANGE, True),
    ("GCMC, 8 pressures, 298 K", lambda N: g1T * N, fs.ORANGE, fs.DASH, tint(fs.ORANGE, 0.45), False),
    (f"$K(x)$, {NTR:,} training MOFs", lambda N: T_full + N * c_in, fs.BLUE, "-", fs.BLUE, True),
    ("$K(x)$, 200 training MOFs", lambda N: T_200 + N * c_in, fs.BLUE, fs.DASH, tint(fs.BLUE, 0.55), True),
    ("$K(x)$, inputs only", lambda N: N * c_in, fs.BLUE, fs.DOT, tint(fs.BLUE, 0.25), False),
]
DB = [("This work", 2064), ("ToBaCCo", 13512), ("hMOF", 137953), ("ARC-MOF", 280000)]; N = np.geomspace(1e3, 1e6, 300)   # ARC-MOF: approximately 280,000 structures
H0, HF = 4.95, 5.45; SC = H0 / HF
fig = plt.figure(figsize=(fs.W, HF)); YT, HT_ = (0.535 * H0 + 0.5) / HF, 0.37 * SC   # version 108: legend of panel a below panel a, outside the data
def dbmarks(ax):
    for lab, n in DB: ax.axvline(n, color=fs.MUTED, lw=0.6, ls=fs.DOT, zorder=0)
    top = ax.secondary_xaxis("top"); top.set_xticks([n for _, n in DB]); top.set_xticklabels([lab if lab != "ARC-MOF" else "" for lab, _ in DB]); top.tick_params(axis="x", length=0, pad=2); top.minorticks_off()
    [t.set_ha({"hMOF": "right"}.get(t.get_text(), "center")) for t in top.get_xticklabels()]
    ax.annotate("ARC-MOF", xy=(280000, 1.0), xycoords=ax.get_xaxis_transform(), xytext=(-5, 2), textcoords="offset points", ha="left", va="bottom", fontsize=8, color=fs.INK, annotation_clip=False)
# (a) total cost against the number of MOFs
ax = fig.add_axes([0.085, YT, 0.385, HT_])
for lab, f, col, ls, _, show in ROUTES:
    if show: ax.plot(N, f(N), color=col, ls=ls, lw=1.5 if col == fs.INK else 1.3)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(1e3, 1e6); ax.set_ylim(1e3, 3e8); ax.set_xlabel("Number of MOFs"); ax.set_ylabel("Total computational cost (core-hours)"); dbmarks(ax)
leg = fig.legend([Line2D([], [], color=col, ls=ls, lw=1.4) for _, _, col, ls, _, show in ROUTES if show], [{"TMMC, all MOFs": "TMMC", "GCMC, 8 pressures, 3 temperatures": "GCMC, 3 temperatures"}.get(lab, lab) for lab, *_, show in ROUTES if show],
                loc="center", bbox_to_anchor=((0.085 + 0.385 / 2), 2.45 / HF), ncol=2, fontsize=8, handlelength=2.1, labelspacing=0.25, columnspacing=1.2, borderpad=0.45); boxed(leg)
ax.text(-0.215, 1.12, "a", transform=ax.transAxes, fontsize=10, fontweight="bold", va="center")
# (b) cost of TMMC for all MOFs divided by the cost of the K(x) route with its training set, on a logarithmic axis; the symbols give the ratio at the sizes of the three sets of MOFs
bx = fig.add_axes([0.585, YT, 0.385, HT_]); lim = (c_tm + c_in) / c_in; gain = lambda Ct, n_=N: n_ * (c_tm + c_in) / (Ct + n_ * c_in)
bx.plot(N, gain(T_full), color=fs.BLUE, lw=1.3); bx.plot(N, gain(T_200), color=fs.BLUE, lw=1.3, ls=fs.DASH); bx.axhline(lim, color=fs.BLUE, lw=1.0, ls=fs.DOT); bx.axhline(1.0, color=fs.INK, lw=0.6, zorder=0)
fmt = lambda v: f"{v:.1f}" if v < 10 else f"{v:.0f}"
for Ct, mk, row in ((T_full, "o", FULL), (T_200, "s", R200)):
    for j, (lab, n_) in enumerate(DB):
        v = gain(Ct, float(n_)); assert f"ratio_N{n_}" not in row or abs(v - float(row[f"ratio_N{n_}"])) < 0.01, (lab, v); bx.plot([n_], [v], marker=mk, ms=4.6, mfc="white", mec=fs.BLUE, mew=1.0, ls="none", zorder=4)
        if mk == "o" and v < 2: bx.text(n_ * 1.5, v * 0.98, fmt(v), ha="left", va="center", fontsize=8, color=fs.INK)        # placement as in Figure 6b of the main text
        elif mk == "o": bx.text(n_ * 1.2, v * 0.93, fmt(v), ha="left", va="top", fontsize=8, color=fs.INK)
        elif j == 0: bx.text(n_ * 1.2, v * 0.93, fmt(v), ha="left", va="top", fontsize=8, color=fs.INK)
        elif j < 2: bx.text(n_ * 0.84, v * 1.08, fmt(v), ha="right", va="bottom", fontsize=8, color=fs.INK)
        elif j == 2: bx.text(n_ * 0.9, lim * 1.1, fmt(v), ha="right", va="bottom", fontsize=8, color=fs.INK)
        else: bx.text(n_ * 1.12, lim * 1.1, fmt(v), ha="left", va="bottom", fontsize=8, color=fs.INK)
bx.text(2.6e3, lim * 1.1, f"limit, {lim:.0f}", ha="left", va="bottom", fontsize=8, color=fs.INK); bx.text(8.6e5, 1.12, "equal computational cost", ha="right", va="bottom", fontsize=8, color=fs.INK, zorder=6)   # version 108: no white box, so that the dotted lines stay visible
bx.set_xscale("log"); bx.set_yscale("log"); bx.set_xlim(1e3, 1e6); bx.set_ylim(0.5, 160); bx.set_yticks([1, 2, 5, 10, 20, 50, 100]); bx.set_yticklabels(["1", "2", "5", "10", "20", "50", "100"]); bx.minorticks_off(); bx.set_xscale("log"); dbmarks(bx)
bx.set_xlabel("Number of MOFs"); bx.set_ylabel("Computational cost of TMMC /\nthat of the $K(x)$ route")
bx.text(-0.19, 1.12, "b", transform=bx.transAxes, fontsize=10, fontweight="bold", va="center")
# (c, d, e) bars for the three databases, million core-hours, on one logarithmic axis
XB0, XB1 = 0.02, 1000.0
for k, (lab, n) in enumerate(DB[1:]):
    b = fig.add_axes([0.36 + k * 0.215, 0.125 * SC, 0.165, 0.265 * SC]); v = np.array([f(n) for _, f, *_ in ROUTES]) / 1e6; y = np.arange(len(ROUTES))[::-1]
    b.barh(y, v - XB0, left=XB0, height=0.68, color=[r[4] for r in ROUTES], edgecolor=[r[2] for r in ROUTES], linewidth=0.6, zorder=3)   # version 106: logarithmic axis, as Figure 6a
    for yy, vv in zip(y, v): b.text(vv * 1.25, yy, f"{vv:.1f}" if vv >= 10 else f"{vv:.2f}", va="center", ha="left", fontsize=8, color=fs.INK)
    b.set_yticks(y); b.set_yticklabels([r[0] for r in ROUTES] if k == 0 else [], fontsize=8); b.tick_params(axis="y", length=0); b.set_xscale("log"); b.set_xlim(XB0, XB1); b.set_xticks([0.1, 1, 10, 100]); b.set_xticklabels(["0.1", "1", "10", "100"]); b.minorticks_off(); b.grid(axis="x", visible=True, zorder=0); b.set_ylim(-0.6, len(ROUTES) - 0.4)
    for sp in ("top", "right"): b.spines[sp].set_visible(False)
    b.set_title(f"{lab}, {n:,}", fontsize=8.5, fontweight="bold", loc="left", pad=4); b.set_xlabel("Total computational cost (million core-hours, logarithmic axis)" if k == 1 else "")   # one label for the three panels
    if k == 0: fig.text(0.004, (0.125 + 0.265 * 1.11) * SC, "c", fontsize=10, fontweight="bold", va="center")
    else: b.text(-0.14, 1.11, "cde"[k], transform=b.transAxes, fontsize=10, fontweight="bold", va="center")
    print(lab, n, " ".join(f"{r[0]}: {vv:.3f}" for r, vv in zip(ROUTES, v)))
print("ratio at the sizes:", [round(gain(T_full, float(n_)), 2) for _, n_ in DB], f"({NTR:,} training MOFs);", [round(gain(T_200, float(n_)), 2) for _, n_ in DB], "(200)")
fs.save(fig, "/home/claude/paper/figures_si_v14/figS_scaling"); plt.close(fig)
