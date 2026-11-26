"""Shared functions of the task C scripts (calc_C). Reads the stored predictions only; writes nothing outside calc_C.
Functions boot and the reweighting are copied from metrics_c.py and routes.py (R.loading), which are not modified."""
import sys, pickle, collections, csv
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km, mpdlib as ml
from metrics_c_const import EXCL

OUT = Path("/home/claude/x/v48/calc_C")
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); PW = P[EV]          # 47 pressures of the evaluation window, 0.0559 to 100 bar
ROUTES = ("kn3", "kn3x", "kn3_geow", "langmuir")
LABEL = {"kn3": "K(x)", "kn3x": "extended K(x)", "kn3_geow": "Widom-only", "langmuir": "Langmuir"}
EDGE = 0.01                                                                        # threshold of the probability of the largest macrostate
MINP = 10                                                                          # a MOF is dropped when fewer pressures remain

def boot(x, f=np.median, n=10000, seed=0):
    """95% percentile bootstrap (copied from metrics_c.py)."""
    r = np.random.default_rng(seed); x = np.asarray(x); s = f(x[r.integers(0, len(x), (n, len(x)))], axis=1); return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))

def gmeans(values, groups):
    """Mean over the MOFs of each parent group (groups sorted by name, as in gagg of metrics_c.py)."""
    d = collections.defaultdict(list)
    for v, k in zip(values, groups): d[k].append(v)
    return np.array([np.mean(d[k]) for k in sorted(d)])

def reweight(l, e, T, Pb, var=None):
    """Mean N (as R.loading, same operations) and the probability of the largest macrostate at T and the pressures Pb (bar)."""
    N = np.arange(len(l)); Pb = np.atleast_1d(np.asarray(Pb, float)); db = 1.0 / T - 1.0 / ml.T0
    z = l[None, :] + N[None, :] * np.log(Pb[:, None] / ml.P0) + N[None, :] * np.log(ml.T0 / T) - e[None, :] * db
    if var is not None: z = z + 0.5 * var[None, :] * db * db
    z -= z.max(axis=1, keepdims=True); w = np.exp(z); s = w.sum(axis=1); return (w * N).sum(axis=1) / s, w[:, -1] / s

_CACHE = {}
def load(g):
    """Reference and predicted MPDs of the 201 test MOFs of gas g: dict(test, grp, ref[m] = (lnPi, eps, var), pred[route][m] = (normalized lnPi, eps))."""
    if g in _CACHE: return _CACHE[g]
    b = R.build(g); PX = pickle.load(open(R.TAB / "routes_ext.pkl", "rb")); test = [m for m in b["test"] if m not in EXCL]
    pred = {}
    for r in ROUTES:
        src = PX[g] if r == "kn3x" else b["routes"][r]
        pred[r] = {m: (R.norm(np.asarray(src[m][0], float)), np.asarray(src[m][1], float)) for m in test}
    _CACHE[g] = dict(b=b, test=test, grp=[b["grp"][m] for m in test], ref={m: b["ref"][m] for m in test}, pred=pred)
    return _CACHE[g]

def isotherms(g, T):
    """Arrays over the test MOFs and the 100 pressures P: qref, edge probability of the reference, and q and edge probability of every route.
    First-order temperature extrapolation with the energies of each side (reference: simulated energies; routes: predicted energies), as in temp_range.py."""
    d = load(g); nm = len(d["test"]); qr = np.empty((nm, len(P))); er = np.empty_like(qr); q = {r: np.empty_like(qr) for r in ROUTES}; ed = {r: np.empty_like(qr) for r in ROUTES}
    for k, m in enumerate(d["test"]):
        l0, e0, v0 = d["ref"][m]; qr[k], er[k] = reweight(l0, e0, T, P)
        for r in ROUTES:
            l, e = d["pred"][r][m]; q[r][k], ed[r][k] = reweight(l, e, T, P)
    return qr, er, q, ed

def relerr(q, qr):
    """Relative error at the 100 pressures with the floor of temp_range.py: max(1e-8, 1e-6 max of the reference isotherm at the same temperature)."""
    fl = np.maximum(1e-8, 1e-6 * qr.max(axis=1, keepdims=True)); return (q - qr) / np.maximum(qr, fl)

def rms(rel, mask):
    """100 sqrt(mean of rel^2 over the masked pressures) per MOF; NaN where the mask is empty."""
    cnt = mask.sum(axis=1); s = np.where(mask, rel ** 2, 0.0).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"): return 100 * np.sqrt(s / cnt)

def summary(values, groups):
    """Median over the parent-group means and its 95% bootstrap CI; (nan, nan, nan, 0) without data."""
    if len(values) == 0: return float("nan"), float("nan"), float("nan"), 0
    v = gmeans(values, groups); lo, hi = boot(v); return float(np.median(v)), lo, hi, len(v)

def dump(name, rows):
    with open(OUT / name, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
