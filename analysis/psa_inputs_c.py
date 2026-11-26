"""Isotherm inputs for the PVSA rerun of the 50 process MOFs (CO2/N2), from the MPDs reassembled with the Widom K(0).
Sets: reference (reassembled MPD, simulated macrostate energies); widom_nsat (MPD and energies predicted from K_H, U_W and
N_sat); widom_geom (the same with N_sat predicted from geometric descriptors, K_H and U_W). 278, 298 and 318 K; 50
log-spaced pressures from 1e-4 to 10 bar; loadings in mol/kg. A dual-site Langmuir check fit with relative weighting is included."""
import csv, sys, numpy as np
from pathlib import Path
from scipy.optimize import least_squares
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as Rt
OUT = Path("/home/claude/x/v14/c/psa_out"); OUT.mkdir(exist_ok=True)
P50 = [r["mof_id"] for r in csv.DictReader(open("/home/claude/repo_data/data/process/membership.csv")) if r["process_50"] == "True"]
TS = (278.0, 298.0, 318.0); PBAR = np.geomspace(1e-4, 10.0, 50); Rg = 8.314462618; rows, fits = [], []
for g in ("CO2", "N2"):
    b = Rt.build(g)
    for m in P50:
        sets = {"reference": b["ref"][m][:2], "widom_nsat": b["routes"]["kn3"][m], "widom_geom": b["routes"]["kn3_geow"][m]}
        for tag, (l, e) in sets.items():
            l = Rt.norm(np.asarray(l, float)); qq = {T: Rt.loading(l, np.asarray(e, float), T, PBAR) / b["Mc"][m] for T in TS}
            for T in TS:
                for p, q in zip(PBAR, qq[T]): rows.append([tag, m, g, T, f"{p * 1e5:.6g}", f"{q:.8g}"])
            Pp = np.concatenate([PBAR * 1e5] * 3); Tt = np.repeat(TS, len(PBAR)); qd = np.concatenate([qq[T] for T in TS]); wt = qd + 1e-3 * qd.max()
            def f(x):
                qs1, lb1, qs2, lb2, dH = x; a = np.exp(-dH / Rg * (1 / Tt - 1 / 298.0)); b1 = np.exp(lb1) * a; b2 = np.exp(lb2) * a
                return (qs1 * b1 * Pp / (1 + b1 * Pp) + qs2 * b2 * Pp / (1 + b2 * Pp) - qd) / wt
            best = None
            for s in ([qd.max(), -10, qd.max() / 3, -14, -25000], [qd.max() / 2, -8, qd.max() / 2, -12, -20000], [qd.max() * 2, -12, qd.max() / 5, -9, -30000]):
                r = least_squares(f, s, bounds=([0, -40, 0, -40, -80000], [100, 5, 100, 5, 0]))
                if best is None or r.cost < best.cost: best = r
            x = best.x; rel = f(x) * wt / np.maximum(qd, 1e-12)
            i1 = np.argmin(np.abs(PBAR - 0.1)); i2 = np.argmin(np.abs(PBAR - 0.85)); k298 = len(PBAR)
            fits.append([tag, m, g, f"{x[0]:.6g}", f"{np.exp(x[1]):.6g}", f"{x[2]:.6g}", f"{np.exp(x[3]):.6g}", f"{x[4]:.6g}", 298.0, f"{100 * np.sqrt(np.mean(rel ** 2)):.2f}", f"{100 * rel[k298 + i1]:.2f}", f"{100 * rel[k298 + i2]:.2f}"])
with open(OUT / "isotherms_long.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["set", "mof", "gas", "T_K", "P_Pa", "q_mol_per_kg"]); w.writerows(rows)
with open(OUT / "dsl_check_fits.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["set", "mof", "gas", "qs1_mol_kg", "b1_298K_1_Pa", "qs2_mol_kg", "b2_298K_1_Pa", "dH_J_mol", "refT_K", "rms_rel_err_pct", "rel_err_0.1bar_298K_pct", "rel_err_0.85bar_298K_pct"]); w.writerows(fits)
F = np.array([[float(x[9]), float(x[10]), float(x[11])] for x in fits]); tags = np.array([x[0] + " " + x[2] for x in fits])
for t in sorted(set(tags)):
    s = F[tags == t]; print(f"{t:22s} DSL check fit: rms relative error median {np.median(s[:,0]):.1f}% (max {s[:,0].max():.1f}%); at 0.1 bar median {np.median(np.abs(s[:,1])):.1f}%, at 0.85 bar {np.median(np.abs(s[:,2])):.1f}%")
print("rows", len(rows), "fits", len(fits))
