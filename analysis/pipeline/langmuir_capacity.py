"""Langmuir (lattice) model with three choices of the capacity, test set, 298 K: N_sat = N_max/1.1 (the model of the main text),
N_max = floor(1.1 N_sat), and the loading of the reference MPD at 100 bar and 298 K. Median over the parent-group means of the RMSRE (0.05 to 100 bar).
Writes tables/c_langmuir_capacity.csv."""
import csv, sys, collections, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R
from metrics_c_const import EXCL
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); rows = []
for g in R.GASES:
    b = R.build(g); test = [m for m in b["test"] if m not in EXCL]; E = {k: collections.defaultdict(list) for k in ("N_sat = N_max/1.1", "N_max = floor(1.1 N_sat)", "reference loading at 100 bar and 298 K")}
    for m in test:
        l0, e0, _ = b["ref"][m]; n = b["n"][m]; q0 = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max()); z = np.zeros(n)
        caps = {"N_sat = N_max/1.1": (n - 1) / 1.1, "N_max = floor(1.1 N_sat)": float(n - 1), "reference loading at 100 bar and 298 K": float(R.loading(l0, e0, 298.0, [100.0])[0])}
        for k, cap in caps.items():
            q = R.loading(R.lnpi_langmuir(b["k0"][m], cap, n), z, 298.0, P); E[k][b["grp"][m]].append(100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2)))
    for k, d in E.items(): rows.append(dict(gas=g, capacity=k, rmsre_median=float(np.median([np.mean(v) for v in d.values()]))))
    ref = np.median([np.mean(v) for v in E["N_sat = N_max/1.1"].values()]); S = {(r["gas"], r["route"]): r for r in csv.DictReader(open(R.TAB / "c_summary.csv"))}
    assert abs(ref - float(S[(g, "langmuir")]["rmsre_median"])) < 1e-9, "differs from the Langmuir route of routes.py"
with open(R.TAB / "c_langmuir_capacity.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r)
