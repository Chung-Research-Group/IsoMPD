"""Isotherm-model fits with the Python port of the group's fitting wrapper (wf/wrapper_port.py; MATLAB sources: fitCO2Isotherm.m, fitN2Isotherm.m,
Isotherm_fitting_diffT.m, Isotherm_fitting.m, isotherm_fit_opt.m). Isotherms at 278, 298 and 318 K on 50 logarithmically spaced pressures from 1e-5 to 100 bar
(the grid of the isotherm files of the earlier process study). CO2 is fitted first (model selection at 278 K), N2 and CH4 take its model type and saturation capacities.

usage: ext_fit_port.py TAG WEIGHTING(uniform|biased) ORDER(same|free) [noise_percent seed]
 uniform  unweighted residuals (setting of the wrapper scripts); biased: weights mean(q)/q (the other option of the wrapper)
 same     site 1 is the stronger site of CO2 and b1 >= b2 is imposed for N2 and CH4 with several starts (added here); free: the wrapper as it is
Writes tables/c_extfitwf_TAG_{params,by_mof,metrics}.csv (same columns as ext_fit_wf.py)."""
import csv, sys, numpy as np
from scipy.optimize import least_squares
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
from metrics_c_const import EXCL, RT
TAG, WEIGHTING, ORDER = sys.argv[1:4]; NOISE = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0; SEED = int(sys.argv[5]) if len(sys.argv) > 5 else 11; GRID = "wf"
sys.path.insert(0, "/home/claude/x/v14/c/wf"); import wrapper_port as W
TS = (278.0, 298.0, 318.0); PB = np.geomspace(1e-5, 100.0, 50) if GRID == "wf" else np.geomspace(1e-4, 10.0, 50); RG = W.RG; TREF = 278.0; TE = 298.0
Pp = np.concatenate([PB] * 3); Tt = np.repeat(TS, len(PB)); arr = np.exp(-(1 / Tt - 1 / TREF) / RG * 1e4)      # b(T) = b(TREF) * arr**(dH / 10 kJ/mol)
NP = len(Pp); QMAX = 50.0; LBMAX = np.log(10.0 * 1e5)                                                        # 10 1/Pa in 1/bar
SETS = {"reference": None, "kn3": "kn3", "kn3_geow": "kn3_geow", "langmuir": "langmuir", "pcamlp": "pcamlp"}; GASES = ("CO2", "N2", "CH4")
if NOISE > 0: SETS = {"reference": None}
B = {g: R.build(g) for g in GASES}; test = [m for m in B["CO2"]["test"] if m not in EXCL]
for g in GASES:                                             # PCA+MLP (seed 42): predicted MPD at 298 K with the simulated macrostate energies
    z = np.load(RT / f"runs/pca_mlp/seed42/{g}/reconstructed_mpds.npz"); ii = {str(m): i for i, m in enumerate(z["mof_ids"])}
    B[g]["routes"]["pcamlp"] = {m: (R.norm(np.asarray(z["predicted_lnpi"][ii[m], :B[g]["n"][m]], float)), B[g]["ref"][m][1]) for m in B[g]["test"]}
def mpd(g, s, m):
    l, e = (B[g]["ref"][m][:2] if s == "reference" else B[g]["routes"][SETS[s]][m]); return R.norm(np.asarray(l, float)), np.asarray(e, float)
def iso(g, s, m, P=PB, Ts=TS):
    l, e = mpd(g, s, m); return np.concatenate([R.loading(l, e, T, P) / B[g]["Mc"][m] for T in Ts])
def wt(qd): return np.ones_like(qd) if OBJ == "abs" else 1.0 / (qd + 1e-3 * qd.max())
def ds(q1, lb1, q2, lb2, h, P=Pp, a=arr):
    f = a ** h; b1 = np.exp(lb1) * f; b2 = np.exp(lb2) * f; return q1 * b1 * P / (1 + b1 * P) + q2 * b2 * P / (1 + b2 * P)
def ss(q1, lb1, h, P=Pp, a=arr):
    b1 = np.exp(lb1) * a ** h; return q1 * b1 * P / (1 + b1 * P)
