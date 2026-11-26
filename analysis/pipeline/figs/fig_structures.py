"""Figure of the four benchmark MOF structures, rendered from CIF files with PyMOL (ray traced, orthographic).

usage: fig_structures.py render|compose WORKDIR UIO66.cif ZIF9.cif ZIF20.cif MFU5.cif [panel ...]
The CIF files are only parsed (ASE). Hydrogen atoms are not drawn. Each panel shows a slab of the periodic framework seen along a
lattice direction; the projected unit cell is drawn on top by compose."""
import sys, json, warnings, numpy as np
warnings.filterwarnings("ignore")
MODE, WORK = sys.argv[1], sys.argv[2]; PATHS = dict(zip(("uio66", "zif9", "zif20", "mfu5"), sys.argv[3:7])); ONLY = sys.argv[7:]
# element colours (RGB) and drawn radii (A); the same in all panels
COL = {"C": (0.42, 0.42, 0.42), "N": (0.16, 0.35, 0.86), "O": (0.86, 0.14, 0.14), "Cl": (0.45, 0.72, 0.10), "Zr": (0.05, 0.58, 0.60), "Co": (0.86, 0.33, 0.62), "Zn": (0.48, 0.42, 0.78), "Cu": (0.90, 0.52, 0.10)}
METALS = ("Zr", "Co", "Zn", "Cu"); RAD = {"C": 0.34, "N": 0.36, "O": 0.36, "Cl": 0.50}; RMETAL = 0.85; STICK = 0.15
RCOV = {"C": 0.76, "N": 0.71, "O": 0.66, "Cl": 1.02, "Zr": 1.75, "Co": 1.50, "Zn": 1.22, "Cu": 1.32}
# name, identifier, PLD, LCD (from the descriptor table of the data set), view direction [uvw], in-plane x axis [uvw], frame (A), slab thickness (A), centre (fractional)
PANELS = {
    "uio66": dict(name="UiO-66", cid="2014[Zr][fcu]3[ASR]3", pld=3.96, lcd=8.46, view=(1, 1, 0), xax=(-1, 1, 0), frame=34.0, thick=14.67, center=(0.5, 0.5, 0.5)),
    "zif9": dict(name="ZIF-9", cid="2015[Co][sod]3[ASR]1", pld=2.46, lcd=5.63, view=(1, 1, 1), xax=(1, -1, 0), frame=36.0, thick=15.76, center=(-0.1003, -0.1003, -0.1003), shift_range=0.5),
    "zif20": dict(name="ZIF-20", cid="2007[Zn][lta]3[ASR]1", pld=2.91, lcd=15.26, view=(0, 0, 1), xax=(1, 0, 0), frame=50.0, thick=17.2, center=(0.5, 0.5, 0.5), shift_range=0.3),
    "mfu5": dict(name="MFU-5", cid="2010[Cu][nan]3[ASR]17", pld=11.38, lcd=13.36, view=(0, 0, 1), xax=(1, 0, 0), frame=50.0, thick=17.10, center=(0.5, 0.5, 0.5)),
}
if len(sys.argv) > 7 and sys.argv[7].startswith("{"): PANELS_OVERRIDE = json.loads(sys.argv[7]); ONLY = sys.argv[8:]
else: PANELS_OVERRIDE = {}
PX = int(PANELS_OVERRIDE.pop("_px", 1700))
for k, v in PANELS_OVERRIDE.items(): PANELS[k].update(v)

