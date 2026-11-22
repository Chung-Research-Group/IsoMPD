"""The trained models: from the inexpensive inputs of a MOF to its MPD.

Three models are distributed, each trained separately for CO2, CH4, and N2:

``kx``
    The K(x) model. Inputs for one gas: the Henry coefficient and the adsorption energy at infinite
    dilution from a Widom insertion, and the saturation loading and the energy per molecule at
    saturation from one GCMC simulation (4 inputs).
``kx-extended``
    The extended K(x) model. The four inputs of each of the three gases, five geometric descriptors,
    and the mass of the simulation cell (18 inputs). It needs the simulations of the three gases.
``kx-geometry``
    The Widom-only route. The saturation loading is predicted from the geometric descriptors, the cell
    mass, and the Widom results, so that no saturation simulation is needed (8 inputs). Less accurate;
    meant for a first ranking.

Each model returns ln K at 13 fractional loadings above zero (relative to ln K(0), which is an input),
the energy per molecule at 14 fractional loadings (relative to the Widom energy), and, for ``kx`` and
``kx-extended``, the energy variance per molecule for the second-order temperature term.
"""
from __future__ import annotations

import json
import warnings
from functools import lru_cache
from importlib import resources

import numpy as np

from . import core
from .core import GASES, MPD
from .trees import Ensemble

MODELS = ("kx", "kx-extended", "kx-geometry")
GEOMETRY = ("pld", "lcd", "asa", "void_fraction", "density")
GAS_INPUTS = ("henry", "u_widom", "n_sat", "u_sat")
N_SAT_LIMIT = 200.0     # structures with a larger saturation loading were not part of the data set


class ApplicabilityWarning(UserWarning):
    """The inputs lie outside the range in which the model was tested."""


def others(gas):
    """The two other gases, in the order used for the inputs of the extended model."""
    return [g for g in GASES if g != gas]


# ------------------------------------------------------------------ input vectors (shared with training)
def features_kx(lnk0, n_max, u_widom, u_sat=None):
    """Inputs of the K(x) regressors: ln K(0), ln N_max, their difference, U_W and, if given, U_sat."""
    lnk0, n_max, u_widom = (np.atleast_1d(np.asarray(a, float)) for a in (lnk0, n_max, u_widom))
    lnn = np.log(n_max)
    cols = [lnk0, lnn, lnk0 - lnn, u_widom]
    if u_sat is not None:
        cols.append(np.atleast_1d(np.asarray(u_sat, float)))
    return np.column_stack(cols)


def features_geometry(geometry, cell_mass):
    """PLD, LCD, ASA, void fraction, density, and ln of the cell mass."""
    geometry = np.atleast_2d(np.asarray(geometry, float))
    return np.column_stack([geometry, np.log(np.atleast_1d(np.asarray(cell_mass, float)))])


def features_extended(gas, lnk0, n_max, u_widom, u_sat, geometry, cell_mass):
    """Inputs of the extended model. lnk0, n_max, u_widom, u_sat: dicts with one array per gas."""
    o = others(gas)
    cross = np.column_stack([np.atleast_1d(np.asarray(lnk0[h], float)) for h in o]
                            + [np.atleast_1d(np.asarray(u_widom[h], float)) for h in o]
                            + [np.log(np.atleast_1d(np.asarray(n_max[h], float))) for h in o]
                            + [np.atleast_1d(np.asarray(u_sat[h], float)) for h in o])
    return np.column_stack([features_kx(lnk0[gas], n_max[gas], u_widom[gas], u_sat[gas]),
                            features_geometry(geometry, cell_mass), cross])


def features_nmax(geometry, cell_mass, lnk0, u_widom):
    """Inputs of the regressor that predicts ln N_max without a saturation simulation."""
    return np.column_stack([features_geometry(geometry, cell_mass),
                            np.atleast_1d(np.asarray(lnk0, float)), np.atleast_1d(np.asarray(u_widom, float))])


def domain_kx(lnk0, n_max, u_widom, u_sat):
    """Input quantities of the K(x) model for the distance to the training set (U_sat -> U_W if undefined)."""
    lnk0, n_max, u_widom, u_sat = (np.atleast_1d(np.asarray(a, float)) for a in (lnk0, n_max, u_widom, u_sat))
    return np.column_stack([lnk0, u_widom, np.log(n_max), np.where(np.isfinite(u_sat), u_sat, u_widom)])


