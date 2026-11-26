"""Figure 1 (workflow): (a) the simulation route and the prediction route to an MPD, the isotherms, and the fitted isotherm model, (b) the K(x) model, (c) one test MOF as an example.
The basis-coefficient network (PCA+MLP) is described in the Supporting Information (fig_workflow_4panel.py.bak is the earlier four-panel version)."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
import csv
from matplotlib.patches import Circle, Rectangle
from matplotlib.lines import Line2D
from PIL import Image
import make_workflow as mw
from make_si_figures import trimmed, STRUCTURES
import kcurve_model as km
from metrics_c_const import RT
setup(); plt.rcParams.update({"axes.grid": False})
GREY = "#6f747b"; mw.TINT[GREY] = "#ecedef"; mw.DEEP[GREY] = "#454a52"; TINT, DEEP = mw.TINT, mw.DEEP; T_TITLE, T_BODY, T_SMALL = mw.T_TITLE, mw.T_BODY, mw.T_SMALL; XM = mw.XM
COL = {"K(x) model": fs.BLUE, "Langmuir": fs.ORANGE}; LS = {"K(x) model": fs.DASH, "Langmuir": fs.DOT}
g = "CO2"; b = R.build(g); mof = open(OUT + "fig_route_example.txt").read().strip(); n = b["n"][mof]; N = np.arange(n); l0, e0, _ = b["ref"][mof]; lk, ek = b["routes"]["kn3"][mof]; ll, el = b["routes"]["langmuir"][mof]
L = {"ref": l0, "K(x) model": R.norm(np.asarray(lk, float)), "Langmuir": R.norm(np.asarray(ll, float))}; assert len(L["K(x) model"]) == n
shifted = lambda key, x: L[key][:n] + N * x
lnr = next(x for x in np.linspace(0, 12, 241) if np.argmax(shifted("ref", x)) >= 0.42 * n); top = shifted("ref", lnr).max()
def mpd(axm, keys, fill=False):
    nrm = lambda k: shifted(k, lnr) - np.logaddexp.reduce(shifted(k, lnr)); hi = max(nrm(k).max() for k in keys)
    for k in keys:
        c = fs.INK if k == "ref" else COL[k]; y = nrm(k)
        if fill: axm.fill_between(N, hi - 45, y, color="#ecebe6", lw=0)
        axm.plot(N, y, color=c, ls="-" if k == "ref" else LS[k], lw=1.3 if k == "ref" else 1.15)
    axm.set_ylim(hi - 45, hi + 6); axm.set_xlim(0, n - 1)
lnKf = lambda l: np.diff(l) + np.log(np.arange(1, len(l))); xk = np.arange(n - 1) / (n - 2); Kref, Kmod, Klan = lnKf(l0), lnKf(L["K(x) model"]), lnKf(ll); jn = np.round(km.XN * (n - 2)).astype(int)
P = np.geomspace(1e-4, 100, 140); Mc = b["Mc"][mof]; iso = lambda l, e, T: R.loading(l, e, T, P) / Mc

DY = 18.0; HB = 28.6; HT = 4.82 + DY * fs.W / XM; YM = XM * HT / fs.W; Y0 = HB + DY       # panel a: y > Y0; panel b: HB < y < Y0; panels c and d: y < HB
fig = plt.figure(figsize=(fs.W, HT)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, XM); ax.set_ylim(0, YM); ax.axis("off"); c = mw.Canvas(ax)
# ================================================= panel a: the two routes
ax.text(0.6, YM - 0.4, "a", fontsize=10, fontweight="bold", va="top")
yt, yb, hc = Y0 + 34.0, Y0 + 11.0, 13.0; ym = (yt + yb) / 2; xa, wa, xb, wb, xc, wc = 35.2, 18.6, 56.2, 11.4, 69.8, 14.4
SIM, PRED = ("#eeeeea", "#3b3f46"), ("#eeecf8", "#4636a8"); _C = {}
for _l in open(R.TAB / "c_cost.csv"):
    if _l.startswith('"'): _n, _r = _l[1:].split('",', 1); _C[_n] = float(_r.split(",")[0])
COST = {"SIMULATION ROUTE": f"{_C['TMMC, every fourth macrostate (reference MPDs)']:.0f} core-hours per MOF", "PREDICTION ROUTE": f"{_C['Widom (10,000 cycles) + saturation GCMC']:.1f} core-hours per MOF"}; print("costs in the figure:", COST)
NTRAIN = int((np.asarray(b["split"]) == "train").sum())
for y0, lab, (fill, ink) in ((yt - hc / 2 - 1.3, "SIMULATION ROUTE", SIM), (yb - hc / 2 - 1.3, "PREDICTION ROUTE", PRED)):
    c.card(33.6, y0, 51.9, hc + 5.2, fc=fill, ec="none", r=1.3, z=1); ax.text(35.2, y0 + hc + 3.55, lab, fontsize=8, fontweight="bold", color=ink, va="center", zorder=4)
    ax.text(84.0, y0 + hc + 3.55, COST[lab], fontsize=8, color=ink, va="center", ha="right", zorder=5, bbox=dict(boxstyle="round,pad=0.25,rounding_size=0.8", fc="white", ec=ink, lw=0.6))
c.card(0.8, ym - 9.6, 13.4, 19.2); ai = ax.inset_axes([2.3, ym - 5.0, 10.4, 10.4], transform=ax.transData, zorder=5)
_im = Image.open("/home/claude/x/v14/c/figs/struct_work/uio66.png").convert("RGB"); _w, _h = _im.size; ai.imshow(_im.crop((int(0.16 * _w), int(0.10 * _h), int(0.84 * _w), int(0.78 * _h))), interpolation="lanczos"); ai.axis("off"); ax.text(7.5, ym + 7.6, "MOF data set", ha="center", va="center", fontsize=T_TITLE, fontweight="bold", zorder=4); ax.text(7.5, ym - 7.4, f"{len(b['ids']):,} structures", ha="center", va="center", fontsize=8, zorder=4)
xs, ws, hs = 16.6, 15.0, 17.2; c.card(xs, ym - hs / 2, ws, hs); c.title(xs + 1.2, ym + hs / 2 - 1.4, "Short\nsimulations")
c.body(xs + 1.2, ym + 1.7, "saturation GCMC\ngives $\\mathit{N}_{sat}$, $\\mathit{U}_{sat}$", linespacing=1.25); c.body(xs + 1.2, ym - 3.3, "Widom insertion\ngives $\\mathit{K}_{H}$ and $\\mathit{U}_{W}$", linespacing=1.25)
c.arrow([(14.2, ym), (xs, ym)])
wn = xb + wb - xa; c.card(xa, yt - hc / 2, wn, hc); c.title(xa + 1.2, yt + hc / 2 - 1.3, "TMMC simulations"); c.body(xa + 1.2, yt + hc / 2 - 3.7, "one simulation per sampled macrostate")
x0, sq, gp = xa + 1.2, 1.7, 0.95; labels = ["0", "4", "8", "12", "16", "20", "24"]; yq = yt - 2.0
for i in range(11):
    xi = x0 + i * (sq + gp)
    if i in (7, 8, 9): ax.add_patch(Circle((xi + sq / 2, yq), 0.2, fc=fs.MUTED, ec="none", zorder=4)); continue
    ax.add_patch(Rectangle((xi, yq - sq / 2), sq, sq, fc="#dfe3ea", ec=fs.GAS_SHADE["CH4"], lw=0.5, zorder=4))
    ax.text(xi + sq / 2, yq - 2.1, labels[i] if i < 7 else "$\\mathit{N}_{max}$", ha="center", va="center", fontsize=T_SMALL, color=fs.INK, zorder=4)
c.card(xc, yt - hc / 2, wc, hc); c.title(xc + 0.8, yt + hc / 2 - 1.3, "Reference MPD")
mpd(c.mini(xc + 2.6, yt - hc / 2 + 2.3, wc - 4.0, 6.2, "$\\mathit{N}$", "ln $\\Pi$"), ["ref"], fill=True)
c.arrow([(xs + ws / 2, ym + hs / 2), (xs + ws / 2, yt), (xa, yt)]); c.arrow([(xa + wn, yt), (xc, yt)])
ax.text(xs + 0.3, yt + 1.2, "$\\mathit{N}_{sat}$: range of $\\mathit{N}$\n$\\mathit{K}_{H}$: first step $\\mathit{K}(0)$", fontsize=6.3, va="bottom", ha="left", linespacing=1.3, color=SIM[1], zorder=4)
c.card(xa, yb - hc / 2, wa, hc); c.title(xa + 1.2, yb + hc / 2 - 1.3, "Input vector")
chip = lambda x, y, t, opt=False: ax.text(x, y, t, fontsize=8, va="center", ha="left", color=fs.INK, zorder=5, bbox=dict(boxstyle="round,pad=0.26,rounding_size=0.7", fc="white" if opt else TINT[fs.BLUE], ec=GREY if opt else fs.BLUE, lw=0.6, ls=(0, (2.2, 1.4)) if opt else "-"))
for x, t in ((xa + 1.1, "$\\mathit{K}_{H}$"), (xa + 5.2, "$\\mathit{U}_{W}$"), (xa + 9.3, "$\\mathit{N}_{sat}$"), (xa + 13.9, "$\\mathit{U}_{sat}$")): chip(x, yb + 1.5, t)
chip(xa + 1.1, yb - 1.6, "+ geometry", True); chip(xa + 1.1, yb - 4.5, "+ other gases", True)
c.card(xb, yb - hc / 2, wb, hc); c.title(xb + 1.2, yb + hc / 2 - 1.3, "$\\mathit{K}(\\mathit{x})$ model")
c.trees(xb + 2.0, yb - 0.6, wb - 4.0, 5.6, fs.BLUE); ax.text(xb + wb / 2, yb - 5.0, "GBT (panel b)", ha="center", va="center", fontsize=6.2, color=DEEP[fs.BLUE], zorder=4)
c.card(xc, yb - hc / 2, wc, hc); c.title(xc + 0.8, yb + hc / 2 - 1.3, "Predicted MPD")
mpd(c.mini(xc + 2.6, yb - hc / 2 + 2.3, wc - 4.0, 6.2, "$\\mathit{N}$", "ln $\\hat{\\Pi}$"), ["K(x) model"])
c.arrow([(xs + ws / 2, ym - hs / 2), (xs + ws / 2, yb + 1.3), (xa, yb + 1.3)]); ax.text(xs + 0.3, yb - 0.2, "inputs of the model", fontsize=6.3, va="top", ha="left", color=PRED[1], zorder=4); c.arrow([(7.5, ym - 9.6), (7.5, yb - 2.4), (xa, yb - 2.4)])
c.arrow([(xa + wa, yb), (xb, yb)]); c.arrow([(xb + wb, yb), (xc, yb)])
yg = (yt - hc / 2 - 1.3 + yb - hc / 2 - 1.3 + hc + 5.2) / 2
c.arrow([(xc + wc / 2, yt - hc / 2), (xc + wc / 2, yg), (xb + wb / 2, yg), (xb + wb / 2, yb + hc / 2)], color=PRED[1], ls=(0, (3, 2)), lw=1.0)
c.body(xb + wb / 2 - 1.6, yg, f"training on {NTRAIN:,} MOFs", ha="right", va="center", color=PRED[1], fontweight="bold", fontsize=7.0)
xr, wr = 86.2, 13.2; c.card(xr, yb - hc / 2, wr, yt - yb + hc); c.title(xr + 0.8, yt + hc / 2 - 1.3, "Isotherms"); c.body(xr + 0.8, yt + hc / 2 - 3.7, "by reweighting")
ytc = yt + hc / 2; m3 = c.mini(xr + 2.5, ytc - 15.4, wr - 3.6, 9.4, "pressure", "uptake")
m3.plot(P, iso(l0, e0, 298.0), color=fs.INK, lw=1.3); m3.plot(P, iso(L["K(x) model"], ek, 298.0), color=fs.BLUE, ls=fs.DASH, lw=1.15)
m3.set_xscale("log"); m3.set_yscale("log"); m3.set_xlim(1e-4, 100); m3.minorticks_off(); m3.set_xticks([]); m3.set_yticks([])
c.arrow([(xc + wc, yt), (xr, yt)]); c.arrow([(xc + wc, yb), (xr, yb)])
c.arrow([(xr + wr / 2, ytc - 19.4), (xr + wr / 2, ytc - 21.6)]); ax.text(xr + 0.8, ytc - 23.9, "Isotherm\nmodel", fontsize=T_TITLE, fontweight="bold", va="center", ha="left", linespacing=1.15, zorder=4)
c.body(xr + 0.8, ytc - 26.6, "parameters\nfor process\nsimulators", linespacing=1.25)        # last step of the route: the fitted extended Langmuir model (package IsoMPD)
# ================================================= panel b: the K(x) model
ax.plot([0.8, XM - 0.8], [Y0 + 0.9, Y0 + 0.9], color=fs.GRID, lw=0.8); ax.plot([0.8, XM - 0.8], [HB + 0.9, HB + 0.9], color=fs.GRID, lw=0.8)
ytd = Y0 - 0.6; yd = HB + 7.4
ax.text(0.6, ytd - 0.4, "b", fontsize=10, fontweight="bold", va="top"); ax.text(4.0, ytd - 0.75, "$\\mathit{K}(\\mathit{x})$ model", fontsize=7.6, fontweight="bold", va="top", color=DEEP[fs.BLUE])
ax.text(16.6, ytd - 0.85, "physical target anchored at the Henry limit", fontsize=7.0, va="top", color=fs.INK)
for dy, t in ((3.75, "ln $\\mathit{K}_{H}$"), (1.25, "$\\mathit{U}_{W}$"), (-1.25, "ln($\\mathit{N}_{max}$/$\\mathit{M}$)"), (-3.75, "$\\mathit{U}_{sat}$")):
    ax.text(10.4, yd + dy, t, ha="right", va="center", fontsize=6.8); c.arrow([(11.2, yd + dy), (13.4, yd + dy)])
c.trees(13.4, yd, 12.0, 9.0, fs.BLUE); ax.text(19.4, yd + 5.6, "GBT, one per node", ha="center", va="center", fontsize=6.6, fontweight="bold", color=DEEP[fs.BLUE])
c.arrow([(25.4, yd), (28.6, yd)])
mk = c.mini(32.4, yd - 3.6, 13.0, 8.0, "$\\mathit{x}$ = $\\mathit{N}$ / ($\\mathit{N}_{max}$ − 1)", "ln $\\mathit{K}$")
mk.plot(xk, Kref, color=fs.INK, lw=1.3); mk.plot(xk, Kmod, color=fs.BLUE, ls=fs.DASH, lw=1.0); mk.plot(km.XN[1:], Kmod[np.minimum(jn[1:], n - 2)], ls="none", marker="^", ms=3.2, color=fs.BLUE, mec="white", mew=0.3)
mk.plot([0], [b["k0"][mof]], ls="none", marker="o", ms=4.2, mfc="white", mec=fs.INK, mew=0.9, zorder=6)
lo, hi = min(Kref.min(), Kmod.min()), max(Kref.max(), Kmod.max()); mk.set_ylim(lo - 0.12 * (hi - lo), hi + 0.25 * (hi - lo)); mk.set_xlim(-0.04, 1.02)
mk.annotate("$\\mathit{K}(0)$", xy=(0, b["k0"][mof]), xytext=(0.12, hi + 0.12 * (hi - lo)), fontsize=6.2, va="center", arrowprops=dict(arrowstyle="-", lw=0.5, color=fs.INK))
c.arrow([(46.2, yd), (49.0, yd)])
c.card(49.0, yd - 3.4, 16.4, 6.8); ax.text(57.2, yd + 1.2, "$\\Pi(\\mathit{N}$+1) / $\\Pi(\\mathit{N})$", ha="center", va="center", fontsize=6.8, zorder=4)
ax.text(57.2, yd - 1.4, "= $\\mathit{K}(\\mathit{N})$ / ($\\mathit{N}$+1)", ha="center", va="center", fontsize=6.8, zorder=4)
c.arrow([(65.4, yd), (68.4, yd)]); mpd(c.mini(71.0, yd - 3.4, 8.6, 6.2, "$\\mathit{N}$", "ln $\\hat{\\Pi}$"), ["K(x) model"])
for dy, t in ((2.8, "$\\mathit{x}$ = 0: Henry limit"), (0.0, "$\\mathit{x}$ = 1: last step"), (-2.8, "$\\mathit{u}(\\mathit{x})$ from $\\mathit{U}_{W}$")): ax.text(82.2, yd + dy, t, ha="left", va="center", fontsize=6.3)
ytop = HB - 0.6
# ================================================= panel c: example
x0 = 0.6; ax.text(x0, ytop - 0.4, "c", fontsize=10, fontweight="bold", va="top"); ax.text(x0 + 3.4, ytop - 0.75, "Example", fontsize=7.6, fontweight="bold", va="top", color=fs.INK); ax.text(x0 + 12.6, ytop - 0.85, "CO$_2$ in one test MOF", fontsize=7.0, va="top", color=fs.INK)
d1 = c.mini(7.0, 5.4, 22.0, 12.6, "$\\mathit{x}$ = $\\mathit{N}$ / ($\\mathit{N}_{max}$ − 1)", "ln $\\mathit{K}$")
d1.plot(xk, Klan, color=fs.ORANGE, ls=fs.DOT, lw=1.1); d1.plot(xk, Kref, color=fs.INK, lw=1.4); d1.plot(xk, Kmod, color=fs.BLUE, ls=fs.DASH, lw=1.2); d1.plot([0], [b["k0"][mof]], ls="none", marker="o", ms=4.2, mfc="white", mec=fs.INK, mew=0.9, zorder=6, clip_on=False)
d1.set_ylim(Kref.min() - 0.6, b["k0"][mof] + 0.9); d1.set_xlim(0, 1.0); d1.set_xticks([0, 0.5, 1]); d1.set_xticklabels(["0", "0.5", "1"]); d1.yaxis.set_major_locator(__import__("matplotlib").ticker.MaxNLocator(4, integer=True)); d1.tick_params(labelsize=6.0, length=2, pad=1.5)
dm = c.mini(39.5, 5.4, 22.0, 12.6, "$\\mathit{N}$", "ln $\\Pi$"); mpd(dm, ["Langmuir", "ref", "K(x) model"]); dm.set_xticks([0, n - 1]); dm.set_xticklabels(["0", "$\\mathit{N}_{max}$ − 1"]); dm.tick_params(labelsize=6.0, length=2, pad=1.5); c.arrow([(30.4, 11.7), (35.4, 11.7)]); c.arrow([(62.9, 11.7), (67.9, 11.7)])
d2 = c.mini(72.0, 5.4, 22.0, 12.6, "pressure", "uptake"); cols = {278.0: "#0f3d7a", 298.0: fs.BLUE, 318.0: "#7fb2ee"}; Pd = np.geomspace(3e-3, 100, 120)
for T in (278.0, 298.0, 318.0):
    d2.plot(Pd, R.loading(l0, e0, T, Pd) / Mc, color=fs.INK, lw=1.3); d2.plot(Pd, R.loading(L["K(x) model"], ek, T, Pd) / Mc, color=cols[T], ls=fs.DASH, lw=1.15)
d2.plot(Pd, R.loading(ll, el, 298.0, Pd) / Mc, color=fs.ORANGE, ls=fs.DOT, lw=1.1)
d2.set_xscale("log"); d2.set_yscale("log"); d2.set_xlim(3e-3, 100); d2.minorticks_off(); d2.set_xticks([1e-2, 1, 100]); d2.set_xticklabels(["0.01", "1", "100"]); d2.set_yticks([]); d2.tick_params(labelsize=6.0, length=2, pad=1.5); d2.set_xlabel("pressure (bar)", fontsize=d2.xaxis.label.get_fontsize(), labelpad=1.0); d2.text(0.96, 0.06, "278, 298, 318 K", transform=d2.transAxes, ha="right", va="bottom", fontsize=6.0, color=fs.INK)
h = [Line2D([], [], color=fs.INK, lw=1.3), Line2D([], [], color=fs.BLUE, ls=fs.DASH, lw=1.2), Line2D([], [], color=fs.ORANGE, ls=fs.DOT, lw=1.1)]
leg = ax.legend(h, ["Reference MPD", "$\\mathit{K}(\\mathit{x})$ model", "Langmuir"], loc="center", bbox_to_anchor=(50.0, 21.9), bbox_transform=ax.transData, ncol=3, fontsize=6.2, handlelength=1.8, columnspacing=1.2, borderpad=0.35); boxed(leg)
fs.save(fig, OUT + "fig_workflow")
print("example MOF", mof, "n", n)
