"""Macrostate probability distributions (MPDs) and the isotherms that follow from them.

An MPD, Pi(N), is the probability of finding N adsorbed molecules in the simulation cell at a reference
temperature T0 and reference pressure P0. The ratio of successive probabilities,

    K(N) = (N + 1) Pi(N + 1) / Pi(N),

is the Widom insertion factor at loading N times the number of ideal-gas molecules in the cell volume.
K(0) follows from the Henry coefficient, K(0) = K_H P0 M, with M the mass of the simulation cell.

All pressures in this module are in bar and are fugacities (the reference data were computed with a
fugacity coefficient of one). Energies are in kelvin (energy divided by the Boltzmann constant).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

T0 = 298.0          # reference temperature of the MPDs, K
P0 = 0.1            # reference pressure of the MPDs, bar
P0_PA = 1.0e4       # the same in Pa
GASES = ("CO2", "CH4", "N2")

#: Fractional loadings x = N / (N_max - 1) at which ln K and the energies are predicted.
XN = np.array([0.0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])


def _normalize(lnpi):
    return lnpi - np.logaddexp.reduce(lnpi)


# ------------------------------------------------------------------ grid points <-> full curves
def lnk_from_lnpi(lnpi):
    """ln K(N) for N = 0 to N_max - 1 from ln Pi(N), N = 0 to N_max."""
    lnpi = np.asarray(lnpi, float)
    return np.diff(lnpi) + np.log(np.arange(1, len(lnpi)))


def lnk_nodes(lnpi):
    """ln K at the 14 fractional loadings XN, by linear interpolation of ln K in N."""
    n = len(lnpi)
    return np.interp(XN * (n - 2), np.arange(n - 1), lnk_from_lnpi(lnpi))


def lnpi_from_lnk_nodes(nodes, n):
    """Normalized ln Pi(N), N = 0 to n - 1, from ln K at the grid points XN."""
    lnk = np.interp(np.arange(n - 1), XN * (n - 2), np.asarray(nodes, float))
    return _normalize(np.r_[0.0, np.cumsum(lnk - np.log(np.arange(1, n)))])


def energy_nodes(energy):
    """Energy per molecule, [eps(N) - eps(0)] / N, at the grid points (N from 1 to N_max)."""
    n = len(energy)
    N = np.arange(1, n)
    return np.interp(XN * (n - 2) + 1, N, (np.asarray(energy, float)[1:] - energy[0]) / N)


def energy_from_nodes(nodes, n):
    """Macrostate energies eps(N) - eps(0), N = 0 to n - 1, from the energy per molecule at the grid points."""
    N = np.arange(1, n)
    return np.r_[0.0, np.interp(N, XN * (n - 2) + 1, np.asarray(nodes, float)) * N]


def variance_nodes(variance):
    """Energy variance per molecule, sigma^2(N) / N, at the grid points (N from 1 to N_max)."""
    n = len(variance)
    N = np.arange(1, n)
    return np.interp(XN * (n - 2) + 1, N, np.asarray(variance, float)[1:] / N)


def variance_from_nodes(nodes, n):
    """Energy variances sigma^2(N), N = 0 to n - 1, from the variance per molecule at the grid points."""
    N = np.arange(1, n)
    return np.r_[0.0, np.interp(N, XN * (n - 2) + 1, np.asarray(nodes, float)) * N]


# ------------------------------------------------------------------ unit conversions of the inputs
def lnk0_from_henry(henry, cell_mass):
    """ln K(0) from the Henry coefficient in mol/(kg Pa) and the molar mass of the simulation cell in kg/mol."""
    return np.log(np.asarray(henry, float) * P0_PA * np.asarray(cell_mass, float))


def n_max_from_n_sat(n_sat):
    """Largest macrostate, floor(1.1 N_sat), with a lower limit of 4."""
    return np.maximum(4, np.floor(1.1 * np.asarray(n_sat, float) + 1e-9)).astype(int)


# ------------------------------------------------------------------ the MPD
@dataclass
class MPD:
    """One macrostate probability distribution at the reference state (298 K, 0.1 bar).

    Attributes
    ----------
    gas : str
    lnpi : ndarray
        Normalized ln Pi(N) for N = 0 to N_max at T0 and P0.
    energy : ndarray
        Mean potential energy of macrostate N relative to N = 0, in K.
    cell_mass : float
        Mass of the framework atoms in one mole of simulation cells, kg/mol. It converts molecules per
        cell to mol/kg.
    variance : ndarray or None
        Variance of the potential energy of macrostate N, in K^2 (second-order temperature term).
    model : str
        Name of the model that produced the MPD.
    info : dict
        Inputs and applicability information recorded by the model.
    """

    gas: str
    lnpi: np.ndarray
    energy: np.ndarray
    cell_mass: float
    variance: np.ndarray | None = None
    model: str = ""
    info: dict = field(default_factory=dict)

    def __post_init__(self):
        self.lnpi = _normalize(np.asarray(self.lnpi, float))
        self.energy = np.asarray(self.energy, float)
        if self.energy.shape != self.lnpi.shape:
            raise ValueError("lnpi and energy must have the same length")
        if self.variance is not None:
            self.variance = np.asarray(self.variance, float)
            if self.variance.shape != self.lnpi.shape:
                raise ValueError("lnpi and variance must have the same length")

    # -------------------------------------------------------------- basic properties
    @property
    def n_max(self):
        """Largest macrostate."""
        return len(self.lnpi) - 1

    @property
    def N(self):
        return np.arange(len(self.lnpi))

    def lnk(self):
        """ln K(N), N = 0 to N_max - 1, at the reference state."""
        return lnk_from_lnpi(self.lnpi)

    # -------------------------------------------------------------- reweighting
    def _check_order(self, order):
        if order not in (1, 2):
            raise ValueError("order must be 1 or 2")
        if order == 2 and self.variance is None:
            raise ValueError("this MPD has no energy variances; the second-order term is not available")

    def reweight(self, T, P, order=1):
        """Normalized ln Pi(N) at temperature T (K) and pressures P (bar).

        The pressure dependence is exact. The temperature dependence uses the macrostate energies
        (order=1) and, with order=2, also their variances. Returns an array of shape (len(P), N_max + 1).
        """
        self._check_order(order)
        P = np.atleast_1d(np.asarray(P, float))
        if np.any(P <= 0) or T <= 0:
            raise ValueError("temperature and pressures must be positive")
        N = self.N
        db = 1.0 / T - 1.0 / T0
        z = self.lnpi[None, :] + N[None, :] * (np.log(P[:, None] / P0) + np.log(T0 / T)) - self.energy[None, :] * db
        if order == 2:
            z = z + 0.5 * self.variance[None, :] * db * db
        return z - np.logaddexp.reduce(z, axis=1)[:, None]

    def loading(self, T, P, order=1):
        """Mean number of molecules per simulation cell at T (K) and pressures P (bar)."""
        w = np.exp(self.reweight(T, P, order))
        q = (w * self.N).sum(axis=1)
        return q if np.ndim(P) else float(q[0])

    def uptake(self, T, P, order=1):
        """Absolute uptake in mol/kg at T (K) and pressures P (bar)."""
        q = self.loading(T, P, order)
        return q / self.cell_mass

    def isotherm(self, T=T0, P=None, order=1):
        """Pressures (bar) and absolute uptakes (mol/kg). Default: 47 pressures from 0.05 to 100 bar."""
        if P is None:
            P = np.geomspace(0.05, 100.0, 47)
        P = np.atleast_1d(np.asarray(P, float))
        return P, self.uptake(T, P, order)

    def edge_probability(self, T, P, order=1):
        """Probability of the maximum macrostate at T and P.

        Macrostates above N_max are not part of the MPD. Where this probability is not small (above
        about 0.01), the uptake is underestimated.
        """
        p = np.exp(self.reweight(T, P, order)[:, -1])
        return p if np.ndim(P) else float(p[0])

    def pressure_limit(self, T=T0, tolerance=0.01, order=1):
        """Highest pressure (bar, up to 1000) at which the maximum macrostate holds less than `tolerance`."""
        P = np.geomspace(1e-5, 1000.0, 400)
        ok = self.edge_probability(T, P, order) < tolerance
        if ok.all():
            return float(P[-1])
        if not ok[0]:
            return 0.0
        return float(P[np.argmin(ok) - 1])

    def henry(self):
        """Henry coefficient at T0 in mol/(kg Pa), from K(0)."""
        return float(np.exp(self.lnk()[0]) / (P0_PA * self.cell_mass))

    def to_dict(self):
        d = dict(gas=self.gas, model=self.model, T0=T0, P0_bar=P0, cell_mass_kg_per_mol=self.cell_mass,
                 lnpi=self.lnpi.tolist(), energy_K=self.energy.tolist(), info=self.info)
        if self.variance is not None:
            d["variance_K2"] = self.variance.tolist()
        return d


def langmuir_mpd(gas, lnk0, n_max, u_widom, cell_mass):
    """Lattice (Langmuir) MPD with the same Henry limit and capacity, for comparison.

    K(N) = K(0) (1 - N / N_s) with N_s = N_max / 1.1 sites and a constant energy U_W per molecule.
    """
    n = int(n_max) + 1
    cap = n_max / 1.1
    N = np.arange(n - 1)
    lnpi = np.r_[0.0, np.cumsum(lnk0 + np.log(np.maximum(1.0 - N / cap, 1e-12)) - np.log(N + 1.0))]
    return MPD(gas, lnpi, np.arange(n) * float(u_widom), float(cell_mass), model="langmuir",
               info=dict(lnk0=float(lnk0), n_max=int(n_max), u_widom=float(u_widom)))


def rmsre(q, q_ref, floor=None):
    """Root-mean-square relative error (%) of an isotherm against a reference isotherm."""
    q = np.asarray(q, float)
    q_ref = np.asarray(q_ref, float)
    if floor is None:
        floor = max(1e-8, 1e-6 * q_ref.max())
    return float(100.0 * np.sqrt(np.mean(((q - q_ref) / np.maximum(q_ref, floor)) ** 2)))