def block(key):
    """Atoms (without H) of the periodic framework inside the oriented frame, in camera coordinates, with bonds."""
    from ase.io import read
    from scipy.spatial import cKDTree
    p = PANELS[key]; a = read(PATHS[key]); cell = np.array(a.cell); sym = np.array(a.get_chemical_symbols()); keep = sym != "H"; sym = sym[keep]; frac = a.get_scaled_positions()[keep] % 1.0
    z = np.array(p["view"], float) @ cell; z /= np.linalg.norm(z); x = np.array(p["xax"], float) @ cell; x -= (x @ z) * z; x /= np.linalg.norm(x); y = np.cross(z, x); Rm = np.vstack([x, y, z])
    c0 = np.array(p["center"], float) @ cell; half = p["frame"] / 2 + 9.0; ht = p["thick"] / 2; sr = p.get("shift_range", 3.0); hz = ht + sr + 9.0
    n = int(np.ceil(np.sqrt(2 * half * half + hz * hz) / min(1.0 / np.linalg.norm(np.linalg.inv(cell).T, axis=1)))) + 1    # images needed along each lattice vector
    sh = np.array([(i, j, k) for i in range(-n, n + 1) for j in range(-n, n + 1) for k in range(-n, n + 1)], float)
    pos = ((frac[None, :, :] + sh[:, None, :]).reshape(-1, 3) @ cell - c0) @ Rm.T; s = np.tile(sym, len(sh))
    m = (np.abs(pos[:, 0]) <= half) & (np.abs(pos[:, 1]) <= half) & (np.abs(pos[:, 2]) <= hz); pos = pos[m]; s = s[m]
    t = cKDTree(pos); pairs = t.query_pairs(3.0, output_type="ndarray"); d = np.linalg.norm(pos[pairs[:, 0]] - pos[pairs[:, 1]], axis=1)
    r = np.array([RCOV[e] for e in s]); ism = np.isin(s, METALS); ok = (d < 1.15 * (r[pairs[:, 0]] + r[pairs[:, 1]])) & ~(ism[pairs[:, 0]] & ism[pairs[:, 1]])
    ok &= ~((ism[pairs[:, 0]] & (s[pairs[:, 1]] == "C")) | (ism[pairs[:, 1]] & (s[pairs[:, 0]] == "C"))); pairs = pairs[ok]
    # whole linkers: a group of bonded non-metal atoms is drawn when its centroid lies in the slab, a metal atom when it lies in the slab.
    # The slab is shifted along the view (by at most shift_range) to the position where its two faces are farthest from any such unit.
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    org = ~(ism[pairs[:, 0]] | ism[pairs[:, 1]]); g = coo_matrix((np.ones(org.sum()), (pairs[org, 0], pairs[org, 1])), shape=(len(s), len(s)))
    nc, lab = connected_components(g, directed=False)
    # inorganic nodes: metal atoms together with the single non-metal atoms bonded to them (oxo, hydroxo, chloride) form one unit when the group is finite
    node = ism | (np.bincount(lab, minlength=nc)[lab] == 1); nn = node[pairs[:, 0]] & node[pairs[:, 1]]
    g2 = coo_matrix((np.ones(nn.sum()), (pairs[nn, 0], pairs[nn, 1])), shape=(len(s), len(s))); n2, lab2 = connected_components(g2, directed=False)
    ext = np.zeros(n2); np.maximum.at(ext, lab2, pos[:, 2]); lo = np.full(n2, 1e9); np.minimum.at(lo, lab2, pos[:, 2]); finite = (ext - lo) < 12.0
    unit = np.where(node & finite[lab2], nc + lab2, lab); unit = np.where(node & ~finite[lab2], nc + n2 + np.arange(len(s)), unit); _, unit = np.unique(unit, return_inverse=True)
    zc = (np.bincount(unit, weights=pos[:, 2]) / np.bincount(unit))[unit]
    inner = (np.abs(pos[:, 0]) <= p["frame"] / 2) & (np.abs(pos[:, 1]) <= p["frame"] / 2); hs = np.unique(np.round(zc[inner], 2)); best = (-1.0, 0.0)
    for dl in np.arange(-sr, sr + 1e-9, 0.05):
        cl = min(np.abs(hs - (dl - ht)).min(), np.abs(hs - (dl + ht)).min())
        if cl > best[0] + 1e-6 or (abs(cl - best[0]) <= 1e-6 and abs(dl) < abs(best[1])): best = (cl, dl)
    dl = best[1]; p["shift"] = float(dl); p["clearance"] = float(best[0])
    sel = (zc >= dl - ht) & (zc < dl + ht); remap = -np.ones(len(s), int); remap[sel] = np.arange(sel.sum())
    pairs = pairs[sel[pairs[:, 0]] & sel[pairs[:, 1]]]; pairs = remap[pairs]; pos = pos[sel] - np.array([0.0, 0.0, dl]); s = s[sel]
    corners = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)], float); cc = ((corners - np.array(p["center"])) @ cell) @ Rm.T
    return pos, s, pairs, cc

