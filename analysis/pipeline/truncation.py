"""Truncation of the reference MPDs at N_max: probability of the last macrostate and an estimate of the loading that is lost.
The estimate extends ln K(N) beyond N_max linearly in N (slope of the last eight values below the constant tail, forced negative) and compares the mean loadings."""
import csv, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
sys.path.insert(0, "/home/claude/paper/scripts"); import kcurve_model as km, mpdlib as ml
OUT = R.TAB / "c_truncation.csv"; rows = []
def lnz(l, e, T, P):
    N = np.arange(len(l)); db = 1.0 / T - 1.0 / ml.T0
    return l + N * np.log(P / ml.P0) + N * np.log(ml.T0 / T) - e * db
for g in R.GASES:
    X, names, ln, n, ids, split = km.load_gas(R.D, g)
    en = np.load(R.D / f"ml_package/data/reweighting_energy_{g}.npz")["energy_K"]
    for T in (278.0, 298.0, 318.0):
        for P in (1.0, 10.0, 100.0):
            plast = []; loss = []; sub = []
            for i in range(len(ids)):
                m = int(n[i]); l = ln[i, :m]; e = en[i, :m] - en[i, 0]
                if not np.all(np.isfinite(l)): continue
                z = lnz(l, e, T, P); w = np.exp(z - z.max()); w /= w.sum(); N = np.arange(m)
                q = (w * N).sum(); plast.append(w[-1])
                # extension: ln K at T,P for N >= m-1, linear in N
                lk = np.diff(z) + np.log(N[1:])                     # ln K(N), N = 0..m-2, at (T,P)
                j = len(lk) - 1
                while j > 0 and abs(lk[j] - lk[j - 1]) < 1e-10: j -= 1          # skip the tail in which ln K is held constant by the assembly
                k = min(8, j + 1); sl = np.polyfit(np.arange(k), lk[j + 1 - k:j + 1], 1)[0] if k >= 3 else -1.0
                sl = min(sl, -1e-3); ext = int(max(20, round(0.5 * m)))
                Ne = np.arange(m - 1, m - 1 + ext); lke = lk[-1] + sl * (Ne - (m - 2))
                ze = z[-1] + np.cumsum(lke - np.log(Ne + 1.0)); zz = np.r_[z, ze]; ww = np.exp(zz - zz.max()); ww /= ww.sum()
                qe = (ww * np.arange(len(zz))).sum(); loss.append((qe - q) / qe * 100.0); sub.append(split[i])
            plast = np.array(plast); loss = np.array(loss); sub = np.array(sub); te = sub == "test"
            rows.append(dict(gas=g, T=T, P_bar=P, n=len(plast), frac_plast_gt_0p01=np.mean(plast > 0.01) * 100, frac_plast_gt_0p1=np.mean(plast > 0.1) * 100,
                             median_plast=np.median(plast), loss_median_pct=np.median(loss), loss_p90_pct=np.percentile(loss, 90), loss_max_pct=loss.max(),
                             frac_loss_gt_1pct=np.mean(loss > 1) * 100, frac_loss_gt_5pct=np.mean(loss > 5) * 100, test_loss_median_pct=np.median(loss[te]), test_loss_p90_pct=np.percentile(loss[te], 90)))
            r = rows[-1]; print(g, T, P, " ".join(f"{k}={r[k]:.3g}" for k in list(r)[3:]))
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
