"""SI figure (Figure 5 of the versions up to v35): temperature. (a-c) error of the predicted isotherms between 200 and 400 K; (d) size of the second-order term of the reweighting
(temp_range.py). Light shading: range of the first-order form (250 to 350 K); dark shading in a-c: range tested against GCMC (278 to 318 K)."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
setup(); X = {(r["gas"], float(r["T"])): r for r in read("c_temp_range.csv")}; V = {(r["gas"], float(r["T"])): r for r in read("c_var_model.csv")}; NAVY = "#1d3f72"
TA = (200.0, 210.0, 220.0, 230.0, 240.0, 250.0, 260.0, 270.0, 278.0, 298.0, 318.0, 330.0, 340.0, 350.0, 360.0, 373.0, 385.0, 400.0); TD = TA
fig = plt.figure(figsize=(fs.W, 3.1), layout="constrained"); fig.get_layout_engine().set(w_pad=0.03, h_pad=0.045, wspace=0.02, hspace=0.03)
gs = fig.add_gridspec(1, 5, width_ratios=[1, 1, 1, 0.3, 1.9]); axes = [fig.add_subplot(gs[0, 0])]; axes += [fig.add_subplot(gs[0, k], sharey=axes[0]) for k in (1, 2)]; sub = gs[0, 4].subgridspec(3, 1, hspace=0.0); axd3 = [fig.add_subplot(sub[0])]; axd3 += [fig.add_subplot(sub[k], sharex=axd3[0], sharey=axd3[0]) for k in (1, 2)]   # panel d: one panel for each gas
# errors against the isotherms of the reference MPDs with the second-order form (var_model.py); first order: mean energies only; second order: with predicted variances
ROUTES = (("langmuir_first", fs.ORANGE, fs.DOT, "s", True, "Langmuir, first order"), ("kn3_first", fs.BLUE, fs.DASH, "o", False, "$K(x)$ model, first order"),
          ("kn3_second", fs.BLUE, "-", "o", True, "$K(x)$ model, second order"), ("kn3x_second", NAVY, fs.DASHDOT, "D", True, "extended $K(x)$ model, second order"))
for ax, g, let in zip(axes, fs.GASES, "abc"):
    ax.axvspan(250, 350, color="#f1f0ec", lw=0, zorder=0); ax.axvspan(278, 318, color="#dcdbd5", lw=0, zorder=0)
    for key, col, ls, mk, filled, lab in ROUTES:
        ax.plot(TA, [float(V[(g, t)][key]) for t in TA], color=col, ls=ls, lw=1.2, marker=mk, ms=3.0, mfc=col if filled else "white", mec="white" if filled else col, mew=0.4 if filled else 0.7)
    ax.set_yscale("log"); ax.set_xticks([200, 300, 400]); ax.set_xlim(190, 410); fs.gas_title(ax, g); fs.letter(ax, let, dx=-4 if ax is not axes[0] else -27)
    if ax is not axes[0]: ax.tick_params(labelleft=False)
axes[0].set_ylim(1.2, 40); fs.log_ticks(axes[0], "y", [2, 5, 10, 20]); axes[0].set_ylabel("Median RMSRE (%)"); axes[1].set_xlabel("Temperature (K)")
h = [fs.line(c, ls=ls, marker=mk, ms=4.0, mfc=c if fl else "white", mec="white" if fl else c, mew=0.5 if fl else 0.8) for key, c, ls, mk, fl, lab in ROUTES]
boxed(fig.legend(h, [r[5] for r in ROUTES], loc="outside lower left", ncol=2, fontsize=8, columnspacing=1.2))
for axd, g in zip(axd3, fs.GASES):
    axd.axvspan(250, 350, color="#f1f0ec", lw=0, zorder=0)
    axd.plot(TD, [float(X[(g, t)]["second_order_median"]) for t in TD], color=fs.INK, lw=1.2, marker="o", ms=3.0, mfc=fs.INK, mec="white", mew=0.4)
    axd.plot(TD, [float(X[(g, t)]["second_order_p90"]) for t in TD], color=fs.INK, lw=1.0, ls=fs.DASH, marker="o", ms=2.8, mfc="white", mec=fs.INK, mew=0.7)
    axd.text(0.5, 0.9, fs.GAS_BOLD[g], transform=axd.transAxes, ha="center", va="top", fontsize=8.5, fontweight="bold", color=fs.INK)
    if axd is not axd3[-1]: axd.tick_params(labelbottom=False)
axd3[0].set_xticks([200, 250, 300, 350, 400]); axd3[0].set_xlim(192, 408); axd3[0].set_ylim(0, 13); axd3[0].set_yticks([0, 5, 10]); axd3[-1].set_xlabel("Temperature (K)"); axd3[1].set_ylabel("Change of loading by the\nsecond-order term (%)"); fs.letter(axd3[0], "d", dx=-34)
h = [fs.line(fs.INK, lw=1.2, marker="o", ms=3.4, mfc=fs.INK, mec="white", mew=0.4), fs.line(fs.INK, lw=1.0, ls=fs.DASH, marker="o", ms=3.2, mfc="white", mec=fs.INK, mew=0.7)]
boxed(fig.legend(h, ["median", "90th percentile"], loc="outside lower right", ncol=1, fontsize=8))
fs.save(fig, "/home/claude/paper/figures_si_v14/" + "figS_temperature")