def best_of(f, starts, lo, hi):
    best = None; lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    for s in starts:
        r = least_squares(f, np.clip(s, lo + 1e-9, hi - 1e-9), bounds=(lo, hi), xtol=1e-10, ftol=1e-10, gtol=1e-10)
        if best is None or r.cost < best.cost: best = r
    return best
def khenry(qd): return max(qd[:4].sum() / PB[:4].sum(), 1e-14)                 # at 278 K, 1/bar units of loading
def fit_first(qd):
    """CO2: dual-site and single-site Langmuir with one heat of adsorption; returns model name and (q1, ln b1, q2, ln b2, dH / 10 kJ/mol), site 1 the stronger site."""
    w = wt(qd); qm = max(qd.max(), 1e-9); lk = np.log(khenry(qd) / qm)
    sd = [[0.9 * qm, np.log(1e-5), 0.1 * qm, np.log(5e-6), -2.5], [0.9 * qm, lk, 0.1 * qm, lk - 3, -3.0], [0.5 * qm, lk + 1, 0.7 * qm, lk - 4, -2.5], [1.2 * qm, lk - 1, 0.3 * qm, lk + 2, -3.5],
          [qm, lk + 2, qm, lk - 6, -3.0], [0.3 * qm, lk + 3, 1.5 * qm, lk - 2, -2.0]]
    rd = best_of(lambda x: (ds(*x) - qd) * w, sd, [0, -60, 0, -60, -8], [QMAX, LBMAX, QMAX, LBMAX, 0]); x = rd.x.copy()
    if x[3] > x[1]: x = x[[2, 3, 0, 1, 4]]
    sse_d = np.sum((ds(*x) - qd) ** 2); name = "DS"
    if SELECT == "ssds":
        rs = best_of(lambda y: (ss(*y) - qd) * w, [[qm, lk, -3.0], [1.2 * qm, lk - 1, -2.5], [qm, np.log(1e-5), -2.5]], [0, -60, -8], [QMAX, LBMAX, 0]); sse_s = np.sum((ss(*rs.x) - qd) ** 2)
        if np.sqrt(sse_s / (NP - 2)) <= np.sqrt(sse_d / (NP - 4)): name = "SS"; x = np.array([rs.x[0], rs.x[1], 0.0, -60.0, rs.x[2]])
    return name, x
def fit_other(qd, name, q1, q2):
    """N2 or CH4 with the model type and the saturation capacities of CO2: parameters ln b1, ln b2 and the heat of adsorption."""
    w = wt(qd); kh = khenry(qd); lk = np.log(kh / max(q1 + q2, 1e-9))
    if name == "SS":
        r = best_of(lambda y: (ss(q1, y[0], y[1]) - qd) * w, [[np.log(kh / max(q1, 1e-9)), -1.5], [np.log(kh / max(q1, 1e-9)) + 1, -2.0], [np.log(1e-5), -1.5]], [-60, -8], [LBMAX, 0]); return np.array([r.x[0], -60.0, r.x[1]])
    if ORDER == "same":
        f = lambda y: (ds(q1, y[0], q2, y[0] - y[1], y[2]) - qd) * w
        r = best_of(f, [[lk, 0.0, -1.5], [lk + 1, 3.0, -1.2], [lk + 0.5, 1.0, -1.8], [lk + 2, 8.0, -2.0], [np.log(kh / max(q1, 1e-9)), 20.0, -1.5]], [-60, 0, -8], [LBMAX, 80, 0]); return np.array([r.x[0], r.x[0] - r.x[1], r.x[2]])
    f = lambda y: (ds(q1, y[0], q2, y[1], y[2]) - qd) * w; l1 = np.log(kh / max(q1, 1e-9)); l2 = np.log(kh / max(q2, 1e-9))
    r = best_of(f, [[np.log(1e-5), np.log(5e-6), -1.5], [lk, lk, -1.5], [l1, lk - 20, -1.5], [lk - 20, l2, -1.5], [lk + 1, lk - 2, -1.8], [lk - 2, lk + 1, -1.8]], [-60, -60, -8], [LBMAX, LBMAX, 0]); return r.x.copy()
