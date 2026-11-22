"""Write the benchmark files of examples/benchmark from the data record of the article.

usage: python training/make_benchmark.py --data-root DATA --out examples/benchmark

test_set_inputs.csv      inputs of the 201 test MOFs evaluated in the article (none was used for training)
test_set_reference.npz   isotherms of their reference (TMMC) MPDs at 250, 298, and 350 K, 47 pressures
                         from 0.05 to 100 bar, in molecules per simulation cell
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np

from isompd import core
from train import GEO_COLUMNS, load

# five test structures that the article does not evaluate
EXCLUDED = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}
TEMPERATURES = (250.0, 298.0, 350.0)
PRESSURES = np.geomspace(1e-5, 100.0, 100)
PRESSURES = PRESSURES[PRESSURES >= 0.05 * (1 - 1e-9)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-root", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    D = a.data_root
    L = load(D)
    group = {r["coreid"]: r["group_id"] for r in csv.DictReader(open(D / "metadata/split_assignment.csv"))}
    ids = L["CO2"]["ids"]
    test = [i for i in range(len(ids)) if L["CO2"]["split"][i] == "test" and ids[i] not in EXCLUDED]
    a.out.mkdir(parents=True, exist_ok=True)
    with open(a.out / "test_set_inputs.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["name", "group", "cell_mass", "pld", "lcd", "asa", "void_fraction", "density"]
                   + [f"{g}_{k}" for g in core.GASES for k in ("henry", "u_widom", "n_max", "u_sat")])
        for i in test:
            cm = L["CO2"]["cell_mass"][i]
            row = [ids[i], group[ids[i]], repr(float(cm))] + [repr(float(v)) for v in L["CO2"]["geometry"][i]]
            for g in core.GASES:
                d = L[g]
                us = d["u_sat"][i]
                row += [repr(float(np.exp(d["lnk0"][i]) / (core.P0_PA * cm))), repr(float(d["u_widom"][i])), int(d["n_max"][i]), "" if not np.isfinite(us) else repr(float(us))]
            w.writerow(row)
    out = dict(names=np.array([ids[i] for i in test]), pressures_bar=PRESSURES, temperatures_K=np.array(TEMPERATURES))
    for g in core.GASES:
        lnpi = np.load(D / "ml_package/data" / g / "mpd_values.npz")["lnpi"]
        en = np.load(D / f"ml_package/data/reweighting_energy_{g}.npz")["energy_K"]
        q = np.empty((len(test), len(TEMPERATURES), len(PRESSURES)))
        for k, i in enumerate(test):
            n = L[g]["n"][i]
            ref = core.MPD(g, lnpi[i, :n], en[i, :n] - en[i, 0], L[g]["cell_mass"][i])
            for t, T in enumerate(TEMPERATURES):
                q[k, t] = ref.loading(T, PRESSURES)
        out[f"loading_{g}"] = q
    np.savez_compressed(a.out / "test_set_reference.npz", **out)
    print(len(test), "test MOFs,", len(set(group[ids[i]] for i in test)), "parent groups")


if __name__ == "__main__":
    main()
