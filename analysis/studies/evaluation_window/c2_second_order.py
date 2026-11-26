"""C2: change of the reference isotherms of the test MOFs by the second-order term of the temperature extrapolation.
change = 100 sqrt(mean over the 47 pressures of ((q2 - q1) / max(q1, fl))^2), q1: first order, q2: second order (variances of the macrostate energies),
fl = max(1e-8, 1e-6 max of q1 at the same temperature) as in temp_range.py; metrics_c.py takes the floor from the isotherm at 298 K (both are computed and compared).
Statistics over the 172 parent-group means. Writes c2_second_order.csv. Usage: OMP_NUM_THREADS=1 python3 -B c2_second_order.py"""
import csv, numpy as np
from lib_c import *
TS = (318.0, 350.0, 373.0, 400.0); CHECK = (250.0, 278.0, 348.0, 398.0)               # CHECK: only for the comparison with the existing tables
so_old = {(r["gas"], float(r["T"])): r for r in csv.DictReader(open(R.TAB / "c_second_order.csv"))}
tr_old = {(r["gas"], float(r["T"])): r for r in csv.DictReader(open(R.TAB / "c_temp_range.csv"))}
rows = []; w1 = w2 = wf = 0.0
for g in R.GASES:
    d = load(g); grp = d["grp"]; q298 = np.array([reweight(*d["ref"][m][:2], 298.0, P)[0] for m in d["test"]]); fl298 = np.maximum(1e-8, 1e-6 * q298.max(axis=1, keepdims=True))
    for T in TS + CHECK:
        q1 = np.empty((len(grp), len(P))); q2 = np.empty_like(q1)
        for k, m in enumerate(d["test"]):
            l0, e0, v0 = d["ref"][m]; q1[k] = reweight(l0, e0, T, P)[0]; q2[k] = reweight(l0, e0, T, P, v0)[0]
        flT = np.maximum(1e-8, 1e-6 * q1.max(axis=1, keepdims=True))
        ch = 100 * np.sqrt(np.mean((((q2 - q1) / np.maximum(q1, flT))[:, EV]) ** 2, axis=1)); ch298 = 100 * np.sqrt(np.mean((((q2 - q1) / np.maximum(q1, fl298))[:, EV]) ** 2, axis=1))
        sg = 100 * np.mean(((q2 - q1) / np.maximum(q1, flT))[:, EV], axis=1)                # signed mean relative change
        for k in np.where((q1[:, EV] < flT).any(axis=1))[0]: print("   floor active:", g, T, d["test"][k], "N_max", len(d["ref"][d["test"][k]][0]) - 1, "pressures below the floor:", int((q1[k, EV] < flT[k]).sum()), "q1 at 100 bar %.3g" % q1[k, -1])
        v = gmeans(ch, grp); v298 = gmeans(ch298, grp); lo, hi = boot(v); wf = max(wf, float(np.abs(v - v298).max()))
        row = dict(gas=g, T_K=T, in_task=int(T in TS), n_mof=len(grp), n_group=len(v), change_median=float(np.median(v)), change_median_lo=lo, change_median_hi=hi, change_p90=float(np.quantile(v, 0.9)), change_max=float(v.max()),
                   change_max_single_mof=float(ch.max()), signed_change_median=float(np.median(gmeans(sg, grp))), floor_active_points=int((q1[:, EV] < flT).sum()))
        rows.append(row); msg = ""
        if (g, T) in so_old:
            o = so_old[(g, T)]; dd = max(abs(float(np.median(v298)) - float(o["change_median"])), abs(float(np.quantile(v298, 0.9)) - float(o["change_p90"])), abs(float(v298.max()) - float(o["change_max"]))); w1 = max(w1, dd); msg += " | c_second_order.csv: max diff %.2g" % dd
        if (g, T) in tr_old:
            o = tr_old[(g, T)]; dd = max(abs(row["change_median"] - float(o["second_order_median"])), abs(row["change_p90"] - float(o["second_order_p90"]))); w2 = max(w2, dd); msg += " | c_temp_range.csv: max diff %.2g" % dd
        print(g, T, "median %.3f [%.3f, %.3f], p90 %.3f, max %.3f (single MOF %.3f), signed %.3f" % (row["change_median"], lo, hi, row["change_p90"], row["change_max"], row["change_max_single_mof"], row["signed_change_median"]) + msg)
print("largest difference to c_second_order.csv (median, p90, max; floor of metrics_c.py): %.3g; to c_temp_range.csv (median, p90): %.3g; between the two floors (any group mean): %.3g" % (w1, w2, wf))
assert w1 < 1e-9 and w2 < 1e-9
dump("c2_second_order.csv", rows)
