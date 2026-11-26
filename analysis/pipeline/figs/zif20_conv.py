"""Conventional cubic cell of the database structure of ZIF-20 (2007[Zn][lta]3[ASR]1.cif, primitive rhombohedral cell) and the centre of its largest cavity.
The cubic cell vectors are -a1+a2+a3, a1-a2+a3, a1+a2-a3. Writes zif20_conv.cif and prints the fractional coordinates of the point farthest from all atoms. Usage: zif20_conv.py IN.cif"""
import sys, numpy as np
from ase.io import read, write
from ase.build import make_supercell
from scipy.spatial import cKDTree
a = read(sys.argv[1]); P = np.array([[-1, 1, 1], [1, -1, 1], [1, 1, -1]]); c = make_supercell(a, P); cell = np.array(c.cell)
print("primitive atoms", len(a), "| conventional atoms", len(c), "| cell lengths", np.round(c.cell.lengths(), 3), "angles", np.round(c.cell.angles(), 2), "| density check: formula", c.get_chemical_formula())
write("zif20_conv.cif", c)
f = c.get_scaled_positions() % 1.0; img = np.array([(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)], float); pos = ((f[None, :, :] + img[:, None, :]).reshape(-1, 3)) @ cell; t = cKDTree(pos)
n = 48; g = (np.indices((n, n, n)).reshape(3, -1).T + 0.5) / n; d, _ = t.query(g @ cell); k = np.argsort(d)[::-1][:8]
print("largest distances to the nearest atom (A) and their fractional positions:"); [print("  %.2f" % d[i], np.round(g[i], 3)) for i in k]
best = g[k[0]]; np.save("zif20_cage_center.npy", best)
