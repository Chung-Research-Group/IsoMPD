"""Figure 1: the route from a Widom insertion and the saturation loading to the MPD, with one test MOF as an example."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import kcurve_model as km
setup(); g = "CO2"; b = R.build(g)
rows = [r for r in read("c_metrics_by_mof.csv") if r["gas"] == g and r["route"] == "kn3"]
med = np.median([float(r["rmsre"]) for r in rows]); cand = sorted((abs(float(r["rmsre"]) - med), r["mof"]) for r in rows if 80 <= b["n"][r["mof"]] <= 140)
# Version 89: the example MOF of version 48 is kept while its error stays within 1 percentage point of the median of the test set, so that the figure shows the same MOF.
KEEP = "2011[V][bpq]3[ASR]1"; ek_ = [float(r["rmsre"]) for r in rows if r["mof"] == KEEP]; m = KEEP if ek_ and abs(ek_[0] - med) < 1.0 else cand[0][1]; print("median of the test set", round(float(med), 2), "| closest candidate", cand[0][1])
n = b["n"][m]; l0, e0, v0 = b["ref"][m]; lk, ek = b["routes"]["kn3"][m]; ll, el = b["routes"]["langmuir"][m]
print("example MOF:", m, "N_max", n - 1, "kn3 RMSRE", [r["rmsre"] for r in rows if r["mof"] == m][0], "Langmuir", [r["rmsre"] for r in read("c_metrics_by_mof.csv") if r["gas"] == g and r["route"] == "langmuir" and r["mof"] == m][0])
fig = plt.figure(figsize=(fs.W, 4.55), layout="constrained"); gs = fig.add_gridspec(2, 2, height_ratios=[1.02, 1.0]); ax0 = fig.add_subplot(gs[0, :]); ax1 = fig.add_subplot(gs[1, 0]); ax2 = fig.add_subplot(gs[1, 1])
ax0.set_axis_off(); ax0.set_xlim(0, 100); ax0.set_ylim(0, 40)
def box(x, y, w, h, title, body, fc="white", ec=fs.INK, tc=fs.INK):
    ax0.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=1.2", fc=fc, ec=ec, lw=0.8))
    ax0.text(x + w / 2, y + h - 2.2, title, ha="center", va="top", fontsize=7.8, fontweight="bold", color=tc)
    ax0.text(x + w / 2, y + h - 6.6, body, ha="center", va="top", fontsize=7, color=tc, linespacing=1.25)
def arrow(x1, y1, x2, y2, color=fs.INK, ls="-"):
    ax0.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=8, lw=0.9, color=color, ls=ls, shrinkA=0, shrinkB=0))
box(0.5, 23.5, 21, 15.5, "Widom insertion", "empty framework, 298 K\n$K_\\mathrm{H}$ and $U_\\mathrm{W}$", fc="#eaf2fc", ec=fs.BLUE)
box(0.5, 3.0, 21, 15.5, "Saturation loading", "$N_\\mathrm{sat}$ from one GCMC run\nor from geometry", fc="#eaf2fc", ec=fs.BLUE)
box(28.5, 11.5, 20, 19, "Model", "gradient-boosted trees\n$\\ln K(x)$ and $u(x)$ at\n14 fractional loadings")
box(55.5, 11.5, 19, 19, "MPD", "$\\ln\\Pi(N)$ and $\\varepsilon(N)$\nat 298 K and 0.1 bar")
box(81.5, 23.5, 18, 15.5, "Isotherms", "any pressure,\n278 to 318 K")
box(81.5, 3.0, 18, 15.5, "Process metrics", "working capacity,\nselectivity, PVSA")
arrow(22.0, 31, 28.2, 24.5); arrow(22.0, 10.5, 28.2, 17.5); arrow(49, 21, 55.2, 21); arrow(75, 24, 81.2, 31); arrow(90.5, 23.2, 90.5, 19.0)
ax0.text(51.5, 4.3, "trained on TMMC reference MPDs of 1,676 MOFs", ha="center", va="center", fontsize=7, color=fs.MUTED); arrow(38.5, 6.2, 38.5, 11.2, color=fs.MUTED, ls=(0, (2, 1.5)))
fs.letter(ax0, "a", dx=-6, dy=-6)
# b: ln K against fractional loading
x = np.arange(n - 1) / (n - 2); lnK = lambda l: np.diff(l) + np.log(np.arange(1, len(l)))
ax1.plot(x, lnK(l0), color=fs.INK, lw=1.6, label="TMMC reference"); ax1.plot(np.arange(len(lk) - 1) / (len(lk) - 2), lnK(lk), color=fs.BLUE, lw=1.4, ls=fs.DASH, label="model")
ax1.plot(x, lnK(ll), color=fs.ORANGE, lw=1.4, ls=fs.DOT, label="Langmuir"); ax1.plot([0], [b["k0"][m]], marker="o", ms=5, mfc="white", mec=fs.INK, mew=1.0, ls="none", label="$K(0)$ from Widom insertion", zorder=5)
ax1.set_xlabel("Fractional loading, $x = N/(N_\\mathrm{max} - 1)$"); ax1.set_ylabel("$\\ln K(N)$"); ax1.set_ylim(lnK(l0).min() - 1.2, b["k0"][m] + 0.8); boxed(ax1.legend(loc="lower left")); fs.letter(ax1, "b")
# c: isotherms at three temperatures
P = np.geomspace(1e-3, 100, 120); Mc = b["Mc"][m]; cols = {278.0: "#0f3d7a", 298.0: fs.BLUE, 318.0: "#7fb2ee"}
for T in (278.0, 298.0, 318.0):
    ax2.plot(P, R.loading(l0, e0, T, P) / Mc, color=fs.INK, lw=1.5); ax2.plot(P, R.loading(lk, ek, T, P) / Mc, color=cols[T], lw=1.3, ls=fs.DASH)
ax2.plot(P, R.loading(ll, el, 298.0, P) / Mc, color=fs.ORANGE, lw=1.3, ls=fs.DOT)
ax2.set_xscale("log"); ax2.set_yscale("log"); ax2.set_xlim(1e-3, 100); ax2.set_ylim(R.loading(l0, e0, 318.0, np.array([1e-3]))[0] / Mc * 0.6, None); ax2.axvspan(0.05, 100, color=fs.FAINT, zorder=0)
ax2.set_xlabel("Pressure (bar)"); ax2.set_ylabel(fs.UPTAKE); fs.log_ticks(ax2, "x", [1e-3, 1e-2, 1e-1, 1, 10, 100], ["0.001", "0.01", "0.1", "1", "10", "100"])
h = [fs.line(fs.INK, lw=1.5), fs.line(fs.BLUE, ls=fs.DASH), fs.line(fs.ORANGE, ls=fs.DOT)]
boxed(ax2.legend(h, ["TMMC reference", "model (278, 298, 318 K)", "Langmuir (298 K)"], loc="lower right")); fs.letter(ax2, "c")
ax2.text(0.03, 0.95, "278 K", transform=ax2.transAxes, fontsize=7, color=fs.MUTED, va="top"); ax2.annotate("318 K", xy=(0.02, R.loading(l0, e0, 318.0, np.array([0.02]))[0] / Mc), xytext=(8, -12), textcoords="offset points", fontsize=7, color=fs.MUTED)
fs.save(fig, OUT + "fig_route"); open(OUT + "fig_route_example.txt", "w").write(f"{m}\n")
