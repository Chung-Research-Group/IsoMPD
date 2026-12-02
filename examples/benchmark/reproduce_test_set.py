"""Reproduce the test-set errors of the article with the packaged models of the article.

usage: python examples/benchmark/reproduce_test_set.py

For the 201 test MOFs (165 clusters of related structures), the script predicts the MPDs with the three models
(model set "article") and with the Langmuir model. It reweights the MPDs to 250, 298, and 350 K. It compares
their isotherms between 0.05 and 100 bar with those of the reference (TMMC) MPDs. The error of a MOF is the
root-mean-square relative error (RMSRE). The table gives the median over the clusters of the mean error of each
cluster, as in the article. The exit status is 1 if a value at 298 K differs from Table 1 of the article by
0.06 percentage points or more.
"""
from __future__ import annotations

import collections
import csv
import sys
import warnings
from pathlib import Path

import numpy as np

import isompd
from isompd import cli, core

HERE = Path(__file__).resolve().parent
# Median RMSRE (%) at 298 K in Table 1 of the article: CO2, CH4, N2
ARTICLE_298 = {"kx": (6.9, 5.6, 2.6), "kx-extended": (5.7, 4.9, 2.2), "widom-only": (10.1, 9.3, 5.1), "langmuir": (17.3, 12.5, 6.8)}


def main():
    rows = cli.read_inputs(HERE / "test_set_inputs.csv")
    ref = np.load(HERE / "test_set_reference.npz")
    assert [r["name"] for r in rows] == [str(x) for x in ref["names"]]
    P, TS = ref["pressures_bar"], ref["temperatures_K"]
    groups = [r["group"] for r in rows]
    warnings.simplefilter("ignore", isompd.ApplicabilityWarning)
    pred = {m: cli.predict_table(rows, m, model_set="article") for m in isompd.MODELS}   # the models trained on the 1,470 training MOFs
    pred["langmuir"] = {g: [core.langmuir_mpd(g, p.info["lnk0"], p.info["n_max"], p.info["u_widom"], p.cell_mass) for p in pred["kx"][g]] for g in core.GASES}
    table = {}
    for model, res in pred.items():
        for gi, g in enumerate(core.GASES):
            for t, T in enumerate(TS):
                err = collections.defaultdict(list)
                for k, mpd in enumerate(res[g]):
                    err[groups[k]].append(core.rmsre(mpd.loading(float(T), P), ref[f"loading_{g}"][k, t]))
                table[(model, g, float(T))] = float(np.median([np.mean(v) for v in err.values()]))
    print(f"Median RMSRE (%) of the isotherms, 0.05 to 100 bar, {len(rows)} test MOFs in {len(set(groups))} clusters\n")
    print(f"{'model':13s}" + "".join(f"{g + ' ' + format(T, '.0f') + ' K':>12s}" for g in core.GASES for T in TS))
    for model in pred:
        print(f"{model:13s}" + "".join(f"{table[(model, g, float(T))]:12.1f}" for g in core.GASES for T in TS))
    worst = max(abs(table[(m, g, 298.0)] - ARTICLE_298[m][i]) for m in ARTICLE_298 for i, g in enumerate(core.GASES))
    print(f"\nLargest difference to Table 1 of the article at 298 K: {worst:.2f} percentage points")
    return 0 if worst < 0.06 else 1


if __name__ == "__main__":
    sys.exit(main())
