"""Shared definitions of Task A (near-twin structures across the data split). Functions only: importing this module reads data but writes nothing."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import sys, csv, re, collections
import numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
from metrics_c_const import EXCL

OUT = "/home/claude/x/v47/calc_A"
# criterion: (tolerance of PLD and LCD in A, relative tolerance of void fraction and density)
CRIT = {"G": (0.1, 0.02), "S": (0.05, 0.01), "W": (0.2, 0.05)}
GEO4 = ("PLD", "LCD", "void_fraction", "density")

def load_geo():
    """ids, split, parent group, and the four geometric descriptors (identical for the three gases; asserted)."""
    out = None
    for g in R.GASES:
        X, names, ln, n, ids, split = km.load_gas(R.D, g); A = X[:, [names.index(k) for k in GEO4]]
        if out is None: out = ([str(m) for m in ids], np.array([str(s) for s in split]), A)
        else: assert out[0] == [str(m) for m in ids] and np.array_equal(out[1], split) and np.array_equal(out[2], A)
    ids, split, A = out; grp = np.array([R.GRP[m] for m in ids]); return np.array(ids), split, grp, A

def twin_matrix(A, rows, cols, crit, eps=0.0):
    """Boolean matrix T[a, b]: structure cols[b] is a near-twin of structure rows[a] under the criterion; the relative tolerances refer to the row structure.
    eps: additive slack on the four scaled differences (0 for the definition; 1e-9 only for the boundary check)."""
    dA, rel = CRIT[crit]; a = A[rows][:, None, :]; b = A[cols][None, :, :]; d = np.abs(a - b)
    return (d[..., 0] <= dA + eps) & (d[..., 1] <= dA + eps) & (d[..., 2] <= rel * a[..., 2] + eps) & (d[..., 3] <= rel * a[..., 3] + eps)

def scaled_distance(A, rows, cols):
    """Chebyshev distance in units of criterion G: max(|dPLD|/0.1, |dLCD|/0.1, |dVF|/(0.02 VF_row), |drho|/(0.02 rho_row)). A pair is a twin under G iff the distance is <= 1
    and under S iff it is <= 0.5 (W is not a uniform scaling of G)."""
    a = A[rows][:, None, :]; b = A[cols][None, :, :]; d = np.abs(a - b)
    return np.maximum.reduce([d[..., 0] / 0.1, d[..., 1] / 0.1, d[..., 2] / (0.02 * a[..., 2]), d[..., 3] / (0.02 * a[..., 3])])

_ID = re.compile(r"^(\d{4})\[([^\]]*)\]\[([^\]]*)\](\d+)\[([^\]]*)\](\d+)$")
def parse_id(m):
    """year, metal label, topology label, dimension digit, ASR/FSR label, running index of an id such as 2001[Co][dia]3[ASR]1."""
    x = _ID.match(m); assert x, m; return dict(year=x.group(1), metal=x.group(2), topo=x.group(3), dim=x.group(4), kind=x.group(5), idx=x.group(6))

def boot(x, f=np.median, n=10000, seed=0):
    """95% percentile bootstrap of f over the entries of x (copied from metrics_c.py)."""
    r = np.random.default_rng(seed); x = np.asarray(x); s = f(x[r.integers(0, len(x), (n, len(x)))], axis=1); return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))

def gmeans(vals, groups):
    """Means over the entries of each group, in the sorted order of the group labels (as gagg of metrics_c.py)."""
    d = collections.defaultdict(list)
    for v, k in zip(vals, groups): d[k].append(v)
    ks = sorted(d); return ks, np.array([np.mean(d[k]) for k in ks])

def dump(name, rows, fields=None):
    with open(f"{OUT}/{name}", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields or list(rows[0])); w.writeheader(); w.writerows(rows)

def clusters(ids, grp, A, crit="G", same_mass=False):
    """Clusters over all structures: connected components of the graph with the edges (i) same parent group and (ii) near-twin under the criterion,
    symmetric (the relative tolerances are fulfilled relative to either member). With same_mass, (iii) identical unit-cell molar mass (relative difference < 1e-6).
    Labels: integers 0..C-1 in the order of the first member in ids. Returns the labels and the number of twin edges between different parent groups."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    n = len(ids); allr = np.arange(n); T = twin_matrix(A, allr, allr, crit); T = T | T.T; np.fill_diagonal(T, False)
    E = T | (grp[:, None] == grp[None, :])
    if same_mass:
        uc = np.array([float(R.META[m]["unit_cell_molar_mass_g_mol"]) for m in ids]); E = E | (np.abs(uc[None, :] / uc[:, None] - 1) < 1e-6)
    nc, lab = connected_components(csr_matrix(E), directed=False); first = {}
    for i in range(n): first.setdefault(lab[i], len(first))
    lab = np.array([first[x] for x in lab]); cross = int(np.triu(T & (grp[:, None] != grp[None, :]), 1).sum())
    return lab, cross
