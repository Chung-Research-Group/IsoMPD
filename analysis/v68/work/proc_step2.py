"""Process data, step 2 (received 23 Nov): the 754 operating points of the reference Pareto fronts (purity of at least 0.95 with the reference isotherms; 37 of the 50 test MOFs)
evaluated again with the isotherm models fitted to the K(x) and to the extended K(x) predictions. Compared with the detailed evaluation of the same points with the reference isotherms."""
import csv, sys, statistics as st
import numpy as np
from scipy.stats import spearmanr
ref_f, kx_f, ex_f, out = sys.argv[1:5]
def load(f):
    with open(f, newline="", encoding="utf-8-sig") as h: r = list(csv.reader(h))
    return r[0], r[1:]
hr, R = load(ref_f); col = {h: i for i, h in enumerate(hr)}
cost_cols = [h for h in hr if "tonne" in h.lower()]; print("reference columns with $/tonne:", cost_cols, "| n columns", len(hr), "| n values in row 1", len(R[0]))
ic = col[[h for h in cost_cols if h.lower().startswith("rerun")][-1]] if any(h.lower().startswith("rerun") for h in cost_cols) else None
print("reference cost column:", hr[ic] if ic is not None else None)
ref = dict(s=[r[col["Structure"]] for r in R], pu=np.array([float(r[col["Rerun Purity (-)"]]) for r in R]), re=np.array([float(r[col["Rerun Recovery (-)"]]) for r in R]), c=np.array([float(r[ic]) for r in R]),
           dv=np.array([[float(r[j]) for j in range(2, 11)] for r in R]))
def model(f):
    h, M = load(f); assert len(M) == len(R)
    d = dict(s=[r[0] for r in M], pu=np.array([float(r[10]) for r in M]), re=np.array([float(r[11]) for r in M]), c=np.array([float(r[12]) for r in M]), dv=np.array([[float(r[j]) for j in range(1, 10)] for r in M]))
    assert d["s"] == ref["s"] and np.allclose(d["dv"], ref["dv"], rtol=1e-5), "operating points differ from the reference file"; return d
S = sorted(set(ref["s"])); idx = {s: np.array([i for i, x in enumerate(ref["s"]) if x == s]) for s in S}
print(f"points {len(R)} | MOFs {len(S)} | reference: purity {ref['pu'].min():.3f} to {ref['pu'].max():.3f}, recovery {ref['re'].min():.3f} to {ref['re'].max():.3f}, cost {ref['c'].min():.0f} to {ref['c'].max():.0f}")
rows = []
def q(d, pu=0.95, re=0.90): return (d["pu"] >= pu) & (d["re"] >= re)
for name, f in (("K(x)", kx_f), ("extended K(x)", ex_f)):
    m = model(f); dpu = 100 * (m["pu"] - ref["pu"]); dre = 100 * (m["re"] - ref["re"]); dc = 100 * (m["c"] - ref["c"]) / ref["c"]
    print(f"\n== {name}: points")
    print(f"purity: median difference {np.median(dpu):+.2f} points, median |difference| {np.median(abs(dpu)):.2f}, 90th percentile {np.percentile(abs(dpu), 90):.2f}; points with purity >= 0.95: reference {int((ref['pu'] >= 0.95).sum())}, model {int((m['pu'] >= 0.95).sum())}; >= 0.90: {int((m['pu'] >= 0.90).sum())}")
    print(f"recovery: median difference {np.median(dre):+.2f} points, median |difference| {np.median(abs(dre)):.2f}, 90th percentile {np.percentile(abs(dre), 90):.2f}")
    print(f"cost: median relative difference {np.median(dc):+.1f}%, median |relative difference| {np.median(abs(dc)):.1f}%, 90th percentile {np.percentile(abs(dc), 90):.1f}%; Spearman over points {spearmanr(m['c'], ref['c'])[0]:.2f}")
    # per MOF: medians over its points, then statistics over MOFs
    pm = {s: (np.median(abs(dpu[idx[s]])), np.median(abs(dre[idx[s]])), np.median(abs(dc[idx[s]])), np.median(dpu[idx[s]]), np.median(dc[idx[s]])) for s in S}
    a = np.array(list(pm.values())); print(f"per MOF (median over MOFs of the median over its points): |purity| {np.median(a[:, 0]):.2f} points, |recovery| {np.median(a[:, 1]):.2f} points, |cost| {np.median(a[:, 2]):.1f}%; signed purity {np.median(a[:, 3]):+.2f}, signed cost {np.median(a[:, 4]):+.1f}%")
    for lab, (pu, re) in (("purity >= 0.95 and recovery >= 0.90", (0.95, 0.90)), ("purity >= 0.95", (0.95, 0.0)), ("purity >= 0.90 and recovery >= 0.90", (0.90, 0.90))):
        qr, qm = q(ref, pu, re), q(m, pu, re); R_ = {s for s in S if qr[idx[s]].any()}; M_ = {s for s in S if qm[idx[s]].any()}; both = sorted(R_ & M_)
        cr = np.array([ref["c"][idx[s]][qr[idx[s]]].min() for s in both]); cm = np.array([m["c"][idx[s]][qm[idx[s]]].min() for s in both])
        rho = spearmanr(cr, cm)[0] if len(both) > 2 else float("nan"); err = 100 * abs(cm - cr) / cr if len(both) else np.array([np.nan])
        agree = len(both) + len(set(S) - R_ - M_)
        print(f"MOFs, {lab}: reference {len(R_)}, model {len(M_)}, both {len(both)}, reference only {len(R_ - M_)}, model only {len(M_ - R_)}, neither {len(set(S) - R_ - M_)}; agreement {100 * agree / len(S):.0f}% of {len(S)}; lowest cost of the MOFs in both: Spearman {rho:.2f}, median |error| {np.median(err):.1f}%, mean {np.mean(err):.1f}%")
        rows.append([name, lab, len(R_), len(M_), len(both), f"{100 * agree / len(S):.1f}", f"{rho:.3f}", f"{np.median(err):.2f}"])
    # same operating point of lowest reference cost (qualifying under the reference): cost with the model at that point
    qr = q(ref); best = {s: idx[s][qr[idx[s]]][np.argmin(ref["c"][idx[s]][qr[idx[s]]])] for s in S if qr[idx[s]].any()}; b = np.array(list(best.values()))
    e = 100 * (m["c"][b] - ref["c"][b]) / ref["c"][b]
    print(f"at the point of lowest reference cost of each MOF ({len(b)} MOFs with purity >= 0.95 and recovery >= 0.90): model purity median {np.median(m['pu'][b]):.3f} (min {m['pu'][b].min():.3f}), recovery median {np.median(m['re'][b]):.3f}; cost error median {np.median(e):+.1f}%, median |error| {np.median(abs(e)):.1f}%; Spearman of the cost {spearmanr(m['c'][b], ref['c'][b])[0]:.2f}; MOFs whose point keeps purity >= 0.95 and recovery >= 0.90: {int(q(m)[b].sum())}, purity >= 0.90 and recovery >= 0.90: {int(q(m, 0.90, 0.90)[b].sum())}")
with open(out, "w", newline="") as h: csv.writer(h).writerows([["model", "criterion", "reference", "model_n", "both", "agreement_pct", "spearman_lowest_cost", "median_abs_cost_error_pct"]] + rows)