def render(key, px=PX):
    import pymol
    from pymol import cmd
    p = PANELS[key]; pos, s, bonds, cc = block(key); pdb = f"{WORK}/{key}.pdb"
    with open(pdb, "w") as fh:
        for i, (e, q) in enumerate(zip(s, pos)): fh.write("HETATM%5d %-4s MOF X   1    %8.3f%8.3f%8.3f  1.00  0.00          %2s\n" % (i + 1, e.upper()[:4], q[0], q[1], q[2], e))
        for i, j in bonds: fh.write("CONECT%5d%5d\n" % (i + 1, j + 1))
        fh.write("END\n")
    assert len(s) < 99999
    cmd.reinitialize(); cmd.set("connect_mode", 1); cmd.load(pdb, "m")
    for e in COL: cmd.set_color("col_" + e, list(COL[e])); cmd.color("col_" + e, "m and elem " + e)
    for e, r in RAD.items(): cmd.alter("m and elem " + e, f"vdw={r}")
    for e in METALS: cmd.alter("m and elem " + e, f"vdw={RMETAL}")
    cmd.rebuild(); cmd.hide("everything"); cmd.show("sticks", "m"); cmd.show("spheres", "m")
    cmd.set("stick_radius", STICK); cmd.set("sphere_scale", 1.0); cmd.set("stick_ball", 0); cmd.set("valence", 0)
    cmd.bg_color("white"); cmd.set("ray_opaque_background", 1); cmd.set("orthoscopic", 1); cmd.set("field_of_view", 20)
    cmd.set("ambient", 0.42); cmd.set("direct", 0.55); cmd.set("reflect", 0.35); cmd.set("specular", 0.12); cmd.set("shininess", 12); cmd.set("light_count", 2)
    cmd.set("ray_shadows", 0); cmd.set("ray_trace_mode", 1); cmd.set("ray_trace_gain", 0.06); cmd.set("ray_trace_color", "black"); cmd.set("antialias", 2); cmd.set("sphere_quality", 2)
    cmd.set("depth_cue", 1); cmd.set("ray_trace_fog", 1); cmd.set("fog", 0.9); cmd.set("fog_start", 0.25)
    dist = (p["frame"] / 2) / np.tan(np.radians(10.0)); ht = p["thick"] / 2
    cmd.set_view((1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, -dist, 0, 0, 0, dist - ht - 1.5, dist + ht + 0.75 * p["thick"], -20.0))
    cmd.ray(px, px); cmd.png(f"{WORK}/{key}.png", dpi=500, quiet=1)
    json.dump(dict(cell_corners=cc.tolist(), natoms=int(len(s)), nbonds=int(len(bonds)), frame=p["frame"], thick=p["thick"], view=p["view"], xax=p["xax"], shift=p["shift"], clearance=p["clearance"], natoms_in_frame=int(((np.abs(pos[:, 0]) <= p["frame"] / 2) & (np.abs(pos[:, 1]) <= p["frame"] / 2)).sum()), elements=sorted(set(s))), open(f"{WORK}/{key}.json", "w"))
    print(key, "atoms drawn", len(s), "bonds", len(bonds), "slab shift %.2f A, clearance %.2f A" % (p["shift"], p["clearance"])); sys.stdout.flush()

