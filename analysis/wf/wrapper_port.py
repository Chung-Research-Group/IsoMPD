"""Python port of the group's isotherm-fitting wrapper (MATLAB: fitCO2Isotherm.m, fitN2Isotherm.m, Isotherm_fitting_diffT.m,
Isotherm_fitting.m, isotherm_fit_opt.m; settings as in the scripts: model 'auto', algorithms 'auto', weights 'Uniform', no multistart).

Procedure for the first gas (CO2), isotherms at several temperatures on the same pressures (Pa), loadings in mol/kg:
 1. Reference temperature (278 K) only: single-site and dual-site Langmuir are fitted by unweighted least squares from the initial guess of
    isotherm_fit_opt.m (get_guess), bounds 0 <= q_s <= 50, 0 <= b <= 10 1/Pa; the model with the smaller RMSE = sqrt(SSE / (N - p)) is kept.
 2. For every other temperature one factor theta scales the pressure so that the reference fit reproduces that isotherm (least squares with the
    weights of the fit; the MATLAB wrapper fits theta without weights, which differs only for the biased weighting; changed in version 121).
 3. The heat of adsorption follows from a fit of exp(-dH / R (1/T - 1/T_ref)) to the factors theta.
 4. The parameters of the model of step 1 are fitted again to all isotherms with the pressures multiplied by theta. These parameters and dH are stored.
Other gases (N2 in the wrapper): the model type and the saturation capacities of the first gas are imposed, the affinities are fitted, steps 1 to 4 as above.
MATLAB runs lsqnonlin with three algorithms from one start and keeps the lowest RMSE; here the bounded least-squares methods of SciPy are run from
the same start and the lowest RMSE is kept."""
import numpy as np
from scipy.optimize import least_squares
RG = 8.3144; UB_Q = 50.0; UB_B = 10.0
METHODS = ("trf",); XSCALE = "jac"                   # trust-region-reflective from the one start, the first algorithm of the wrapper; with this setting the port
                                                     # gives the site labels of the stored MATLAB fits for 162 of 186 dual-site CO2 fits (wf/calib_port.py)
def f_ss(p, P): return p[0] * p[1] * P / (1 + p[1] * P)
def f_ds(p, P): return p[0] * p[1] * P / (1 + p[1] * P) + p[2] * p[3] * P / (1 + p[3] * P)
FUN = {"SS": f_ss, "DS": f_ds}; NPAR = {"SS": 2, "DS": 4}
def get_guess(Q, P):
    """Saturation loading and Langmuir constant as in get_guess of isotherm_fit_opt.m (Q and P with one column per temperature)."""
    try:
        j = np.unravel_index(np.argmax(Q), Q.shape)[1]; q = Q[:, j]; p = P[:, j]; k = q != 0; q = q[k]; p = p[k]; o = np.argsort(q, kind="stable"); q = q[o]; p = p[o]; im = int(np.argmax(q))
        if im - 4 < 0: raise IndexError
        qs = q[im - 4:im + 1].mean(); kh = (q[:4] @ p[:4]) / (p[:4] @ p[:4]); return qs, kh / qs
    except Exception: return np.nan, np.nan
def guesses(Q, P):
    qs, k = get_guess(Q, P); qs = Q.max() if not np.isfinite(qs) else qs; k = 1e-10 if not np.isfinite(k) else k
    return {"SS": np.array([qs, k]), "DS": np.array([0.9 * qs, k, 0.1 * qs, 0.5 * k])}
def bounds(model): return np.zeros(NPAR[model]), (np.array([UB_Q, UB_B]) if model == "SS" else np.array([UB_Q, UB_B, UB_Q, UB_B]))
def weights(Q, kind):
    """'uniform' or 'biased' (mean loading over loading, the second option of the wrapper, which weights small loadings)."""
    return np.ones_like(Q) if kind == "uniform" else Q.mean() / np.maximum(Q, 1e-300)
def lsq_ordered(P, Q, q1, q2, starts, w):
    """Dual-site fit of the two affinities with given capacities and b1 >= b2 (variables ln b1 and ln(b1/b2) >= 0); best of the starts."""
    f = lambda y: w * (Q - f_ds([q1, np.exp(y[0]), q2, np.exp(y[0] - y[1])], P)); best = None; lo = np.array([-80.0, 0.0]); hi = np.array([np.log(UB_B), 80.0])
    for b1, b2 in starts:
        y0 = np.clip([np.log(max(b1, 1e-30)), np.log(max(b1, 1e-30) / max(min(b2, b1), 1e-30))], lo + 1e-9, hi - 1e-9)
        r = least_squares(f, y0, bounds=(lo, hi), ftol=1e-12, xtol=1e-12, gtol=1e-12, max_nfev=10000)
        if best is None or r.cost < best.cost: best = r
    y = best.x; x = np.array([q1, np.exp(y[0]), q2, np.exp(y[0] - y[1])]); return x, float(np.sum((Q - f_ds(x, P)) ** 2))
