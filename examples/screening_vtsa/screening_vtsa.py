"""Rank MOFs for a vacuum-temperature swing. An isotherm at one temperature cannot describe this cycle.

The cycle adsorbs CO2 at 298 K and 1 bar and desorbs it at 350 K and 0.1 bar. For the 201 test MOFs of the
article, the script predicts the CO2 MPD with the extended K(x) model of the article (model set "article").
It calculates the working capacity of the cycle and compares it with the working capacity from the reference
(TMMC) MPDs. The inputs and the reference isotherms are the files in examples/benchmark.

usage: python examples/screening_vtsa/screening_vtsa.py
"""
import time
import warnings
from pathlib import Path

import numpy as np

import isompd
from isompd import cli

HERE = Path(__file__).resolve().parents[1] / "benchmark"     # examples/benchmark: inputs and reference isotherms of the test MOFs
ADS, DES = (298.0, 1.0), (350.0, 0.1)          # (K, bar) of adsorption and desorption


def ranks(x):
    r = np.empty(len(x)); r[np.argsort(x)] = np.arange(len(x)); return r


rows = cli.read_inputs(HERE / "test_set_inputs.csv")
ref = np.load(HERE / "test_set_reference.npz")
cell_mass = np.array([float(r["cell_mass"]) for r in rows])          # kg per mole of simulation cells

t0 = time.perf_counter()
warnings.simplefilter("ignore", isompd.ApplicabilityWarning)
mpds = cli.predict_table(rows, "kx-extended", gases=["CO2"], model_set="article")["CO2"]   # test MOFs: models trained without them
wc_pred = np.array([m.uptake(*ADS) - m.uptake(*DES) for m in mpds])                        # mol/kg
seconds = time.perf_counter() - t0

# Reference working capacity: TMMC isotherms at 298 and 350 K, interpolated on a logarithmic pressure grid
lnP, TS, q = np.log(ref["pressures_bar"]), list(ref["temperatures_K"]), ref["loading_CO2"]          # molecules per cell
at = lambda k, T, P: np.interp(np.log(P), lnP, q[k, TS.index(T)]) / cell_mass[k]
wc_ref = np.array([at(k, *ADS) - at(k, *DES) for k in range(len(rows))])

rho = np.corrcoef(ranks(wc_pred), ranks(wc_ref))[0, 1]
err = np.median(np.abs(wc_pred - wc_ref) / wc_ref) * 100
top_ref, top_pred = set(np.argsort(-wc_ref)[:10]), set(np.argsort(-wc_pred)[:20])
print(f"{len(rows)} MOFs predicted in {seconds:.1f} s")
print(f"CO2 working capacity, 298 K and 1 bar to 350 K and 0.1 bar")
print(f"  Spearman coefficient with the TMMC values: {rho:.2f}")
print(f"  median relative error: {err:.0f}%")
print(f"  10 best MOFs by TMMC found among the 20 best by prediction: {len(top_ref & top_pred)} of 10\n")
print(f"{'MOF':28s}{'predicted':>11s}{'TMMC':>8s}  (mol/kg)")
for k in np.argsort(-wc_pred)[:5]:
    print(f"{rows[k]['name']:28s}{wc_pred[k]:11.2f}{wc_ref[k]:8.2f}")
