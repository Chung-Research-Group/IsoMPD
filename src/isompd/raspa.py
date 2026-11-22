"""Read the inputs of the models from RASPA 2 output files.

``read_saturation`` was checked against an output file of the data set of the article. In
``read_widom``, the line of the Henry coefficient has the format found in those output files; the
line of the adsorption energy follows the RASPA 2 source code and was not checked against an output
file of a Widom run. Both functions raise an error if a value is not found.
"""
from __future__ import annotations

import re

GAS_NAMES = {"CO2": "CO2", "methane": "CH4", "CH4": "CH4", "N2": "N2"}
_NUM = r"([-+]?\d+\.?\d*(?:[eE][-+]?\d+)?)"


def _read(path):
    with open(path, errors="replace") as fh:
        return fh.read()


def _cell_mass(text):
    m = re.findall(r"^Framework Mass:\s+" + _NUM + r"\s+\[g/mol\]", text, re.M)
    if not m:
        raise ValueError("framework mass not found")
    return float(m[-1]) / 1000.0


def _block_average(text, title):
    """The line 'Average <value>' of the last block with this title."""
    i = text.rfind("\n" + title)
    if i < 0:
        raise ValueError(f"block {title!r} not found")
    m = re.search(r"^\s+Average\s+" + _NUM, text[i:], re.M)
    if not m:
        raise ValueError(f"average of block {title!r} not found")
    return float(m.group(1))


def read_saturation(path):
    """Saturation loading and energy per molecule from the output of a single-component GCMC run.

    Returns a dict with ``gas``, ``n_sat`` (molecules per simulation cell), ``u_sat`` (K; None if the
    cell holds fewer than one molecule), and ``cell_mass`` (kg per mole of simulation cells).
    """
    text = _read(path)
    if "Simulation finished" not in text:
        raise ValueError(f"{path}: the simulation did not finish")
    comp = re.findall(r"^Component \d+ \[(\S+)\]", text, re.M)
    if len(set(comp)) != 1:
        raise ValueError(f"{path}: expected one component, found {sorted(set(comp))}")
    m = re.findall(r"^\s+Average loading absolute\s+" + _NUM + r"\s+\+/-", text, re.M)
    if not m:
        raise ValueError(f"{path}: average loading not found")
    n_sat = float(m[-1])
    u = _block_average(text, "Average Host-Adsorbate energy:") + _block_average(text, "Average Adsorbate-Adsorbate energy:")
    return dict(gas=GAS_NAMES.get(comp[0], comp[0]), n_sat=n_sat, u_sat=u / n_sat if n_sat >= 1.0 else None, cell_mass=_cell_mass(text))


def read_widom(path):
    """Henry coefficients and adsorption energies from the output of a Widom insertion run.

    Returns {gas: dict(henry, henry_error, u_widom, cell_mass)} with the Henry coefficient in
    mol/(kg Pa) and the adsorption energy at infinite dilution, <U_gh>_1 - <U_h>_0, in K.
    """
    text = _read(path)
    if "Simulation finished" not in text:
        raise ValueError(f"{path}: the simulation did not finish")
    cm = _cell_mass(text)
    henry = re.findall(r"^\s+\[(\S+)\] Average Henry coefficient:\s+" + _NUM + r"\s+\+/-\s+" + _NUM + r"\s+\[mol/kg/Pa\]", text, re.M)
    energy = dict((n, float(v)) for n, v in re.findall(r"^\s+\[(\S+)\] Average\s+<U_gh>_1-<U_h>_0:\s+" + _NUM + r"\s+\+/-\s+\S+\s+\[K\]", text, re.M))
    if not henry:
        raise ValueError(f"{path}: Henry coefficient not found")
    out = {}
    for name, k, err in henry:
        if float(k) <= 0:
            raise ValueError(f"{path}: the Henry coefficient of {name} is not positive; was this a Widom run?")
        if name not in energy:
            raise ValueError(f"{path}: adsorption energy of {name} not found")
        out[GAS_NAMES.get(name, name)] = dict(henry=float(k), henry_error=float(err), u_widom=energy[name], cell_mass=cm)
    return out
