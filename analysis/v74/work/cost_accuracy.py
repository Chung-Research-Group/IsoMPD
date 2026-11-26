"""Two candidate figures of cost against accuracy (for a decision of the authors; not in the manuscript).
Accuracy: RMSRE of the loading against GCMC for the 20 test MOFs, pooled over 250, 298, and 350 K for each MOF (24 points), median over the MOFs.
GCMC routes are tested out of sample: each pressure is left out and predicted from the others (g1.py). Cost: core-hours per MOF for the three gases."""
import sys, pickle, collections, warnings
import numpy as np
warnings.filterwarnings("ignore")
src = open("/home/claude/x/v70/work/g1.py").read().split("res = collections.defaultdict(list)\nfor g in R.GASES:")[0]
sys.argv = ["g1", "/home/claude/x/v64/item1_zip/item1_GCMC_results.csv", "/tmp/unused.csv"]; exec(src)
PX = pickle.load(open(R.TAB / "routes_ext.pkl", "rb")); OUT = "/home/claude/x/v74/work/"
ROUTES = ["widom", "langmuir", "kx", "ext", "gcmc1", "gcmc3", "ref"]; E = {r: {} for r in ROUTES}
for g in R.GASES:
    d = B.load(g); b = R.build(g); uw = {d["ids"][i]: float(d["uw"][i]) for i in range(len(d["ids"]))}; acc = collections.defaultdict(list)
    for m in mofs:
        D = {T: np.array(sorted(G[(m, g, T)])) for T in TS}; Mc = b["Mc"][m]; qall = np.concatenate([D[T][:, 1] for T in TS]); Pall = np.concatenate([D[T][:, 0] for T in TS]); Tall = np.concatenate([np.full(len(D[T]), T) for T in TS]); n8 = len(D[298.0]); jall = np.concatenate([np.arange(len(D[T])) for T in TS])
        relp = lambda pred: rms((pred - qall) / np.maximum(qall, 1e-12))
        l0, e0, v0 = b["ref"][m]
        for key, (l, e) in (("ref", (l0, e0)), ("kx", b["routes"]["kn3"][m]), ("ext", PX[g][m]), ("widom", b["routes"]["kn3_geow"][m]), ("langmuir", b["routes"]["langmuir"][m])):
            l = R.norm(np.asarray(l, float)); e = np.asarray(e, float); acc[key].append(relp(np.concatenate([R.loading(l, e, T, D[T][:, 0]) / Mc for T in TS])))
        c = np.full(len(qall), np.nan)                                       # three temperatures, one pressure left out
        for j in range(n8):
            k = jall != j; bf3 = fit(Pall[k], Tall[k], qall[k], "fit"); c[~k] = model(bf3[2][:-1], Pall[~k], Tall[~k], bf3[1], bf3[2][-1])
        acc["gcmc3"].append(relp(c))
        P8, q8 = D[298.0][:, 0], D[298.0][:, 1]; T8 = np.full(n8, 298.0); a = np.full(n8, np.nan)       # 298 K: one pressure left out; 250 and 350 K: fit at 298 K moved with the Widom heat
        for j in range(n8):
            k = np.arange(n8) != j; bf = fit(P8[k], T8[k], q8[k], None); a[j] = model(bf[2], P8[j], 298.0, bf[1])
        bf = fit(P8, T8, q8, None); dH = KB * uw[m] - RG * 298.0
        acc["gcmc1"].append(relp(np.concatenate([model(bf[2], D[250.0][:, 0], 250.0, bf[1], dH), a, model(bf[2], D[350.0][:, 0], 350.0, bf[1], dH)])))
    for r in ROUTES: E[r][g] = float(np.nanmedian(acc[r]))
NAME = {"widom": "Widom-only model", "langmuir": "Langmuir model", "kx": "K(x) model", "ext": "Extended K(x) model", "gcmc1": "GCMC, 1 temperature\n+ Widom heat, fit", "gcmc3": "GCMC, 3 temperatures, fit", "ref": "TMMC (reference MPD)"}
COST = {"widom": (5.1, 0.5), "langmuir": (8.4, 3.8), "kx": (8.4, 3.8), "ext": (8.4, 3.8), "gcmc1": (15.7, 11.1), "gcmc3": (32.0, 32.0), "ref": (262.0, 262.0)}      # as run; with Widom insertions of 10,000 cycles
for r in ROUTES: print(f"{NAME[r].replace(chr(10), ' '):42s} cost {COST[r][0]:6.1f} ({COST[r][1]:5.1f})  error " + " / ".join(f"{E[r][g]:.1f}" for g in R.GASES))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "pdf.fonttype": 42, "axes.linewidth": 0.6, "mathtext.fontset": "custom", "mathtext.rm": "Liberation Sans", "mathtext.it": "Liberation Sans:italic"})
INK = "#1F1F1F"; COL = {"widom": "#2D7A57", "langmuir": "#C4622D", "kx": "#2C69A5", "ext": "#1F3A5F", "gcmc1": "#8d95a1", "gcmc3": "#5b6470", "ref": "#1F1F1F"}; GC = {"CO2": "#3E4C5E", "CH4": "#8d95a1", "N2": "#c9ced6"}; GL = {"CO2": r"CO$_2$", "CH4": r"CH$_4$", "N2": r"N$_2$"}
def boxed(leg): fr = leg.get_frame(); fr.set_edgecolor(INK); fr.set_linewidth(0.5); fr.set_facecolor("white"); fr.set_alpha(1.0)
# candidate 1: aligned bars
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.5, 3.5), gridspec_kw=dict(width_ratios=[1.0, 1.25], wspace=0.06)); y = np.arange(len(ROUTES))[::-1]
for i, r in zip(y, ROUTES):
    a1.barh(i, COST[r][0], height=0.56, color=COL[r], zorder=3); a1.text(COST[r][0] * 1.15, i, f"{COST[r][0]:g}", va="center", ha="left", color=INK)
    if COST[r][1] != COST[r][0]: a1.plot([COST[r][1]] * 2, [i - 0.36, i + 0.36], color=INK, lw=1.3, zorder=5)
    for k, g in enumerate(R.GASES): a2.barh(i + 0.24 - 0.24 * k, E[r][g], height=0.22, color=GC[g], zorder=3, label=GL[g] if r == ROUTES[0] else None)
    a2.text(max(E[r].values()) + 0.3, i, " / ".join(f"{E[r][g]:.1f}" for g in R.GASES), va="center", ha="left", color=INK)
