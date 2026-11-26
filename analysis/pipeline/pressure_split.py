"""Median absolute relative error of the predicted uptake below 1 bar and at or above 10 bar (298 K, test set), by route."""
import csv, sys, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R
from metrics_c_const import EXCL
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); PW = P[EV]; rows = []
for g in R.GASES:
    b = R.build(g); test = [m for m in b["test"] if m not in EXCL]
    for route in ("kn3", "kn3_geow", "langmuir"):
        e = []
        for m in test:
            l0, e0, _ = b["ref"][m]; l, en = b["routes"][route][m]; q0 = R.loading(l0, e0, 298.0, P); q = R.loading(R.norm(np.asarray(l, float)), en, 298.0, P); e.append(((q - q0) / q0)[EV])
        e = np.array(e); rows.append(dict(gas=g, route=route, n=len(test), abs_err_pct_below_1bar=100 * np.median(np.abs(e[:, PW < 1])), abs_err_pct_from_10bar=100 * np.median(np.abs(e[:, PW >= 10])))); print(rows[-1])
with open(R.TAB / "c_pressure_split.csv", "w", newline="") as fh: w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
