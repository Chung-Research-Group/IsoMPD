"""Figure 1 (concept): how an isotherm follows from one MPD. CO2 in UiO-66 at 298 K, database MPD (every fourth macrostate, Widom K(0))."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
import json
setup(); g = "CO2"; m = "2014[Zr][fcu]3[ASR]3"; b = R.build(g); ln0, e, _ = b["ref"][m]; N = np.arange(len(ln0))
J = json.load(open("/home/claude/repo_v48/gcmc_validation/validation_comparisons.json")); f = next(float(p["factor_mmolg_per_N"]) for p in J["provenance"] if p["MOF"] == "UiO66" and p["gas"] == g and p["method"] == "full_dN1")
c = next(c for c in J["curves"] if c["MOF"] == "UiO66" and c["gas"] == g and c["temperature_K"] == 298 and c["method"] == "full_dN1")
assert abs(f - 1.0 / b["Mc"][m]) < 1e-6 * f, (f, 1.0 / b["Mc"][m])
SHADE = {0.1: "#9dc3f0", 1.0: "#2a78d6", 10.0: "#123e78"}; LABEL = {0.1: "0.1 bar (reference)", 1.0: "1 bar", 10.0: "10 bar"}
def at(P): v = ln0 + N * np.log(P / 0.1); return v - np.logaddexp.reduce(v)
fig, axes = fs.new(1, 3, 2.45); mean = {}
for P in (0.1, 1.0, 10.0):
    v = at(P); pi = np.exp(v); mean[P] = float((N * pi).sum())
    axes[0].plot(N, v, color=SHADE[P], lw=1.6); axes[1].fill_between(N, 0, pi, color=SHADE[P], alpha=0.22, lw=0); axes[1].plot(N, pi, color=SHADE[P], lw=1.5)
    axes[1].plot([mean[P]] * 2, [0, pi.max()], color=SHADE[P], lw=0.9, ls=(0, (3, 2))); axes[1].text(mean[P], pi.max() + 0.008, f"{mean[P]:.0f}", ha="center", va="bottom", fontsize=7, color=fs.INK)
ax = axes[0]; ax.set_ylim(-60, 4); ax.set_xlim(0, N[-1]); ax.set_xlabel("Number of adsorbed molecules, $\\mathit{N}$"); ax.set_ylabel("ln $\\Pi(\\mathit{N})$"); fs.letter(ax, "a"); ax.set_title("Reweighting tilts ln $\\Pi$", fontsize=8, pad=5)
ax = axes[1]; ax.set_xlim(0, N[-1]); ax.set_ylim(0, max(np.exp(at(P)).max() for P in (0.1, 1.0, 10.0)) * 1.25); ax.set_xlabel("Number of adsorbed molecules, $\\mathit{N}$"); ax.set_ylabel("Probability, $\\Pi(\\mathit{N})$"); fs.letter(ax, "b")
ax.set_title("Higher pressure, higher $\\mathit{N}$", fontsize=8, pad=5); fs.tag(ax, "numbers: mean loading $\\langle\\mathit{N}\\rangle$", "upper right", fontsize=6.8)
ax = axes[2]; Pf = np.logspace(-3, 2, 200); ax.plot(Pf, R.loading(ln0, e, 298.0, Pf) * f, color=fs.INK, lw=1.5, label="from the MPD")
P = np.array(c["pressure_bar"]); q = np.array(c["GCMC_mmolg"]); s = P >= 1e-3; ax.plot(P[s], q[s], "o", ms=3.4, mfc="white", mec=fs.INK, mew=0.8, label="GCMC", zorder=4)
for Pk in (0.1, 1.0, 10.0): ax.plot([Pk], [mean[Pk] * f], "o", ms=6.2, mfc=SHADE[Pk], mec="white", mew=0.8, zorder=5)
ax.set_xscale("log"); ax.set_xlim(1e-3, 100); ax.set_ylim(0, None); ax.set_xlabel("Pressure (bar)"); ax.set_ylabel(fs.UPTAKE); boxed(ax.legend(loc="upper left", handlelength=1.6)); fs.letter(ax, "c"); ax.set_title("Each mean is one isotherm point", fontsize=8, pad=5)
fs.log_ticks(ax, "x", [1e-3, 1e-2, 1e-1, 1, 10, 100], ["0.001", "0.01", "0.1", "1", "10", "100"])
boxed(fig.legend([fs.line(SHADE[P], "-", 1.6) for P in (0.1, 1.0, 10.0)], [LABEL[P] for P in (0.1, 1.0, 10.0)], loc="outside upper center", ncol=3, handlelength=1.8, columnspacing=1.8))
fs.save(fig, OUT + "fig_concept"); print("mean loading (molecules per cell):", {k: round(v, 2) for k, v in mean.items()}, "| N_max", int(N[-1]))
