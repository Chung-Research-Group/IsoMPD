"""Process data, step 2 with the corrected reference (received 24 Nov): the 754 operating points evaluated with the isotherm models fitted to the reference MPDs,
to the K(x) predictions, and to the extended K(x) predictions; same code, properties, and operating conditions according to the sender.
Checks the difference and summary files of the sender, then the statistics per point and per MOF, and the change against the earlier (isothermal) reference file."""
import csv, sys
import numpy as np
from scipy.stats import spearmanr
ref_f, kx_f, ex_f, dif_f, old_f = sys.argv[1:6]
def rd(f):
    with open(f, newline="", encoding="utf-8-sig") as h: r = list(csv.reader(h))
    return r[0], [x for x in r[1:] if x]
def camp(f):
    h, M = rd(f); assert h[0] == "structure" and h[10].startswith("Purity") and h[11].startswith("Recovery") and h[12].startswith("costTotal"), h
    return dict(s=[r[0] for r in M], dv=np.array([[float(x) for x in r[1:10]] for r in M]), pu=np.array([float(r[10]) for r in M]), re=np.array([float(r[11]) for r in M]), c=np.array([float(r[12]) for r in M]))
ref, kx, ex = camp(ref_f), camp(kx_f), camp(ex_f); n = len(ref["s"])
for m in (kx, ex): assert m["s"] == ref["s"] and np.allclose(m["dv"], ref["dv"], rtol=1e-6), "operating points differ"
S = sorted(set(ref["s"])); idx = {s: np.array([i for i, x in enumerate(ref["s"]) if x == s]) for s in S}
print(f"points {n} | MOFs {len(S)} | all values finite: {all(np.isfinite(d[k]).all() for d in (ref, kx, ex) for k in ('pu', 're', 'c'))}")
print(f"reference: purity {ref['pu'].min():.3f} to {ref['pu'].max():.3f} (mean {ref['pu'].mean():.4f}), recovery {ref['re'].min():.3f} to {ref['re'].max():.3f} (mean {ref['re'].mean():.4f}), cost {ref['c'].min():.0f} to {ref['c'].max():.0f} (mean {ref['c'].mean():.2f})")
# 1. the difference file of the sender
h, Dm = rd(dif_f); c = {x: i for i, x in enumerate(h)}; g = lambda name: np.array([float(r[c[name]]) for r in Dm])
assert [r[c["structure"]] for r in Dm] == ref["s"]
chk = [("Purity_reference (-)", ref["pu"]), ("Recovery_reference (-)", ref["re"]), ("Cost_reference ($/tonne)", ref["c"]), ("Purity_Kx (-)", kx["pu"]), ("Recovery_Kx (-)", kx["re"]), ("Cost_Kx ($/tonne)", kx["c"]),
       ("Purity_Kx_extended (-)", ex["pu"]), ("Recovery_Kx_extended (-)", ex["re"]), ("Cost_Kx_extended ($/tonne)", ex["c"]),
       ("Error_Purity_Kx_minus_reference (pp)", 100 * (kx["pu"] - ref["pu"])), ("Error_Recovery_Kx_extended_minus_reference (pp)", 100 * (ex["re"] - ref["re"])), ("Error_Cost_Kx_minus_reference ($/tonne)", kx["c"] - ref["c"])]
