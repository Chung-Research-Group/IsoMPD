"""Open fraction of the projection of one lattice period along low-index directions (heavy atoms as discs of 1.1 A), to choose the view."""
import sys, itertools, warnings, numpy as np
warnings.filterwarnings("ignore")
from ase.io import read
from math import gcd
for path in sys.argv[1:]:
    a = read(path); cell = np.array(a.cell); sym = np.array(a.get_chemical_symbols()); frac = a.get_scaled_positions()[sym != "H"] % 1.0; out = []
    dmin = min(1.0 / np.linalg.norm(np.linalg.inv(cell).T, axis=1))
    for uvw in itertools.product((-1, 0, 1, 2), repeat=3):
        if uvw == (0, 0, 0) or gcd(gcd(abs(uvw[0]), abs(uvw[1])), abs(uvw[2])) != 1: continue
        if next(v for v in uvw if v != 0) < 0: continue
        zv = np.array(uvw, float) @ cell; T = np.linalg.norm(zv)
        if T > 60: continue
        z = zv / T; x = np.cross(z, [1.0, 0.3, 0.2]); x /= np.linalg.norm(x); y = np.cross(z, x); half = 22.0; hz = T / 2
        n = int(np.ceil(np.sqrt(2 * half ** 2 + hz ** 2) / dmin)) + 1
        sh = np.array(list(itertools.product(range(-n, n + 1), repeat=3)), float); pos = (frac[None] + sh[:, None]).reshape(-1, 3) @ cell
        px, py, pz = pos @ x, pos @ y, pos @ z; m = (np.abs(px) < half) & (np.abs(py) < half) & (pz >= -hz) & (pz < hz)
        g = np.zeros((200, 200), bool); gx = ((px[m] + 20) / 0.2).astype(int); gy = ((py[m] + 20) / 0.2).astype(int)
        for dx in range(-6, 7):
            for dy in range(-6, 7):
                if dx * dx + dy * dy <= 30:
                    ix = gx + dx; iy = gy + dy; ok = (ix >= 0) & (ix < 200) & (iy >= 0) & (iy < 200); g[ix[ok], iy[ok]] = True
        # largest empty disc radius (coarse): distance transform
        from scipy.ndimage import distance_transform_edt
        out.append((round(1 - g.mean(), 3), round(float(distance_transform_edt(~g).max() * 0.2), 2), uvw, round(T, 2)))
    out.sort(reverse=True); print(path.split("/")[-1][:40]); [print("   open %.3f  largest empty disc %.2f A  view %s  period %.2f A" % o) for o in out[:7]]
