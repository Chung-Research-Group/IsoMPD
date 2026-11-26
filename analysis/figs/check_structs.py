import sys, numpy as np, warnings
warnings.filterwarnings("ignore")
from ase.io import read
from ase.neighborlist import neighbor_list
for p in sys.argv[1:]:
    a = read(p); f = a.get_chemical_formula(); V = a.get_volume(); M = a.get_masses().sum(); rho = M / V / 0.602214076
    print("\n", p.split("/")[-1], "| atoms", len(a), "|", f, "| cell", np.round(a.cell.cellpar(), 3), "| V %.1f | M %.2f | rho %.4f" % (V, M, rho))
    i, j, d = neighbor_list("ijd", a, 2.6); s = np.array(a.get_chemical_symbols()); met = {"Co", "Zn", "Zr", "Cu"}
    def rng(e1, e2, lo, hi):
        m = (s[i] == e1) & (s[j] == e2) & (d > lo) & (d < hi); return (m.sum(), round(float(d[m].min()), 3), round(float(d[m].max()), 3)) if m.any() else (0,)
    print("  C-H", rng("C", "H", 0.5, 1.25), "C-C", rng("C", "C", 1.1, 1.75), "C-N", rng("C", "N", 1.1, 1.65), "C-O", rng("C", "O", 1.0, 1.6))
    for e in met:
        if (s == e).any():
            for l in ("N", "O"):
                r = rng(e, l, 1.5, 2.6)
                if r[0]: print("  %s-%s" % (e, l), r, "per metal %.2f" % (r[0] / (s == e).sum()))
    print("  shortest contact overall %.3f" % d.min(), "| H with exactly one C within 1.25:", int(sum(((s[j] == "C") & (i == k) & (d < 1.25)).sum() == 1 for k in np.where(s == "H")[0])), "of", int((s == "H").sum()))
