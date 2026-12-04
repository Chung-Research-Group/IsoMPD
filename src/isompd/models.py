"""The trained models: from the inexpensive inputs of a MOF to its MPD.

Three models are distributed, each trained separately for CO2, CH4, and N2:

``kx``
    The K(x) model. Inputs for one gas: the Henry coefficient and the adsorption energy at infinite
    dilution from a Widom insertion, and the saturation loading and the energy per molecule at
    saturation from one GCMC simulation (4 inputs).
``kx-extended``
    The extended K(x) model. The four inputs of each of the three gases and five geometric
    descriptors (17 inputs). It needs the simulations of the three gases.
``widom-only``
    The Widom-only model. The Henry coefficients and Widom energies of the three gases and five
    geometric descriptors (11 inputs); no saturation simulation is needed. A first stage predicts
    the saturation loading and the saturation energy of each gas, and the K(x) regressors take the
    predicted values. Less accurate; meant for a first ranking.

K(0) and N_max are quantities of the simulation cell. They enter the regressors per mass of the cell,
ln[K(0)/M] and ln(N_max/M), so that no input of a model depends on the size of the simulation cell.
The molar mass of the simulation cell, M, is needed only to convert between the Henry coefficient and K(0) and between molecules
per cell and mol/kg.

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

MODELS = ("kx", "kx-extended", "widom-only")
MODEL_SETS = ("full", "article")   # full: trained on all 2,064 MOFs of the data set (for use); article: trained on the 1,470 training MOFs (results of the article)
DEFAULT_MODEL_SET = "full"
GEOMETRY = ("pld", "lcd", "asa", "void_fraction", "density")
GAS_INPUTS = ("henry", "u_widom", "n_sat", "u_sat")
N_SAT_LIMIT = 200.0     # structures with a larger saturation loading were not part of the data set


class ApplicabilityWarning(UserWarning):
    """The inputs lie outside the range in which the model was tested."""


def others(gas):
    """The two other gases, in the order used for the inputs of the extended model."""
    return [g for g in GASES if g != gas]


def _a(x):
    return np.atleast_1d(np.asarray(x, float))


# ------------------------------------------------------------------ input vectors (shared with training)
def features_kx(lnk0, n_max, u_widom, cell_mass, u_sat=None):
    """Inputs of the K(x) regressors: ln[K(0)/M], ln(N_max/M), ln K(0) - ln N_max, U_W and, if given, U_sat.

    lnk0 and n_max are the values of the simulation cell; M is the molar mass of the simulation cell in kg/mol.
    """
    lnk0, n_max, u_widom, lnm = _a(lnk0), _a(n_max), _a(u_widom), np.log(_a(cell_mass))
    lnn = np.log(n_max)
    cols = [lnk0 - lnm, lnn - lnm, lnk0 - lnn, u_widom]
    if u_sat is not None:
        cols.append(_a(u_sat))
    return np.column_stack(cols)


def features_extended(gas, lnk0, n_max, u_widom, u_sat, geometry, cell_mass):
    """Inputs of the extended model. lnk0, n_max, u_widom, u_sat: dicts with one array per gas."""
    o = others(gas)
    lnm = np.log(_a(cell_mass))
    cross = np.column_stack([_a(lnk0[h]) - lnm for h in o] + [_a(u_widom[h]) for h in o]
                            + [np.log(_a(n_max[h])) - lnm for h in o] + [_a(u_sat[h]) for h in o])
    return np.column_stack([features_kx(lnk0[gas], n_max[gas], u_widom[gas], cell_mass, u_sat[gas]),
                            np.atleast_2d(np.asarray(geometry, float)), cross])


def ln_pore_volume(geometry):
    """ln of the pore volume per mass, ln(void fraction / density)."""
    geometry = np.atleast_2d(np.asarray(geometry, float))
    return np.log(geometry[:, GEOMETRY.index("void_fraction")]) - np.log(geometry[:, GEOMETRY.index("density")])


def ln_pore_volume_cell(geometry, cell_mass):
    """ln of the pore volume of the simulation cell, up to a constant: ln(void fraction) + ln M - ln(density).

    The order of the operations is that of the training code of the article. The Widom-only model was trained
    on numbers computed in this order, and the packaged model reproduces the article to the last bit only with it.
    """
    geometry = np.atleast_2d(np.asarray(geometry, float))
    return np.log(geometry[:, GEOMETRY.index("void_fraction")]) + np.log(_a(cell_mass)) - np.log(geometry[:, GEOMETRY.index("density")])


def features_saturation(geometry, cell_mass, lnk0, u_widom):
    """Inputs of the first stage of the Widom-only model, which predicts N_max of the three gases:
    the geometric descriptors, ln of the pore volume per mass, and ln[K(0)/M] and U_W of the three gases.
    The regressor of the saturation energy takes these inputs and the predicted ln(N_max / pore volume)."""
    lnm = np.log(_a(cell_mass))
    return np.column_stack([np.atleast_2d(np.asarray(geometry, float)), ln_pore_volume(geometry)]
                           + [_a(lnk0[h]) - lnm for h in GASES] + [_a(u_widom[h]) for h in GASES])


def features_widom_only(gas, lnk0, ln_n_max, u_widom, u_sat, geometry, cell_mass):
    """Inputs of the K(x) regressors of the Widom-only model. ln_n_max and u_sat: predicted values (dicts)."""
    o = others(gas)
    lnm = np.log(_a(cell_mass))
    cross = np.column_stack([_a(lnk0[h]) - lnm for h in o] + [_a(u_widom[h]) for h in o]
                            + [_a(ln_n_max[h]) - lnm for h in o] + [_a(u_sat[h]) for h in o])
    own = np.column_stack([_a(lnk0[gas]) - lnm, _a(ln_n_max[gas]) - lnm, _a(lnk0[gas]) - _a(ln_n_max[gas]), _a(u_widom[gas]), _a(u_sat[gas])])
    return np.column_stack([own, np.atleast_2d(np.asarray(geometry, float)), ln_pore_volume_cell(geometry, cell_mass) - lnm, cross])


def domain_kx(lnk0, n_max, u_widom, u_sat, cell_mass):
    """Input quantities of the K(x) model for the distance to the training set (U_sat -> U_W if undefined)."""
    lnk0, n_max, u_widom, u_sat, lnm = _a(lnk0), _a(n_max), _a(u_widom), _a(u_sat), np.log(_a(cell_mass))
    return np.column_stack([lnk0 - lnm, u_widom, np.log(n_max) - lnm, np.where(np.isfinite(u_sat), u_sat, u_widom)])


def domain_extended(gas, lnk0, n_max, u_widom, u_sat, geometry, cell_mass):
    o = others(gas)
    lnm = np.log(_a(cell_mass))
    usd = {h: np.where(np.isfinite(_a(u_sat[h])), _a(u_sat[h]), _a(u_widom[h])) for h in o}
    cross = np.column_stack([_a(lnk0[h]) - lnm for h in o] + [_a(u_widom[h]) for h in o]
                            + [np.log(_a(n_max[h])) - lnm for h in o] + [usd[h] for h in o])
    return np.column_stack([domain_kx(lnk0[gas], n_max[gas], u_widom[gas], u_sat[gas], cell_mass),
                            np.atleast_2d(np.asarray(geometry, float)), cross])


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
    def __init__(self, name, gas, model_set=DEFAULT_MODEL_SET):
        fname = f"{name.replace('-', '_')}_{gas}.npz"
        with (resources.files("isompd") / "data" / "models" / model_set / fname).open("rb") as fh:
            with np.load(fh, allow_pickle=False) as z:
                arrays = {k: z[k] for k in z.files}
        self.name, self.gas, self.model_set = name, gas, model_set
        self.meta = json.loads(str(arrays["meta"]))
        self.K = Ensemble.from_arrays(arrays, "K/")
        self.U = Ensemble.from_arrays(arrays, "U/")
        self.S = Ensemble.from_arrays(arrays, "S/") if "S/feature" in arrays else None
        # first stage of the Widom-only model: ln(N_max / pore volume) and U_sat - U_W of this gas
        self.Nsat = Ensemble.from_arrays(arrays, "N/") if "N/feature" in arrays else None
        self.Usat = Ensemble.from_arrays(arrays, "W/") if "W/feature" in arrays else None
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
def load_model(name, gas, model_set=DEFAULT_MODEL_SET):
    if model_set not in MODEL_SETS:
        raise ValueError(f"unknown model set {model_set!r}; available: {', '.join(MODEL_SETS)}")
    if name not in MODELS:
        raise ValueError(f"unknown model {name!r}; available: {', '.join(MODELS)}")
    if gas not in GASES:
        raise ValueError(f"no model for {gas!r}; the models were trained for {', '.join(GASES)}")
    return _Model(name, gas, model_set)


def model_info(name=None, gas=None, model_set=DEFAULT_MODEL_SET):
    """Metadata of the distributed models (training set, inputs, settings)."""
    return {(m, g): load_model(m, g, model_set).meta for m in ([name] if name else MODELS) for g in ([gas] if gas else GASES)}


# ------------------------------------------------------------------ prediction
def _assemble(model, gas, Z, lnk0, n_states, u_widom, cell_mass, info, q_domain=None):
    """MPDs from the values predicted at the grid points. n_states: number of macrostates of each MPD."""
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
    if np.any(~(cell_mass > 0)):
        raise ValueError("cell_mass must be positive (kg per mole of simulation cells)")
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
                         "Without a saturation simulation, use the model 'widom-only'.")
    return lnk0, u_widom, n_max, us, cell_mass


def predict(gas, *, cell_mass, u_widom, henry=None, lnk0=None, n_sat=None, n_max=None, u_sat=None, model_set=DEFAULT_MODEL_SET):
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
        Alternatively give ``n_max``, the maximum macrostate.
    u_sat : float
        Energy per molecule at saturation in K: (host-adsorbate + adsorbate-adsorbate energy) / <N>
        of the same GCMC simulation. Not needed when the cell holds fewer than one molecule.
    model_set : "full" (default) or "article"
        "full": models trained on all 2,064 MOFs of the data set. "article": models trained on the 1,470
        training MOFs, which give the test-set results of the article.

    Returns
    -------
    MPD
    """
    lnk0, u_widom, n_max, us, cell_mass = _gas_arrays(gas, henry, lnk0, u_widom, n_sat, n_max, u_sat, cell_mass)
    m = load_model("kx", gas, model_set)
    Z = features_kx(lnk0, n_max, u_widom, cell_mass, us)
    info = [dict(lnk0=float(lnk0[i]), u_widom=float(u_widom[i]), n_max=int(n_max[i]), u_sat=float(us[i])) for i in range(len(Z))]
    out = _assemble(m, gas, Z, lnk0, np.maximum(3, n_max + 1), u_widom, cell_mass, info, domain_kx(lnk0, n_max, u_widom, us, cell_mass))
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


