"""Figure of the fits: quantities from the extended Langmuir model fitted to the isotherms of a predicted MPD against those from the same model fitted to the
isotherms of the reference MPD (201 test MOFs, 298 K, fit with relative weighting; ext_fit_port.py Pb and ext_fit_port_x.py Pxb).
(a-c) CO2 working capacity between 1 and 0.1 bar and competitive selectivities at 1 bar for the extended K(x) model (version 108; before: K(x) model) and the Langmuir model.
(d) Median absolute relative error of the ten quantities for the four models (version 133: selectivities at 0.1, 1, 5, and 10 bar; the values at 5 and 10 bar
from ext_fit_hp.py, which recomputes those at 0.1 and 1 bar from the stored parameters).
Legends: one boxed legend with the four models for all panels, between the two rows (color);
in panels a to c a boxed key with the median errors of the two models."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
from metrics_c_const import EXCL
from matplotlib.patches import Patch
setup(); NAVY = "#1d3f72"
B = read("c_extfitwf_Pb_by_mof.csv"); BX = read("c_extfitwf_Pxb_by_mof.csv"); M = {(r["set"], r["quantity"]): r for r in read("c_extfitwf_Pb_metrics.csv") + [r for r in read("c_extfitwf_Pxb_metrics.csv") if r["set"] == "kn3x"]}
ref = {r["mof"]: r for r in B if r["set"] == "reference"}; refx = {r["mof"]: r for r in BX if r["set"] == "reference"}
QS = ("wc", "wc_psa", "s_n2", "s_n2_01", "s_ch4", "s_ch4_01")
HP = {(r["set"], r["quantity"]): r for r in read("c_extfitwf_hp_metrics.csv") if r["set"] != "reference"}
assert all(abs(float(HP[k]["median_abs_rel_err_pct"]) - float(M[k]["median_abs_rel_err_pct"])) < 1e-9 for k in HP if k[1] in QS), "selectivities at 0.1 and 1 bar of ext_fit_hp.py differ from the fits"
M.update({k: v for k, v in HP.items() if k[1] not in QS})
assert len(ref) == 201 and set(ref) == set(refx) and not set(ref) & EXCL and all(abs(float(ref[m][q]) - float(refx[m][q])) <= 1e-6 * abs(float(ref[m][q])) for m in ref for q in QS), "reference fits of the two runs differ"
PAN = (("wc", "CO$_2$ working capacity (mol/kg)", "1 to 0.1 bar", (0.03, 12)), ("s_n2", "CO$_2$/N$_2$ selectivity", "1 bar, 15% CO$_2$", (1.5, 3000)), ("s_ch4", "CO$_2$/CH$_4$ selectivity", "1 bar, equimolar", (0.6, 600)))
HF = 5.32; fig = plt.figure(figsize=(fs.W, HF)); gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 0.80], left=0.085, right=0.985, top=1 - 0.26 / HF, bottom=0.564 / HF, hspace=0.58, wspace=0.34); out = {}
for j, ((key, lab, cond, (lo, hi)), let) in enumerate(zip(PAN, "abc")):
    ax = fig.add_subplot(gs[0, j])
    for route, kw in (("langmuir", dict(marker="s", ms=2.8, mfc="none", mec=fs.ORANGE, mew=0.6, alpha=0.9, zorder=2)), ("kn3x", dict(marker="D", ms=3.0, mfc=NAVY, mec="white", mew=0.35, zorder=3))):
        src, rf = (BX, refx) if route == "kn3x" else (B, ref)
        s = [r for r in src if r["set"] == route]; assert len(s) == 201; x = np.array([float(rf[r["mof"]][key]) for r in s]); y = np.array([float(r[key]) for r in s])
        out[(key, route)] = int(((x < lo) | (x > hi) | (y < lo) | (y > hi)).sum()); ax.plot(np.clip(x, lo, hi), np.clip(y, lo, hi), ls="none", clip_on=False, **kw)
    ax.plot([lo, hi], [lo, hi], color=fs.INK, lw=0.7, zorder=1); ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
    ax.set_xlabel("Fit to reference MPD"); ax.set_ylabel("Fit to predicted MPD" if j == 0 else ""); ax.set_title(lab, fontsize=8, fontweight="bold", pad=5); fs.tag(ax, cond, loc="lower right", color=fs.INK); fs.letter(ax, let, dx=-27 if j == 0 else -20)
    tk = [t for t in (0.1, 1, 10, 100, 1000) if lo <= t <= hi]; fs.log_ticks(ax, "x", tk); fs.log_ticks(ax, "y", tk)
    h = [fs.line(NAVY, ls="none", marker="D", ms=3.3, mfc=NAVY, mec="white", mew=0.35), fs.line(fs.ORANGE, ls="none", marker="s", ms=3.2, mfc="none", mec=fs.ORANGE, mew=0.7)]
    boxed(ax.legend(h, [f"{float(M[('kn3x', key)]['median_abs_rel_err_pct']):.0f}%", f"{float(M[('langmuir', key)]['median_abs_rel_err_pct']):.0f}%"], loc="upper left", ncol=2, fontsize=8, handlelength=0.8, handletextpad=0.15,
                    columnspacing=0.9, borderpad=0.35, borderaxespad=0.45))
# (d) median errors of the six quantities
ax = fig.add_subplot(gs[1, :]); MODELS = (("langmuir", "Langmuir model", fs.ORANGE), ("kn3_geow", "Widom-only model", fs.AQUA), ("kn3", "$K(x)$ model", fs.BLUE), ("kn3x", "extended $K(x)$ model", NAVY))
QD = ("wc", "wc_psa", "s_n2_01", "s_n2", "s_n2_5", "s_n2_10", "s_ch4_01", "s_ch4", "s_ch4_5", "s_ch4_10")
QLAB = ("1 to\n0.1 bar", "5 to\n1 bar", "0.1 bar", "1 bar", "5 bar", "10 bar", "0.1 bar", "1 bar", "5 bar", "10 bar"); QGRP = ((0, 1, "CO$_2$ working capacity"), (2, 5, "CO$_2$/N$_2$ selectivity"), (6, 9, "CO$_2$/CH$_4$ selectivity"))
bw = 0.24
for i, q in enumerate(QD):
    for k, (s, lab, col) in enumerate(MODELS):
        v = float(M[(s, q)]["median_abs_rel_err_pct"]); x = i + (k - 1.5) * bw; ax.bar(x, v, width=bw * 0.9, color=col, edgecolor="white", linewidth=0.5, zorder=3)
        ax.text(x, v + 0.5, f"{v:.0f}", ha="center", va="bottom", fontsize=8, color=fs.INK)
        if i == 0: ax.text(x, v + 4.8, lab.replace("$K(x)$ model", "$K(x)$").replace(" model", ""), rotation=90, ha="center", va="bottom", fontsize=8, color=fs.INK)   # model names on the first group (version 117)
ax.set_xticks(range(len(QD))); ax.set_xticklabels(QLAB); ax.tick_params(axis="x", length=0); ax.set_xlim(-0.5, len(QD) - 0.5); ax.set_ylim(0, 42); ax.set_yticks([0, 10, 20, 30, 40]); ax.set_ylabel("Median error (%)"); ax.grid(axis="x", visible=False); fs.letter(ax, "d", dx=-27)
for a_, b_, t in QGRP:
    ax.plot([a_ - 0.45, b_ + 0.45], [-0.235, -0.235], transform=ax.get_xaxis_transform(), color=fs.INK, lw=0.6, clip_on=False)
    ax.text((a_ + b_) / 2, -0.27, t, transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=8, fontweight="bold", color=fs.INK)
lg = fig.legend([Patch(fc=c, ec="white") for _, _, c in MODELS], [l for _, l, _ in MODELS], loc="center", bbox_to_anchor=(0.535, 2.49 / HF), ncol=4, fontsize=8,
                handlelength=1.1, handletextpad=0.5, columnspacing=1.8, borderpad=0.45); boxed(lg)
print("MOFs outside the axes:", out); print({q: [round(float(M[(s, q)]["median_abs_rel_err_pct"]), 1) for s, _, _ in MODELS] for q in QD}); print({q: [round(float(M[(s, q)]["spearman"]), 2) for s, _, _ in MODELS] for q in QD})
fs.save(fig, OUT + "fig_fits")
