"""Figures of the README: what a prediction needs (workflow.svg) and its computational cost (speedup.svg).

Numbers are those of the article (core-hours per MOF for CO2, CH4, and N2; totals for database sizes; GCMC values are
estimates from benchmark structures). Run: python docs/figures/make_figures.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch

OUT = Path(__file__).resolve().parent
INK, MUTED, BLUE, ORANGE, NAVY = "#1b1b1b", "#6f747b", "#2a78d6", "#eb6834", "#1d3f72"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "svg.fonttype": "path", "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "axes.edgecolor": INK, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})


def save(fig, name):
    fig.savefig(OUT / f"{name}.svg", bbox_inches="tight", pad_inches=0.05)    # text as paths: same look in every browser
    plt.close(fig)


def box(ax, x, y, w, h, title, lines, fc, ec):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.06", fc=fc, ec=ec, lw=0.8))
    ax.text(x + 0.1, y + h - 0.12, title, fontweight="bold", va="top", ha="left")
    ax.text(x + 0.1, y + h - 0.40, "\n".join(lines), va="top", ha="left", linespacing=1.35)


def arrow(ax, a, b, color=INK, ls="-"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=10, lw=0.9, color=color, ls=ls, shrinkA=0, shrinkB=0))


def workflow():
    fig, ax = plt.subplots(figsize=(8.8, 3.5)); ax.set_xlim(0, 8.8); ax.set_ylim(0, 3.5); ax.axis("off")
    light, pale = "#e8f0fb", "#f3f4f6"
    ax.text(0.0, 3.42, "For each MOF and gas (CO$_2$, CH$_4$, N$_2$)", fontweight="bold", va="top")
    box(ax, 0.0, 2.05, 3.3, 1.05, "Widom insertion, 298 K", ["$K_\\mathrm{H}$ and $U_\\mathrm{W}$, empty framework", "0.5 core-hours per MOF, three gases"], "white", INK)
    box(ax, 0.0, 0.85, 3.3, 1.05, "GCMC at 273 K, 100 bar", ["$N_\\mathrm{sat}$ and $U_\\mathrm{sat}$, one state point", "3.3 core-hours per MOF, three gases"], "white", INK)
    box(ax, 0.0, 0.0, 3.3, 0.72, "Geometric descriptors", ["kx-extended and widom-only models"], pale, MUTED)
    box(ax, 3.75, 0.85, 1.75, 2.25, "IsoMPD", ["trained trees", "predict ln $K(N)$", "and macrostate", "energies", "", "8 ms per MOF,", "one core"], light, BLUE)
    box(ax, 6.1, 2.05, 2.7, 1.05, "MPD $\\Pi(N)$", ["isotherms at any pressure", "250 to 350 K"], "white", INK)
    box(ax, 6.1, 0.85, 2.7, 1.05, "Isotherm models", ["fitted for Aspen Adsorption,", "gPROMS, and MATLAB"], "white", INK)
    for y in (2.57, 1.37): arrow(ax, (3.3, y), (3.75, y))
    arrow(ax, (3.3, 0.36), (3.75, 1.0), color=MUTED)
    arrow(ax, (5.5, 2.57), (6.1, 2.57)); arrow(ax, (7.45, 2.05), (7.45, 1.9))
    ax.text(3.75, 0.62, "Replaces TMMC: one simulation per sampled macrostate,", va="top", fontsize=8, color=MUTED)
    ax.text(3.75, 0.37, "262 core-hours per MOF for the three gases", va="top", fontsize=8, color=MUTED)
    save(fig, "workflow")


def speedup():
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.4, 2.9), gridspec_kw=dict(width_ratios=[1, 1.15], wspace=0.75))
    # (a) per MOF
    rows = [("TMMC (reference MPDs)", 262.0, INK), ("GCMC, 8 pressures, 3 temperatures*", 31.8, ORANGE),
            ("IsoMPD inputs (kx, kx-extended)", 3.8, BLUE), ("IsoMPD inputs (widom-only)", 0.51, "#9dc1ee")]
    for i, (lab, v, c) in enumerate(rows):
        a.barh(-i, v - 0.1, color=c, height=0.62, left=0.1)    # bar from the axis at 0.1 to v
        a.text(v * 1.15, -i, f"{v:g}", va="center", fontsize=8)
    a.set_yticks([-i for i in range(len(rows))]); a.set_yticklabels([r[0] for r in rows]); a.tick_params(axis="y", length=0)
    a.set_xscale("log"); a.set_xlim(0.1, 3000); a.set_xlabel("Core-hours per MOF, three gases")
    a.set_title("(a) One MOF", loc="left", fontweight="bold", fontsize=9)
    a.text(15, -2, "about 70x fewer than TMMC,\n8x fewer than GCMC", ha="left", va="center", fontsize=8, color=NAVY)
    for s in ("top", "right"): a.spines[s].set_visible(False)
    # (b) databases, totals with the trained models of this package (inputs only)
    db = [("ToBaCCo\n13,512", 3.594, 0.430, 0.051), ("hMOF\n137,953", 36.696, 4.388, 0.525), ("ARC-MOF\n280,000", 74.482, 8.907, 1.066)]
    w = 0.26
    for i, (lab, t, g, k) in enumerate(db):
        for j, (v, c) in enumerate(((t, INK), (g, ORANGE), (k, BLUE))):
            b.bar(i + (j - 1) * w, v - 0.01, width=w * 0.92, color=c, bottom=0.01)
    b.set_xticks(range(len(db))); b.set_xticklabels([d[0] for d in db]); b.tick_params(axis="x", length=0)
    b.set_yscale("log"); b.set_ylim(0.01, 300); b.set_ylabel("Million core-hours")
    b.set_title("(b) Databases of MOFs", loc="left", fontweight="bold", fontsize=9)
    for s in ("top", "right"): b.spines[s].set_visible(False)
    leg = b.legend([Patch(fc=c) for c in (INK, ORANGE, BLUE)], ["TMMC", "GCMC*", "IsoMPD inputs"], loc="upper left", bbox_to_anchor=(1.02, 1.0), fontsize=8, frameon=True)
    leg.get_frame().set_edgecolor(INK); leg.get_frame().set_linewidth(0.6)
    fig.text(0.0, -0.13, "*GCMC estimated from benchmark structures. Totals in (b) use the trained models of this package; "
             "training new models on 1,470 MOFs adds 0.40 million core-hours.", fontsize=8, color=MUTED)
    save(fig, "speedup")


if __name__ == "__main__":
    workflow(); speedup()
