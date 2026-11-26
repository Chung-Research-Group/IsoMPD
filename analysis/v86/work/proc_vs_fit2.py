"""Per MOF: difference of the process results (model isotherms against reference isotherms, same operating points, corrected reference of 24 Nov)
against the difference of the fitted isotherm models themselves (fits of IsoData_v48 for the reference and for the two models)."""
import sys, csv, numpy as np
from scipy.stats import spearmanr
exec(open("/home/claude/x/v68/work/fit_compare2.py").read().split("D, OLD = sys.argv")[0])
D = "/home/claude/x/v68/fits_zip"
F = {(g, k): load(f"{D}/{g}_IsothermFits_IsoData_{n}.mat") for g in ("CO2", "N2") for k, n in (("ref", "reference"), ("kx", "Kx"), ("ext", "Kx_extended"))}
S = sorted(set(r[0] for r in list(csv.reader(open("/home/claude/x/v86/proc_up/reference.csv", newline="", encoding="utf-8-sig")))[1:] if r)); T = 298.0
pts = (("CO2", 0.15e5), ("N2", 0.85e5), ("CO2", 0.01e5), ("CO2", 1.05e5), ("N2", 5.95e5))
for key in ("kx", "ext"):
    pm = np.load(f"/home/claude/x/v86/work/permof_{key}.npy"); iso = np.array([[100 * (q(F[(g, key)][s], P, T) / q(F[(g, "ref")][s], P, T) - 1) for g, P in pts] for s in S]); dev = np.max(np.abs(iso), axis=1)
    sel = iso[:, 0] - iso[:, 1]                                   # CO2 at 0.15 bar minus N2 at 0.85 bar: change of the selectivity at feed conditions, in percent
    print(f"== {key}: isotherm-model differences over {len(S)} MOFs: CO2 0.15 bar median {np.median(iso[:, 0]):+.1f}% (median |d| {np.median(abs(iso[:, 0])):.1f}%), N2 0.85 bar median {np.median(iso[:, 1]):+.1f}% (median |d| {np.median(abs(iso[:, 1])):.1f}%)")
    print(f"   Spearman of the largest isotherm difference with |purity| {spearmanr(dev, abs(pm[:, 0]))[0]:.2f}, |recovery| {spearmanr(dev, abs(pm[:, 1]))[0]:.2f}, |cost| {spearmanr(dev, abs(pm[:, 2]))[0]:.2f}")
    print(f"   signed: purity difference with (CO2 minus N2 difference) {spearmanr(sel, pm[:, 0])[0]:.2f}; with CO2 at 0.15 bar {spearmanr(iso[:, 0], pm[:, 0])[0]:.2f}; with N2 at 0.85 bar {spearmanr(iso[:, 1], pm[:, 0])[0]:.2f}; recovery with CO2 at 0.01 bar {spearmanr(iso[:, 2], pm[:, 1])[0]:.2f}; cost with CO2 at 0.15 bar {spearmanr(iso[:, 0], pm[:, 2])[0]:.2f}")
    for lim in (5, 10, 1e9):
        m = dev < lim
        if m.sum(): print(f"   largest isotherm difference below {lim:g}% ({int(m.sum())} MOFs): median |purity| {np.median(abs(pm[m, 0])):.1f} points (largest {abs(pm[m, 0]).max():.1f}), |recovery| {np.median(abs(pm[m, 1])):.1f} points, |cost| {np.median(abs(pm[m, 2])):.1f}%")
    for s in ("2016[Co][sql]2[ASR]3", "2010[Sm][flu]3[ASR]1", "2018[Cd][sql]2[ASR]3", "2014[Co][nan]3[ASR]14"):
        i = S.index(s); print(f"     {s:24s} isotherm differences (%): " + " ".join(f"{x:+6.1f}" for x in iso[i]) + f" | purity {pm[i, 0]:+.1f}, recovery {pm[i, 1]:+.1f} points, cost {pm[i, 2]:+.0f}%")
