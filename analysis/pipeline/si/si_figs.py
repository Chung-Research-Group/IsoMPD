"""Figures of the v14 Supporting Information (style of figstyle.py; every legend has a frame)."""
import csv, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, "/home/claude/paper/scripts"); sys.path.insert(0, "/home/claude/x/v14/c")
import figstyle as fs, routes as R
import matplotlib.pyplot as plt
from metrics_c_const import EXCL
OUT = "/home/claude/paper/figures_si_v14/"; TAB = R.TAB; GASES = R.GASES
BEN = {"UiO66": "2014[Zr][fcu]3[ASR]3", "ZIF9": "2015[Co][sod]3[ASR]1", "ZIF20": "2007[Zn][lta]3[ASR]1", "MFU5": "2010[Cu][nan]3[ASR]17"}
BLAB = {"UiO66": "UiO-66", "ZIF9": "ZIF-9", "ZIF20": "ZIF-20", "MFU5": "MFU-5"}
fs.setup(); plt.rcParams.update({"legend.frameon": True, "legend.edgecolor": fs.INK, "legend.fancybox": False, "legend.framealpha": 1.0, "legend.borderpad": 0.45, "legend.borderaxespad": 0.5, "patch.linewidth": 0.6})
def boxed(leg):
    leg.get_frame().set_linewidth(0.6); leg.get_frame().set_edgecolor(fs.INK); leg.get_frame().set_facecolor("white"); return leg
read = lambda name: list(csv.DictReader(open(TAB / name)))
which = set(sys.argv[1:]) or {"k0", "bench", "nsat"}

if "k0" in which:      # Widom K(0) against the first TMMC node
    rows = read("si_k0_tmmc_by_mof.csv"); fig, axes = fs.new(1, 3, 2.5)
    for ax, g, let in zip(axes, GASES, "abc"):
        rr = [r for r in rows if r["gas"] == g]; rel = np.array([float(r["widom_rel"]) for r in rr]); d = np.array([float(r["d_ext"]) for r in rr])
        k0 = np.array([float(r["d_ext"]) for r in rr]); Wz = np.load(f"/home/claude/repo_v48/data/ml_package/data/widom_{g}.npz", allow_pickle=True); k100 = dict(zip([str(x) for x in Wz["mof_ids"]], Wz["lnK0_100k"]))      # version 89: K(0) of the reference MPDs (Widom insertions with 100,000 cycles)
        kw = np.array([float(k100[r["mof"]]) for r in rr]); kt = kw - d; good = rel < 0.05
        lim = [min(kw.min(), kt.min()) - 0.3, max(kw.max(), kt.max()) + 0.3]
        ax.plot(lim, lim, color=fs.INK, lw=0.7, zorder=1)
        h1 = ax.scatter(kt[good], kw[good], s=5, color=fs.BLUE, alpha=0.45, lw=0, zorder=3, rasterized=True)
        h2 = ax.scatter(kt[~good], kw[~good], s=13, facecolors="none", edgecolors=fs.ORANGE, marker="s", linewidths=0.6, zorder=2, rasterized=True)
        ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal"); fs.gas_title(ax, g); fs.letter(ax, let)
        ax.set_xlabel("ln $\\mathit{K}$ from the first TMMC node"); ax.set_ylabel("ln $\\mathit{K}$(0) from Widom insertion" if g == "CO2" else "")
        fs.tag(ax, f"median difference {np.median(d):+.3f}".replace("-", "\u2212"), loc="lower right")
        if g == "CO2": boxed(ax.legend([h1, h2], ["Widom error < 5%", "Widom error $\\geq$ 5%"], loc="upper left", handletextpad=0.2, markerscale=1.4))
    fs.save(fig, OUT + "figS_k0")

