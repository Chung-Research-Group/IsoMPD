"""Test-set metrics for v14 (three gases, Widom K(0)). Isotherm errors over 0.05-100 bar; parent-group means; medians over groups.
Writes c_metrics_by_mof.csv, c_summary.csv, c_paired.csv, c_temperature.csv, c_sparse_gcmc.csv, c_widom_noise.csv, c_nsat.csv, c_second_order.csv."""
import csv, sys, collections, pickle
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
from analysis_paired import has_step
TAB = R.TAB; RT = Path("/home/claude/x/v14/c/retrain"); P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); PW = P[EV]
EXCL = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}   # test MOFs with a counterpart in training or validation
SEEDS = (42, 43, 44, 45, 46)
def boot(x, f=np.median, n=10000, seed=0):
    r = np.random.default_rng(seed); x = np.asarray(x); s = f(x[r.integers(0, len(x), (n, len(x)))], axis=1); return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))
def gagg(rows, key):
    d = collections.defaultdict(list)
    for r in rows: d[r["group"]].append(r[key])
    return np.array([np.mean(d[k]) for k in sorted(d)])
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
per, temp, sparse, noise, nsat, so = [], [], [], [], [], []
for g in R.GASES:
    b = R.build(g); test = [m for m in b["test"] if m not in EXCL]; rng = np.random.default_rng(1)
    preds = {k: v for k, v in b["routes"].items()}
    KZ = np.load(TAB / "kcurve_nodes.npz", allow_pickle=True); kid = {str(m): j for j, m in enumerate(KZ[f"{g}|ids"])}
    preds["representation"] = {m: (km.lnpi_from_nodes(KZ[f"{g}|true"][kid[m]], b["n"][m]), b["ref"][m][1]) for m in b["test"]}
    # retrained networks, if present
    mids = None
    for s in SEEDS:
        f = RT / f"runs/pca_mlp/seed{s}/{g}/reconstructed_mpds.npz"
        if f.exists():
            z = np.load(f); ii = {str(m): i for i, m in enumerate(z["mof_ids"])}
            preds[f"pcamlp_seed{s}"] = {m: (R.norm(np.asarray(z["predicted_lnpi"][ii[m], :b["n"][m]], float)), b["ref"][m][1]) for m in b["test"]}
    f = RT / f"runs/deeponet/{g}/predicted_mpds.npz"
    if f.exists():
        z = np.load(f); ii = {str(m): i for i, m in enumerate(z["mof_ids"])}
        preds["deeponet"] = {m: (R.norm(np.asarray(z["predicted_lnpi"][ii[m], :b["n"][m]], float)), b["ref"][m][1]) for m in b["test"]}
    f = RT / f"fits/{g}/rank_30/masked_low_rank_model.npz"
    if f.exists() and (RT / f"fits/{g}/rank_30/latent_coefficients.csv").exists():
        mdl = np.load(f); co = {r["mof_id"]: r for r in csv.DictReader(open(RT / f"fits/{g}/rank_30/latent_coefficients.csv"))}; cols = sorted([c for c in next(iter(co.values())) if c.startswith("LC")], key=lambda c: int(c[2:]))
        preds["rank30"] = {m: (R.norm((mdl["mean_curve"] + np.array([float(co[m][c]) for c in cols]) @ mdl["basis"].T)[:b["n"][m]]), b["ref"][m][1]) for m in b["test"]}
    for m in test:
        l0, e0, v0 = b["ref"][m]; Mc = b["Mc"][m]; grp = b["grp"][m]
        qref = {T: R.loading(l0, e0, T, P) for T in (278.0, 298.0, 318.0)}; fl = max(1e-8, 1e-6 * qref[298.0].max())
        err = lambda q, T: 100 * np.sqrt(np.mean((((q - qref[T]) / np.maximum(qref[T], fl))[EV]) ** 2))
        for name, d in preds.items():
            l, e = d[m]; l = R.norm(np.asarray(l, float)); q = R.loading(l, e, 298.0, P)
            per.append(dict(gas=g, mof=m, group=grp, route=name, rmsre=err(q, 298.0), mae=float(np.mean(np.abs(q - qref[298.0])[EV]) / Mc), step=int(has_step(l, 0.05, 100.0)),
                            bias=float(np.mean(((q - qref[298.0]) / np.maximum(qref[298.0], fl))[EV]) * 100)))
        # temperature transfer
        for T in (278.0, 318.0):
            lk, ek = b["routes"]["kn3"][m]; l2, e2 = b["routes"]["kn2"][m]
            cases = {"langmuir": b["routes"]["langmuir"][m], "kn2": (l2, e2), "kn3_nousat": b["routes"]["kn3_nousat"][m], "kn3": (lk, ek), "kn3_geo": b["routes"]["kn3_geo"][m], "kn3_geow": b["routes"]["kn3_geow"][m],
                     "reference MPD, predicted energies (kn3)": (l0, ek[:len(l0)] if len(ek) >= len(l0) else np.r_[ek, ek[-1] + (ek[-1] - ek[-2]) * np.arange(1, len(l0) - len(ek) + 1)]),
                     "kn3 MPD, simulated energies": (lk, e0), "reference MPD, second order": None}
            for name, c in cases.items():
                q = R.loading(l0, e0, T, P, v0) if c is None else R.loading(c[0], c[1], T, P)
                temp.append(dict(gas=g, mof=m, group=grp, T=T, case=name, rmsre=err(q, T)))
        # second-order term at higher temperatures (reference MPD)
        for T in (318.0, 348.0, 373.0, 398.0):
            q1 = R.loading(l0, e0, T, P); q2 = R.loading(l0, e0, T, P, v0); so.append(dict(gas=g, mof=m, group=grp, T=T, change_pct=100 * np.sqrt(np.mean((((q2 - q1) / np.maximum(q1, fl))[EV]) ** 2))))
        # sparse GCMC + Langmuir fit, emulated from the reference isotherm
        for k, model in ((3, "ssl"), (5, "dsl"), (8, "dsl")):
            pts = np.geomspace(0.05, 100, k); qk = R.loading(l0, e0, 298.0, pts)
            for sig in (0.0, 0.03):
                qq = qk * np.exp(sig * rng.standard_normal(k)) if sig else qk
                sparse.append(dict(gas=g, mof=m, group=grp, k=k, model=model, noise=sig, rmsre=err(np.interp(P, P, fit_iso(pts, qq, model)(P)), 298.0)))
        nsat.append(dict(gas=g, mof=m, group=grp, Nmax=b["Nmax"][m], Ngeo=b["Ngeo"][m], Ngeow=b["Ngeow"][m]))
    # Widom noise: K_H with the error expected for 10,000 cycles (sqrt(10) times the reported relative error), kn3 route
    X, names, ln, n, ids, split = km.load_gas(R.D, g); idx = {str(m): i for i, m in enumerate(ids)}
    for rep in range(5):
        k0n = np.array([b["k0"][m] + np.sqrt(10) * b["rel"][m] * rng.standard_normal() for m in test]); Nm = np.array([b["Nmax"][m] for m in test]); uw = np.array([b["uw"][m] for m in test]); usn = np.array([b["us"][m] for m in test])
        lnMn = np.log(np.array([b["Mc"][m] for m in test])); Z = np.c_[k0n - lnMn, np.log(Nm) - lnMn, k0n - np.log(Nm), uw, usn]; Kp = np.c_[k0n, np.column_stack([mm.predict(Z) for mm in b["models"]["mK3"]]) + k0n[:, None]]
        for j, m in enumerate(test):
            l0, e0, _ = b["ref"][m]; q0 = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max()); q = R.loading(km.lnpi_from_nodes(Kp[j], b["n"][m]), e0, 298.0, P)
            noise.append(dict(gas=g, mof=m, group=b["grp"][m], rep=rep, rmsre=100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2))))
    print(g, "done:", len(test), "test MOFs,", len(set(b["grp"][m] for m in test)), "groups; routes:", len(preds)); sys.stdout.flush()