def ext(par, p, T=TE):
    """Extended Langmuir model: loadings of the components in par (gas -> (q1, ln b1, q2, ln b2, dH / 10 kJ/mol), 278 K) at partial pressures p (bar)."""
    f = lambda h: np.exp(-h * 1e4 / RG * (1 / T - 1 / TREF)); b1 = {g: np.exp(v[1]) * f(v[4]) for g, v in par.items()}; b2 = {g: np.exp(v[3]) * f(v[4]) for g, v in par.items()}
    d1 = 1 + sum(b1[g] * p[g] for g in p); d2 = 1 + sum(b2[g] * p[g] for g in p)
    return {g: par[g][0] * b1[g] * p[g] / d1 + par[g][2] * b2[g] * p[g] / d2 for g in p}
PW = np.array([0.1, 1.0, 5.0]); win = (PB >= 0.1) & (PB <= 10.0); rng = np.random.default_rng(SEED); prm, mix = [], []
for k, m in enumerate(test):
    for s in SETS:
        q = {g: iso(g, s, m) for g in GASES}
        if NOISE > 0: q = {g: v * np.exp(NOISE / 100 * rng.standard_normal(NP)) for g, v in q.items()}
        Ppa = PB * 1e5; Tsa = np.array(TS); r = W.fit_gas(Ppa, q["CO2"].reshape(3, -1).T, Tsa, weighting=WEIGHTING, ordered=(ORDER == "same")); name = r["model"]
        def tup(rr):
            p_ = rr["params"]; return (p_[0], np.log(max(p_[1] * 1e5, 1e-300)), p_[2], np.log(max(p_[3] * 1e5, 1e-300)), rr["dH"] / 1e4) if name == "DS" else (p_[0], np.log(max(p_[1] * 1e5, 1e-300)), 0.0, -60.0, rr["dH"] / 1e4)
        par = {"CO2": tup(r)}; x = par["CO2"]
        for g in ("N2", "CH4"):
            par[g] = tup(W.fit_gas(Ppa, q[g].reshape(3, -1).T, Tsa, model=name, qs_fixed=(r["params"][0],) if name == "SS" else (r["params"][0], r["params"][2]), weighting=WEIGHTING, ordered=(ORDER == "same")))
        f298 = lambda h: np.exp(-h * 1e4 / RG * (1 / TE - 1 / TREF))
        for g in GASES:
            v = par[g]; fit = ds(*v); q3 = q[g].reshape(3, -1); f3 = fit.reshape(3, -1); p_ = 4 if name == "DS" else 2
            prm.append(dict(mof=m, set=s, gas=g, model=name, qs1=v[0], b1_278_per_bar=np.exp(v[1]), qs2=v[2], b2_278_per_bar=np.exp(v[3]), dH_kJ=10 * v[4],
                            henry_298=(v[0] * np.exp(v[1]) + v[2] * np.exp(v[3])) * f298(v[4]), rmse=np.sqrt(np.sum((fit - q[g]) ** 2) / (NP - p_)),
                            dev_win_298_pct=100 * np.mean(np.abs(f3[1, win] / q3[1, win] - 1)), dev_all_pct=100 * np.median(np.abs(fit / np.maximum(q[g], 1e-300) - 1))))
        pure = lambda P: ext({"CO2": par["CO2"]}, {"CO2": P})["CO2"]
        def smix(g2, y, P):
            v = ext({g: par[g] for g in ("CO2", g2)}, {"CO2": y * P, g2: (1 - y) * P}); return (v["CO2"] / v[g2]) / (y / (1 - y)), v["CO2"]
        s1, q1 = smix("N2", 0.15, 1.0); s01, _ = smix("N2", 0.15, 0.1); c1, _ = smix("CH4", 0.5, 1.0); c01, _ = smix("CH4", 0.5, 0.1)
        d = iso("CO2", s, m, PW, (TE,))                                                     # the same working capacities directly from the isotherm
        mix.append(dict(mof=m, set=s, model=name, wc=pure(1.0) - pure(0.1), wc_psa=pure(5.0) - pure(1.0), s_n2=s1, s_n2_01=s01, s_ch4=c1, s_ch4_01=c01, q_co2_mix=q1, wc_iso=d[1] - d[0], wc_psa_iso=d[2] - d[1],
                        same_order_n2=int((par["N2"][1] >= par["N2"][3]) == (par["CO2"][1] >= par["CO2"][3])), same_order_ch4=int((par["CH4"][1] >= par["CH4"][3]) == (par["CO2"][1] >= par["CO2"][3]))))
    if k % 40 == 0: print("fitted", k + 1, "of", len(test)); sys.stdout.flush()
