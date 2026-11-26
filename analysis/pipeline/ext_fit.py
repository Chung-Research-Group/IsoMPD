"""Isotherm-model fits for process simulation: dual-site Langmuir with one heat of adsorption per gas, fitted to isotherms at
278, 298 and 318 K (50 pressures from 1e-4 to 10 bar), for the reference MPDs and for the predicted MPDs of the test MOFs.
CO2 is fitted first; N2 and CH4 share the two saturation capacities of CO2 and the order of the two sites (extended
dual-site Langmuir model), as in the fit files of the earlier process study. Quantities from the fitted models (298 K): CO2 working capacity between 1 and 0.1 bar and between 5 and 1 bar (pure CO2);
competitive selectivity from the extended model at total pressures of 1 and 0.1 bar (CO2/N2 15/85, CO2/CH4 50/50).
The same quantities from the fit to the reference MPD and from the fit to a predicted MPD are compared.
Writes c_extfit_params.csv (per MOF, set and gas), c_extfit_by_mof.csv (mixture quantities) and c_extfit_metrics.csv."""
import csv, sys, numpy as np
from scipy.optimize import least_squares
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
from metrics_c_const import EXCL
TS = (278.0, 298.0, 318.0); PB = np.geomspace(1e-4, 10.0, 50); RG = 8.314462618; T0 = 298.0
Pp = np.concatenate([PB] * 3); Tt = np.repeat(TS, len(PB)); arr = np.exp(-(1 / Tt - 1 / T0) / RG)      # b(T) = b(T0) * arr**dH
SETS = {"reference": None, "kn3": "kn3", "kn3_geow": "kn3_geow", "langmuir": "langmuir", "pcamlp": "pcamlp"}; GASES = ("CO2", "N2", "CH4")
B = {g: R.build(g) for g in GASES}; test = [m for m in B["CO2"]["test"] if m not in EXCL]
# PCA+MLP (seed 42): predicted MPD at 298 K with the simulated macrostate energies (this model does not predict energies)
from metrics_c_const import RT
for g in GASES:
    z = np.load(RT / f"runs/pca_mlp/seed42/{g}/reconstructed_mpds.npz"); ii = {str(m): i for i, m in enumerate(z["mof_ids"])}
    B[g]["routes"]["pcamlp"] = {m: (R.norm(np.asarray(z["predicted_lnpi"][ii[m], :B[g]["n"][m]], float)), B[g]["ref"][m][1]) for m in B[g]["test"]}
def iso(g, s, m):
    l, e = (B[g]["ref"][m][:2] if s == "reference" else B[g]["routes"][SETS[s]][m]); l = R.norm(np.asarray(l, float)); e = np.asarray(e, float)
    return np.concatenate([R.loading(l, e, T, PB) / B[g]["Mc"][m] for T in TS])
def dsl(qs1, lb1, qs2, lb2, dH, P=Pp, a=arr):
    f = a ** dH; b1 = np.exp(lb1) * f; b2 = np.exp(lb2) * f; return qs1 * b1 * P / (1 + b1 * P) + qs2 * b2 * P / (1 + b2 * P)
def fit_co2(qd):
    wt = qd + 1e-3 * qd.max(); f = lambda x: (dsl(*x) - qd) / wt; qm = max(qd.max(), 1e-6); kh = max(qd[len(PB)] / PB[0], 1e-12); best = None
    for s in ([qm, np.log(kh / qm), qm / 3, np.log(kh / qm) - 4, -25000], [qm / 2, np.log(kh / qm) + 1, qm, np.log(kh / qm) - 2, -20000], [2 * qm, np.log(kh / qm) - 1, qm / 5, np.log(kh / qm) + 2, -35000], [qm, -2.0, qm / 3, -6.0, -25000]):
        s = np.clip(s, [1e-9, -39, 1e-9, -39, -79000], [199, 19, 199, 19, -1])
        r = least_squares(f, s, bounds=([0, -40, 0, -40, -80000], [200, 20, 200, 20, 0]))
        if best is None or r.cost < best.cost: best = r
    x = best.x.copy()
    if x[3] > x[1]: x = x[[2, 3, 0, 1, 4]]                                                  # site 1 = the stronger site
    return x, 100 * np.sqrt(np.mean(((dsl(*x) - qd) / np.maximum(qd, 1e-12 * qm)) ** 2))
def fit_shared(qd, qs1, qs2):
    """Second gas with the saturation capacities of CO2 and the same order of the sites (b1 >= b2): parameters ln b1, ln(b1/b2) >= 0 and dH."""
    wt = qd + 1e-3 * qd.max(); f = lambda x: (dsl(qs1, x[0], qs2, x[0] - x[1], x[2]) - qd) / wt; kh = max(qd[len(PB)] / PB[0], 1e-14); lk = np.log(kh / max(qs1 + qs2, 1e-9)); best = None
    for s in ([lk, 0.0, -15000], [lk + 1, 3.0, -12000], [lk + 0.5, 1.0, -18000], [lk + 2, 8.0, -20000], [np.log(kh / max(qs1, 1e-9)), 20.0, -15000]):
        s = np.clip(s, [-49, 0, -79000], [19, 59, -1]); r = least_squares(f, s, bounds=([-50, 0, -80000], [20, 60, 0]))
        if best is None or r.cost < best.cost: best = r
    x = best.x; y = np.array([x[0], x[0] - x[1], x[2]]); return y, 100 * np.sqrt(np.mean(((dsl(qs1, y[0], qs2, y[1], y[2]) - qd) / np.maximum(qd, 1e-12 * qd.max())) ** 2))
