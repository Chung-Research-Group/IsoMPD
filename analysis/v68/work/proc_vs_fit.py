"""Per MOF: difference of the process results (K(x) isotherms against reference isotherms at the same operating points) against the difference of the isotherm models themselves.
A process difference that does not shrink for MOFs whose two isotherm models agree does not come from the predicted isotherms."""
import sys, csv, numpy as np
from scipy.stats import spearmanr
exec(open("/home/claude/x/v68/work/fit_compare2.py").read().split("D, OLD = sys.argv")[0])
D = "/home/claude/x/v68/fits_zip"; OLD = "/home/claude/repo_v14c/data/process/execution_inputs/reevaluation_reference/IsoParams"
F = {(g, k): load(f) for g in ("CO2", "N2") for k, f in (("old", f"{OLD}/{g}_IsothermFits.mat"), ("kx", f"{D}/{g}_IsothermFits_IsoData_Kx.mat"), ("ext", f"{D}/{g}_IsothermFits_IsoData_Kx_extended.mat"))}
rd = lambda f: list(csv.reader(open(f, newline="", encoding="utf-8-sig")))
R_ = rd("/home/claude/repo_v14c/data/process/true_pareto_with_singlepoint_recovery.csv"); h = {x: i for i, x in enumerate(R_[0])}; R_ = R_[1:]
ref = dict(s=[r[h["Structure"]] for r in R_], pu=np.array([float(r[h["Rerun Purity (-)"]]) for r in R_]), re=np.array([float(r[h["Rerun Recovery (-)"]]) for r in R_]), c=np.array([float(r[h["Rerun costTotal ($/tonne)"]]) for r in R_]))
S = sorted(set(ref["s"])); idx = {s: np.array([i for i, x in enumerate(ref["s"]) if x == s]) for s in S}; T = 298.0
for key, f in (("kx", "/home/claude/x/v68/proc_in/kx.csv"), ("ext", "/home/claude/x/v68/proc_in/kx_extended.csv")):
    M = rd(f)[1:]; pu = np.array([float(r[10]) for r in M]); re = np.array([float(r[11]) for r in M]); rows = []
    for s in S:
        dq = 100 * (q(F[("CO2", key)][s], 0.15e5, T) / q(F[("CO2", "old")][s], 0.15e5, T) - 1); dn = 100 * (q(F[("N2", key)][s], 0.85e5, T) / q(F[("N2", "old")][s], 0.85e5, T) - 1)
        dq1 = 100 * (q(F[("CO2", key)][s], 0.01e5, T) / q(F[("CO2", "old")][s], 0.01e5, T) - 1); dq7 = 100 * (q(F[("CO2", key)][s], 7e5 * 0.15, T) / q(F[("CO2", "old")][s], 7e5 * 0.15, T) - 1); dn7 = 100 * (q(F[("N2", key)][s], 7e5 * 0.85, T) / q(F[("N2", "old")][s], 7e5 * 0.85, T) - 1)
        rows.append((s, dq, dn, dq1, dq7, dn7, np.median(100 * (pu[idx[s]] - ref["pu"][idx[s]])), np.median(100 * (re[idx[s]] - ref["re"][idx[s]])), len(idx[s])))
    a = np.array([r[1:8] for r in rows]); dev = np.max(np.abs(a[:, :5]), axis=1)
    print(f"== {key}: Spearman over 37 MOFs between the largest isotherm difference (five state points) and |purity difference| {spearmanr(dev, np.abs(a[:, 5]))[0]:.2f}, |recovery difference| {spearmanr(dev, np.abs(a[:, 6]))[0]:.2f}")
    print(f"   MOFs with all five isotherm differences below 5%: {int((dev < 5).sum())}; below 10%: {int((dev < 10).sum())}")
    for lim in (5, 10, 1e9):
        m = dev < lim
        if m.sum(): print(f"   isotherm difference below {lim:g}% ({int(m.sum())} MOFs): purity difference median {np.median(a[m, 5]):+.1f} points (range {a[m, 5].min():+.1f} to {a[m, 5].max():+.1f}), recovery difference median {np.median(a[m, 6]):+.1f} points (range {a[m, 6].min():+.1f} to {a[m, 6].max():+.1f})")
    print("   five MOFs with the smallest isotherm difference: CO2 0.15 bar, N2 0.85 bar, CO2 0.01 bar, CO2 1.05 bar, N2 5.95 bar (%) | purity, recovery (points)")
    for i in np.argsort(dev)[:5]: r = rows[i]; print(f"     {r[0]:26s} {r[1]:+5.1f} {r[2]:+5.1f} {r[3]:+5.1f} {r[4]:+5.1f} {r[5]:+5.1f} | {r[6]:+6.1f} {r[7]:+6.1f}  ({r[8]} points)")