def dump(name, rows):
    with open(R.TAB / name, "w", newline="") as fh: w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
dump(f"c_extfitwf_{TAG}_params.csv", prm); dump(f"c_extfitwf_{TAG}_by_mof.csv", mix)
if NOISE > 0: sys.exit(0)
out = []; n = len(test); k10 = int(round(0.1 * n)); k20 = int(round(0.2 * n)); KEYS = ("wc", "wc_psa", "s_n2", "s_n2_01", "s_ch4", "s_ch4_01", "q_co2_mix")
ref = {r["mof"]: r for r in mix if r["set"] == "reference"}; rp = {(r["mof"], r["gas"]): r for r in prm if r["set"] == "reference"}
for s in ("kn3", "kn3_geow", "langmuir", "pcamlp"):
    d = {r["mof"]: r for r in mix if r["set"] == s}; dp = {(r["mof"], r["gas"]): r for r in prm if r["set"] == s}
    for key in KEYS:
        p = np.array([d[m][key] for m in test]); t = np.array([ref[m][key] for m in test]); top = set(np.argsort(-t)[:k10])
        out.append(dict(set=s, quantity=key, spearman=spearmanr(p, t)[0], median_abs_rel_err_pct=100 * np.median(np.abs(p / t - 1)), recall_top10_in_top20=len(top & set(np.argsort(-p)[:k20])) / k10, extra=""))
    for g in GASES:
        p = np.array([dp[(m, g)]["dH_kJ"] for m in test]); t = np.array([rp[(m, g)]["dH_kJ"] for m in test])
        out.append(dict(set=s, quantity=f"dH_{g}_kJ", spearman=spearmanr(p, t)[0], median_abs_rel_err_pct=100 * np.median(np.abs(p / t - 1)), recall_top10_in_top20="", extra=np.median(np.abs(p - t))))
    out.append(dict(set=s, quantity="same_model_as_reference", spearman="", median_abs_rel_err_pct="", recall_top10_in_top20="", extra=np.mean([d[m]["model"] == ref[m]["model"] for m in test])))
for s in SETS:
    d = {r["mof"]: r for r in mix if r["set"] == s}
    for g in GASES:
        e = np.array([r["dev_win_298_pct"] for r in prm if r["set"] == s and r["gas"] == g]); out.append(dict(set=s, quantity=f"fit_dev_0.1_10bar_298K_{g}", spearman="", median_abs_rel_err_pct=np.median(e), recall_top10_in_top20="", extra=np.quantile(e, 0.9)))
        e = np.array([r["dev_all_pct"] for r in prm if r["set"] == s and r["gas"] == g]); out.append(dict(set=s, quantity=f"fit_dev_all_points_{g}", spearman="", median_abs_rel_err_pct=np.median(e), recall_top10_in_top20="", extra=np.quantile(e, 0.9)))
    for key in ("wc", "wc_psa"):                                                           # fit against the isotherm it was fitted to
        p = np.array([d[m][key] for m in test]); t = np.array([d[m][key + "_iso"] for m in test]); out.append(dict(set=s, quantity=f"fit_vs_isotherm_{key}", spearman=spearmanr(p, t)[0], median_abs_rel_err_pct=100 * np.median(np.abs(p / t - 1)), recall_top10_in_top20="", extra=""))
    out.append(dict(set=s, quantity="single_site_count", spearman="", median_abs_rel_err_pct="", recall_top10_in_top20="", extra=sum(d[m]["model"] == "SS" for m in test)))
    out.append(dict(set=s, quantity="same_site_order_n2_ch4", spearman="", median_abs_rel_err_pct="", recall_top10_in_top20="", extra="%.3f/%.3f" % (np.mean([d[m]["same_order_n2"] for m in test if d[m]["model"] == "DS"]), np.mean([d[m]["same_order_ch4"] for m in test if d[m]["model"] == "DS"]))))
dump(f"c_extfitwf_{TAG}_metrics.csv", out)
for r in out: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