def compose(out):
    sys.path.insert(0, "/home/claude/x/v14/c/figs"); import common
    import matplotlib.pyplot as plt, matplotlib.image as mpimg
    from matplotlib.lines import Line2D
    fs = common.fs; common.setup(); fig = plt.figure(figsize=(6.5, 7.35)); order = ("uio66", "zif9", "zif20", "mfu5"); el = []
    for k, (key, lab) in enumerate(zip(order, "abcd")):
        p = PANELS[key]; meta = json.load(open(f"{WORK}/{key}.json")); im = mpimg.imread(f"{WORK}/{key}.png"); h = p["frame"] / 2
        ax = fig.add_axes([0.035 + 0.49 * (k % 2), 0.555 - 0.46 * (k // 2), 0.44, 0.44 * 6.5 / 7.35])
        ax.imshow(im, extent=(-h, h, -h, h), interpolation="lanczos", zorder=1); ax.set_xlim(-h, h); ax.set_ylim(-h, h); ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values(): sp.set_visible(True); sp.set_linewidth(0.6); sp.set_edgecolor(fs.MUTED)
        from scipy.spatial import ConvexHull
        cc = np.array(meta["cell_corners"])[:, :2]; hull = cc[ConvexHull(cc).vertices]; hull = np.vstack([hull, hull[:1]])              # outline of the projected unit cell
        ax.plot(hull[:, 0], hull[:, 1], color=fs.INK, lw=0.7, ls=(0, (4, 2.5)), zorder=3, clip_on=True)
        x0 = -h + 0.06 * 2 * h; y0 = -h + 0.06 * 2 * h                                                  # 10 A scale bar on a white patch
        ax.add_patch(plt.Rectangle((x0 - 0.025 * 2 * h, y0 - 0.03 * 2 * h), 10 + 0.05 * 2 * h, 0.115 * 2 * h, fc="white", ec="none", alpha=0.85, zorder=4))
        ax.plot([x0, x0 + 10], [y0, y0], color=fs.INK, lw=1.6, solid_capstyle="butt", zorder=5); ax.text(x0 + 5, y0 + 0.018 * 2 * h, "10 Å", ha="center", va="bottom", fontsize=7.5, color=fs.INK, zorder=5)
        ax.set_title(p["name"], fontsize=9.5, fontweight="bold", pad=17)
        ax.annotate(f"{p['cid']}, PLD {p['pld']:.2f} Å, LCD {p['lcd']:.2f} Å", xy=(0.5, 1), xycoords="axes fraction", xytext=(0, 5), textcoords="offset points", ha="center", va="bottom", fontsize=7.5, color=fs.MUTED)
        ax.annotate(lab, xy=(0, 1), xycoords="axes fraction", xytext=(0, 17), textcoords="offset points", fontsize=10, fontweight="bold", ha="left", va="bottom")
        el += meta["elements"]
    names = [e for e in ("C", "N", "O", "Cl", "Zr", "Co", "Zn", "Cu") if e in el]
    hd = [Line2D([], [], marker="o", ls="none", markersize=(8.5 if e in METALS else 6.0), markerfacecolor=COL[e], markeredgecolor="black", markeredgewidth=0.5) for e in names]
    common.boxed(fig.legend(hd, names, loc="lower center", bbox_to_anchor=(0.5, 0.012), ncol=len(names), fontsize=8.5, handletextpad=0.25, columnspacing=1.5, borderpad=0.55))
    fig.savefig(out + ".pdf", dpi=400); fig.savefig(out + ".png", dpi=450); print("written", out + ".pdf")

if MODE == "render":
    import pymol; pymol.finish_launching(["pymol", "-qc"])
    for key in (ONLY or list(PANELS)): render(key)
elif MODE == "compose":
    compose(ONLY[0] if ONLY else "/home/claude/paper/figures_si_v14/figS1_structures")