def domain_extended(gas, lnk0, n_max, u_widom, u_sat, geometry, cell_mass):
    o = others(gas)
    usd = {h: np.where(np.isfinite(np.atleast_1d(np.asarray(u_sat[h], float))), np.atleast_1d(np.asarray(u_sat[h], float)),
                       np.atleast_1d(np.asarray(u_widom[h], float))) for h in o}
    cross = np.column_stack([np.atleast_1d(np.asarray(lnk0[h], float)) for h in o]
                            + [np.atleast_1d(np.asarray(u_widom[h], float)) for h in o]
                            + [np.log(np.atleast_1d(np.asarray(n_max[h], float))) for h in o] + [usd[h] for h in o])
    return np.column_stack([domain_kx(lnk0[gas], n_max[gas], u_widom[gas], u_sat[gas]),
                            features_geometry(geometry, cell_mass), cross])


def knn_distance(a, b, k=5, skip_self=False):
    """Mean Euclidean distance of each row of a to its k nearest rows of b."""
    out = np.empty(len(a))
    for s in range(0, len(a), 512):
        d = np.sqrt(((a[s:s + 512, None, :] - b[None, :, :]) ** 2).sum(-1))
        d.sort(axis=1)
        out[s:s + 512] = d[:, 1:k + 1].mean(1) if skip_self else d[:, :k].mean(1)
    return out


# ------------------------------------------------------------------ model files
class _Model:
    def __init__(self, name, gas):
        fname = f"{name.replace('-', '_')}_{gas}.npz"
        with (resources.files("isompd") / "data" / "models" / fname).open("rb") as fh:
            with np.load(fh, allow_pickle=False) as z:
                arrays = {k: z[k] for k in z.files}
        self.name, self.gas = name, gas
        self.meta = json.loads(str(arrays["meta"]))
        self.K = Ensemble.from_arrays(arrays, "K/")
        self.U = Ensemble.from_arrays(arrays, "U/")
        self.S = Ensemble.from_arrays(arrays, "S/") if "S/feature" in arrays else None
        self.Nmax = Ensemble.from_arrays(arrays, "N/") if "N/feature" in arrays else None
        if "domain/train" in arrays:
            self.domain = dict(mean=arrays["domain/mean"], std=arrays["domain/std"],
                               train=arrays["domain/train"].astype(float), ref=self.meta["domain_reference"])
        else:
            self.domain = None

    def distance(self, q):
        """Mean distance to the five nearest training MOFs in the standardized space of the inputs."""
        if self.domain is None:
            return None
        return knn_distance((q - self.domain["mean"]) / self.domain["std"], self.domain["train"])


@lru_cache(maxsize=None)
def load_model(name, gas):
    if name not in MODELS:
        raise ValueError(f"unknown model {name!r}; available: {', '.join(MODELS)}")
    if gas not in GASES:
        raise ValueError(f"no model for {gas!r}; the models were trained for {', '.join(GASES)}")
    return _Model(name, gas)


def model_info(name=None, gas=None):
    """Metadata of the distributed models (training set, inputs, settings)."""
    return {(m, g): load_model(m, g).meta for m in ([name] if name else MODELS) for g in ([gas] if gas else GASES)}


# ------------------------------------------------------------------ prediction
def _assemble(model, gas, Z, lnk0, n_states, u_widom, cell_mass, info, q_domain=None):
    """MPDs from the predicted nodes. n_states: number of macrostates of each MPD."""
    kp = model.K.predict(Z)
    up = model.U.predict(Z)
    sp = model.S.predict(Z) if model.S is not None else None
    dist = model.distance(q_domain) if q_domain is not None else None
    out = []
    for i in range(len(Z)):
        n = int(n_states[i])
        lnpi = core.lnpi_from_lnk_nodes(np.r_[lnk0[i], lnk0[i] + kp[i]], n)
        energy = core.energy_from_nodes(u_widom[i] + up[i], n)
        variance = core.variance_from_nodes(np.exp(sp[i]), n) if sp is not None else None
        inf = dict(info[i])
        if dist is not None:
            ref = model.domain["ref"]
            inf["distance"] = float(dist[i])
            inf["distance_reference"] = ref
            inf["far_from_training_data"] = bool(dist[i] > ref["train_p99"])
            if inf["far_from_training_data"]:
                warnings.warn(f"{gas}: the inputs lie far from the training data (distance {dist[i]:.2f}; 99% of the training "
                              f"MOFs lie within {ref['train_p99']:.2f}). The errors grow with this distance.", ApplicabilityWarning, stacklevel=3)
        out.append(MPD(gas, lnpi, energy, float(cell_mass[i]), variance, model=model.name, info=inf))
    return out


