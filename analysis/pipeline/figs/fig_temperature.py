"""Figure 3: median RMSRE of the isotherms from one predicted MPD between 250 and 350 K, with the first-order form of the temperature extrapolation
for the predicted and for the reference MPDs (temp_range.py). Dark shading: range tested against GCMC (278 to 318 K).
The earlier four-panel figure with the second-order form is fig_temperature_si.py (Supporting Information)."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
setup(); X = {(r["gas"], float(r["T"])): r for r in read("c_temp_range.csv")}; NAVY = "#1d3f72"
import csv as _csv; G20 = {(r["gas"], r["T"]): r for r in _csv.DictReader(open("/home/claude/x/v14/c/tables/v64/gcmc20_summary.csv"))}
TA = [t for t in sorted({t for _, t in X}) if 250.0 <= t <= 350.0]; print("temperatures:", TA)
ROUTES = (("langmuir_median", fs.ORANGE, fs.DOT, "s", "Langmuir model"), ("kn3_geow_median", fs.AQUA, fs.DASH, "^", "Widom-only model"),
          ("kn3_median", fs.BLUE, "-", "o", "$K(x)$ model"), ("kn3x_median", NAVY, fs.DASHDOT, "D", "extended $K(x)$ model"))
fig, axes = fs.new(1, 3, 2.95, sharey=True)
for ax, g, let in zip(axes, fs.GASES, "abc"):
    for key, col, ls, mk, lab in ROUTES:
        ax.plot(TA, [float(X[(g, t)][key]) for t in TA], color=col, ls=ls, lw=1.3, marker=mk, ms=4.0, mfc=col, mec="white", mew=0.5)
    for key, col, mk in (("kn3", fs.BLUE, "o"), ("ref", fs.INK, "D")):                # 20 test MOFs against GCMC (tables/v64/gcmc20_summary.csv)
        ax.plot([250, 298, 350], [float(G20[(g, t)][key]) for t in ("250.0", "298.0", "350.0")], ls="none", marker=mk, ms=5.2 if mk == "o" else 4.6, mfc="white", mec=col, mew=1.1, zorder=6)
    ax.set_yscale("log"); ax.set_xticks([250, 300, 350]); ax.set_xlim(244, 356); fs.gas_title(ax, g); fs.letter(ax, let, dx=-4 if ax is not axes[0] else -27)
    print(g, {lab: (round(min(float(X[(g, t)][key]) for t in TA), 1), round(max(float(X[(g, t)][key]) for t in TA), 1)) for key, _, _, _, lab in ROUTES})
axes[0].set_ylim(1.0, 30); fs.log_ticks(axes[0], "y", [2, 5, 10, 20]); axes[0].set_ylabel("Median RMSRE (%)"); axes[1].set_xlabel("Temperature (K)")
h = [fs.line(c, ls=ls, marker=mk, ms=4.4, mfc=c, mec="white", mew=0.5) for key, c, ls, mk, lab in ROUTES] + [fs.line(fs.BLUE, ls="none", marker="o", ms=5.0, mfc="white", mew=1.1), fs.line(fs.INK, ls="none", marker="D", ms=4.4, mfc="white", mew=1.1)]
boxed(fig.legend(h, [r[4] for r in ROUTES] + ["$K(x)$ model against GCMC", "reference MPD against GCMC"], loc="outside lower center", ncol=3, fontsize=8, columnspacing=1.4))
fs.save(fig, OUT + "fig_temperature")
