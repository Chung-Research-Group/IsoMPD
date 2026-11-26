"""Figure 2: database MPDs against GCMC for the four benchmark structures at 278, 298 and 318 K."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
import json
setup()
BEN = {"UiO66": "2014[Zr][fcu]3[ASR]3", "ZIF9": "2015[Co][sod]3[ASR]1", "ZIF20": "2007[Zn][lta]3[ASR]1", "MFU5": "2010[Cu][nan]3[ASR]17"}
comp = json.load(open("/home/claude/repo_v48/gcmc_validation/validation_comparisons.json"))
fac = {(p["MOF"], p["gas"]): p["factor_mmolg_per_N"] for p in comp["provenance"] if p["method"] == "full_dN1"}
curves = {(c["MOF"], c["gas"], c["temperature_K"]): c for c in comp["curves"] if c["method"] == "full_dN1"}
TC = {278: "#0f3d7a", 298: fs.BLUE, 318: "#7fb2ee"}; TM = {278: "o", 298: "s", 318: "^"}
fig, axes = fs.new(1, 3, 2.55, gridspec_kw=dict(width_ratios=[1, 1, 1.05]))
for ax, g, let in zip(axes[:2], ("CO2", "N2"), "ab"):
    b = R.build(g); l, e, v = b["ref"][BEN["UiO66"]]; f = fac[("UiO66", g)]; Pd = np.geomspace(1e-3, 100, 150)
    for T in (278, 298, 318):
        c = curves[("UiO66", g, T)]; P = np.array(c["pressure_bar"]); q = np.array(c["GCMC_mmolg"]); w = P >= 1e-3
        ax.plot(Pd, R.loading(l, e, float(T), Pd) * f, color=TC[T], lw=1.3)
        ax.plot(P[w], q[w], ls="none", marker=TM[T], ms=3.6, mfc="white", mec=TC[T], mew=0.9, zorder=4)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(1e-3, 100); ax.axvspan(0.05, 100, color=fs.FAINT, zorder=0)
    fs.log_ticks(ax, "x", [1e-3, 1e-2, 1e-1, 1, 10, 100], ["0.001", "0.01", "0.1", "1", "10", "100"]); ax.set_xlabel("Pressure (bar)"); ax.set_ylabel(fs.UPTAKE)
    ax.set_title("UiO-66, " + fs.GAS_BOLD[g], fontsize=8.5, fontweight="bold", pad=5); fs.letter(ax, let)
    h = [fs.line(TC[T], lw=1.3, marker=TM[T], ms=3.6, mfc="white", mec=TC[T], mew=0.9) for T in (278, 298, 318)]
    boxed(ax.legend(h, ["278 K", "298 K", "318 K"], loc="lower right", title="GCMC (symbols)\nMPD (lines)", title_fontsize=7, handlelength=2.4))
ax = axes[2]; rows = read("c_benchmark_gcmc.csv"); MK = {"UiO66": "o", "ZIF9": "s", "ZIF20": "^", "MFU5": "D"}; NAME = {"UiO66": "UiO-66", "ZIF9": "ZIF-9", "ZIF20": "ZIF-20", "MFU5": "MFU-5"}
for k, g in enumerate(fs.GASES):
    for j, T in enumerate((278, 298, 318)):
        for i, mof in enumerate(MK):
            r = [r for r in rows if r["gas"] == g and int(r["T"]) == T and r["MOF"] == mof][0]
            ax.plot([k + (j - 1) * 0.24 + (i - 1.5) * 0.045], [float(r["first_order"])], ls="none", marker=MK[mof], ms=4.0, mfc=TC[T], mec="white", mew=0.5, zorder=3)
    y = np.array([float(r["first_order"]) for r in rows if r["gas"] == g]); ax.plot([k - 0.4, k + 0.4], [np.median(y)] * 2, color=fs.INK, lw=1.0, zorder=2)
ax.set_yscale("log"); ax.set_ylim(0.6, 150); fs.log_ticks(ax, "y", [1, 2, 5, 10, 20], ["1", "2", "5", "10", "20"]); ax.set_xticks(range(3)); ax.set_xticklabels([fs.GAS_LABEL[g] for g in fs.GASES]); ax.set_xlim(-0.55, 2.55); ax.grid(axis="x", visible=False)
ax.set_ylabel("RMSRE against GCMC (%)"); ax.set_title("Four structures", fontsize=8.5, fontweight="bold", pad=5); fs.letter(ax, "c")
h = [fs.line(fs.INK, ls="none", marker=MK[m], ms=4.0, mfc=fs.INK, mec="white", mew=0.5) for m in MK] + [fs.line(fs.INK, lw=1.0)]
boxed(ax.legend(h, [NAME[m] for m in MK] + ["median"], loc="upper right", ncol=2, handlelength=1.2, columnspacing=1.0, fontsize=6.8))
fs.save(fig, OUT + "fig_benchmark")