if "bench" in which:   # benchmark isotherms against GCMC at three temperatures
    comp = json.load(open("/home/claude/repo_v48/gcmc_validation/validation_comparisons.json"))
    fac = {(p["MOF"], p["gas"]): p["factor_mmolg_per_N"] for p in comp["provenance"] if p["method"] == "full_dN1"}
    curves = {(c["MOF"], c["gas"], c["temperature_K"]): c for c in comp["curves"] if c["method"] == "full_dN1"}
    TC = {278: (fs.BLUE, "o"), 298: (fs.INK, "s"), 318: (fs.ORANGE, "^")}; Pl = np.geomspace(1e-5, 100, 240)
    fig = plt.figure(figsize=(fs.W, 7.75), layout="constrained"); fig.get_layout_engine().set(w_pad=0.035, h_pad=0.025, wspace=0.02, hspace=0.0)
    gs = fig.add_gridspec(11, 3, height_ratios=[3.0, 1.15, 0.2] * 3 + [3.0, 1.15]); axes = np.empty((4, 3), dtype=object); dxs = np.empty((4, 3), dtype=object)   # isotherm, deviation, and an empty row between the MOFs
    for j_ in range(3):
        for i_ in range(4):
            axes[i_, j_] = fig.add_subplot(gs[3 * i_, j_], sharex=axes[0, j_] if i_ else None); dxs[i_, j_] = fig.add_subplot(gs[3 * i_ + 1, j_], sharex=axes[0, j_]); axes[i_, j_].tick_params(labelbottom=False)
    for i, (mof, cid) in enumerate(BEN.items()):
        for j, g in enumerate(GASES):
            ax = axes[i, j]; dx = dxs[i, j]; b = R.build(g); l, e, v = b["ref"][cid]; f = fac[(mof, g)]; lo = 1e9; dmax = 0.0
            for T, (col, mk) in TC.items():
                c = curves[(mof, g, T)]; Pg = np.array(c["pressure_bar"]); qg = np.array(c["GCMC_mmolg"]); ok = qg > 0
                ax.plot(Pl, R.loading(l, e, float(T), Pl) * f, color=col, lw=1.1, zorder=2)
                ax.plot(Pg[ok], qg[ok], ls="none", marker=mk, ms=3.4, mfc="white", mec=col, mew=0.8, zorder=3); lo = min(lo, qg[ok].min())
                ev = ok & (Pg >= 0.05); dev = 100 * (qg[ev] / (R.loading(l, e, float(T), Pg[ev]) * f) - 1); dmax = max(dmax, np.abs(dev).max())
                dx.plot(Pg[ev], dev, ls="none", marker=mk, ms=2.8, mfc="white", mec=col, mew=0.7, zorder=3)
            ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(1e-5, 100); ax.set_ylim(lo * 0.5, None); ax.axvline(0.05, color=fs.MUTED, lw=0.6, ls=fs.DOT, zorder=1)
            fs.tag(ax, BLAB[mof], loc="lower right", color=fs.INK, fontsize=7.5)
            if i == 0: fs.gas_title(ax, g)
            wide = dmax > 8; dx.set_ylim((-45, 45) if wide else (-9, 9)); dx.set_yticks([-30, 0, 30] if wide else [-5, 0, 5]); dx.axhline(0, color=fs.INK, lw=0.6, zorder=1); dx.axvline(0.05, color=fs.MUTED, lw=0.6, ls=fs.DOT, zorder=1); dx.set_xticks([1e-4, 1e-2, 1, 100]); dx.tick_params(labelbottom=(i == 3))
            if i == 3: dx.set_xlabel("Pressure (bar)")
            if j == 0: dx.set_ylabel("Dev. (%)")
            if j == 0: ax.set_ylabel(fs.UPTAKE)
    hs = [fs.line(c, lw=1.1) for c, m in TC.values()] + [fs.line(c, ls="none", marker=m, mfc="white", mew=0.8, ms=3.6) for c, m in TC.values()]
    boxed(fig.legend(hs, [f"MPD, {T} K" for T in TC] + [f"GCMC, {T} K" for T in TC], loc="outside upper center", ncol=6, columnspacing=1.2, handlelength=1.6))
    fs.save(fig, OUT + "figS_gcmc")

if "nsat" in which:    # saturation loading from the geometric descriptors
    rows = read("c_nsat_by_mof.csv"); fig, axes = fs.new(1, 3, 2.55)
    for ax, g, let in zip(axes, GASES, "abc"):
        rr = [r for r in rows if r["gas"] == g]; t = np.array([float(r["Nmax"]) for r in rr]); a = np.array([float(r["Ngeo"]) for r in rr]); w = np.array([float(r["Ngeow"]) for r in rr])
        lim = np.array([3, 260]); ax.plot(lim, lim, color=fs.INK, lw=0.7); ax.plot(lim, 1.2 * lim, color=fs.MUTED, lw=0.6, ls=fs.DOT); ax.plot(lim, lim / 1.2, color=fs.MUTED, lw=0.6, ls=fs.DOT)
        h1 = ax.scatter(t, a, s=9, color=fs.MUTED, marker="s", alpha=0.55, lw=0, zorder=2); h2 = ax.scatter(t, w, s=11, color=fs.AQUA, marker="^", alpha=0.7, lw=0, zorder=3)
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal"); fs.gas_title(ax, g); fs.letter(ax, let)
        fs.log_ticks(ax, "x", [10, 100]); fs.log_ticks(ax, "y", [10, 100])
        ax.set_xlabel("$\\mathit{N}_{max}$ from GCMC"); ax.set_ylabel("$\\mathit{N}_{max}$ from the model" if g == "CO2" else "")
        if g == "CO2": boxed(ax.legend([h2, h1], ["Widom-only model", "Geometry"], loc="upper left", handletextpad=0.2, markerscale=1.4))
    fs.save(fig, OUT + "figS_nsat")

print("figures done:", sorted(which))
