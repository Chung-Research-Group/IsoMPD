"""R2 of the total loading over the (P, T) surface for the test MOFs, for a comparison of metrics with models that report R2
(for example SorbIIT, J. Chem. Theory Comput. 2024, 20, 5259). Loadings per mass, 47 pressures from 0.05 to 100 bar (log-spaced),
nine temperatures from 250 to 350 K with the first-order form. Writes tables/c_r2_surface.csv."""
import sys, csv
import numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9)
EXCL = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}
TS = (250.0, 260.0, 270.0, 278.0, 298.0, 318.0, 330.0, 340.0, 350.0)
r2 = lambda y, y0: 1 - np.sum((y - y0) ** 2) / np.sum((y0 - y0.mean()) ** 2)
rows = []
for g in R.GASES:
    b = R.build(g); test = [m for m in b["test"] if m not in EXCL]
    print(g, "routes:", sorted(b["routes"].keys()), flush=True)
    for route in ("langmuir", "kn3_geow", "kn3", "kn3x"):
        if route not in b["routes"]: print("  missing", route); continue
        Y, Y0, per = [], [], []
        for m in test:
            l0, e0, _ = b["ref"][m]; lk, ek = b["routes"][route][m]; Mc = b["Mc"][m]
            q0 = np.array([R.loading(l0, e0, T, P)[EV] for T in TS]) / Mc
            q = np.array([R.loading(R.norm(np.asarray(lk, float)), ek, T, P)[EV] for T in TS]) / Mc
            Y.append(q.ravel()); Y0.append(q0.ravel()); per.append(r2(q.ravel(), q0.ravel()))
        Y = np.concatenate(Y); Y0 = np.concatenate(Y0); i298 = TS.index(298.0); n = EV.sum()
        Ya = Y.reshape(len(test), len(TS), n)[:, i298].ravel(); Y0a = Y0.reshape(len(test), len(TS), n)[:, i298].ravel()
        rows.append(dict(gas=g, route=route, r2_pooled=r2(Y, Y0), r2_pooled_298=r2(Ya, Y0a), r2_mean_per_mof=float(np.mean(per)), r2_median_per_mof=float(np.median(per)), r2_min_per_mof=float(np.min(per)), n_mof=len(test)))
        print("  %-9s pooled %.4f  298 K %.4f  per MOF mean %.4f median %.4f min %.3f" % (route, rows[-1]["r2_pooled"], rows[-1]["r2_pooled_298"], rows[-1]["r2_mean_per_mof"], rows[-1]["r2_median_per_mof"], rows[-1]["r2_min_per_mof"]), flush=True)
with open("/home/claude/x/v14/c/tables/c_r2_surface.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