def dump(name, rows):
    with open(TAB / name, "w", newline="") as fh: w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
dump("c_metrics_by_mof.csv", per); dump("c_temperature_by_mof.csv", temp); dump("c_sparse_by_mof.csv", sparse); dump("c_second_order_by_mof.csv", so); dump("c_nsat_by_mof.csv", nsat)
S = []
for g in R.GASES:
    for name in dict.fromkeys(r["route"] for r in per if r["gas"] == g):
        rr = [r for r in per if r["gas"] == g and r["route"] == name]; v = gagg(rr, "rmsre"); lo, hi = boot(v)
        S.append(dict(gas=g, route=name, n_mof=len(rr), n_group=len(v), rmsre_median=np.median(v), rmsre_lo=lo, rmsre_hi=hi, rmsre_p75=np.quantile(v, .75), rmsre_p90=np.quantile(v, .9), mae_mean=gagg(rr, "mae").mean(),
                      step_pct=100 * np.mean([r["step"] for r in rr]), bias_median=np.median(gagg(rr, "bias"))))
    # mean over PCA+MLP seeds
    ps = [s for s in S if s["gas"] == g and s["route"].startswith("pcamlp_seed")]
    if ps: S.append(dict(gas=g, route="pcamlp (median of seeds; range)", n_mof=ps[0]["n_mof"], n_group=ps[0]["n_group"], rmsre_median=np.median([p["rmsre_median"] for p in ps]), rmsre_lo=min(p["rmsre_median"] for p in ps),
                         rmsre_hi=max(p["rmsre_median"] for p in ps), rmsre_p75=np.median([p["rmsre_p75"] for p in ps]), rmsre_p90=np.median([p["rmsre_p90"] for p in ps]), mae_mean=np.median([p["mae_mean"] for p in ps]),
                         step_pct=np.median([p["step_pct"] for p in ps]), bias_median=np.median([p["bias_median"] for p in ps])))
