"""Figures of the README: what a prediction needs (workflow.svg) and what it costs (speedup.svg).

Costs are those of the article: core-hours per MOF for CO2, CH4, and N2; GCMC at eight pressures and three temperatures
measured for 20 test MOFs (51.6 core-hours per MOF); totals for databases as in Figure S7. The example MPD and isotherms are predictions of the
kx-extended model for one test MOF of the article, compared with its TMMC isotherms in examples/benchmark.
Run: python tools/make_figures.py
"""
import warnings
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.hashsalt"] = "isompd"                         # fixed element IDs
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch

import isompd
from isompd import cli

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
BENCH = ROOT / "examples" / "benchmark"
EXAMPLE = "2011[V][bpq]3[ASR]1"                                   # test MOF with the median error of kx-extended for CO2

FONT = "Liberation Sans" if any(f.name == "Liberation Sans" for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
INK, MUTED, GRID = "#1b1b1b", "#6f747b", "#e4e3de"
GRAY_DARK, GRAY_LIGHT = "#5b6169", "#b9bec6"                     # simulation routes without IsoMPD
BLUE_DARK, BLUE, BLUE_LIGHT, BLUE_TINT = "#174a8b", "#2a78d6", "#7fb0ea", "#eaf2fc"   # IsoMPD
T_COLOR = {250.0: BLUE_DARK, 298.0: BLUE, 350.0: BLUE_LIGHT}

plt.rcParams.update({
    "font.family": FONT, "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
    "mathtext.fontset": "custom", "mathtext.rm": FONT, "mathtext.it": FONT + ":italic", "mathtext.bf": FONT + ":bold", "mathtext.cal": FONT, "mathtext.sf": FONT,
    "axes.linewidth": 0.6, "axes.edgecolor": INK, "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK, "ytick.color": INK,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.minor.width": 0.4, "ytick.minor.width": 0.4,
    "xtick.major.size": 2.8, "ytick.major.size": 2.8, "xtick.minor.size": 1.6, "ytick.minor.size": 1.6, "axes.labelpad": 3,
    "axes.spines.top": False, "axes.spines.right": False, "lines.solid_capstyle": "round",
    "legend.frameon": True, "legend.edgecolor": INK, "legend.fancybox": False, "legend.framealpha": 1.0,
    "legend.borderpad": 0.45, "legend.handlelength": 1.8, "legend.handletextpad": 0.5, "legend.labelspacing": 0.3,
    "svg.fonttype": "path",                                       # text as outlines: the same look in every browser
})


def boxed(leg):
    leg.get_frame().set_linewidth(0.6)
    return leg


def plain_log(ax, axis, ticks):
    a = ax.xaxis if axis == "x" else ax.yaxis
    a.set_ticks(ticks)
    a.set_ticklabels([f"{t:g}" for t in ticks])
    a.set_minor_formatter(plt.NullFormatter())


# ----------------------------------------------------------------------------------------------- workflow
def example():
    """Predicted MPD of the example MOF (CO2) and its TMMC isotherms."""
    rows = [r for r in cli.read_inputs(BENCH / "test_set_inputs.csv") if r["name"] == EXAMPLE]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", isompd.ApplicabilityWarning)
        mpd = cli.predict_table(rows, "kx-extended", gases=["CO2"], model_set="article")["CO2"][0]   # a test MOF: model trained without it
    ref = np.load(BENCH / "test_set_reference.npz")
    k = list(ref["names"]).index(EXAMPLE)
    tmmc = {float(T): ref["loading_CO2"][k, i] / float(rows[0]["cell_mass"]) for i, T in enumerate(ref["temperatures_K"])}
    return mpd, ref["pressures_bar"], tmmc


def workflow():
    W, H = 7.0, 3.15
    fig = plt.figure(figsize=(W, H))
    bg = fig.add_axes([0, 0, 1, 1])
    bg.set_xlim(0, W); bg.set_ylim(0, H); bg.axis("off")
    fx, fy = (lambda x: x / W), (lambda y: y / H)

    def card(x, y, w, h, title, lines, note=None, ec=INK, fc="white", ls="-", tcolor=INK, tsize=8):
        bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.05", fc=fc, ec=ec, lw=0.7, ls=ls))
        bg.text(x + 0.09, y + h - 0.08, title, fontweight="bold", va="top", color=tcolor, fontsize=tsize)
        bg.text(x + 0.09, y + h - 0.28, "\n".join(lines), va="top", linespacing=1.4)
        if note:
            bg.text(x + 0.09, y + 0.09, note, va="bottom", color=MUTED)

    def arrow(a, b, color=INK, ls="-"):
        bg.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=8, lw=0.8, color=color, ls=ls, shrinkA=0, shrinkB=0))

    # column heads with a rule, on one baseline
    for x, w, head in ((0.05, 1.85, "Inputs for CO$_\\mathbf{2}$, CH$_\\mathbf{4}$, and N$_\\mathbf{2}$"), (2.18, 1.20, "Model"),
                       (3.62, 1.48, "Predicted MPD, 298 K"), (5.32, 1.63, "Isotherms")):
        bg.text(x, 2.88, head, fontweight="bold", va="bottom")
        bg.plot([x, x + w], [2.84, 2.84], color=INK, lw=0.6)

    # inputs and model
    card(0.05, 1.90, 1.85, 0.80, "Widom insertion", ["empty framework, 298 K", "$K_\\mathrm{H}$ and $U_\\mathrm{W}$"],
         "0.5 core-hours per MOF", ec=BLUE, fc=BLUE_TINT)
    card(0.05, 0.99, 1.85, 0.80, "Saturation GCMC", ["273 K, 100 bar", "$N_\\mathrm{sat}$ and $U_\\mathrm{sat}$"],
         "3.3 core-hours per MOF", ec=BLUE, fc=BLUE_TINT)
    card(0.05, 0.08, 1.85, 0.80, "Geometric descriptors", ["pore diameters, surface area,", "void fraction, density"],
         "kx-extended and widom-only", ec=MUTED, ls=(0, (3, 2)))
    card(2.18, 0.99, 1.20, 1.71, "IsoMPD", ["gradient-boosted", "trees predict ln $K$", "and the energy at", "fractional loadings"],
         "0.004 core-seconds\nper MOF", ec=BLUE, tcolor=BLUE, tsize=9.5)
    bg.text(2.78, 0.68, "trained on TMMC MPDs\nof 2,064 MOFs\n(262 core-hours per MOF)", ha="center", va="top", color=MUTED,
            linespacing=1.4)
    arrow((2.78, 0.72), (2.78, 0.99), color=MUTED, ls=(0, (3, 2)))
    for y in (2.30, 1.39):
        arrow((1.90, y), (2.18, y))
    arrow((1.90, 0.48), (2.18, 1.08), color=MUTED, ls=(0, (3, 2)))

    mpd, P_ref, tmmc = example()
    # predicted MPD at 298 K: one distribution, reweighted to three pressures
    m = fig.add_axes([fx(3.87), fy(1.36), fx(1.23), fy(1.32)])
    lnpi = mpd.reweight(298.0, np.array([0.1, 1.0, 10.0]))
    for z, P, c in zip(lnpi, (0.1, 1.0, 10.0), (BLUE_LIGHT, BLUE, BLUE_DARK)):
        pi = np.exp(z)
        m.fill_between(mpd.N, pi, color=c, alpha=0.18, lw=0)
        m.plot(mpd.N, pi, color=c, lw=1.1)
        i = int(np.argmax(pi))
        m.text(mpd.N[i] - 2, pi[i] * 1.05, f"{P:g} bar", ha="left", va="bottom")
    m.set_xlim(0, mpd.n_max); m.set_xticks([t for t in (0, 50, 100, 150, 200) if t <= mpd.n_max]); m.set_ylim(0, np.exp(lnpi).max() * 1.3)
    m.set_yticks([]); m.set_ylabel("$\\Pi(N)$"); m.set_xlabel("Molecules per cell, $N$")
    # isotherms at three temperatures from the same MPD, against TMMC
    a = fig.add_axes([fx(5.84), fy(1.36), fx(1.03), fy(1.32)])
    P = np.geomspace(0.01, 100, 200)
    sel = np.arange(len(P_ref))[::4]
    for T, c in T_COLOR.items():
        a.plot(P, mpd.uptake(T, P), color=c, lw=1.1, zorder=3)
        a.plot(P_ref[sel], tmmc[T][sel], ls="none", marker="o", ms=3.0, mfc="white", mec=c, mew=0.7, zorder=4)
    a.set_xscale("log"); a.set_yscale("log"); a.set_xlim(0.01, 100); a.set_ylim(0.01, 20)
    plain_log(a, "x", [0.01, 1, 100]); plain_log(a, "y", [0.01, 0.1, 1, 10])
    a.set_xlabel("Pressure (bar)"); a.set_ylabel("Uptake (mol/kg)")
    arrow((3.38, 2.02), (3.64, 2.02)); arrow((5.12, 2.02), (5.30, 2.02))
    handles = [Line2D([], [], color=INK, lw=1.1), Line2D([], [], ls="none", marker="o", ms=3.0, mfc="white", mec=INK, mew=0.7)]
    handles += [Line2D([], [], color=c, lw=1.6) for c in T_COLOR.values()]
    boxed(fig.legend(handles, ["IsoMPD", "TMMC"] + [f"{T:.0f} K" for T in T_COLOR], loc="center",
                     bbox_to_anchor=(fx(5.29), fy(0.71)), ncol=5, handlelength=1.3, columnspacing=1.0))
    bg.text(3.62, 0.53, f"Example: CO$_2$ in the test MOF {EXAMPLE},\nmodel of the article (trained without this MOF)\nIsotherm models for process simulators: isompd fit",
            va="top", color=MUTED, linespacing=1.45)
    return fig


