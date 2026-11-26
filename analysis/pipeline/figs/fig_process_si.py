"""Figure: process-relevant quantities at 298 K from predicted MPDs against the TMMC reference (test set).
Working capacity of CO2 between 1 and 0.1 bar and between 5 and 1 bar; ideal selectivities at 1 bar and at 0.1 bar.
Version 109: extended K(x) model (navy diamonds) in place of the K(x) model, as in Figure 5.
Version 119: each legend sits between the title and the panel, so that it covers no point; lettering at 8 pt."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
from metrics_c_const import EXCL
setup(); NAVY = "#1d3f72"; B = read("c_process_by_mof.csv"); M = {(r["route"], r["metric"]): r for r in read("c_process_metrics.csv") if r["set"] == "test set"}
PAN = (("wc", "CO$_2$ working capacity (mol/kg)", "1 to 0.1 bar", (0.03, 12)), ("s_n2", "Ideal CO$_2$/N$_2$ selectivity", "1 bar", (1.5, 200)), ("s_ch4", "Ideal CO$_2$/CH$_4$ selectivity", "1 bar", (0.6, 60)),
       ("wc_psa", "CO$_2$ working capacity (mol/kg)", "5 to 1 bar", (0.03, 12)), ("s_n2_01", "Ideal CO$_2$/N$_2$ selectivity", "0.1 bar", (1.5, 2000)), ("s_ch4_01", "Ideal CO$_2$/CH$_4$ selectivity", "0.1 bar", (0.6, 600)))
fig, axes = fs.new(2, 3, 5.55); out = {}
for ax, (key, lab, cond, (lo, hi)), let in zip(axes.flat, PAN, "abcdef"):
    for route, kw in (("langmuir", dict(marker="s", ms=2.8, mfc="none", mec=fs.ORANGE, mew=0.6, alpha=0.9, zorder=2)), ("kn3x", dict(marker="D", ms=3.0, mfc=NAVY, mec="white", mew=0.35, zorder=3))):
        s = [r for r in B if r["route"] == route and r["mof"] not in EXCL]; x = np.array([float(r["ref_" + key]) for r in s]); y = np.array([float(r[key]) for r in s]); ok = (x > 0) & (y > 0); assert len(s) == 201, len(s)
        ax.plot(x[ok], y[ok], ls="none", **kw); out[(key, route)] = int(((x < lo) | (x > hi) | (y < lo) | (y > hi)).sum())
    ax.plot([lo, hi], [lo, hi], color=fs.INK, lw=0.7, zorder=1); ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
    ax.set_xlabel("Reference MPD"); ax.set_ylabel("Predicted" if key in ("wc", "wc_psa") else ""); ax.set_title(lab, fontsize=8, fontweight="bold", pad=33); fs.tag(ax, cond, loc="lower right", fontsize=8); fs.letter(ax, let, dx=-27 if key in ("wc", "wc_psa") else -20)
    tk = [t for t in (0.1, 1, 10, 100, 1000) if lo <= t <= hi]; fs.log_ticks(ax, "x", tk); fs.log_ticks(ax, "y", tk)
    h = [fs.line(NAVY, ls="none", marker="D", ms=3.3, mfc=NAVY, mec="white", mew=0.35), fs.line(fs.ORANGE, ls="none", marker="s", ms=3.2, mfc="none", mec=fs.ORANGE, mew=0.7)]
    boxed(ax.legend(h, [f"extended $K(x)$, $\\rho$ = {float(M[('kn3x', key)]['spearman']):.2f}", f"Langmuir, $\\rho$ = {float(M[('langmuir', key)]['spearman']):.2f}"], loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=8, handlelength=0.9, handletextpad=0.3, borderpad=0.35, borderaxespad=0.3))
fs.save(fig, "/home/claude/paper/figures_si_v14/figS_process"); print("MOFs outside the axes:", out)
