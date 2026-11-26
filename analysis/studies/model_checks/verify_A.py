"""Independent check of the values of the extended K(x) model that version 95 added to the main text ([A] marks of the review copy).
(1) Test set, 298 K: predictions of the package IsoMPD on GitHub (main, v0.5.0) against the reference MPDs of the benchmark:
    median and 90th percentile of the RMSRE over the cluster means, mean absolute error (mol/kg) over the cluster means.
(2) Cross-validation: per-structure errors of the analysis pipeline (ext_cv/cv_per_structure.csv): medians over the cluster means,
    median paired differences (extended minus K(x)), errors at 250 and 350 K, random sets of clusters of the size of the test set.
Usage: OMP_NUM_THREADS=1 PYTHONPATH=/home/claude/isompd/src python3 -I verify_A.py"""
import collections, csv, sys, warnings
from pathlib import Path
import numpy as np
sys.path.insert(0, "/home/claude/isompd/src")
import isompd
from isompd import cli, core

B = Path("/home/claude/isompd/examples/benchmark")
rows = cli.read_inputs(B / "test_set_inputs.csv"); ref = np.load(B / "test_set_reference.npz")
P, TS = ref["pressures_bar"], [float(t) for t in ref["temperatures_K"]]; t298 = TS.index(298.0)
groups = [r["group"] for r in rows]
warnings.simplefilter("ignore", isompd.ApplicabilityWarning)
print("(1) test set, 298 K, package on GitHub")
for m in ("kx-extended", "kx"):
    pred = cli.predict_table(rows, m)
    out = []
    for g in core.GASES:
        e, a = collections.defaultdict(list), collections.defaultdict(list)
        for k, mpd in enumerate(pred[g]):
            q, r = mpd.loading(298.0, P), ref[f"loading_{g}"][k, t298]
            e[groups[k]].append(core.rmsre(q, r)); a[groups[k]].append(float(np.mean(np.abs(q - r))))
        ce = np.array([np.mean(v) for v in e.values()]); ca = np.array([np.mean(v) for v in a.values()])
        out.append(f"{g}: median {np.median(ce):.1f}, p90 {np.percentile(ce, 90):.1f}, MAE {ca.mean():.3f}")
    print(f"  {m:12s}", " | ".join(out))

print("(2) cross-validation, per-structure errors of the pipeline")
R = list(csv.DictReader(open("/home/claude/x/v14/c/ext_cv/cv_per_structure.csv")))
G = [r["group"] for r in R]
def clmeans(col):
    d = collections.defaultdict(list)
    for r, g in zip(R, G): d[g].append(float(r[col]))
    return {g: float(np.mean(v)) for g, v in d.items()}
for T in ("250", "298", "350"):
    line = []
    for gas in ("CO2", "CH4", "N2"):
        x, b = clmeans(f"{gas}|A|{T}"), clmeans(f"{gas}|baseline|{T}")
        d = np.median([x[g] - b[g] for g in x])
        line.append(f"{gas}: ext {np.median(list(x.values())):.1f}, K(x) {np.median(list(b.values())):.1f}, paired {d:+.1f}")
    print(f"  {T} K ", " | ".join(line))
size = collections.Counter(G); cl = list(size)
rng = np.random.default_rng(2025)
draws = []
for _ in range(5000):
    order = rng.permutation(len(cl)); pick, n = [], 0
    for i in order:
        pick.append(cl[i]); n += size[cl[i]]
        if n >= 206: break
    draws.append(pick)
test = {"CO2": (5.7, 6.9), "CH4": (4.9, 5.6), "N2": (2.2, 2.6)}
for gas in ("CO2", "CH4", "N2"):
    res = []
    for k, (lab, col) in enumerate((("ext", "A"), ("K(x)", "baseline"))):
        m = clmeans(f"{gas}|{col}|298")
        meds = np.array([np.median([m[c] for c in d]) for d in draws])
        lo, hi = np.percentile(meds, [2.5, 97.5]); pct = 100 * np.mean(meds < test[gas][k])
        res.append(f"{lab} {lo:.1f} to {hi:.1f}, test set at percentile {pct:.0f}")
    print(f"  random sets {gas}:", " | ".join(res))
