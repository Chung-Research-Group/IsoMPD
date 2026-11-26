"""Independent recomputation of a few numbers of task C without lib_c (plain loops, R.loading and scipy logsumexp), compared with the CSV files.
Usage: OMP_NUM_THREADS=1 python3 -B check_independent.py (after c1_window.py, c2_second_order.py, c4_ranges.py)"""
import sys, csv, pickle, collections
sys.dont_write_bytecode = True
import numpy as np
from scipy.special import logsumexp
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, mpdlib as ml
from metrics_c_const import EXCL
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); PW = P[EV]
PX = pickle.load(open(R.TAB / "routes_ext.pkl", "rb"))
def edge(l, e, T, Pb):
    N = np.arange(len(l)); z = l[None, :] + N[None, :] * np.log(Pb[:, None] / ml.P0) + N[None, :] * np.log(ml.T0 / T) - e[None, :] * (1 / T - 1 / ml.T0); return np.exp(z[:, -1] - logsumexp(z, axis=1))
def boot(x, n=10000, seed=0):
    r = np.random.default_rng(seed); x = np.asarray(x); s = np.median(x[r.integers(0, len(x), (n, len(x)))], axis=1); return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))
W = {(r["gas"], float(r["T_K"]), r["route"], r["filter"]): r for r in csv.DictReader(open("c1_window.csv"))}
C4 = {(r["gas"], float(r["T_K"]), r["route"], r["range_bar"], r["filter"]): r for r in csv.DictReader(open("c4_ranges.csv"))}
worst = 0.0
for g, T, route in (("CO2", 250.0, "kn3"), ("N2", 250.0, "kn3_geow"), ("CH4", 260.0, "kn3x"), ("N2", 298.0, "langmuir")):
    b = R.build(g); test = [m for m in b["test"] if m not in EXCL]; A, B, C, H = (collections.defaultdict(list) for _ in range(4)); nb = nc = 0; pm = []
    for m in test:
        l0, e0, _ = b["ref"][m]; l, e = (PX[g] if route == "kn3x" else b["routes"][route])[m]; l = R.norm(np.asarray(l, float)); grp = b["grp"][m]
        q0 = R.loading(l0, e0, T, P); q = R.loading(l, e, T, P); fl = max(1e-8, 1e-6 * q0.max()); rel = ((q - q0) / np.maximum(q0, fl))[EV]
        mb = edge(l0, e0, T, PW) < 0.01; mc = mb & (edge(l, np.asarray(e, float), T, PW) < 0.01)
        A[grp].append(100 * np.sqrt(np.mean(rel ** 2)))
        if mb.sum() >= 10: B[grp].append(100 * np.sqrt(np.mean(rel[mb] ** 2))); nb += 1; pm.append(PW[mb].max())
        if mc.sum() >= 10: C[grp].append(100 * np.sqrt(np.mean(rel[mc] ** 2))); nc += 1
        hi = mb & (PW >= 10)
        if hi.sum() >= 5: H[grp].append(100 * np.sqrt(np.mean(rel[hi] ** 2)))
    for name, d, n in (("a", A, len(test)), ("b", B, nb), ("c", C, nc)):
        v = np.array([np.mean(d[k]) for k in sorted(d)]); lo, hi = boot(v); w = W[(g, T, route, name)]
        dd = max(abs(np.median(v) - float(w["rmsre_median"])), abs(lo - float(w["rmsre_lo"])), abs(hi - float(w["rmsre_hi"]))); worst = max(worst, dd)
        assert n == int(w["n_mof"]) and len(v) == int(w["n_group"])
        print(g, T, route, name, "median %.4f [%.4f, %.4f], %d MOFs, %d groups | difference to c1_window.csv %.2g" % (np.median(v), lo, hi, n, len(v), dd))
    assert abs(np.median(pm) - float(W[(g, T, route, "b")]["pmax_kept_median_bar"])) < 1e-9
    if (g, T, route, "10-100", "b") in C4:                                              # c4_ranges.csv has 250, 298, and 350 K
        v = np.array([np.mean(H[k]) for k in sorted(H)]); dd = abs(np.median(v) - float(C4[(g, T, route, "10-100", "b")]["rmsre_median"])); worst = max(worst, dd)
        print(g, T, route, "10-100 bar, filter b: median %.4f | difference to c4_ranges.csv %.2g" % (np.median(v), dd))
print("largest difference: %.3g" % worst); assert worst < 1e-9
# numbers of record at 298 K (full window)
REC = {"kn3": (7.44, 5.48, 2.54), "kn3x": (5.81, 4.44, 2.30), "kn3_geow": (10.65, 9.48, 4.90), "langmuir": (17.5, 12.5, 6.4)}
for r, rec in REC.items():
    got = [float(W[(g, 298.0, r, "a")]["rmsre_median"]) for g in R.GASES]; print(r, "298 K:", ["%.3f" % x for x in got], "record", rec, "max difference %.3f" % max(abs(a - b) for a, b in zip(got, rec)))
    assert max(abs(a - b) for a, b in zip(got, rec)) < (0.01 if r != "langmuir" else 0.06)
# CIs and step counts of the existing summary table, and the temperature table of metrics_c.py (floor from the isotherm at 298 K)
S = {(r["gas"], r["route"]): r for r in csv.DictReader(open(R.TAB / "c_summary.csv"))}; M3 = {(r["gas"], r["set"]): r for r in csv.DictReader(open("c3_monotonic.csv"))}
TT = {(r["gas"], float(r["T"]), r["case"]): r for r in csv.DictReader(open(R.TAB / "c_temperature.csv"))}; w1 = w2 = w3 = 0.0
for g in R.GASES:
    for r in REC:
        w = W[(g, 298.0, r, "a")]; s = S[(g, r)]; w1 = max(w1, abs(float(w["rmsre_median"]) - float(s["rmsre_median"])), abs(float(w["rmsre_lo"]) - float(s["rmsre_lo"])), abs(float(w["rmsre_hi"]) - float(s["rmsre_hi"])))
        w2 = max(w2, abs(100 * int(M3[(g, r)]["n_has_step_all"]) / 201 - float(s["step_pct"])))
        for T in (278.0, 318.0):
            if (g, T, r) in TT: w3 = max(w3, abs(float(W[(g, T, r, "a")]["rmsre_median"]) - float(TT[(g, T, r)]["rmsre_median"])))
print("c_summary.csv: largest difference of median and CI at 298 K %.2g; of the percentage of MPDs with a step (has_step) %.2g; c_temperature.csv (278 and 318 K): %.2g" % (w1, w2, w3)); assert w1 < 1e-9 and w2 < 1e-9