def predict_extended(inputs, geometry, cell_mass, model_set=DEFAULT_MODEL_SET):
    """MPDs of CO2, CH4, and N2 in one MOF from the extended K(x) model (17 inputs).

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
    model_set : "full" (default) or "article", as for :func:`predict`.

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
        m = load_model("kx-extended", g, model_set)
        Z = features_extended(g, lnk0, nmax, uw, us, geo, cm)
        info = [dict(lnk0=float(lnk0[g][i]), u_widom=float(uw[g][i]), n_max=int(nmax[g][i]), u_sat=float(us[g][i])) for i in range(len(Z))]
        r = _assemble(m, g, Z, lnk0[g], np.maximum(3, nmax[g] + 1), uw[g], cm, info, domain_extended(g, lnk0, nmax, uw, us, geo, cm))
        out[g] = r[0] if len(r) == 1 else r
    return out


def predict_saturation(lnk0, u_widom, geometry, cell_mass, model_set=DEFAULT_MODEL_SET):
    """First stage of the Widom-only model: predicted ln N_max (per simulation cell) and U_sat of the three gases.

    lnk0, u_widom: dicts with one array per gas. Returns two dicts with one array per gas.
    """
    cm = _a(cell_mass)
    F = features_saturation(geometry, cm, lnk0, u_widom)
    lnvp = ln_pore_volume_cell(geometry, cm)
    ln_n, us = {}, {}
    for g in GASES:
        m = load_model("widom-only", g, model_set)
        ln_n[g] = m.Nsat.predict(F)[:, 0] + lnvp                       # the regressor returns ln(N_max / pore volume of the cell)
        us[g] = m.Usat.predict(np.column_stack([F, ln_n[g] - lnvp]))[:, 0] + _a(u_widom[g])
    return ln_n, us


def predict_widom_only(inputs, geometry, cell_mass, model_set=DEFAULT_MODEL_SET):
    """MPDs of CO2, CH4, and N2 in one MOF without a saturation simulation (model ``widom-only``, 11 inputs).

    Parameters
    ----------
    inputs : dict
        For each of "CO2", "CH4", "N2" a dict with ``henry`` (or ``lnk0``) and ``u_widom``.
    geometry : dict
        The five geometric descriptors, as for :func:`predict_extended`.
    cell_mass : float
        kg per mole of simulation cells (the cell of the Widom insertions).
    model_set : "full" (default) or "article", as for :func:`predict`.

    The saturation loading and the saturation energy of each gas are predicted from the Widom results
    of the three gases and the geometric descriptors; ``mpd.info`` reports the predicted values.

    Returns
    -------
    dict of MPD, one per gas
    """
    missing = [g for g in GASES if g not in inputs]
    if missing:
        raise ValueError(f"the Widom-only model needs the Widom results of the three gases; missing: {', '.join(missing)}")
    geo = _geometry_array(geometry)
    if np.any(~(geo[:, GEOMETRY.index("void_fraction")] > 0)) or np.any(~(geo[:, GEOMETRY.index("density")] > 0)):
        raise ValueError("the Widom-only model needs a positive void fraction and density")
    A = {g: _gas_arrays(g, inputs[g].get("henry"), inputs[g].get("lnk0"), inputs[g]["u_widom"], None, None, None, cell_mass, need_saturation=False)
         for g in GASES}
    lnk0 = {g: A[g][0] for g in GASES}
    uw = {g: A[g][1] for g in GASES}
    cm = A["CO2"][4]
    ln_n, us = predict_saturation(lnk0, uw, geo, cm, model_set)
    out = {}
    for g in GASES:
        m = load_model("widom-only", g, model_set)
        Z = features_widom_only(g, lnk0, ln_n, uw, us, geo, cm)
        n_est = np.exp(ln_n[g])
        n_states = np.maximum(3, np.rint(n_est).astype(int) + 1)
        info = [dict(lnk0=float(lnk0[g][i]), u_widom=float(uw[g][i]), n_max_predicted=float(n_est[i]), u_sat_predicted=float(us[g][i])) for i in range(len(Z))]
        r = _assemble(m, g, Z, lnk0[g], n_states, uw[g], cm, info)
        out[g] = r[0] if len(r) == 1 else r
    return out
