"""Earlier reference fits (behind the original Pareto optimization) against the new reference fits (IsoData_v48), 37 MOFs: heats of adsorption and loadings at several states.
Tests whether the change of the fits can explain the change of the reference process results at the same operating points."""
import sys, csv, numpy as np
exec(open("/home/claude/x/v68/work/fit_compare2.py").read().split("D, OLD = sys.argv")[0])
D = "/home/claude/x/v68/fits_zip"; OLD = "/home/claude/repo_v14c/data/process/execution_inputs/reevaluation_reference/IsoParams"
S = sorted(set(r[0] for r in list(csv.reader(open("/home/claude/x/v86/proc_up/reference.csv", newline="", encoding="utf-8-sig")))[1:] if r))
for g in ("CO2", "N2"):
    o = load(f"{OLD}/{g}_IsothermFits.mat"); n = load(f"{D}/{g}_IsothermFits_IsoData_reference.mat")
    dho = np.array([o[s]["dH"][0] for s in S]) / 1000; dhn = np.array([n[s]["dH"][0] for s in S]) / 1000
    print(f"== {g}: dH earlier median {np.median(dho):.1f} kJ/mol, new median {np.median(dhn):.1f}; new minus earlier: median {np.median(dhn - dho):+.2f}, median |d| {np.median(abs(dhn - dho)):.2f}, above 2 kJ/mol: {int((abs(dhn - dho) > 2).sum())} MOFs, largest {abs(dhn - dho).max():.1f}; refT earlier {sorted(set(float(o[s]['T'][0]) for s in S))}, new {sorted(set(float(n[s]['T'][0]) for s in S))}; number of parameters earlier {sorted(set(len(o[s]['p']) for s in S))}, new {sorted(set(len(n[s]['p']) for s in S))}")
    for P, T in ((0.15e5, 298.0), (0.15e5, 338.0), (0.01e5, 298.0), (0.01e5, 338.0), (1.05e5, 298.0), (0.85e5, 298.0), (0.85e5, 338.0), (5.95e5, 298.0), (0.10e5, 298.0)):
        e = 100 * (np.array([q(n[s], P, T) for s in S]) / np.array([q(o[s], P, T) for s in S]) - 1)
        print(f"   {P / 1e5:5.2f} bar, {T:.0f} K: new against earlier median {np.median(e):+5.1f}%, median |d| {np.median(abs(e)):4.1f}%, above 10%: {int((abs(e) > 10).sum()):2d}, above 20%: {int((abs(e) > 20).sum()):2d}")
# does the change of the reference process result per MOF follow the change of the fits?
h, O = (lambda r: (r[0], r[1:]))(list(csv.reader(open("/home/claude/repo_v48/data/process/true_pareto_with_singlepoint_recovery.csv", newline="", encoding="utf-8-sig")))); c = {x: i for i, x in enumerate(h)}
RW = [r for r in list(csv.reader(open("/home/claude/x/v86/proc_up/reference.csv", newline="", encoding="utf-8-sig")))[1:] if r]
st = [r[0] for r in RW]; pn = np.array([float(r[10]) for r in RW]); rn = np.array([float(r[11]) for r in RW]); po = np.array([float(r[c["Rerun Purity (-)"]]) for r in O]); porig = np.array([float(r[c["Original purity (%)"]]) for r in O]) / 100
idx = {s: np.array([i for i, x in enumerate(st) if x == s]) for s in S}; d = np.array([np.median(100 * (pn[idx[s]] - porig[idx[s]])) for s in S])
oc = load(f"{OLD}/CO2_IsothermFits.mat"); nc = load(f"{D}/CO2_IsothermFits_IsoData_reference.mat"); on = load(f"{OLD}/N2_IsothermFits.mat"); nn = load(f"{D}/N2_IsothermFits_IsoData_reference.mat")
fc = np.array([100 * (q(nc[s], 0.15e5, 298.0) / q(oc[s], 0.15e5, 298.0) - 1) for s in S]); fn = np.array([100 * (q(nn[s], 0.85e5, 298.0) / q(on[s], 0.85e5, 298.0) - 1) for s in S])
from scipy.stats import spearmanr
small = (abs(fc) < 3) & (abs(fn) < 5)
print(f"== new reference minus original Pareto purity per MOF: median {np.median(d):+.1f} points (range {d.min():+.1f} to {d.max():+.1f}); Spearman with the CO2 fit change {spearmanr(fc, d)[0]:.2f}, with the N2 fit change {spearmanr(fn, d)[0]:.2f}")
print(f"   MOFs whose fits changed little (CO2 at 0.15 bar below 3%, N2 at 0.85 bar below 5%): {int(small.sum())}; their purity change: median {np.median(d[small]):+.1f} points (range {d[small].min():+.1f} to {d[small].max():+.1f})")
ro = np.array([float(r[c["Rerun Recovery (-)"]]) for r in O]); d2 = np.array([np.median(100 * (pn[idx[s]] - po[idx[s]])) for s in S]); d3 = np.array([np.median(100 * (rn[idx[s]] - ro[idx[s]])) for s in S])
print(f"   same MOFs, new reference minus earlier re-evaluation: purity median {np.median(d2[small]):+.1f} points, recovery median {np.median(d3[small]):+.1f} points; all 37: purity {np.median(d2):+.1f}, recovery {np.median(d3):+.1f}")
print(f"   MOFs with a new reference purity within 2 points of the original Pareto purity: {int((abs(d) < 2).sum())} of {len(S)}; below by more than 5 points: {int((d < -5).sum())}")
