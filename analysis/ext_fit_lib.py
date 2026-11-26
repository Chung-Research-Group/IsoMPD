"""Functions of ext_fit.py (isotherms, dual-site Langmuir fits, extended model), for reuse."""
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
