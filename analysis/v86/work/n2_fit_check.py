"""N2 (and CO2) loadings of the fitted isotherm models at feed conditions (298 K): reference fit of IsoData_v48 (used in the campaign of 24 Nov) against the earlier reference fit
and against the fits of the two models. A reference fit that departs from the earlier reference fit and from both model fits points to the fit, not to the predicted MPDs."""
import sys, csv, numpy as np
exec(open("/home/claude/x/v68/work/fit_compare2.py").read().split("D, OLD = sys.argv")[0])
D = "/home/claude/x/v68/fits_zip"; OLD = "/home/claude/repo_v14c/data/process/execution_inputs/reevaluation_reference/IsoParams"
F = {(g, k): load(f) for g in ("CO2", "N2") for k, f in (("old", f"{OLD}/{g}_IsothermFits.mat"), ("ref", f"{D}/{g}_IsothermFits_IsoData_reference.mat"), ("kx", f"{D}/{g}_IsothermFits_IsoData_Kx.mat"), ("ext", f"{D}/{g}_IsothermFits_IsoData_Kx_extended.mat"))}
S = sorted(set(r[0] for r in list(csv.reader(open("/home/claude/x/v86/proc_up/reference.csv", newline="", encoding="utf-8-sig")))[1:] if r)); T = 298.0
pm = {k: np.load(f"/home/claude/x/v86/work/permof_{k}.npy") for k in ("kx", "ext")}
for g, P in (("N2", 0.85e5), ("CO2", 0.15e5)):
    v = {k: np.array([q(F[(g, k)][s], P, T) for s in S]) for k in ("old", "ref", "kx", "ext")}
    d_new_old = 100 * (v["ref"] / v["old"] - 1); print(f"== {g} at {P / 1e5:g} bar, 298 K, 37 MOFs: new reference fit against earlier reference fit: median |d| {np.median(abs(d_new_old)):.1f}%, above 10%: {int((abs(d_new_old) > 10).sum())} MOFs, above 20%: {int((abs(d_new_old) > 20).sum())}")
    for k in ("kx", "ext"):
        a = 100 * (v[k] / v["ref"] - 1); b = 100 * (v[k] / v["old"] - 1); print(f"   {k}: against the new reference fit median |d| {np.median(abs(a)):.1f}% (above 20%: {int((abs(a) > 20).sum())}); against the earlier reference fit median |d| {np.median(abs(b)):.1f}% (above 20%: {int((abs(b) > 20).sum())})")
    for i in np.argsort(-abs(d_new_old))[:5]:
        print(f"     {S[i]:24s} loading: earlier ref {v['old'][i]:.4g}, new ref {v['ref'][i]:.4g} ({d_new_old[i]:+.0f}%), K(x) {v['kx'][i]:.4g}, extended {v['ext'][i]:.4g} | purity difference K(x) {pm['kx'][i, 0]:+.1f}, extended {pm['ext'][i, 0]:+.1f} points")
