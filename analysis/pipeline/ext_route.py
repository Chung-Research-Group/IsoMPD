"""Extended K(x) model (route kn3x): the inputs of the K(x) model (ln[K(0)/M], ln[N_max/M], their difference, U_W, U_sat) plus five geometric descriptors
and ln[K(0)/M], U_W, ln[N_max/M] and U_sat of the other two gases (17 input quantities; M is the mass of the simulation cell, which is not an input). Same regressors and settings as the K(x) model.
Route kn3x_nousat: the same without the three saturation energies (14 input quantities).
Computes the test-set metrics of metrics_c.py and proc_c.py for the two routes and appends them to the result tables (rows of the routes are replaced)."""
import csv, sys, collections, pickle, numpy as np
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
from analysis_paired import has_step
from metrics_c_const import EXCL
TAB = R.TAB; P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); NAMES = ("kn3x", "kn3x_nousat"); D = R.D
def boot(x, f=np.median, n=10000, seed=0):
    r = np.random.default_rng(seed); x = np.asarray(x); s = f(x[r.integers(0, len(x), (n, len(x)))], axis=1); return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))
def gagg(rows, key):
    d = collections.defaultdict(list)
    for r in rows: d[r["group"]].append(r[key])
    return np.array([np.mean(d[k]) for k in sorted(d)])
L = {}
for g in R.GASES:
    X, names, ln, n, ids, split = km.load_gas(D, g); c = {k: names.index(k) for k in names}
    en = np.load(D / f"ml_package/data/reweighting_energy_{g}.npz")["energy_K"]; W = np.load(D / f"ml_package/data/widom_{g}.npz")
    SG = np.load(D / f"ml_package/data/saturation_energy_{g}.npz"); assert [str(x) for x in SG["mof_ids"]] == [str(x) for x in ids]
    L[g] = dict(X=X, c=c, ln=ln, n=n, ids=ids, split=split, en=en, k0=W["lnK0"], uw=W["energy_K"], us=SG["usat_K"], Mc=np.array([R.cell_mass(m) for m in ids]))
assert all(list(L[g]["ids"]) == list(L["CO2"]["ids"]) for g in R.GASES)
B = {g: R.build(g) for g in R.GASES}; PREDS = {k: {} for k in NAMES}; chk = {}
for g in R.GASES:
    d = L[g]; X, c, ln, n, ids, split, en, k0, uw, Mc = (d[k] for k in ("X", "c", "ln", "n", "ids", "split", "en", "k0", "uw", "Mc")); Nmax = (n - 1).astype(float); lnN = np.log(Nmax); tr = split == "train"; others = [h for h in R.GASES if h != g]
    Y = np.array([km.lnk_nodes(ln[i], n[i]) for i in range(len(ids))]); U = np.array([R.u_nodes(en[i], n[i]) for i in range(len(ids))])
    lnM = np.log(Mc); basen = np.c_[k0 - lnM, lnN - lnM, k0 - lnN, uw]; base = np.c_[basen, d["us"]]; geo = X[:, [c[k] for k in R.GEO]]
    crossn = np.column_stack([L[h]["k0"] - lnM for h in others] + [L[h]["uw"] for h in others] + [np.log((L[h]["n"] - 1).astype(float)) - lnM for h in others])
    cross = np.c_[crossn, np.column_stack([L[h]["us"] for h in others])]
    for NAME, Z in (("kn3x", np.c_[base, geo, cross]), ("kn3x_nousat", np.c_[basen, geo, crossn])):
        assert Z.shape[1] == {"kn3x": 18, "kn3x_nousat": 15}[NAME]                                   # 17 and 14 input quantities and ln K(0) - ln N_max
        Kp = np.c_[k0, np.column_stack([R.fit(Z[tr], Y[tr, j] - k0[tr]).predict(Z) for j in range(1, 14)]) + k0[:, None]]
        Up = np.column_stack([R.fit(Z[tr], U[tr, j] - uw[tr]).predict(Z) for j in range(14)]) + uw[:, None]
        PREDS[NAME][g] = {str(ids[i]): (km.lnpi_from_nodes(Kp[i], n[i]), R.eps_from_nodes(Up[i], n[i])) for i in np.where(split == "test")[0]}
    # check: the same code with the inputs of the K(x) model reproduces the stored route kn3
    Kb = np.c_[k0, np.column_stack([R.fit(base[tr], Y[tr, j] - k0[tr]).predict(base) for j in range(1, 14)]) + k0[:, None]]; i0 = np.where(split == "test")[0][0]
    chk[g] = float(np.abs(km.lnpi_from_nodes(Kb[i0], n[i0]) - np.asarray(B[g]["routes"]["kn3"][str(ids[i0])][0])).max())