print("difference file against the three campaign files, largest absolute deviation:", max(float(np.max(np.abs(g(k) - v))) for k, v in chk))
# 2. statistics
def q(d, pu, re): return (d["pu"] >= pu) & (d["re"] >= re)
for name, m in (("K(x)", kx), ("extended K(x)", ex)):
    dpu = 100 * (m["pu"] - ref["pu"]); dre = 100 * (m["re"] - ref["re"]); dc = 100 * (m["c"] - ref["c"]) / ref["c"]
    print(f"\n== {name}: points")
    print(f"purity   mean {dpu.mean():+.2f}, median {np.median(dpu):+.2f} points; mean |d| {abs(dpu).mean():.2f}, median |d| {np.median(abs(dpu)):.2f}, 90th percentile {np.percentile(abs(dpu), 90):.2f}; Spearman {spearmanr(m['pu'], ref['pu'])[0]:.3f}")
    print(f"recovery mean {dre.mean():+.2f}, median {np.median(dre):+.2f} points; mean |d| {abs(dre).mean():.2f}, median |d| {np.median(abs(dre)):.2f}, 90th percentile {np.percentile(abs(dre), 90):.2f}; Spearman {spearmanr(m['re'], ref['re'])[0]:.3f}")
    print(f"cost     mean {dc.mean():+.1f}%, median {np.median(dc):+.1f}%; mean |d| {abs(dc).mean():.1f}%, median |d| {np.median(abs(dc)):.1f}%, 90th percentile {np.percentile(abs(dc), 90):.1f}%; Spearman {spearmanr(m['c'], ref['c'])[0]:.3f}")
    A = np.array([[np.mean(ref[k][idx[s]]) for s in S] + [np.mean(m[k][idx[s]]) for s in S] for k in ("pu", "re", "c")]); k = len(S)
    print(f"per MOF (mean over its points, {k} MOFs): Spearman purity {spearmanr(A[0, :k], A[0, k:])[0]:.2f}, recovery {spearmanr(A[1, :k], A[1, k:])[0]:.2f}, cost {spearmanr(A[2, :k], A[2, k:])[0]:.2f}; "
          f"median |d| purity {np.median(100 * abs(A[0, k:] - A[0, :k])):.2f} points, recovery {np.median(100 * abs(A[1, k:] - A[1, :k])):.2f} points, cost {np.median(100 * abs(A[2, k:] - A[2, :k]) / A[2, :k]):.1f}%")
    top = set(np.argsort(A[2, :k])[:10]); print(f"   10 MOFs of lowest mean cost with the reference found in the 10 lowest with the model: {len(top & set(np.argsort(A[2, k:])[:10]))}")
    for lab, (pu, re) in (("purity >= 0.95 and recovery >= 0.90", (0.95, 0.90)), ("purity >= 0.95", (0.95, 0.0)), ("purity >= 0.90", (0.90, 0.0)), ("purity >= 0.90 and recovery >= 0.80", (0.90, 0.80))):
        qr, qm = q(ref, pu, re), q(m, pu, re); R_ = {s for s in S if qr[idx[s]].any()}; M_ = {s for s in S if qm[idx[s]].any()}
        print(f"   {lab}: points reference {int(qr.sum())}, model {int(qm.sum())}, both {int((qr & qm).sum())} | MOFs reference {len(R_)}, model {len(M_)}, both {len(R_ & M_)}, agreement {100 * (len(R_ & M_) + len(set(S) - R_ - M_)) / len(S):.0f}%")
    w = np.argsort(-abs(dpu))[:3]; print("   largest purity differences:", "; ".join(f"{ref['s'][i]} {100 * ref['pu'][i]:.1f} -> {100 * m['pu'][i]:.1f}" for i in w))
    pm = np.array([[np.median(dpu[idx[s]]), np.median(dre[idx[s]]), np.median(dc[idx[s]])] for s in S]); w = np.argsort(-abs(pm[:, 0]))[:4]
    print("   MOFs with the largest median purity difference:", "; ".join(f"{S[i]} {pm[i, 0]:+.1f} points (recovery {pm[i, 1]:+.1f}, cost {pm[i, 2]:+.0f}%)" for i in w))
    np.save(f"/home/claude/x/v86/work/permof_{'kx' if m is kx else 'ext'}.npy", pm)
# 3. earlier reference file (isothermal settings, earlier fits)
h, O = rd(old_f); c = {x: i for i, x in enumerate(h)}; assert [r[c["Structure"]] for r in O] == ref["s"]
o = dict(pu=np.array([float(r[c["Rerun Purity (-)"]]) for r in O]), re=np.array([float(r[c["Rerun Recovery (-)"]]) for r in O]), cc=np.array([float(r[c["Rerun costTotal ($/tonne)"]]) for r in O]),
         opu=np.array([float(r[c["Original purity (%)"]]) for r in O]) / 100, oc=np.array([float(r[c["Original cost ($/tonne)"]]) for r in O]))
assert np.allclose(np.array([[float(r[j]) for j in range(2, 11)] for r in O]), ref["dv"], rtol=1e-6)
print("\n== reference of 24 Nov against the earlier files (same 754 points)")
print(f"earlier re-evaluation (isothermal): purity mean {o['pu'].mean():.4f}, recovery mean {o['re'].mean():.4f}, cost mean {o['cc'].mean():.1f}; original Pareto values: purity mean {o['opu'].mean():.4f}, cost mean {o['oc'].mean():.1f}")
print(f"new minus earlier re-evaluation: purity median {np.median(100 * (ref['pu'] - o['pu'])):+.1f} points, recovery median {np.median(100 * (ref['re'] - o['re'])):+.1f} points, cost median {np.median(100 * (ref['c'] - o['cc']) / o['cc']):+.1f}%")
print(f"new minus original Pareto values: purity median {np.median(100 * (ref['pu'] - o['opu'])):+.1f} points, cost median {np.median(100 * (ref['c'] - o['oc']) / o['oc']):+.1f}%")
print(f"points with purity >= 0.95: original {int((o['opu'] >= 0.95).sum())}, earlier re-evaluation {int((o['pu'] >= 0.95).sum())}, new reference {int((ref['pu'] >= 0.95).sum())}; with recovery >= 0.90 as well: earlier {int(((o['pu'] >= 0.95) & (o['re'] >= 0.90)).sum())}, new {int(((ref['pu'] >= 0.95) & (ref['re'] >= 0.90)).sum())}")
print(f"earlier step-2 numbers reproduced (model minus earlier re-evaluation), purity median: K(x) {np.median(100 * (kx['pu'] - o['pu'])):+.1f}, extended {np.median(100 * (ex['pu'] - o['pu'])):+.1f} points")