# ----------------------------------------------------------------------------------------------- cost
def speedup():
    W, H = 7.0, 3.2
    fig = plt.figure(figsize=(W, H))
    fx, fy = (lambda x: x / W), (lambda y: y / H)
    X0 = 0.1
    # (a) one MOF, three gases
    a = fig.add_axes([fx(1.62), fy(1.12), fx(1.95), fy(1.58)])
    rows = [("TMMC\nreference MPDs", [(262.2, GRAY_DARK)], "262"),
            ("GCMC*\n8 pressures, 3 temperatures", [(51.6, GRAY_LIGHT)], "51.6"),
            ("IsoMPD inputs\nkx, kx-extended", [(0.51, BLUE_DARK), (3.81, BLUE)], "3.8"),
            ("IsoMPD inputs\nwidom-only", [(0.51, BLUE_DARK)], "0.5")]
    for i, (_, segs, lab) in enumerate(rows):
        left = X0
        for end, c in segs:
            a.barh(-i, end - left, left=left, height=0.58, color=c, edgecolor="white", lw=0.6, zorder=3)
            left = end
        a.text(left * 1.18, -i, lab, va="center", ha="left")
    a.set_yticks([-i for i in range(len(rows))]); a.set_yticklabels([r[0] for r in rows], linespacing=1.25)
    a.tick_params(axis="y", length=0)
    a.set_xscale("log"); a.set_xlim(X0, 6000); a.set_ylim(-3.55, 0.5)
    plain_log(a, "x", [0.1, 1, 10, 100, 1000]); a.set_xlabel("Core-hours per MOF")
    a.grid(axis="x", color=GRID, lw=0.5, zorder=0)

    def bracket(x, y0, y1, text):
        a.plot([x / 1.25, x, x, x / 1.25], [y0, y0, y1, y1], color=INK, lw=0.6, zorder=4)
        a.text(x * 1.18, (y0 + y1) / 2, text, va="center", ha="left", color=BLUE_DARK, fontweight="bold")
    bracket(1600, 0, -2, "70×")
    bracket(450, -1, -2, "14×")
    # (b) databases of MOFs (Figure S7 of the article)
    b = fig.add_axes([fx(4.55), fy(1.12), fx(2.38), fy(1.58)])
    db = [("ToBaCCo\n13,512", 13512, 3.594, 0.697, 0.051), ("hMOF\n137,953", 137953, 36.696, 7.120, 0.525),
          ("ARC-MOF\n280,000", 280000, 74.482, 14.452, 1.066)]
    LAB = {3.594: "3.59", 0.697: "0.70", 0.051: "0.05", 36.696: "36.7", 7.120: "7.12", 0.525: "0.53",
           74.482: "74.5", 14.452: "14.5", 1.066: "1.07"}                 # labels as printed in Figure S7 of the article
    w, B0 = 0.26, 1e-3
    for i, (_, n, t, g, k) in enumerate(db):
        wid = n * 0.512e-6
        for x, segs, v in ((i - w, [(t, GRAY_DARK)], t), (i, [(g, GRAY_LIGHT)], g), (i + w, [(wid, BLUE_DARK), (k, BLUE)], k)):
            bottom = B0
            for top, c in segs:
                b.bar(x, top - bottom, bottom=bottom, width=w * 0.9, color=c, edgecolor="white", lw=0.6, zorder=3)
                bottom = top
            b.text(x, v * 1.25, LAB[v], ha="center", va="bottom")
    b.set_xticks(range(len(db))); b.set_xticklabels([d[0] for d in db], linespacing=1.25); b.tick_params(axis="x", length=0)
    b.set_yscale("log"); b.set_ylim(B0, 1000); plain_log(b, "y", [0.001, 0.01, 0.1, 1, 10, 100])
    b.set_ylabel("Million core-hours"); b.grid(axis="y", color=GRID, lw=0.5, zorder=0)
    for ax, letter, head, x in ((a, "a", "One MOF, CO$_\\mathbf{2}$, CH$_\\mathbf{4}$, and N$_\\mathbf{2}$", 0.05),
                                (b, "b", "Databases of MOFs", 3.95)):
        fig.text(fx(x), fy(2.95), letter, fontsize=10, fontweight="bold", va="baseline")
        fig.text(fx(x + 0.2), fy(2.95), head, fontweight="bold", va="baseline")
    handles = [Patch(fc=c, ec="white") for c in (GRAY_DARK, GRAY_LIGHT, BLUE_DARK, BLUE)]
    boxed(fig.legend(handles, ["TMMC", "GCMC*", "IsoMPD inputs: Widom insertion", "IsoMPD inputs: saturation GCMC"],
                     loc="center", bbox_to_anchor=(0.5, fy(0.52)), ncol=4, columnspacing=1.4))
    fig.text(fx(0.05), fy(0.05), "*GCMC at 8 pressures and 3 temperatures, measured for 20 test MOFs. Totals in b as in the article;\n"
             "TMMC totals include the input simulations, and training new models on 1,470 MOFs adds 396,000 core-hours.",
             color=MUTED, va="bottom", linespacing=1.35)
    return fig


def save(fig, name):
    fig.savefig(ASSETS / f"{name}.svg", facecolor="white", metadata={"Date": None})   # no date, so that a rerun gives the same file
    plt.close(fig)


if __name__ == "__main__":
    save(workflow(), "workflow")
    save(speedup(), "speedup")
