"""Fitted isotherm models against the isotherm tables they were fitted to (IsoData_v48), at feed conditions and 298 K, for the 37 MOFs of the process comparison.
Loading of the table by log-log interpolation in pressure. Sets: reference (new fit of 24 Nov campaign and the earlier fit), K(x), extended K(x)."""
import sys, csv, numpy as np
exec(open("/home/claude/x/v68/work/fit_compare2.py").read().split("D, OLD = sys.argv")[0])
D = "/home/claude/x/v68/fits_zip"; OLD = "/home/claude/repo_v14c/data/process/execution_inputs/reevaluation_reference/IsoParams"; ISO = "/home/claude/x/v48/student_request/IsoData_v48"
F = {(g, k): load(f) for g in ("CO2", "N2") for k, f in (("old", f"{OLD}/{g}_IsothermFits.mat"), ("ref", f"{D}/{g}_IsothermFits_IsoData_reference.mat"), ("kx", f"{D}/{g}_IsothermFits_IsoData_Kx.mat"), ("ext", f"{D}/{g}_IsothermFits_IsoData_Kx_extended.mat"))}
S = sorted(set(r[0] for r in list(csv.reader(open("/home/claude/x/v86/proc_up/reference.csv", newline="", encoding="utf-8-sig")))[1:] if r))
def data(setname, s, g, P, T=298):
    a = np.loadtxt(f"{ISO}/IsoData_{setname}/{s}/{g}/{T}/isotherms.csv", delimiter=","); m = a[:, 1] > 0; return float(np.exp(np.interp(np.log(P), np.log(a[m, 0]), np.log(a[m, 1]))))
pm = {k: np.load(f"/home/claude/x/v86/work/permof_{k}.npy") for k in ("kx", "ext")}
for g, P in (("N2", 0.85e5), ("CO2", 0.15e5), ("CO2", 0.01e5)):
    dr = np.array([data("reference", s, g, P) for s in S]); print(f"== {g} at {P / 1e5:g} bar, 298 K ({len(S)} MOFs)")
    for lab, k, setname in (("earlier reference fit", "old", "reference"), ("new reference fit", "ref", "reference"), ("K(x) fit", "kx", "Kx"), ("extended fit", "ext", "Kx_extended")):
        d = np.array([data(setname, s, g, P) for s in S]); f = np.array([q(F[(g, k)][s], P, 298.0) for s in S]); e = 100 * (f / d - 1)
        print(f"   {lab:22s} against its own table: median |d| {np.median(abs(e)):5.1f}%, above 10%: {int((abs(e) > 10).sum()):2d}, above 20%: {int((abs(e) > 20).sum()):2d}, largest {abs(e).max():.0f}% ({S[int(np.argmax(abs(e)))]})")
    for k, setname in (("kx", "Kx"), ("ext", "Kx_extended")):
        d = np.array([data(setname, s, g, P) for s in S]); e = 100 * (d / dr - 1); print(f"   tables themselves, {setname} against reference: median |d| {np.median(abs(e)):.1f}%, above 20%: {int((abs(e) > 20).sum())}")
    if g == "N2":
        f = np.array([q(F[(g, "ref")][s], P, 298.0) for s in S]); e = 100 * (f / dr - 1)
        for i in np.argsort(-abs(e))[:6]: print(f"     {S[i]:24s} table {dr[i]:.4g}, new reference fit {f[i]:.4g} ({e[i]:+.0f}%), earlier fit {q(F[(g, 'old')][S[i]], P, 298.0):.4g}, K(x) table {data('Kx', S[i], g, P):.4g} | purity difference K(x) {pm['kx'][i, 0]:+.1f}, extended {pm['ext'][i, 0]:+.1f} points")
        bad = abs(e) > 20; print(f"   MOFs whose new reference N2 fit departs from its table by more than 20%: {int(bad.sum())}; median |purity difference| there: K(x) {np.median(abs(pm['kx'][bad, 0])):.1f}, extended {np.median(abs(pm['ext'][bad, 0])):.1f} points; elsewhere: K(x) {np.median(abs(pm['kx'][~bad, 0])):.1f}, extended {np.median(abs(pm['ext'][~bad, 0])):.1f}")
