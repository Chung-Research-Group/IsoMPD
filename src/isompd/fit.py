"""Isotherm models for process simulators: an extended Langmuir model fitted to the isotherms of MPDs.

A process model takes the isotherms as a fitted model with a description of competitive adsorption.
This module fits the Langmuir model with one or two sites,

    q(P, T) = sum_k  q_s,k b_k(T) P / (1 + b_k(T) P),     b_k(T) = b_k(T_ref) exp[-dH/R (1/T - 1/T_ref)],

to the isotherms of each gas at several temperatures. The first gas (CO2 by default) is fitted first;
the other gases take its number of sites and its saturation capacities q_s,k, so that the fits form
an extended Langmuir model for mixtures,

    q_i = sum_k  q_s,k b_k,i p_i / (1 + sum_j b_k,j p_j).

The procedure is that of the article (isotherm-fitting procedure of the process simulations of the
group): (1) single-site and dual-site models are fitted at the reference temperature and the one with
the smaller root-mean-square error is kept; (2) for each other temperature, one factor that scales the
pressure is fitted; (3) the heat of adsorption dH is fitted to these factors; (4) the parameters are
fitted again to all isotherms on the scaled pressures.

Needs SciPy (pip install "isompd[fit]").
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

R_GAS = 8.3144            # J/(mol K), the value of the fitting procedure
Q_MAX = 50.0              # upper bound of a saturation capacity, mol/kg
B_MAX = 10.0              # upper bound of an affinity, 1/Pa
DEFAULT_T = (278.0, 298.0, 318.0)
DEFAULT_P = np.geomspace(1e-5, 100.0, 50)        # bar


def _least_squares():
    try:
        from scipy.optimize import least_squares
    except ImportError as e:                      # pragma: no cover
        raise ImportError('isompd.fit needs SciPy: pip install "isompd[fit]"') from e
    return least_squares


def _single(p, P):
    return p[0] * p[1] * P / (1 + p[1] * P)


def _dual(p, P):
    return p[0] * p[1] * P / (1 + p[1] * P) + p[2] * p[3] * P / (1 + p[3] * P)


_FUN = {1: _single, 2: _dual}
_NPAR = {1: 2, 2: 4}


def _guess(Q, P):
    """Saturation loading and affinity from the isotherm with the largest loading."""
    try:
        j = np.unravel_index(np.argmax(Q), Q.shape)[1]
        q, p = Q[:, j], P[:, j]
        k = q != 0
        q, p = q[k], p[k]
        o = np.argsort(q, kind="stable")
        q, p = q[o], p[o]
        im = int(np.argmax(q))
        if im - 4 < 0:
            raise IndexError
        qs = q[im - 4:im + 1].mean()
        kh = (q[:4] @ p[:4]) / (p[:4] @ p[:4])
        qs, k = qs, kh / qs
    except Exception:
        qs, k = np.nan, np.nan
    qs = Q.max() if not np.isfinite(qs) else qs
    k = 1e-10 if not np.isfinite(k) else k
    return {1: np.array([qs, k]), 2: np.array([0.9 * qs, k, 0.1 * qs, 0.5 * k])}


def _weights(Q, kind):
    if kind == "uniform":
        return np.ones_like(Q)
    if kind == "relative":
        return Q.mean() / np.maximum(Q, 1e-300)
    raise ValueError("weighting must be 'relative' or 'uniform'")


def _lsq(n_sites, P, Q, x0, lo, hi, w):
    """Bounded least squares from x0; parameters with lo == hi are held. Returns parameters and the unweighted sum of squares."""
    least_squares = _least_squares()
    x0 = np.array(x0, float)
    free = hi > lo

    def expand(y):
        x = lo.astype(float).copy()
        x[free] = y
        return x

    r = least_squares(lambda y: w * (Q - _FUN[n_sites](expand(y), P)), np.clip(x0[free], lo[free], hi[free]), bounds=(lo[free], hi[free]),
                      method="trf", x_scale="jac", ftol=1e-12, xtol=1e-12, gtol=1e-12, max_nfev=10000)
    x = expand(r.x)
    return x, float(np.sum((Q - _FUN[n_sites](x, P)) ** 2))


def _lsq_ordered(P, Q, q1, q2, starts, w):
    """Dual-site fit of the affinities with given capacities and b1 >= b2; best of several starts."""
    least_squares = _least_squares()
    f = lambda y: w * (Q - _dual([q1, np.exp(y[0]), q2, np.exp(y[0] - y[1])], P))
    lo, hi = np.array([-80.0, 0.0]), np.array([np.log(B_MAX), 80.0])
    best = None
    for b1, b2 in starts:
        y0 = np.clip([np.log(max(b1, 1e-30)), np.log(max(b1, 1e-30) / max(min(b2, b1), 1e-30))], lo + 1e-9, hi - 1e-9)
        r = least_squares(f, y0, bounds=(lo, hi), ftol=1e-12, xtol=1e-12, gtol=1e-12, max_nfev=10000)
        if best is None or r.cost < best.cost:
            best = r
    y = best.x
    x = np.array([q1, np.exp(y[0]), q2, np.exp(y[0] - y[1])])
    return x, float(np.sum((Q - _dual(x, P)) ** 2))


def fit_gas(P, Q, T, n_sites=None, qs_fixed=None, weighting="relative", ordered=False):
    """Fit one gas. P: pressures in Pa (n,); Q: loadings in mol/kg (n, nT); T: temperatures in K, the first is the reference.

    n_sites None: one and two sites are compared at the reference temperature. qs_fixed: saturation
    capacities taken from another gas. Returns a dict with n_sites, params (q_s1, b1, [q_s2, b2]; b in
    1/Pa at the reference temperature), dH (J/mol), and rmse (mol/kg).
    """
    least_squares = _least_squares()
    P = np.asarray(P, float)
    Q = np.asarray(Q, float)
    T = np.asarray(T, float)
    n = len(P)
    PP = np.repeat(P[:, None], len(T), axis=1)
    g = _guess(Q, PP)
    out = {}

    def setup(m):
        lo = np.zeros(_NPAR[m])
        hi = np.array([Q_MAX, B_MAX] * m)
        x0 = g[m].copy()
        if qs_fixed is not None:
            for i, k in zip(range(0, 2 * m, 2), qs_fixed):
                x0[i] = lo[i] = hi[i] = k
        return x0, lo, hi

    for m in ([n_sites] if n_sites else [1, 2]):                      # step 1: reference temperature
        x0, lo, hi = setup(m)
        w = _weights(Q[:, 0], weighting)
        if ordered and qs_fixed is not None and m == 2:
            k = x0[1]
            x, sse = _lsq_ordered(P, Q[:, 0], x0[0], x0[2], [(k, 0.5 * k), (k, k), (3 * k, 0.1 * k), (10 * k, 1e-3 * k), (k * (x0[0] + x0[2]) / max(x0[0], 1e-9), 1e-8 * k)], w)
        else:
            x, sse = _lsq(m, P, Q[:, 0], x0, lo, hi, w)
        out[m] = (x, np.sqrt(sse / (n - _NPAR[m])))
    m = min(out, key=lambda k: out[k][1])
    xref = out[m][0]
    theta = np.ones(len(T))
    for i in range(1, len(T)):                                        # step 2: pressure factor of each temperature
        wi = _weights(Q[:, i], weighting)                             # the weighting of the fit applies to this step as well
        theta[i] = least_squares(lambda th: wi * (Q[:, i] - _FUN[m](xref, P * th[0])), [1.0], bounds=([0.0], [1000.0]), ftol=1e-12, xtol=1e-12, gtol=1e-12).x[0]
    inv = 1.0 / T - 1.0 / T[0]                                        # step 3: heat of adsorption from the factors
    dH = 1e4 * least_squares(lambda h: theta - np.exp(-h[0] * 1e4 / R_GAS * inv), [-1.0], bounds=([-10.0], [0.0]), ftol=1e-14, xtol=1e-14, gtol=1e-14).x[0]
    x0, lo, hi = setup(m)                                             # step 4: all isotherms on the scaled pressures
    Pn = (PP * theta[None, :]).T.ravel()
    Qn = Q.T.ravel()
    wn = _weights(Qn, weighting)
    if ordered and qs_fixed is not None and m == 2:
        k = x0[1]
        x, sse = _lsq_ordered(Pn, Qn, x0[0], x0[2], [(xref[1], xref[3]), (k, 0.5 * k), (k, k), (3 * k, 0.1 * k), (10 * k, 1e-3 * k)], wn)
    else:
        x, sse = _lsq(m, Pn, Qn, x0, lo, hi, wn)
    if ordered and qs_fixed is None and m == 2 and x[3] > x[1]:
        x = x[[2, 3, 0, 1]]
    return dict(n_sites=m, params=x, dH=float(dH), rmse=float(np.sqrt(sse / (len(Qn) - _NPAR[m]))))


@dataclass
class ExtendedLangmuir:
    """Extended Langmuir model with one or two sites and common saturation capacities.

    Attributes
    ----------
    gases : tuple of str
    n_sites : 1 or 2
    qs : ndarray (2,)
        Saturation capacities of the sites in mol/kg (the second is zero for a single-site model).
    b_ref : dict gas -> ndarray (2,)
        Affinities of the sites at T_ref in 1/Pa.
    dH : dict gas -> float
        Heat of adsorption in J/mol (negative), one value per gas for both sites.
    T_ref : float
        Reference temperature of the fit in K.
    info : dict
        Settings of the fit and, per gas, the deviation of the fitted model from the isotherms.
    """

    gases: tuple
    n_sites: int
    qs: np.ndarray
    b_ref: dict
    dH: dict
    T_ref: float
    info: dict = field(default_factory=dict)

    def b(self, gas, T):
        """Affinities of the two sites at temperature T, in 1/Pa."""
        return self.b_ref[gas] * np.exp(-self.dH[gas] / R_GAS * (1.0 / T - 1.0 / self.T_ref))

    def b0(self, gas):
        """Pre-exponential factors, b(T) = b0 exp(-dH / (R T)), in 1/Pa."""
        return self.b_ref[gas] * np.exp(self.dH[gas] / (R_GAS * self.T_ref))

    def pure(self, gas, T, P):
        """Loading of the pure gas in mol/kg at T (K) and pressures P (bar)."""
        p = np.asarray(P, float) * 1e5
        b = self.b(gas, T)
        return sum(self.qs[k] * b[k] * p / (1 + b[k] * p) for k in range(2))

    def mixture(self, partial_pressures, T):
        """Loadings in mol/kg of the gases of a mixture. partial_pressures: dict gas -> bar."""
        p = {g: np.asarray(v, float) * 1e5 for g, v in partial_pressures.items()}
        b = {g: self.b(g, T) for g in p}
        den = [1 + sum(b[g][k] * p[g] for g in p) for k in range(2)]
        return {g: sum(self.qs[k] * b[g][k] * p[g] / den[k] for k in range(2)) for g in p}

    def henry(self, gas, T):
        """Henry coefficient of the fitted model in mol/(kg Pa)."""
        return float(self.qs @ self.b(gas, T))

    def to_dict(self):
        return dict(model="extended Langmuir", n_sites=self.n_sites, T_ref_K=self.T_ref, R_J_per_mol_K=R_GAS,
                    qs_mol_per_kg=[float(v) for v in self.qs], gases=list(self.gases),
                    b_ref_per_Pa={g: [float(v) for v in self.b_ref[g]] for g in self.gases},
                    b0_per_Pa={g: [float(v) for v in self.b0(g)] for g in self.gases},
                    dH_J_per_mol={g: float(self.dH[g]) for g in self.gases}, info=self.info,
                    equations=["q_i = sum_k qs_k b_k,i p_i / (1 + sum_j b_k,j p_j), q in mol/kg, p in Pa",
                               "b_k,i(T) = b_ref_k,i exp[-dH_i/R (1/T - 1/T_ref)] = b0_k,i exp[-dH_i/(R T)]"])


def fit_extended_langmuir(mpds, temperatures=DEFAULT_T, pressures=None, weighting="relative", ordered=False, first=None, n_sites=None):
    """Fit the extended Langmuir model to the isotherms of MPDs.

    Parameters
    ----------
    mpds : dict gas -> MPD
        One MPD per gas (any object with ``uptake(T, P)`` in mol/kg, P in bar).
    temperatures : sequence of float
        Temperatures of the isotherms in K; the first is the reference temperature of the fit.
    pressures : array, optional
        Pressures in bar. Default: 50 pressures spaced logarithmically from 1e-5 to 100 bar.
    weighting : "relative" or "uniform"
        "relative" divides each residual by the loading, so that the low-pressure region and with it the
        Henry coefficient count; competitive selectivities need this weighting. "uniform" fits the
        loadings themselves and is determined by the high loadings.
    ordered : bool
        Label the stronger site of the first gas as site 1 and impose b1 >= b2 for the other gases.
    first : str, optional
        Gas that sets the number of sites and the saturation capacities. Default: CO2 if present.
    n_sites : 1 or 2, optional
        Number of sites. Default: the model with the smaller root-mean-square error at the reference
        temperature is kept.

    Returns
    -------
    ExtendedLangmuir
    """
    gases = tuple(mpds)
    if not gases:
        raise ValueError("no MPD given")
    first = first or ("CO2" if "CO2" in mpds else gases[0])
    if first not in mpds:
        raise ValueError(f"no MPD for the first gas {first!r}")
    T = np.asarray(temperatures, float)
    if len(T) < 2:
        raise ValueError("at least two temperatures are needed for the heat of adsorption")
    P = DEFAULT_P if pressures is None else np.asarray(pressures, float)
    Q = {g: np.column_stack([mpds[g].uptake(float(t), P) for t in T]) for g in gases}
    if n_sites not in (None, 1, 2):
        raise ValueError("n_sites must be 1 or 2")
    r0 = fit_gas(P * 1e5, Q[first], T, n_sites=n_sites, weighting=weighting, ordered=ordered)
    m = r0["n_sites"]
    qs_fixed = tuple(r0["params"][0:2 * m:2])
    res = {first: r0}
    for g in gases:
        if g != first:
            res[g] = fit_gas(P * 1e5, Q[g], T, n_sites=m, qs_fixed=qs_fixed, weighting=weighting, ordered=ordered)
    qs = np.array([qs_fixed[0], qs_fixed[1] if m == 2 else 0.0])
    b_ref = {g: np.array([res[g]["params"][1], res[g]["params"][3] if m == 2 else 0.0]) for g in gases}
    model = ExtendedLangmuir(gases, m, qs, b_ref, {g: res[g]["dH"] for g in gases}, float(T[0]))
    win = (P >= 0.1) & (P <= 10.0)
    dev = {}
    for g in gases:
        fit = np.column_stack([model.pure(g, float(t), P) for t in T])
        rel = np.abs(fit / np.maximum(Q[g], 1e-300) - 1.0)
        dev[g] = dict(rmse_mol_per_kg=res[g]["rmse"], median_deviation_pct=float(100 * np.median(rel)),
                      median_deviation_0p1_to_10_bar_pct=float(100 * np.median(rel[win])) if win.any() else None)
    model.info = dict(weighting=weighting, ordered=bool(ordered), first_gas=first, temperatures_K=[float(t) for t in T],
                      pressure_range_bar=[float(P.min()), float(P.max())], n_pressures=int(len(P)), fit=dev)
    return model