def ext(par, p, T=T0):
    """Extended dual-site Langmuir: loadings of the components in par (dict gas -> (qs1, lb1, qs2, lb2, dH)) at partial pressures p (bar)."""
    f = lambda dH: np.exp(-dH / RG * (1 / T - 1 / T0)); b1 = {g: np.exp(v[1]) * f(v[4]) for g, v in par.items()}; b2 = {g: np.exp(v[3]) * f(v[4]) for g, v in par.items()}
    d1 = 1 + sum(b1[g] * p[g] for g in p); d2 = 1 + sum(b2[g] * p[g] for g in p)
    return {g: par[g][0] * b1[g] * p[g] / d1 + par[g][2] * b2[g] * p[g] / d2 for g in p}
prm, mix = [], []
for k, m in enumerate(test):
    for s in SETS:
        q = {g: iso(g, s, m) for g in GASES}; x, e = fit_co2(q["CO2"]); par = {"CO2": tuple(x)}; err = {"CO2": e}
        for g in ("N2", "CH4"):
            y, e = fit_shared(q[g], x[0], x[2]); par[g] = (x[0], y[0], x[2], y[1], y[2]); err[g] = e
        for g in GASES:
            v = par[g]; prm.append(dict(mof=m, set=s, gas=g, qs1=v[0], b1_298=np.exp(v[1]), qs2=v[2], b2_298=np.exp(v[3]), dH_kJ=v[4] / 1e3, henry_298=v[0] * np.exp(v[1]) + v[2] * np.exp(v[3]), fit_rms_rel_pct=err[g]))
        pure = lambda P: ext({"CO2": par["CO2"]}, {"CO2": P})["CO2"]
        def smix(g2, y, P):
            v = ext({g: par[g] for g in ("CO2", g2)}, {"CO2": y * P, g2: (1 - y) * P}); return (v["CO2"] / v[g2]) / (y / (1 - y)), v["CO2"]
        s1, q1 = smix("N2", 0.15, 1.0); s01, _ = smix("N2", 0.15, 0.1); c1, _ = smix("CH4", 0.5, 1.0); c01, _ = smix("CH4", 0.5, 0.1)
        mix.append(dict(mof=m, set=s, wc=pure(1.0) - pure(0.1), wc_psa=pure(5.0) - pure(1.0), s_n2=s1, s_n2_01=s01, s_ch4=c1, s_ch4_01=c01, q_co2_mix=q1))
    if k % 40 == 0: print("fitted", k + 1, "of", len(test)); sys.stdout.flush()
def dump(name, rows):
    with open(R.TAB / name, "w", newline="") as fh: w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
dump("c_extfit_params.csv", prm); dump("c_extfit_by_mof.csv", mix)
out = []; n = len(test); k10 = int(round(0.1 * n)); k20 = int(round(0.2 * n))
ref = {r["mof"]: r for r in mix if r["set"] == "reference"}; rp = {(r["mof"], r["gas"]): r for r in prm if r["set"] == "reference"}
for s in ("kn3", "kn3_geow", "langmuir", "pcamlp"):
    d = {r["mof"]: r for r in mix if r["set"] == s}; dp = {(r["mof"], r["gas"]): r for r in prm if r["set"] == s}
    for key in ("wc", "wc_psa", "s_n2", "s_n2_01", "s_ch4", "s_ch4_01", "q_co2_mix"):
        p = np.array([d[m][key] for m in test]); t = np.array([ref[m][key] for m in test]); top = set(np.argsort(-t)[:k10])
        out.append(dict(set=s, quantity=key, spearman=spearmanr(p, t)[0], median_abs_rel_err_pct=100 * np.median(np.abs(p / t - 1)), recall_top10_in_top20=len(top & set(np.argsort(-p)[:k20])) / k10, median_abs_diff=""))
    for g in GASES:
        p = np.array([dp[(m, g)]["dH_kJ"] for m in test]); t = np.array([rp[(m, g)]["dH_kJ"] for m in test])
        out.append(dict(set=s, quantity=f"dH_{g}_kJ", spearman=spearmanr(p, t)[0], median_abs_rel_err_pct=100 * np.median(np.abs(p / t - 1)), recall_top10_in_top20="", median_abs_diff=np.median(np.abs(p - t))))
    p = np.array([dp[(m, "CO2")]["qs1"] + dp[(m, "CO2")]["qs2"] for m in test]); t = np.array([rp[(m, "CO2")]["qs1"] + rp[(m, "CO2")]["qs2"] for m in test])
    out.append(dict(set=s, quantity="qsat_total", spearman=spearmanr(p, t)[0], median_abs_rel_err_pct=100 * np.median(np.abs(p / t - 1)), recall_top10_in_top20="", median_abs_diff=np.median(np.abs(p - t))))
for s in SETS:
    for g in GASES:
        e = np.array([r["fit_rms_rel_pct"] for r in prm if r["set"] == s and r["gas"] == g]); out.append(dict(set=s, quantity=f"fit_error_{g}", spearman="", median_abs_rel_err_pct=np.median(e), recall_top10_in_top20="", median_abs_diff=np.quantile(e, 0.9)))
dump("c_extfit_metrics.csv", out)
for r in out: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