def _gas_arrays(gas, henry, lnk0, u_widom, n_sat, n_max, u_sat, cell_mass, need_saturation=True):
    cell_mass = np.atleast_1d(np.asarray(cell_mass, float))
    if (henry is None) == (lnk0 is None):
        raise ValueError("give either henry (mol/(kg Pa)) or lnk0")
    lnk0 = core.lnk0_from_henry(henry, cell_mass) if lnk0 is None else np.atleast_1d(np.asarray(lnk0, float))
    lnk0 = np.broadcast_to(lnk0, cell_mass.shape).astype(float)
    u_widom = np.broadcast_to(np.atleast_1d(np.asarray(u_widom, float)), cell_mass.shape).astype(float)
    if not need_saturation:
        return lnk0, u_widom, None, None, cell_mass
    if (n_sat is None) == (n_max is None):
        raise ValueError("give either n_sat (molecules per simulation cell) or n_max")
    if n_max is None:
        n_sat = np.broadcast_to(np.atleast_1d(np.asarray(n_sat, float)), cell_mass.shape)
        if np.any(n_sat >= N_SAT_LIMIT):
            warnings.warn(f"{gas}: N_sat >= {N_SAT_LIMIT:.0f} molecules per simulation cell; such structures were not part of "
                          "the data set. Use a smaller simulation cell if the cutoff allows it.", ApplicabilityWarning, stacklevel=3)
        n_max = core.n_max_from_n_sat(n_sat)
        below_one = n_sat < 1.0
    else:
        n_max = np.broadcast_to(np.atleast_1d(np.asarray(n_max)), cell_mass.shape).astype(int)
        below_one = None
    if np.any(n_max < 2):
        raise ValueError("n_max must be at least 2")
    us = np.full(cell_mass.shape, np.nan) if u_sat is None else np.broadcast_to(
        np.atleast_1d(np.asarray([np.nan if v is None else v for v in np.atleast_1d(np.asarray(u_sat, object))], float)), cell_mass.shape).astype(float)
    if below_one is None:
        may_miss = n_max <= 4                       # with n_max given, U_sat may be missing only for the smallest cells
    else:
        us = np.where(below_one, np.nan, us)        # U_sat is not defined below one molecule per cell
        may_miss = below_one
    if np.any(~np.isfinite(us) & ~may_miss):
        raise ValueError(f"{gas}: u_sat is required when the cell holds one molecule or more at saturation. "
                         "Without a saturation simulation, use the model 'kx-geometry'.")
    return lnk0, u_widom, n_max, us, cell_mass


def predict(gas, *, cell_mass, u_widom, henry=None, lnk0=None, n_sat=None, n_max=None, u_sat=None):
    """MPD of one gas in one MOF from the K(x) model (4 inputs).

    Parameters
    ----------
    gas : "CO2", "CH4", or "N2"
    cell_mass : float
        Mass of the framework atoms in one mole of simulation cells, kg/mol
        (molar mass of the unit cell in g/mol times the number of unit cells, divided by 1000).
    u_widom : float
        Adsorption energy at infinite dilution from the Widom insertion at 298 K, in K.
    henry : float
        Henry coefficient at 298 K in mol/(kg Pa). Alternatively give ``lnk0`` = ln(K_H P0 M).
    n_sat : float
        Saturation loading in molecules per simulation cell (GCMC at 273 K and 100 bar).
        Alternatively give ``n_max``, the largest macrostate.
    u_sat : float
        Energy per molecule at saturation in K: (host-adsorbate + adsorbate-adsorbate energy) / <N>
        of the same GCMC simulation. Not needed when the cell holds fewer than one molecule.

    Returns
    -------
    MPD
    """
    lnk0, u_widom, n_max, us, cell_mass = _gas_arrays(gas, henry, lnk0, u_widom, n_sat, n_max, u_sat, cell_mass)
    m = load_model("kx", gas)
    Z = features_kx(lnk0, n_max, u_widom, us)
    info = [dict(lnk0=float(lnk0[i]), u_widom=float(u_widom[i]), n_max=int(n_max[i]), u_sat=float(us[i])) for i in range(len(Z))]
    out = _assemble(m, gas, Z, lnk0, np.maximum(3, n_max + 1), u_widom, cell_mass, info, domain_kx(lnk0, n_max, u_widom, us))
    return out[0] if np.ndim(cell_mass) == 1 and len(out) == 1 else out


