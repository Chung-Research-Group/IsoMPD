"""Error of the predicted macrostate energies per molecule, u(x) = [eps(N) - eps(0)]/N, at the 14 fractional loadings (test set).
Routes: K(x) model with and without the saturation energy U_sat among its inputs (kn3, kn3_nousat) and the extended model with and without the saturation
energies (kn3x, kn3x_nousat). Median over the parent-group means of the absolute error, over all nodes above x = 0 and over the three nodes at x >= 0.8.
Writes tables/c_energy_nodes.csv."""
import csv, sys, pickle, collections, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R
from metrics_c_const import EXCL
PX = {"kn3x": pickle.load(open(R.TAB / "routes_ext.pkl", "rb")), "kn3x_nousat": pickle.load(open(R.TAB / "routes_ext_nousat.pkl", "rb"))}; rows = []
for g in R.GASES:
    b = R.build(g); test = [m for m in b["test"] if m not in EXCL]
    for route in ("kn3_nousat", "kn3", "kn3x_nousat", "kn3x"):
        a_all, a_hi, r_hi = (collections.defaultdict(list) for _ in range(3))
        for m in test:
            n = b["n"][m]; e0 = b["ref"][m][1]; ep = (PX[route][g][m] if route in PX else b["routes"][route][m])[1]; assert len(ep) == n
            u0 = R.u_nodes(e0, n); up = R.u_nodes(np.asarray(ep, float), n); d = np.abs(up - u0); grp = b["grp"][m]
            a_all[grp].append(d[1:].mean()); a_hi[grp].append(d[-3:].mean()); r_hi[grp].append(100 * np.mean(d[-3:] / np.abs(u0[-3:])))
        med = lambda dd: float(np.median([np.mean(v) for v in dd.values()]))
        rows.append(dict(gas=g, route=route, n_group=len(a_all), mae_all_K=round(med(a_all), 2), mae_x08_K=round(med(a_hi), 2), rel_x08_pct=round(med(r_hi), 2))); print(rows[-1], flush=True)
with open(R.TAB / "c_energy_nodes.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
