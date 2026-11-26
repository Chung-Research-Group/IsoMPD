"""GCMC at k pressures with a Langmuir fit, emulated from the reference isotherms at 298 K (as in metrics_c.py), for a range of k.
Points: k pressures spaced logarithmically from 0.05 to 100 bar. Models: single-site (ssl) and dual-site (dsl) Langmuir, least squares on
relative residuals, four starts. Noise: log-normal with a standard deviation of 0, 2 and 3 percent (two samples each).
Error: RMSRE over the evaluation window against the reference isotherm; median over the parent-group means of the 204 test MOFs."""
import csv, sys, collections, numpy as np
from multiprocessing import Pool
from scipy.optimize import least_squares
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
EXCL = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 - 1e-12
CASES = [(3, "ssl"), (4, "ssl"), (5, "ssl"), (5, "dsl"), (6, "dsl"), (8, "dsl"), (10, "dsl"), (12, "dsl"), (16, "dsl"), (22, "dsl"), (7, "dsl")]; SIG = (0.0, 0.02, 0.03); NS = 2      # seven pressures last, so that the noise samples of the other cases do not depend on it
dsl = lambda x, p: x[0] * x[1] * p / (1 + x[1] * p) + x[2] * x[3] * p / (1 + x[3] * p)
ssl = lambda x, p: x[0] * x[1] * p / (1 + x[1] * p)
def fit_iso(pts, qk, model):
    fl = max(1e-8, 1e-6 * qk.max()); best = None
    if model == "ssl": f, x0, lb, ub = ssl, [qk.max() * 1.2, 1.0], [0, 1e-8], [1e5, 1e6]
    else: f, x0, lb, ub = dsl, [qk.max(), 5.0, qk.max() / 2, 0.05], [0, 1e-8, 0, 1e-8], [1e5, 1e6, 1e5, 1e6]
    for s in (1.0, 0.1, 10.0, 0.01):
        x = np.array(x0, float); x[1] *= s
        r = least_squares(lambda x: (f(x, pts) - qk) / np.maximum(qk, fl), x, bounds=(lb, ub))
        if best is None or r.cost < best[0]: best = (r.cost, r.x)
    return lambda p: f(best[1], p)
def work(a):
    g, m, grp, l0, e0, seed = a; rng = np.random.default_rng(seed); q0 = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max()); out = []
    for k, model in CASES:
        pts = np.geomspace(0.05, 100, k); qk = R.loading(l0, e0, 298.0, pts)
        for sig in SIG:
            for j in range(1 if sig == 0 else NS):
                qq = qk * np.exp(sig * rng.standard_normal(k)) if sig else qk; q = fit_iso(pts, qq, model)(P)
                out.append((g, m, grp, k, model, sig, j, 100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2))))
    return out
if __name__ == "__main__":
    jobs = []
    for gi, g in enumerate(R.GASES):
        b = R.build(g)
        for mi, m in enumerate(x for x in b["test"] if x not in EXCL): l0, e0, _ = b["ref"][m]; jobs.append((g, m, b["grp"][m], np.asarray(l0, float), np.asarray(e0, float), 1000 * gi + mi))
    with Pool(2) as pool: res = [r for chunk in pool.imap_unordered(work, jobs, chunksize=8) for r in chunk]
    rows = []
    for g in R.GASES:
        for k, model in CASES:
            for sig in SIG:
                d = collections.defaultdict(list)
                for r in res:
                    if r[0] == g and r[3] == k and r[4] == model and r[5] == sig: d[r[2]].append(r[7])
                v = np.array([np.mean(d[x]) for x in sorted(d)]); rows.append(dict(gas=g, k=k, model=model, noise=sig, n_group=len(v), rmsre_median=np.median(v), rmsre_p90=np.quantile(v, 0.9)))
    with open(R.TAB / "c_sparse_scan.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for sig in SIG:
        print(f"noise {sig:.2f}: median RMSRE (%) CO2 / CH4 / N2 [p90]")
        for k, model in CASES:
            x = {r["gas"]: r for r in rows if r["k"] == k and r["model"] == model and r["noise"] == sig}
            print(f"  k={k:2d} {model}: " + " / ".join(f"{x[g]['rmsre_median']:.2f}" for g in R.GASES) + "   [" + " / ".join(f"{x[g]['rmsre_p90']:.1f}" for g in R.GASES) + "]")
