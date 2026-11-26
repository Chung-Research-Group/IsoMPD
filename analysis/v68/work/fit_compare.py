"""Compare the isotherm-model parameters behind the process evaluation: reference fits used for the Pareto optimization (old files), reference fits of the new archive, and the K(x) and extended K(x) fits of the new archive."""
import sys, h5py, numpy as np
R = 8.314462618
def load(f):
    out = {}
    with h5py.File(f, "r") as h:
        g = h["results"]; n = g["struc"].shape[0]
        def val(name, i):
            v = np.array(h[g[name][i, 0]]); return "".join(chr(c) for c in v.ravel()) if v.dtype == np.uint16 else v.ravel().astype(float)
        for i in range(n): out[val("struc", i)] = dict(model=val("modelName", i), p=val("params", i), dH=val("dH", i), T=val("refT", i), rmse=val("RMSE", i))
    return out
def q(d, P, T, qs=None):
    p = d["p"]; n = len(p) // 2; dH = d["dH"][0]; Tf = d["T"][0]; tot = 0.0
    for k in range(n):
        qsk, bk = p[2 * k], p[2 * k + 1]; b = bk * np.exp(-dH / R * (1 / T - 1 / Tf)); tot += qsk * b * P / (1 + b * P)
    return tot
D = sys.argv[1]; OLD = sys.argv[2]; structs = [l.strip() for l in open(sys.argv[3]) if l.strip()]
F = {(g, k): load(f) for g in ("CO2", "N2") for k, f in (("old", f"{OLD}/{g}_IsothermFits.mat"), ("ref", f"{D}/{g}_IsothermFits_IsoData_reference.mat"), ("kx", f"{D}/{g}_IsothermFits_IsoData_Kx.mat"), ("ext", f"{D}/{g}_IsothermFits_IsoData_Kx_extended.mat"))}
s0 = structs[0]
for g in ("CO2", "N2"):
    for k in ("old", "ref", "kx"): d = F[(g, k)].get(s0); print(g, k, "|", (d["model"], np.round(d["p"], 6), np.round(d["dH"], 1), d["T"]) if d else "missing", "| n structures", len(F[(g, k)]))
print("structures of the process files found: old", sum(s in F[("CO2", "old")] for s in structs), "new", sum(s in F[("CO2", "ref")] for s in structs), "of", len(structs))
ss = [s for s in structs if s in F[("CO2", "old")] and s in F[("CO2", "ref")]]
def stat(x): x = np.array(x); return f"median {np.median(x):+.1f}%, median |.| {np.median(abs(x)):.1f}%, 90th {np.percentile(abs(x), 90):.1f}%, max {abs(x).max():.0f}%"
for T in (298.0,):
    for a, b in (("ref", "old"), ("kx", "ref"), ("ext", "ref"), ("kx", "old")):
        print(f"-- {a} against {b} at {T:.0f} K ({len(ss)} MOFs)")
        for g, P in (("CO2", 0.15e5), ("CO2", 0.1e5), ("CO2", 1.0e5), ("N2", 0.85e5), ("N2", 0.1e5)):
            print(f"   {g} loading at {P / 1e5:.2f} bar:", stat([100 * (q(F[(g, a)][s], P, T) / q(F[(g, b)][s], P, T) - 1) for s in ss]))
        wc = [100 * ((q(F[("CO2", a)][s], 0.15e5, T) - q(F[("CO2", a)][s], 0.01e5, T)) / (q(F[("CO2", b)][s], 0.15e5, T) - q(F[("CO2", b)][s], 0.01e5, T)) - 1) for s in ss]
        sel = [100 * ((q(F[("CO2", a)][s], 0.15e5, T) / q(F[("N2", a)][s], 0.85e5, T)) / (q(F[("CO2", b)][s], 0.15e5, T) / q(F[("N2", b)][s], 0.85e5, T)) - 1) for s in ss]
        dh = [F[("CO2", a)][s]["dH"][0] / 1e3 - F[("CO2", b)][s]["dH"][0] / 1e3 for s in ss]; dhn = [F[("N2", a)][s]["dH"][0] / 1e3 - F[("N2", b)][s]["dH"][0] / 1e3 for s in ss]
        print("   CO2 working capacity 0.15 to 0.01 bar:", stat(wc)); print("   ideal CO2/N2 selectivity (0.15 and 0.85 bar):", stat(sel)); print(f"   dH difference (kJ/mol): CO2 median {np.median(dh):+.2f}, max |.| {np.abs(dh).max():.1f}; N2 median {np.median(dhn):+.2f}, max |.| {np.abs(dhn).max():.1f}")
        print("   model type equal (CO2):", sum(F[("CO2", a)][s]["model"] == F[("CO2", b)][s]["model"] for s in ss), "of", len(ss))
