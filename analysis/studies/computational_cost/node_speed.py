"""Relative speed of the processor classes from the TMMC states: for three consecutive macrostates (N-d, N, N+d) of one MOF and gas, with the outer two on processor class A
and the middle one on class B, ln[t(N)] - mean(ln[t(N-d)], ln[t(N+d)]) estimates ln(time on B / time on A) without the trend in N. Triples with A = B give the bias of the estimator.
Then: CPU time of every run divided by the factor of its class (reference: E5-2650 v4), and the costs per MOF with and without this normalization."""
import csv, sys, collections, numpy as np
f, hw = sys.argv[1:3]; H = {r["node"]: r for r in csv.DictReader(open(hw))}
def cls(node):
    m = H.get(node, {}).get("cpu_model", ""); return "E5-2650v4" if "E5-2650" in m else "Silver4116" if "4116" in m else "Silver4214" if "4214" in m else "EPYC7662" if "7662" in m else node
st = collections.defaultdict(list); rows = []
for r in csv.DictReader(open(f)):
    c = cls(r["node"]); rows.append((r["calculation_type"], r["protocol"], r["coreid"], c, float(r["cpu_core_hours"])))
    if r["calculation_type"] == "TMMC" and int(float(r["N"])) > 0: st[(r["coreid"], r["gas"])].append((int(float(r["N"])), c, float(r["total_cpu_seconds"])))
est = collections.defaultdict(list)
for k, v in st.items():
    v.sort()
    for a, b, c in zip(v, v[1:], v[2:]):
        if b[0] - a[0] == c[0] - b[0] and a[1] == c[1] and min(a[2], b[2], c[2]) > 0: est[(b[1], a[1])].append(np.log(b[2]) - 0.5 * (np.log(a[2]) + np.log(c[2])))
C = sorted({k[0] for k in est}); ref = "E5-2650v4"
print("same class (bias of the estimator): " + "; ".join(f"{c} {np.exp(np.median(est[(c, c)])):.3f} (n={len(est[(c, c)])})" for c in C if (c, c) in est))
fac = {}
for c in C:
    a = est.get((c, ref), []); b = est.get((ref, c), []); x = np.r_[np.array(a), -np.array(b)] if len(a) + len(b) else np.array([np.nan]); fac[c] = float(np.exp(np.median(x))) if c != ref else 1.0
    if c != ref:
        bs = np.random.default_rng(0).choice(x, (2000, len(x))); lo, hi = np.exp(np.percentile(np.median(bs, axis=1), [2.5, 97.5])); print(f"time on {c:11s} / time on {ref}: {fac[c]:.3f} [{lo:.3f}, {hi:.3f}] (n={len(x)})")
# consistency: a pair not involving the reference
for p, q_ in (("EPYC7662", "Silver4116"), ("SG15", "EPYC7662"), ("Silver4214", "Silver4116")):
    a = est.get((p, q_), []); b = est.get((q_, p), []); x = np.r_[np.array(a), -np.array(b)]
    if len(x): print(f"   check {p}/{q_}: direct {np.exp(np.median(x)):.3f} (n={len(x)}), from the factors {fac[p] / fac[q_]:.3f}")
raw = collections.defaultdict(float); nrm = collections.defaultdict(float)
for t, pr, m, c, h in rows: raw[(t, pr)] += h; nrm[(t, pr)] += h / fac.get(c, 1.0)
g = lambda d, t, pr=None: sum(v for k, v in d.items() if k[0] == t and (pr is None or k[1] == pr)) / 2064
for lab, d in (("as measured", raw), (f"normalized to {ref}", nrm)):
    T, S, W1, W2 = g(d, "TMMC"), g(d, "saturation_GCMC"), g(d, "Widom", "original_Widom_100000"), g(d, "Widom", "three_gas_Widom_10000")
    print(f"{lab:26s}: TMMC {T:6.1f}, saturation GCMC {S:.2f}, Widom 100,000 {W1:.2f}, Widom 10,000 {W2:.3f} | inputs {S + W1:.2f} and {S + W2:.2f} core-hours | TMMC/inputs {T / (S + W1):.1f} and {T / (S + W2):.1f} | inputs/TMMC {100 * (S + W2) / T:.2f}%")
