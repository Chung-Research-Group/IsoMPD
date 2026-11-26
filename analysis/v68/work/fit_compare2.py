"""Compare isotherm-model parameters: reference fits behind the Pareto optimization (old files), reference fits of the new archive, K(x) and extended K(x) fits of the new archive.
Structure names are MATLAB string objects; they are decoded from the object store of each file in the order of the object numbers."""
import sys, h5py, numpy as np
R = 8.314462618
def names(h):
    out = []
    for ref in np.array(h["#subsystem#/MCOS"]).ravel():
        ds = h[ref]
        if isinstance(ds, h5py.Dataset) and ds.dtype == np.uint64 and ds.size > 5:
            a = np.array(ds).ravel()
            if a[0] == 1 and a[1] == 2 and a[2] == 1 and a[3] == 1: n = int(a[4]); out.append(np.frombuffer(a[5:].astype("<u8").tobytes(), dtype="<u2")[:n].astype(np.uint8).tobytes().decode("latin1"))
    return out
def load(f):
    out = {}
    with h5py.File(f, "r") as h:
        g = h["results"]; n = g["struc"].shape[0]; nm = names(h); ids = [int(np.array(h[g["struc"][i, 0]]).ravel()[4]) for i in range(n)]
        assert len(nm) >= max(ids), (len(nm), max(ids))
        for i in range(n):
            v = lambda name: np.array(h[g[name][i, 0]]).ravel().astype(float)
            out[nm[ids[i] - 1]] = dict(p=v("params"), dH=v("dH"), T=v("refT"))
    return out
def q(d, P, T):
    p = d["p"]; b = lambda bk: bk * np.exp(-d["dH"][0] / R * (1 / T - 1 / d["T"][0])); return sum(p[2 * k] * b(p[2 * k + 1]) * P / (1 + b(p[2 * k + 1]) * P) for k in range(len(p) // 2))
D, OLD = sys.argv[1], sys.argv[2]; structs = [l.strip() for l in open(sys.argv[3]) if l.strip()]
F = {(g, k): load(f) for g in ("CO2", "N2") for k, f in (("old", f"{OLD}/{g}_IsothermFits.mat"), ("ref", f"{D}/{g}_IsothermFits_IsoData_reference.mat"), ("kx", f"{D}/{g}_IsothermFits_IsoData_Kx.mat"), ("ext", f"{D}/{g}_IsothermFits_IsoData_Kx_extended.mat"))}
print("names decoded, e.g.:", list(F[("CO2", "ref")])[:2], "| old file:", len(F[("CO2", "old")]), "entries, e.g.", list(F[("CO2", "old")])[:2])
ss = [s for s in structs if all(s in F[(g, k)] for g in ("CO2", "N2") for k in ("old", "ref", "kx", "ext"))]; print("MOFs of the process files found in all fit files:", len(ss), "of", len(structs))
stat = lambda x: f"median {np.median(x):+.1f}%, median |.| {np.median(np.abs(x)):.1f}%, 90th {np.percentile(np.abs(x), 90):.1f}%, max {np.abs(x).max():.0f}%"
T = 298.0
for a, b in (("ref", "old"), ("kx", "ref"), ("ext", "ref"), ("kx", "old")):
    print(f"-- {a} against {b}, 298 K, {len(ss)} MOFs")
    for g, P in (("CO2", 0.15e5), ("CO2", 1.0e5), ("N2", 0.85e5)): print(f"   {g} loading at {P / 1e5:.2f} bar:", stat([100 * (q(F[(g, a)][s], P, T) / q(F[(g, b)][s], P, T) - 1) for s in ss]))
    wc = lambda k, s: q(F[("CO2", k)][s], 0.15e5, T) - q(F[("CO2", k)][s], 0.01e5, T); sel = lambda k, s: q(F[("CO2", k)][s], 0.15e5, T) / q(F[("N2", k)][s], 0.85e5, T)
    print("   CO2 working capacity 0.15 to 0.01 bar:", stat([100 * (wc(a, s) / wc(b, s) - 1) for s in ss])); print("   ideal CO2/N2 selectivity:", stat([100 * (sel(a, s) / sel(b, s) - 1) for s in ss]))
    dh = np.array([(F[("CO2", a)][s]["dH"][0] - F[("CO2", b)][s]["dH"][0]) / 1e3 for s in ss]); dn = np.array([(F[("N2", a)][s]["dH"][0] - F[("N2", b)][s]["dH"][0]) / 1e3 for s in ss])
    print(f"   heat of adsorption (kJ/mol): CO2 median {np.median(dh):+.2f}, max |.| {np.abs(dh).max():.1f}; N2 median {np.median(dn):+.2f}, max |.| {np.abs(dn).max():.1f}")
s = ss[0]; print("example", s, "| CO2 old", np.round(F[("CO2", "old")][s]["p"], 7), F[("CO2", "old")][s]["dH"], "| CO2 new reference", np.round(F[("CO2", "ref")][s]["p"], 7), F[("CO2", "ref")][s]["dH"])