print("reproduction of the stored K(x) route (max |d ln Pi|):", chk); assert max(chk.values()) < 1e-8
pickle.dump(PREDS["kn3x"], open(TAB / "routes_ext.pkl", "wb")); pickle.dump(PREDS["kn3x_nousat"], open(TAB / "routes_ext_nousat.pkl", "wb"))
for NAME in NAMES:
    PRED = PREDS[NAME]
    per, temp = [], []
    for g in R.GASES:
        b = B[g]; test = [m for m in b["test"] if m not in EXCL]
        for m in test:
            l0, e0, v0 = b["ref"][m]; Mc = b["Mc"][m]; grp = b["grp"][m]; qref = {T: R.loading(l0, e0, T, P) for T in (278.0, 298.0, 318.0)}; fl = max(1e-8, 1e-6 * qref[298.0].max())
            err = lambda q, T: 100 * np.sqrt(np.mean((((q - qref[T]) / np.maximum(qref[T], fl))[EV]) ** 2))
            for name, (l, e) in ((NAME, PRED[g][m]), ("kn3", b["routes"]["kn3"][m]), ("kn3_nousat", b["routes"]["kn3_nousat"][m]), ("langmuir", b["routes"]["langmuir"][m]), ("all_kh", b["routes"]["all_kh"][m])) + ((("kn3x_nousat", PREDS["kn3x_nousat"][g][m]),) if NAME == "kn3x" else ()):
                l = R.norm(np.asarray(l, float)); q = R.loading(l, e, 298.0, P)
                per.append(dict(gas=g, mof=m, group=grp, route=name, rmsre=err(q, 298.0), mae=float(np.mean(np.abs(q - qref[298.0])[EV]) / Mc), step=int(has_step(l, 0.05, 100.0)), bias=float(np.mean(((q - qref[298.0]) / np.maximum(qref[298.0], fl))[EV]) * 100)))
            for T in (278.0, 318.0):
                l, e = PRED[g][m]; temp.append(dict(gas=g, mof=m, group=grp, T=T, case=NAME, rmsre=err(R.loading(R.norm(np.asarray(l, float)), e, T, P), T)))
    def rewrite(name, new, key):
        rows = [r for r in csv.DictReader(open(TAB / name)) if not key(r)]; fields = list(csv.DictReader(open(TAB / name)).fieldnames)
        with open(TAB / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows); w.writerows(new)
    S, PD, TS = [], [], []
    for g in R.GASES:
        rr = [r for r in per if r["gas"] == g and r["route"] == NAME]; v = gagg(rr, "rmsre"); lo, hi = boot(v)
        S.append(dict(gas=g, route=NAME, n_mof=len(rr), n_group=len(v), rmsre_median=np.median(v), rmsre_lo=lo, rmsre_hi=hi, rmsre_p75=np.quantile(v, .75), rmsre_p90=np.quantile(v, .9), mae_mean=gagg(rr, "mae").mean(), step_pct=100 * np.mean([r["step"] for r in rr]), bias_median=np.median(gagg(rr, "bias"))))
        for second in ("kn3", "kn3_nousat", "langmuir", "all_kh") + (("kn3x_nousat",) if NAME == "kn3x" else ()):
            ra = {r["mof"]: r for r in per if r["gas"] == g and r["route"] == NAME}; rb = {r["mof"]: r for r in per if r["gas"] == g and r["route"] == second}
            for key, f in (("rmsre", np.median), ("mae", np.mean)):
                d = gagg([dict(group=ra[m]["group"], d=ra[m][key] - rb[m][key]) for m in ra], "d"); lo, hi = boot(d, f)
                PD.append(dict(gas=g, first=NAME, second=second, metric=key, stat=f.__name__, diff=float(f(d)), lo=lo, hi=hi, first_better_pct=100 * np.mean(d < 0)))
        for T in (278.0, 318.0):
            v = gagg([r for r in temp if r["gas"] == g and r["T"] == T], "rmsre"); TS.append(dict(gas=g, T=T, case=NAME, rmsre_median=np.median(v), rmsre_p90=np.quantile(v, .9)))
        # consistency of the recomputed K(x) rows with the stored summary
        old = {(r["gas"], r["route"]): r for r in csv.DictReader(open(TAB / "c_summary.csv"))}; vk = gagg([r for r in per if r["gas"] == g and r["route"] == "kn3"], "rmsre"); assert abs(np.median(vk) - float(old[(g, "kn3")]["rmsre_median"])) < 1e-9
    rewrite("c_summary.csv", S, lambda r: r["route"] == NAME); rewrite("c_paired.csv", PD, lambda r: r["first"] == NAME); rewrite("c_temperature.csv", TS, lambda r: r["case"] == NAME)
    rewrite("c_metrics_by_mof.csv", [r for r in per if r["route"] == NAME], lambda r: r["route"] == NAME)
    # process-relevant quantities (proc_c.py)
    P50 = [r["mof_id"] for r in csv.DictReader(open("/home/claude/repo_data/data/process/membership.csv")) if r["process_50"] == "True"]; test = [m for m in B["CO2"]["test"] if m not in EXCL]
    def q(g, route, m, p):
        if route == "reference": l, e, _ = B[g]["ref"][m]
        else: l, e = PRED[g][m]
        return R.loading(R.norm(np.asarray(l, float)), np.asarray(e, float), 298.0, np.atleast_1d(p))[0] / B[g]["Mc"][m]
    def props(route, m):
        c = {p: q("CO2", route, m, p) for p in (0.1, 1.0, 5.0)}; n2 = {p: q("N2", route, m, p) for p in (0.1, 1.0)}; ch4 = {p: q("CH4", route, m, p) for p in (0.1, 1.0)}
        return dict(wc=c[1.0] - c[0.1], s_n2=c[1.0] / n2[1.0], s_ch4=c[1.0] / ch4[1.0], wc_psa=c[5.0] - c[1.0], s_n2_01=c[0.1] / n2[0.1], s_ch4_01=c[0.1] / ch4[0.1])
    ref = {m: props("reference", m) for m in test}; pr = {m: props(NAME, m) for m in test}; rows = []; perp = []
    for m in test: perp.append(dict(route=NAME, mof=m, in_process_50=int(m in P50), **{k: pr[m][k] for k in pr[m]}, **{"ref_" + k: ref[m][k] for k in ref[m]}))
    for label, Sx in (("test set", test), ("process 50", [m for m in P50 if m not in EXCL])):
        for key in ("wc", "s_n2", "s_ch4", "wc_psa", "s_n2_01", "s_ch4_01"):
            p = np.array([pr[m][key] for m in Sx]); t = np.array([ref[m][key] for m in Sx]); n = len(Sx); k10 = max(1, int(round(0.1 * n))); k20 = max(1, int(round(0.2 * n)))
            top = set(np.argsort(-t)[:k10]); rows.append(dict(set=label, n=n, route=NAME, metric=key, spearman=spearmanr(p, t)[0], median_abs_rel_err_pct=100 * np.median(np.abs(p / t - 1)), top10_recall_in_top10=len(top & set(np.argsort(-p)[:k10])) / k10, top10_recall_in_top20=len(top & set(np.argsort(-p)[:k20])) / k10))
    rewrite("c_process_metrics.csv", rows, lambda r: r["route"] == NAME); rewrite("c_process_by_mof.csv", perp, lambda r: r["route"] == NAME)
    for s in S: print(s["gas"], "median RMSRE %.2f (CI %.2f to %.2f), p90 %.1f, MAE %.3f, steps %.1f%%, bias %.2f" % (s["rmsre_median"], s["rmsre_lo"], s["rmsre_hi"], s["rmsre_p90"], s["mae_mean"], s["step_pct"], s["bias_median"]))
    for r in PD:
        if r["metric"] == "rmsre": print(r["gas"], r["first"], "-", r["second"], "%.2f (CI %.2f to %.2f), better for %.0f%% of groups" % (r["diff"], r["lo"], r["hi"], r["first_better_pct"]))
    for r in TS: print(r["gas"], r["T"], "%.2f" % r["rmsre_median"])
    for r in rows:
        if r["set"] == "test set": print(r["metric"], "rho %.2f, error %.0f%%, recall %.0f%%" % (r["spearman"], r["median_abs_rel_err_pct"], 100 * r["top10_recall_in_top20"]))
