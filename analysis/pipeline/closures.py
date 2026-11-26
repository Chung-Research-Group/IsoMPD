"""Classical closed-form closures for K(N) with the inputs of the K(x) model (K(0) from Widom, N_sat from the saturation GCMC run).
  langmuir : lattice gas, ln K(N) - ln K(0) = ln(1 - N/Ns)
  freevol  : free-volume (Ruthven statistical model applied to the simulation cell), Pi(N) ~ K0^N (1 - N/Ns)^N / N!
Ns = c N_sat. c = 1 and c fitted on the training set (one constant per gas, minimum of the median RMSRE).
Writes tables/c_closures.csv."""
import sys, csv, collections
import numpy as np
from scipy.special import gammaln
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9)
EXCL = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}
def lnpi_lang(lnk0, cap, n):
    N = np.arange(n - 1); return R.norm(np.r_[0.0, np.cumsum(lnk0 + np.log(np.maximum(1.0 - N / cap, 1e-12)) - np.log(N + 1.0))])
def lnpi_fv(lnk0, cap, n):
    N = np.arange(n, dtype=float); return R.norm(N * lnk0 + N * np.log(np.maximum(1.0 - N / cap, 1e-300)) - gammaln(N + 1.0))
FUN = {"langmuir": lnpi_lang, "freevol": lnpi_fv}
def err(l, l0, e0):
    q0 = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max()); q = R.loading(l, np.zeros(len(l)), 298.0, P)
    return 100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2))
def gmed(ms, v, grp):
    d = collections.defaultdict(list)
    for m, x in zip(ms, v): d[grp[m]].append(x)
    return float(np.median([np.mean(x) for x in d.values()]))
rows = []; CG = np.round(np.arange(0.8, 3.01, 0.05), 2)
for g in R.GASES:
    b = R.build(g); ids = b["ids"]; split = b["split"]
    train = [m for m, s in zip(ids, split) if s == "train"]; test = [m for m in b["test"] if m not in EXCL]
    for name, f in FUN.items():
        def run(ms, c): return [err(f(b["k0"][m], c * (b["n"][m] - 1) / 1.1, b["n"][m]), b["ref"][m][0], b["ref"][m][1]) for m in ms]
        tr = {c: gmed(train, run(train, c), b["grp"]) for c in CG}; cbest = min(tr, key=tr.get)
        for label, c in (("c = 1", 1.0), ("c fitted on training set", cbest)):
            v = run(test, c); rows.append(dict(gas=g, closure=name, capacity=label, c=c, train_median=tr.get(c, float("nan")), test_median=gmed(test, v, b["grp"]), test_p90=float(np.quantile(v, .9))))
            print(g, name, label, "c=%.2f" % c, "train %.1f" % tr.get(c, float("nan")), "test median %.1f p90 %.1f" % (rows[-1]["test_median"], rows[-1]["test_p90"])); sys.stdout.flush()
with open(R.TAB / "c_closures.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
# paired comparison with the K(x) model (kn3) on the test set
kn = {(r["gas"], r["mof"]): float(r["rmsre"]) for r in csv.DictReader(open(R.TAB / "c_metrics_by_mof.csv")) if r["route"] == "kn3"}
prow = []
for g in R.GASES:
    b = R.build(g); test = [m for m in b["test"] if m not in EXCL]
    for name, f in FUN.items():
        c = [r for r in rows if r["gas"] == g and r["closure"] == name and r["capacity"].startswith("c fitted")][0]["c"]
        d = collections.defaultdict(list)
        for m in test: d[b["grp"][m]].append(kn[(g, m)] - err(f(b["k0"][m], c * (b["n"][m] - 1) / 1.1, b["n"][m]), b["ref"][m][0], b["ref"][m][1]))
        v = np.array([np.mean(x) for x in d.values()]); rs = np.random.default_rng(0); bs = np.median(v[rs.integers(0, len(v), (10000, len(v)))], axis=1)
        prow.append(dict(gas=g, closure=name, c=c, diff_median=float(np.median(v)), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), kx_better_pct=float(100 * np.mean(v < 0)), n_group=len(v)))
        print("paired", prow[-1])
with open(R.TAB / "c_closures_paired.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(prow[0])); w.writeheader(); w.writerows(prow)