def lsq(model, P, Q, x0, lo, hi, w=None):
    """Least squares from x0 (weights w, default none); parameters with lo == hi are held. Returns the parameters and the unweighted sum of squares."""
    x0 = np.array(x0, float); free = hi > lo; w = np.ones_like(Q) if w is None else w
    def expand(y):
        x = lo.astype(float).copy(); x[free] = y; return x
    res = lambda y: w * (Q - FUN[model](expand(y), P)); best = None
    y0 = np.clip(x0[free], lo[free], hi[free])
    for method in METHODS:
        try: r = least_squares(res, y0, bounds=(lo[free], hi[free]), method=method, x_scale=XSCALE, ftol=1e-12, xtol=1e-12, gtol=1e-12, max_nfev=10000)
        except Exception: continue
        if best is None or r.cost < best.cost: best = r
    x = expand(best.x); return x, float(np.sum((Q - FUN[model](x, P)) ** 2))
def fit_gas(P, Q, Ts, iref=0, model=None, qs_fixed=None, weighting="uniform", ordered=False):
    """P (n,), Q (n, nT), Ts (nT,). model None: single-site and dual-site are compared at the reference temperature. qs_fixed: capacities of the first gas.
    ordered (not in the wrapper): for the first gas the sites are relabelled so that b1 >= b2; for the other gases b1 >= b2 is imposed and several starts are used."""
    n = len(P); Tref = Ts[iref]; PP = np.repeat(P[:, None], len(Ts), axis=1); g = guesses(Q, PP); cand = [model] if model else ["SS", "DS"]; out = {}
    def setup(m):
        lo, hi = bounds(m); x0 = g[m].copy()
        if qs_fixed is not None:
            idx = [0] if m == "SS" else [0, 2]
            for i, k in zip(idx, qs_fixed): x0[i] = k; lo[i] = k; hi[i] = k
        return x0, lo, hi
    for m in cand:                                                                         # step 1: reference temperature
        x0, lo, hi = setup(m); wr = weights(Q[:, iref], weighting)
        if ordered and qs_fixed is not None and m == "DS":
            k = x0[1]; x, sse = lsq_ordered(P, Q[:, iref], x0[0], x0[2], [(k, 0.5 * k), (k, k), (3 * k, 0.1 * k), (10 * k, 1e-3 * k), (k * (x0[0] + x0[2]) / max(x0[0], 1e-9), 1e-8 * k)], wr)
        else: x, sse = lsq(m, P, Q[:, iref], x0, lo, hi, wr)
        out[m] = (x, np.sqrt(sse / (n - NPAR[m])))
    m = min(out, key=lambda k: out[k][1]); xref = out[m][0]; theta = np.ones(len(Ts))
    for i, T in enumerate(Ts):                                                             # step 2: pressure factor of each temperature
        if i == iref: continue
        wi = weights(Q[:, i], weighting)                                                   # version 121: weights also in step 2
        r = least_squares(lambda th: wi * (Q[:, i] - FUN[m](xref, P * th[0])), [1.0], bounds=([0.0], [1000.0]), ftol=1e-12, xtol=1e-12, gtol=1e-12); theta[i] = r.x[0]
    inv = 1.0 / np.asarray(Ts) - 1.0 / Tref                                                # step 3: heat of adsorption from the factors
    r = least_squares(lambda h: theta - np.exp(-h[0] * 1e4 / RG * inv), [-1.0], bounds=([-10.0], [0.0]), ftol=1e-14, xtol=1e-14, gtol=1e-14); dH = r.x[0] * 1e4
    x0, lo, hi = setup(m); Pn = (PP * theta[None, :]).T.ravel(); Qn = Q.T.ravel(); wn = weights(Qn, weighting)       # step 4: all isotherms on the scaled pressures
    if ordered and qs_fixed is not None and m == "DS":
        k = x0[1]; x, sse = lsq_ordered(Pn, Qn, x0[0], x0[2], [(xref[1], xref[3]), (k, 0.5 * k), (k, k), (3 * k, 0.1 * k), (10 * k, 1e-3 * k)], wn)
    else: x, sse = lsq(m, Pn, Qn, x0, lo, hi, wn)
    if ordered and qs_fixed is None and m == "DS" and x[3] > x[1]: x = x[[2, 3, 0, 1]]
    return dict(model=m, params=x, dH=dH, theta=theta, rmse=np.sqrt(sse / (len(Qn) - NPAR[m])), rmse_ref={k: v[1] for k, v in out.items()})