a1.set_xscale("log"); a1.set_xlim(0.3, 1500); a1.set_yticks(y); a1.set_yticklabels([NAME[r] for r in ROUTES]); a1.set_xlabel("Computational cost (core-hours per MOF)"); a1.plot([], [], color=INK, lw=1.3, label="with Widom insertions\nof 10,000 cycles"); boxed(a1.legend(loc="center right", handlelength=0.9, borderpad=0.4))
a2.set_yticks(y); a2.set_yticklabels([]); a2.set_xlim(0, 20); a2.set_xlabel("Median RMSRE against GCMC (%)"); a2.axvline(2.0, color=INK, lw=0.6, ls=(0, (1.5, 1.5)), zorder=2); boxed(a2.legend(loc="lower right", ncol=1, handlelength=1.0, borderpad=0.4))
for a, t in ((a1, "a"), (a2, "b")): a.tick_params(length=2.5, width=0.5); [a.spines[s].set_visible(False) for s in ("top", "right")]; a.set_ylim(-0.6, len(ROUTES) - 0.4); a.text(0.0, 1.03, t, transform=a.transAxes, fontweight="bold", fontsize=9, va="bottom")
fig.savefig(OUT + "cost_accuracy_bars.pdf", bbox_inches="tight"); fig.savefig(OUT + "cost_accuracy_bars.png", dpi=200, bbox_inches="tight"); plt.close(fig)
# candidate 2: scatter, one panel per gas
SHORT = {"widom": "Widom-only", "langmuir": "Langmuir", "kx": "K(x)", "ext": "Extended K(x)", "gcmc1": "GCMC, 1 T\n+ Widom heat", "gcmc3": "GCMC, 3 T", "ref": "TMMC"}
OFF = {"widom": (6, 4, "left"), "langmuir": (6, 2, "left"), "kx": (6, 3, "left"), "ext": (-6, -9, "right"), "gcmc1": (5, 6, "left"), "gcmc3": (0, 7, "center"), "ref": (0, 7, "center")}
fig, axs = plt.subplots(1, 3, figsize=(6.5, 2.9), sharey=True, gridspec_kw=dict(wspace=0.07))
for ax, g in zip(axs, R.GASES):
    for r in ROUTES:
        pred = r in ("widom", "langmuir", "kx", "ext"); c0, c1 = COST[r]
        if c1 != c0: ax.annotate("", xy=(c1, E[r][g]), xytext=(c0, E[r][g]), arrowprops=dict(arrowstyle="-|>", color=COL[r], lw=0.7, mutation_scale=6, shrinkA=2.5, shrinkB=0), zorder=3)
        ax.plot(c0, E[r][g], "o" if pred else "s", ms=5.5, mfc=COL[r] if pred else "white", mec=COL[r], mew=1.0, zorder=4)
    ax.axhline(2.0, color=INK, lw=0.6, ls=(0, (1.5, 1.5)), zorder=1); ax.set_xscale("log"); ax.set_xlim(0.25, 900); ax.set_ylim(0, 16.5); ax.tick_params(length=2.5, width=0.5); [ax.spines[s].set_visible(False) for s in ("top", "right")]
    ax.text(0.04, 0.96, GL[g], transform=ax.transAxes, fontweight="bold", va="top")
axs[0].set_ylabel("Median RMSRE against GCMC (%)"); axs[1].set_xlabel("Computational cost (core-hours per MOF for the three gases)")
h = [plt.Line2D([], [], marker="o" if r in ("widom", "langmuir", "kx", "ext") else "s", ls="", ms=5.5, mfc=COL[r] if r in ("widom", "langmuir", "kx", "ext") else "white", mec=COL[r], mew=1.0, label=NAME[r].replace("\n", " ")) for r in ROUTES]
boxed(fig.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, -0.03), ncol=4, handlelength=0.8, borderpad=0.5, columnspacing=1.2))
fig.savefig(OUT + "cost_accuracy_scatter.pdf", bbox_inches="tight"); fig.savefig(OUT + "cost_accuracy_scatter.png", dpi=200, bbox_inches="tight"); plt.close(fig)
from PIL import Image
ims = [Image.open(OUT + f).convert("RGB") for f in ("cost_accuracy_bars.png", "cost_accuracy_scatter.png")]; W = max(i.width for i in ims); c = Image.new("RGB", (W, sum(i.height for i in ims) + 30), "white"); yy = 0
for i in ims: c.paste(i, (0, yy)); yy += i.height + 30
c.thumbnail((1100, 1500)); c.save("/tmp/cost_accuracy_both.png"); print("saved", c.size)