dump("c_summary.csv", S)
PD = []
pairs = [("kn3", "langmuir"), ("kn2", "langmuir"), ("kn3", "kn2"), ("kn3", "kn3_nousat"), ("kn3_nousat", "kn2"), ("kn3_nousat", "langmuir"), ("kn3", "all_kh"), ("kn3", "nn_kh"), ("all_kh", "nn_kh"), ("kn3_geow", "kn3"), ("kn3_geo", "kn3"), ("kn3_geow", "kn3_geo"), ("kn3_geow", "langmuir"), ("kn3_geow", "kn3_geow8"), ("kn3_geow8", "kn3"),
         ("all", "nearest"), ("kn3", "all"), ("kn3", "pcamlp_seed42"), ("all", "pcamlp_seed42"), ("pcamlp_seed42", "nearest"), ("kn3_geow", "pcamlp_seed42")]
for g in R.GASES:
    for A, B in pairs:
        ra = {r["mof"]: r for r in per if r["gas"] == g and r["route"] == A}; rb = {r["mof"]: r for r in per if r["gas"] == g and r["route"] == B}
        if not ra or not rb: continue
        for key, f in (("rmsre", np.median), ("mae", np.mean)):
            d = gagg([dict(group=ra[m]["group"], d=ra[m][key] - rb[m][key]) for m in ra], "d"); lo, hi = boot(d, f)
            PD.append(dict(gas=g, first=A, second=B, metric=key, stat=f.__name__, diff=float(f(d)), lo=lo, hi=hi, first_better_pct=100 * np.mean(d < 0)))
dump("c_paired.csv", PD)
TS = []
for g in R.GASES:
    for T in (278.0, 318.0):
        for name in dict.fromkeys(r["case"] for r in temp):
            v = gagg([r for r in temp if r["gas"] == g and r["T"] == T and r["case"] == name], "rmsre"); TS.append(dict(gas=g, T=T, case=name, rmsre_median=np.median(v), rmsre_p90=np.quantile(v, .9)))
dump("c_temperature.csv", TS)
SP = []
for g in R.GASES:
    for k, model in ((3, "ssl"), (5, "dsl"), (8, "dsl")):
        for sig in (0.0, 0.03):
            v = gagg([r for r in sparse if r["gas"] == g and r["k"] == k and r["noise"] == sig], "rmsre"); SP.append(dict(gas=g, k=k, model=model, noise=sig, rmsre_median=np.median(v), rmsre_p90=np.quantile(v, .9)))
dump("c_sparse_gcmc.csv", SP)
NS = []
for g in R.GASES:
    rr = [r for r in noise if r["gas"] == g]; meds = [np.median(gagg([r for r in rr if r["rep"] == k], "rmsre")) for k in range(5)]
    NS.append(dict(gas=g, rmsre_median_mean=float(np.mean(meds)), rmsre_median_min=float(min(meds)), rmsre_median_max=float(max(meds))))
dump("c_widom_noise.csv", NS)
NT = []
for g in R.GASES:
    rr = [r for r in nsat if r["gas"] == g]
    for key in ("Ngeo", "Ngeow"):
        x = np.array([r[key] / r["Nmax"] for r in rr]); NT.append(dict(gas=g, model=key, ratio_median=np.median(x), ratio_p10=np.quantile(x, .1), ratio_p90=np.quantile(x, .9), abs_ln_median=np.median(np.abs(np.log(x))), within_20pct=100 * np.mean(np.abs(x - 1) < .2)))
dump("c_nsat.csv", NT)
SO = []
for g in R.GASES:
    for T in (318.0, 348.0, 373.0, 398.0):
        v = gagg([r for r in so if r["gas"] == g and r["T"] == T], "change_pct"); SO.append(dict(gas=g, T=T, change_median=np.median(v), change_p90=np.quantile(v, .9), change_max=v.max()))
dump("c_second_order.csv", SO)
print("\nRMSRE (0.05-100 bar, 298 K): median [95% CI] / p90 / MAE mol/kg / steps %")
for s in S:
    if s["route"].startswith("pcamlp_seed"): continue
    print(f"{s['gas']:4s} {s['route']:34s} {s['rmsre_median']:6.1f} [{s['rmsre_lo']:5.1f}, {s['rmsre_hi']:5.1f}] / {s['rmsre_p90']:6.1f} / {s['mae_mean']:.3f} / {s['step_pct']:.1f}")
print("\nTemperature transfer: RMSRE median (p90)")
for t in TS: print(f"{t['gas']:4s} {t['T']:.0f} K {t['case']:44s} {t['rmsre_median']:6.1f} ({t['rmsre_p90']:.1f})")
print("\nSparse GCMC + Langmuir fit:"); [print(f"{s['gas']:4s} k={s['k']} {s['model']} noise {s['noise']}: {s['rmsre_median']:.1f} ({s['rmsre_p90']:.1f})") for s in SP]
print("\nWidom noise (10,000 cycles):", NS); print("\nN_sat:", *NT, sep="\n"); print("\nSecond-order term:", *SO, sep="\n")
print("\nPaired differences (first - second), RMSRE median [CI] and MAE mean [CI]:")
for p in PD: print(f"{p['gas']:4s} {p['first']:14s} - {p['second']:14s} {p['metric']:5s} {p['diff']:+7.3f} [{p['lo']:+.3f}, {p['hi']:+.3f}] first better {p['first_better_pct']:.0f}%")
