"""UMAP projection of the 2,064 structures from the 17 input quantities of the extended K(x) model (five geometric descriptors; ln[K(0)/M], ln(N_max/M), U_W, and U_sat of the three gases;
a missing U_sat is replaced by U_W), standardized. (a) Sets: training, not used (in a cluster with a test structure), validation, and test. (b) RMSRE of the K(x) model for CO2 at 298 K in the
cross-validation over clusters. UMAP: 15 neighbors, minimum distance 0.1, Euclidean metric, random state 0. Writes figS_umap and tables/v48/umap_coordinates.csv."""
import sys; sys.path.insert(0, "/home/claude/x/v14/c/figs")
from common import *
import numpy as np, matplotlib, umap
from matplotlib.colors import LogNorm
import importlib.util
spec = importlib.util.spec_from_file_location("cvcommon", "/home/claude/x/v14/c/ext_cv/common.py"); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
setup(); plt.rcParams.update({"axes.grid": False})
L = C.load(); ids = [str(m) for m in L["ids"]]; split = np.array(L["split"]); grp = np.array(L["grp"]); lnM = np.log(L["Mc"])
geo = L["CO2"]["X"][:, [L["CO2"]["names"].index(k) for k in C.R.GEO]]; cols = [geo]
for g in C.GASES:
    d = L[g]; us = np.where(np.isfinite(d["us"]), d["us"], d["uw"]); cols.append(np.c_[d["k0"] - lnM, np.log(d["n"] - 1.0) - lnM, d["uw"], us])
Z = np.column_stack(cols); assert Z.shape == (2064, 17) and np.isfinite(Z).all(); Z = (Z - Z.mean(0)) / Z.std(0)
E = umap.UMAP(n_neighbors=15, min_dist=0.1, metric="euclidean", random_state=0).fit_transform(Z)
REC = {r["mof"]: float(r["CO2|baseline|298"]) for r in csv.DictReader(open("/home/claude/x/v14/c/ext_cv/cv_per_structure.csv"))}; err = np.array([REC[m] for m in ids])
w = csv.writer(open(TAB / "v48/umap_coordinates.csv", "w", newline="")); w.writerow(["mof", "set", "cluster", "umap_1", "umap_2", "rmsre_cv_CO2_kx"]); w.writerows([[m, split[i], grp[i], f"{E[i, 0]:.4f}", f"{E[i, 1]:.4f}", f"{err[i]:.4g}"] for i, m in enumerate(ids)])
fig, (a, b) = plt.subplots(1, 2, figsize=(fs.W, 3.25)); fig.subplots_adjust(left=0.045, right=0.9, bottom=0.085, top=0.92, wspace=0.08)
SETS = (("train", "Training", fs.BLUE, "o", 5, 0.35, 1), ("validation", "Validation", fs.MUTED, "^", 9, 0.8, 2), ("unused", "Not used", fs.ORANGE, "x", 13, 0.95, 3), ("test", "Test", fs.INK, "o", 9, 1.0, 4))
for key, name, col, mk, sz, al, z in SETS:
    m = split == key; kw = dict(linewidths=0.9) if mk == "x" else dict(linewidths=0.3, edgecolors="white" if key == "test" else "none")
    a.scatter(E[m, 0], E[m, 1], s=sz, c=col, marker=mk, alpha=al, zorder=z, label=f"{name} ({int(m.sum()):,})", **kw)
boxed(a.legend(loc="upper left", fontsize=8, handletextpad=0.3, borderpad=0.4, labelspacing=0.3, markerscale=1.4))
o = np.argsort(err); sc = b.scatter(E[o, 0], E[o, 1], s=6, c=np.clip(err[o], 1, 50), cmap=matplotlib.colors.LinearSegmentedColormap.from_list("blues_t", plt.get_cmap("Blues")(np.linspace(0.22, 1.0, 256))), norm=LogNorm(1, 50), linewidths=0, zorder=2)
cax = fig.add_axes([0.915, 0.085, 0.014, 0.835]); cb = fig.colorbar(sc, cax=cax); cb.set_label(r"RMSRE of the $K(x)$ model, CO$_2$ (%)", fontsize=8); cb.set_ticks([1, 2, 5, 10, 20, 50]); cb.set_ticklabels(["1", "2", "5", "10", "20", "50"]); cb.ax.tick_params(labelsize=8, length=2)
for ax, t in ((a, "a"), (b, "b")):
    ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel("UMAP 1", fontsize=8, labelpad=2); ax.text(0.0, 1.02, t, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")
a.set_ylabel("UMAP 2", fontsize=8, labelpad=2); a.text(0.07, 1.025, "Sets", transform=a.transAxes, fontsize=8.5, fontweight="bold", va="bottom"); b.text(0.07, 1.025, "Error in the cross-validation", transform=b.transAxes, fontsize=8.5, fontweight="bold", va="bottom")
fs.save(fig, "/home/claude/paper/figures_si_v14/figS_umap"); print("sets", {k: int((split == k).sum()) for k in ("train", "validation", "unused", "test")})
# nearest neighbor in the standardized input space: is the nearest structure of each test structure a training structure of another cluster?
from scipy.spatial.distance import cdist
te = np.where(split == "test")[0]; tr = np.where(split == "train")[0]; D = cdist(Z[te], Z[tr]); dtt = cdist(Z[tr], Z[tr]); np.fill_diagonal(dtt, np.inf)
print("median distance to the nearest training structure: test %.3f, training (to another training structure) %.3f" % (np.median(D.min(1)), np.median(dtt.min(1))))
un = np.where(split == "unused")[0]; Dall = cdist(Z[te], Z[np.r_[tr, un]])
w = csv.writer(open(TAB / "v48/umap_stats.csv", "w", newline="")); w.writerow(["key", "value"])
w.writerows([["n_inputs", Z.shape[1]], ["n_neighbors", 15], ["min_dist", 0.1], ["test_to_training_median", f"{np.median(D.min(1)):.4f}"], ["training_to_training_median", f"{np.median(dtt.min(1)):.4f}"],
             ["test_to_training_or_unused_median", f"{np.median(Dall.min(1)):.4f}"], ["test_nearest_is_unused", int((Dall.argmin(1) >= len(tr)).sum())], ["n_test", len(te)]])
print("test to training or not used: %.3f; nearest is a structure that is not used for %d of %d" % (np.median(Dall.min(1)), int((Dall.argmin(1) >= len(tr)).sum()), len(te)))
