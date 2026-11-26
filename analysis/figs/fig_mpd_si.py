"""SI figure (version 89; version 119: extended K(x) model): the MPDs rebuilt from the predicted K(x) against the reference MPDs, for the test MOFs.
(a-c) ln Pi(N) of the predicted MPD (K(x) model) against ln Pi(N) of the reference MPD at the reference state (298 K, reference fugacity), all macrostates of the 201 test MOFs.
(d-f) Difference of ln K(N), predicted minus reference, against the fractional loading x = N / N_max: median and 5th to 95th percentile over the test MOFs,
for the K(x) model and for the MPD rebuilt from the 14 nodes of the reference MPD itself (error of the representation).
Writes figS_mpd and tables/v89/mpd_parity.csv."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
from metrics_c_const import EXCL
import kcurve_model as km
import pickle
EXT = pickle.load(open(TAB / "routes_ext.pkl", "rb"))   # version 119: predicted MPDs of the extended K(x) model (ext_route.py)
from matplotlib.colors import LogNorm
setup(); plt.rcParams.update({"axes.grid": False})
lnK = lambda l: np.diff(l) + np.log(np.arange(1, len(l)))
KZ = np.load(TAB / "kcurve_nodes.npz", allow_pickle=True); XB = np.linspace(0, 1, 21); xc = 0.5 * (XB[1:] + XB[:-1]); rows = []
fig, axes = fs.new(2, 3, 4.9); CUT = {}
for j, g in enumerate(fs.GASES):
    b = R.build(g); test = [m for m in b["test"] if m not in EXCL]; assert len(test) == 201; kid = {str(m): i for i, m in enumerate(KZ[f"{g}|ids"])}
    P, Q, dK, dR, per = [], [], [], [], []
    for m in test:
        l0 = np.asarray(b["ref"][m][0], float); lk = R.norm(np.asarray(EXT[g][str(m)][0], float)); lr = R.norm(np.asarray(km.lnpi_from_nodes(KZ[f"{g}|true"][kid[m]], b["n"][m]), float)); n = len(l0); assert len(lk) == n == len(lr)
        P.append(l0); Q.append(lk); x = np.arange(n - 1) / (n - 1); k0, kk, kr = lnK(l0), lnK(lk), lnK(lr); ib = np.minimum(np.digitize(x, XB) - 1, len(xc) - 1)
        dK.append([np.mean((kk - k0)[ib == i]) if (ib == i).any() else np.nan for i in range(len(xc))]); dR.append([np.mean((kr - k0)[ib == i]) if (ib == i).any() else np.nan for i in range(len(xc))])
        per.append((np.median(np.abs(lk - l0)), np.sqrt(np.mean((kk - k0) ** 2)), np.median(np.abs(lr - l0)), np.sqrt(np.mean((kr - k0) ** 2))))
    P, Q = np.concatenate(P), np.concatenate(Q); dK, dR, per = np.array(dK), np.array(dR), np.array(per)
    # ---- parity of ln Pi
    ax = axes[0, j]; lo = float(np.floor(min(np.percentile(P, 0.5), np.percentile(Q, 0.5)) / 100) * 100); hi = 0.0
    hb = ax.hexbin(P, Q, gridsize=70, extent=(lo, hi, lo, hi), bins="log", cmap="Blues", mincnt=1, linewidths=0.0, zorder=2); hb.set_clim(1, max(hb.get_array().max(), 10))
    ax.plot([lo, hi], [lo, hi], color=fs.INK, lw=0.6, zorder=3); ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal"); fs.gas_title(ax, g); fs.letter(ax, "abc"[j], dx=-30 if j == 0 else -24)
    ax.set_xlabel(r"ln $\Pi(N)$, reference MPD"); ax.set_ylabel(r"ln $\Pi(N)$, predicted MPD" if j == 0 else "")
    tk = np.arange(lo, hi + 1, 200); ax.set_xticks(tk); ax.set_yticks(tk)
    inside = float(np.mean((P >= lo) & (Q >= lo))); mad = float(np.median(np.abs(Q - P))); w1 = float(np.mean(np.abs(Q - P) < 1.0))
    print(g, "macrostates", len(P), "median |difference|", round(mad, 2))   # given in the caption, not in the panel (version 105: a box in the panel covered macrostates)
    # ---- difference of ln K against the fractional loading
    ax = axes[1, j]; ax.axhline(0, color=fs.INK, lw=0.6, zorder=1)
    for d, col, lab, z in ((dK, fs.BLUE, "extended $K(x)$ model", 3), (dR, fs.MUTED, "rebuilt from the nodes of the reference", 2)):
        md, p5, p95 = np.nanmedian(d, 0), np.nanpercentile(d, 5, 0), np.nanpercentile(d, 95, 0); ax.fill_between(xc, p5, p95, color=col, alpha=0.22 if col == fs.BLUE else 0.35, lw=0, zorder=z); ax.plot(xc, md, color=col, lw=1.3, zorder=z + 2)
    ax.set_xlim(0, 1); ax.set_xticks([0, 0.5, 1]); ax.set_xticklabels(["0", "0.5", "1"]); in9 = xc <= 0.9; yl = max(1.0, float(np.ceil(max(abs(np.nanpercentile(dK, 5, 0)[in9]).max(), abs(np.nanpercentile(dK, 95, 0)[in9]).max())))); ax.set_ylim(-yl, yl); CUT[g] = yl      # range of the band up to x = 0.9; beyond it the band is cut by the frame
    ax.set_xlabel(r"Fractional loading, $x = N/N_{\mathrm{max}}$"); ax.set_ylabel(r"ln $K$, predicted minus reference" if j == 0 else ""); fs.letter(ax, "def"[j], dx=-30 if j == 0 else -24)
    rows.append(dict(gas=g, n_mof=len(test), n_macrostates=len(P), lnPi_absdiff_median=mad, lnPi_frac_within_1=w1, lnPi_frac_inside_axes=inside, lnPi_axis_low=lo,
                     lnPi_absdiff_median_per_mof=float(np.median(per[:, 0])), rms_lnK_median_per_mof=float(np.median(per[:, 1])), lnPi_absdiff_median_per_mof_rebuilt=float(np.median(per[:, 2])), rms_lnK_median_per_mof_rebuilt=float(np.median(per[:, 3])),
                     dlnK_p5_min=float(np.nanmin(np.nanpercentile(dK, 5, 0))), dlnK_p95_max=float(np.nanmax(np.nanpercentile(dK, 95, 0))), dlnK_median_absmax=float(np.nanmax(np.abs(np.nanmedian(dK, 0)))),
                     dlnK_rebuilt_p5_min=float(np.nanmin(np.nanpercentile(dR, 5, 0))), dlnK_rebuilt_p95_max=float(np.nanmax(np.nanpercentile(dR, 95, 0)))))
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in rows[-1].items()}, flush=True)
h = [fs.line(fs.BLUE, lw=1.3), fs.line(fs.MUTED, lw=1.3)]
boxed(fig.legend(h, ["Extended $K(x)$ model", "MPD rebuilt from the 14 nodes of its own reference MPD"], loc="outside lower center", ncol=2, fontsize=8, handlelength=1.6, columnspacing=1.6)); print("y ranges of panels d to f:", CUT)
import os; os.makedirs(TAB / "v89", exist_ok=True)
with open(TAB / "v89/mpd_parity.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
fs.save(fig, "/home/claude/paper/figures_si_v14/figS_mpd")
