"""Write a fitted extended Langmuir model as input for process simulators.

Formats
-------
json     all parameters in SI units with the equations (neutral format)
aspen    isotherm parameters IP1, IP2, ... of Aspen Adsorption in its base units (kmol/kg, bar, K)
gproms   parameter values and the equilibrium equations in the gPROMS language
matlab   a MATLAB script that defines a struct with the parameters and function handles

The dual-site parameters for Aspen Adsorption follow the form Dual-Site Langmuir 2 of Aspen Adsorption V14
(eight parameters per component). For one MOF, these parameters were entered in Aspen Adsorption V14, and
the mixture loadings agreed with those of the fitted model. The single-site form and the gPROMS file were
not tested: compare the stated equation with the documentation of your version before use. Each file
states the equation that its numbers belong to.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

from . import __version__
from .fit import R_GAS, ExtendedLangmuir

FORMATS = ("json", "aspen", "gproms", "matlab")
_SUFFIX = {"json": ".json", "aspen": "_aspen.txt", "gproms": "_gproms.txt", "matlab": ".m"}


def safe_name(name):
    """A file-name and MATLAB-safe version of a structure name."""
    s = re.sub(r"[^0-9A-Za-z]+", "_", str(name)).strip("_") or "mof"
    return s if s[0].isalpha() else "mof_" + s


def _header(model, name, comment):
    i = model.info
    lines = [f"IsoMPD {__version__}: extended Langmuir model fitted to the isotherms of predicted MPDs",
             f"structure: {name}" if name else None,
             f"sites: {model.n_sites}; gases: {', '.join(model.gases)}; reference temperature of the fit: {model.T_ref:g} K",
             (f"fit: weighting {i['weighting']}, isotherms at {', '.join(format(t, 'g') for t in i['temperatures_K'])} K, "
              f"{i['n_pressures']} pressures from {i['pressure_range_bar'][0]:g} to {i['pressure_range_bar'][1]:g} bar") if i else None,
             ("median deviation of the fit from the isotherms (%): " + ", ".join(f"{g} {i['fit'][g]['median_deviation_pct']:.1f}" for g in model.gases)) if i else None]
    return "\n".join(comment + " " + s for s in lines if s) + "\n"


# ------------------------------------------------------------------ Aspen Adsorption
def aspen_parameters(model):
    """Isotherm parameters of Aspen Adsorption (base units kmol/kg, bar, K) for a fitted model.

    Returns a dict with ``form`` (name of the isotherm form), ``columns``, and ``IP`` (gas -> list).

    Two sites, "Dual-Site Langmuir 2" of Aspen Adsorption V14 (eight parameters per component):
        w_i = q1 b1_i P_i / (1 + sum_k b1_k P_k) + q2 b2_i P_i / (1 + sum_k b2_k P_k)
        q1 = IP1 and q2 = IP5 (temperature coefficients IP2 = IP6 = 0), b1_i = IP3_i exp(IP4_i/Ts), b2_i = IP7_i exp(IP8_i/Ts)
    One site, "Extended Langmuir 2":
        w_i = IP1_i exp(IP2_i/Ts) P_i / (1 + sum_k IP3_k exp(IP4_k/Ts) P_k)
    """
    out = {}
    for g in model.gases:
        b0 = model.b0(g) * 1e5                      # 1/bar
        e = -model.dH[g] / R_GAS                    # K
        qs = model.qs / 1000.0                      # kmol/kg
        if model.n_sites == 2:
            out[g] = [qs[0], 0.0, b0[0], e, qs[1], 0.0, b0[1], e]
        else:
            out[g] = [qs[0] * b0[0], e, b0[0], e]
    if model.n_sites == 2:
        return dict(form="Dual-Site Langmuir 2", IP=out,
                    columns=["IP1 [kmol/kg]", "IP2 [kmol/kg/K]", "IP3 [1/bar]", "IP4 [K]",
                             "IP5 [kmol/kg]", "IP6 [kmol/kg/K]", "IP7 [1/bar]", "IP8 [K]"],
                    equation=["w_i = q1 b1_i P_i / (1 + sum_k b1_k P_k) + q2 b2_i P_i / (1 + sum_k b2_k P_k)",
                              "q1 = IP1, q2 = IP5 (IP2 = IP6 = 0: saturation capacities independent of temperature)",
                              "b1_i = IP3_i exp(IP4_i/Ts), b2_i = IP7_i exp(IP8_i/Ts)"])
    return dict(form="Extended Langmuir 2", IP=out, columns=["IP1 [kmol/kg/bar]", "IP2 [K]", "IP3 [1/bar]", "IP4 [K]"],
                equation=["w_i = IP1_i exp(IP2_i/Ts) P_i / (1 + sum_k IP3_k exp(IP4_k/Ts) P_k)"])


def aspen_text(model, name=""):
    a = aspen_parameters(model)
    s = _header(model, name, "#")
    s += "#\n# Aspen Adsorption, gas isotherm. Isotherm form assumed: " + a["form"] + "; isotherm dependency: partial pressure\n"
    s += "".join("#   " + e + "\n" for e in a["equation"])
    s += "#   w: loading in kmol/kg; P: partial pressure in bar; Ts: temperature of the solid in K\n"
    s += "#   P is the fugacity of an ideal gas (fugacity coefficient one); w is the absolute loading\n"
    if model.n_sites == 2:
        s += "# Entered and checked in Aspen Adsorption V14 for one MOF. Other versions: compare the form with their help.\n"
    else:
        s += "# The form is that of the Aspen Adsim reference guide; not tested. Compare it with the help of your version before use.\n"
    s += "#\ncomponent," + ",".join(a["columns"]) + "\n"
    for g in model.gases:
        s += g + "," + ",".join(f"{v:.8e}" for v in a["IP"][g]) + "\n"
    s += "#\n# Heat of adsorption for the energy balance (constant), kJ/mol (numerically equal to MJ/kmol)\ncomponent,dH [kJ/mol]\n"
    for g in model.gases:
        s += f"{g},{model.dH[g] / 1e3:.6f}\n"
    return s


# ------------------------------------------------------------------ gPROMS
def gproms_text(model, name=""):
    n = len(model.gases)
    f = lambda v: f"{v:.8e}"
    s = _header(model, name, "#")
    s += ("#\n# gPROMS language. Equilibrium loadings q_eq(i) in mol/kg from the temperature T in K and the partial\n"
          "# pressures p(i) in Pa (fugacities of an ideal gas; absolute loadings). Adapt the names to your model; the text was not run in gPROMS.\n"
          "# The adsorption library of gPROMS has a dual-site Langmuir isotherm. Its parameter definition was not\n"
          "# available when this file format was written: check its definition and units before you enter the values.\n"
          "# Components: " + ", ".join(f"{i + 1} = {g}" for i, g in enumerate(model.gases)) + "\n#\n")
    s += ("PARAMETER\n"
          "    NoComp      AS INTEGER\n"
          "    NoSite      AS INTEGER\n"
          "    R_gas       AS REAL                                # J/(mol K)\n"
          "    T_ref       AS REAL                                # K\n"
          "    q_sat       AS ARRAY(NoSite) OF REAL               # mol/kg\n"
          "    b_ref       AS ARRAY(NoComp, NoSite) OF REAL       # 1/Pa at T_ref\n"
          "    dH_ads      AS ARRAY(NoComp) OF REAL               # J/mol\n\n"
          "SET\n"
          f"    NoComp := {n} ;\n    NoSite := 2 ;\n    R_gas  := {R_GAS} ;\n    T_ref  := {model.T_ref:g} ;\n"
          f"    q_sat  := [ {f(model.qs[0])}, {f(model.qs[1])} ] ;\n")
    for i, g in enumerate(model.gases):
        s += f"    b_ref({i + 1},) := [ {f(model.b_ref[g][0])}, {f(model.b_ref[g][1])} ] ;    # {g}\n"
    s += "    dH_ads := [ " + ", ".join(f(model.dH[g]) for g in model.gases) + " ] ;\n\n"
    s += ("# b(i,k): affinity of component i on site k at T, 1/Pa (declare b, p, q_eq and T as variables of your model)\n"
          "EQUATION\n"
          "    FOR i := 1 TO NoComp DO\n"
          "        FOR k := 1 TO NoSite DO\n"
          "            b(i,k) = b_ref(i,k) * EXP( -dH_ads(i) / R_gas * (1/T - 1/T_ref) ) ;\n"
          "        END\n"
          "        q_eq(i) = q_sat(1) * b(i,1) * p(i) / (1 + SIGMA(b(,1) * p))\n"
          "                + q_sat(2) * b(i,2) * p(i) / (1 + SIGMA(b(,2) * p)) ;\n"
          "    END\n\n")
    s += "# The same affinities as b(T) = b0 exp(-dH_ads / (R_gas T)); b0 in 1/Pa:\n"
    for i, g in enumerate(model.gases):
        b0 = model.b0(g)
        s += f"#   {g}: b0 = [ {f(b0[0])}, {f(b0[1])} ]\n"
    return s


# ------------------------------------------------------------------ MATLAB
def matlab_text(model, name=""):
    f = lambda v: f"{v:.10e}"
    var = "iso"
    s = _header(model, name, "%")
    s += ("%\n% q_i = sum_k qs(k) b(i,k) p_i / (1 + sum_j b(j,k) p_j),  b(i,k) = b_ref(i,k) exp(-dH(i)/R (1/T - 1/T_ref))\n"
          "% loadings in mol/kg (absolute), partial pressures in Pa (fugacities of an ideal gas), T in K, dH in J/mol (negative)\n")
    s += f"{var} = struct();\n{var}.name = '{name}';\n{var}.gases = {{{', '.join(repr(g) for g in model.gases)}}};\n"
    s += f"{var}.n_sites = {model.n_sites};\n{var}.R = {R_GAS};\n{var}.T_ref = {model.T_ref:g};\n"
    s += f"{var}.qs = [{f(model.qs[0])}, {f(model.qs[1])}];                 % mol/kg, one value per site\n"
    s += f"{var}.b_ref = [" + "; ...\n             ".join(f"{f(model.b_ref[g][0])}, {f(model.b_ref[g][1])}" for g in model.gases) + "];   % 1/Pa at T_ref, one row per gas\n"
    s += f"{var}.dH = [" + "; ".join(f(model.dH[g]) for g in model.gases) + "];            % J/mol, one value per gas\n"
    s += (f"{var}.b = @(T) {var}.b_ref .* exp(-{var}.dH ./ {var}.R .* (1 ./ T - 1 / {var}.T_ref));    % affinities at T, gases x sites\n"
          f"% loadings (column, mol/kg) of the mixture with partial pressures p (column, Pa, one entry per gas) at T\n"
          f"{var}.q = @(p, T) sum(({var}.b(T) .* p(:)) .* {var}.qs ./ (1 + sum({var}.b(T) .* p(:), 1)), 2);\n")
    return s


# ------------------------------------------------------------------ JSON
def json_text(model, name=""):
    d = model.to_dict()
    d["structure"] = name
    d["isompd_version"] = __version__
    a = aspen_parameters(model)
    d["aspen_adsorption"] = dict(form=a["form"], columns=a["columns"], IP={g: [float(v) for v in a["IP"][g]] for g in model.gases},
                                 equation=a["equation"], units="w in kmol/kg, P in bar, Ts in K")
    return json.dumps(d, indent=1)


_WRITERS = {"json": json_text, "aspen": aspen_text, "gproms": gproms_text, "matlab": matlab_text}


def write(model, directory, name="mof", formats=FORMATS):
    """Write the model in the given formats. Returns the paths of the files."""
    if not isinstance(model, ExtendedLangmuir):
        raise TypeError("model must be an ExtendedLangmuir object (isompd.fit.fit_extended_langmuir)")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    paths = []
    for fmt in formats:
        if fmt not in _WRITERS:
            raise ValueError(f"unknown format {fmt!r}; available: {', '.join(FORMATS)}")
        p = directory / (safe_name(name) + _SUFFIX[fmt])
        p.write_text(_WRITERS[fmt](model, name))
        paths.append(p)
    return paths
