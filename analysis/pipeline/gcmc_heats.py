"""GCMC at eight pressures and 298 K with isosteric heats as a route to other temperatures, emulated from the reference MPDs of the test MOFs.
Loadings at eight pressures spaced logarithmically between 0.05 and 100 bar at 298 K and the isosteric heat at each pressure (grand-canonical covariance of the
macrostate energy and N) are taken from the reference MPD. With noise, the loadings are multiplied by log-normal noise of 2% (the two noise samples per MOF of
sparse_scan.py for eight pressures, reproduced from its random stream, so that the result at 298 K is that of c_sparse_scan.csv) and the heats get Gaussian
noise of 1 kJ/mol (assumed). For each temperature, the pressures are shifted at constant loading (Clausius-Clapeyron), a dual-site Langmuir model is fitted on the
relative residuals (fit of sparse_scan.py), and the fitted isotherm is scored against that of the reference MPD with the first-order form (47 pressures from
0.05 to 100 bar; mean over the MOFs and samples of a parent group; median over the test groups). Writes tables/c_gcmc_heats.csv."""
import sys, csv, collections
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, sparse_scan as SS
P = SS.P; EV = SS.EV; PK = np.geomspace(0.05, 100, 8); KJ = 1000.0 / 8.314462618     # 1 kJ/mol in K
TS = (250.0, 260.0, 270.0, 278.0, 298.0, 318.0, 330.0, 340.0, 350.0); BEFORE = [k for k, _ in SS.CASES[:SS.CASES.index((8, "dsl"))]]; assert BEFORE == [3, 4, 5, 5, 6] and SS.NS == 2 and SS.SIG == (0.0, 0.02, 0.03)
def rm(q, q0): fl = max(1e-8, 1e-6 * q0.max()); return 100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2))
def work(a):
    g, m, grp, l0, e0, seed = a; rng = np.random.default_rng(seed); rh = np.random.default_rng(seed + 500000); N = np.arange(len(l0)); out = []
    for k in BEFORE:
        for _ in range(2 * SS.NS): rng.standard_normal(k)                      # draws of sparse_scan.py before the case of eight pressures (noise of 2% and 3%, two samples each)
    z = l0[None, :] + N[None, :] * np.log(PK[:, None] / 0.1); z -= z.max(axis=1, keepdims=True); w = np.exp(z); w /= w.sum(axis=1, keepdims=True)
    Nav = (w * N).sum(1); Eav = (w * e0).sum(1); qst = 298.0 - ((w * e0 * N).sum(1) - Eav * Nav) / np.maximum((w * N * N).sum(1) - Nav ** 2, 1e-300)
    qref = {T: R.loading(l0, e0, T, P) for T in TS}
    for T in TS: out.append((g, grp, "no noise", T, rm(SS.fit_iso(PK * np.exp(-qst * (1.0 / T - 1.0 / 298.0)), Nav, "dsl")(P), qref[T])))
    for j in range(SS.NS):
        qk = Nav * np.exp(0.02 * rng.standard_normal(8)); qs = qst + KJ * rh.standard_normal(8)
        for T in TS: out.append((g, grp, "noise", T, rm(SS.fit_iso(PK * np.exp(-qs * (1.0 / T - 1.0 / 298.0)), qk, "dsl")(P), qref[T])))
    return out, float(np.median(qst)) / KJ
if __name__ == "__main__":
    jobs = []
    for gi, g in enumerate(R.GASES):
        b = R.build(g)
        for mi, m in enumerate(x for x in b["test"] if x not in SS.EXCL): l0, e0, _ = b["ref"][m]; jobs.append((g, m, b["grp"][m], np.asarray(l0, float), np.asarray(e0, float), 1000 * gi + mi))
    import pickle, os; CACHE = '/home/claude/x/v36/gcmc_heats_res.pkl'
    if os.path.exists(CACHE): res = pickle.load(open(CACHE, 'rb'))
    else:
        with Pool(2) as pool: res = list(pool.imap_unordered(work, jobs, chunksize=8))
        pickle.dump(res, open(CACHE, 'wb'))
    rows = []; SC = {(r["gas"], int(r["k"]), r["model"], float(r["noise"])): float(r["rmsre_median"]) for r in csv.DictReader(open(R.TAB / "c_sparse_scan.csv"))}
    for g in R.GASES:
        for lab in ("no noise", "noise"):
            for T in TS:
                d = collections.defaultdict(list)
                for out, _ in res:
                    for r in out:
                        if r[0] == g and r[2] == lab and r[3] == T: d[r[1]].append(r[4])
                x = np.array([np.mean(d[k]) for k in sorted(d)]); rows.append(dict(gas=g, T=T, case=lab, rmsre_median=float(np.median(x)), rmsre_p90=float(np.percentile(x, 90)), n_group=len(x)))
            print(g, lab, [round(r["rmsre_median"], 2) for r in rows[-len(TS):]], flush=True)
        for lab, sig in (("no noise", 0.0), ("noise", 0.02)):
            v = [r["rmsre_median"] for r in rows if r["gas"] == g and r["case"] == lab and r["T"] == 298.0][0]; print("  298 K against c_sparse_scan.csv:", lab, round(v, 4), round(SC[(g, 8, "dsl", sig)], 4), flush=True); assert abs(v - SC[(g, 8, "dsl", sig)]) < 1e-3, (g, lab)      # the fits of the two runs agree to the tolerance of the optimizer
    with open(R.TAB / "c_gcmc_heats.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