def _geometry_array(geometry):
    if isinstance(geometry, dict):
        missing = [k for k in GEOMETRY if k not in geometry]
        if missing:
            raise ValueError(f"geometry lacks {', '.join(missing)}")
        return np.column_stack([np.atleast_1d(np.asarray(geometry[k], float)) for k in GEOMETRY])
    g = np.atleast_2d(np.asarray(geometry, float))
    if g.shape[1] != len(GEOMETRY):
        raise ValueError(f"geometry needs {len(GEOMETRY)} values: {', '.join(GEOMETRY)}")
    return g


def predict_extended(inputs, geometry, cell_mass):
    """MPDs of CO2, CH4, and N2 in one MOF from the extended K(x) model (18 inputs).

    Parameters
    ----------
    inputs : dict
        For each of "CO2", "CH4", "N2" a dict with ``henry`` (or ``lnk0``), ``u_widom``, ``n_sat``
        (or ``n_max``), and ``u_sat``, as for :func:`predict`.
    geometry : dict
        ``pld`` and ``lcd`` in angstrom, ``asa`` (accessible surface area) in m2/g, ``void_fraction``,
        and ``density`` in g/cm3, as tabulated in the CoRE MOF 2024 database.
    cell_mass : float
        kg per mole of simulation cells. The three gases must use the same simulation cell.

    Returns
    -------
    dict of MPD, one per gas
    """
    missing = [g for g in GASES if g not in inputs]
    if missing:
        raise ValueError(f"the extended model needs the inputs of the three gases; missing: {', '.join(missing)}")
    geo = _geometry_array(geometry)
    A = {g: _gas_arrays(g, inputs[g].get("henry"), inputs[g].get("lnk0"), inputs[g]["u_widom"], inputs[g].get("n_sat"),
                        inputs[g].get("n_max"), inputs[g].get("u_sat"), cell_mass) for g in GASES}
    lnk0 = {g: A[g][0] for g in GASES}
    uw = {g: A[g][1] for g in GASES}
    nmax = {g: A[g][2] for g in GASES}
    us = {g: A[g][3] for g in GASES}
    cm = A["CO2"][4]
    out = {}
    for g in GASES:
        m = load_model("kx-extended", g)
        Z = features_extended(g, lnk0, nmax, uw, us, geo, cm)
        info = [dict(lnk0=float(lnk0[g][i]), u_widom=float(uw[g][i]), n_max=int(nmax[g][i]), u_sat=float(us[g][i])) for i in range(len(Z))]
        r = _assemble(m, g, Z, lnk0[g], np.maximum(3, nmax[g] + 1), uw[g], cm, info, domain_extended(g, lnk0, nmax, uw, us, geo, cm))
        out[g] = r[0] if len(r) == 1 else r
    return out


def predict_widom_only(gas, *, cell_mass, u_widom, geometry, henry=None, lnk0=None):
    """MPD of one gas in one MOF without a saturation simulation (model ``kx-geometry``, 8 inputs).

    The saturation loading is predicted from the geometric descriptors, the cell mass, the Henry
    coefficient, and the Widom energy. The errors are about twice those of :func:`predict`.
    """
    lnk0, u_widom, _, _, cell_mass = _gas_arrays(gas, henry, lnk0, u_widom, None, None, None, cell_mass, need_saturation=False)
    geo = _geometry_array(geometry)
    m = load_model("kx-geometry", gas)
    n_est = np.exp(m.Nmax.predict(features_nmax(geo, cell_mass, lnk0, u_widom))[:, 0])
    Z = features_kx(lnk0, n_est, u_widom)
    n_states = np.maximum(3, np.rint(n_est).astype(int) + 1)
    info = [dict(lnk0=float(lnk0[i]), u_widom=float(u_widom[i]), n_max_predicted=float(n_est[i])) for i in range(len(Z))]
    out = _assemble(m, gas, Z, lnk0, n_states, u_widom, cell_mass, info)
    return out[0] if len(out) == 1 else out
