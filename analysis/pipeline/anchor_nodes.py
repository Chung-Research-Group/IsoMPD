"""How far does the error fall when ln K is known at one or two fractional loadings from a few extra TMMC macrostates?
The value of ln K at the anchor node(s) is taken from the reference MPD with Gaussian noise (sd 0.03 in ln K) in training and prediction; it is added to the inputs,
and the anchor node itself is not predicted. Inputs: K(x) (3 inputs) and the extended inputs with the emulated saturation energy (ext_cv/common.usat_gc, 1% noise).
Test set of the manuscript (204 MOFs, parent-group means), 298 K. Writes tables/c_anchor_nodes.csv."""
import sys, csv, numpy as np, multiprocessing as mp
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
import routes as R
L = C.load(); grp = L["grp"]; n = len(grp); tr = L["split"] == "train"; idx = np.where((L["split"] == "test") & ~L["excl"])[0]; XN = C.XN
ANCH = [(), (1,), (2,), (3,), (5,), (6,), (8,), (10,), (12,), (2, 8), (3, 8), (2, 6), (3, 6, 10)]
def work(g):
    d = L[g]; B = C.blocks(L, g); ugc, _ = C.usat_gc(d); B["usat_real"] = (ugc * (1.0 + 0.01 * np.random.default_rng(99).standard_normal(n)))[:, None]
    noise = 0.03 * np.random.default_rng(7).standard_normal(d["Y"].shape); Yn = d["Y"] + noise; out = {}
    for name, keys in (("kx", ["base"]), ("ext_usat", ["base", "geo", "mass", "xw", "xn", "usat_real"])):
        Z0 = C.design(B, keys)
        for A in ANCH:
            Z = np.c_[Z0, Yn[:, list(A)] - d["k0"][:, None]] if A else Z0; Kp = np.empty((len(idx), 14)); Kp[:, 0] = d["k0"][idx]
            for j in range(1, 14):
                Kp[:, j] = Yn[idx, j] if j in A else R.fit(Z[tr], d["Y"][tr, j] - d["k0"][tr]).predict(Z[idx]) + d["k0"][idx]
            out[(name, A)] = C.errors(d, Kp, idx)
    return g, out
def boot(x, nb=5000, seed=0):
    r = np.random.default_rng(seed); s = np.median(x[r.integers(0, len(x), (nb, len(x)))], axis=1); return np.percentile(s, 2.5), np.percentile(s, 97.5)
if __name__ == "__main__":
    with mp.Pool(3) as pool: res = dict(pool.map(work, C.GASES))
    rows = []
    for g in C.GASES:
        for (name, A), e in res[g].items():
            gm = C.group_means(e, grp[idx])[1]; ref = C.group_means(res[g][(name, ())], grp[idx])[1]; dd = gm - ref; lo, hi = boot(dd) if A else (0.0, 0.0)
            rows.append(dict(gas=g, inputs=name, anchors=" ".join(f"{XN[a]:g}" for a in A) or "none", median=round(float(np.median(gm)), 2), p90=round(float(np.quantile(gm, .9)), 2), diff=round(float(np.median(dd)), 2), lo=round(float(lo), 2), hi=round(float(hi), 2)))
    with open("/home/claude/x/v14/c/tables/c_anchor_nodes.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for name in ("kx", "ext_usat"):
        print(f"\n{name}: median RMSRE (P90), CO2 | CH4 | N2")
        for A in ANCH:
            a = " ".join(f"{XN[x]:g}" for x in A) or "none"; print(f"  anchors at x = {a:14s} " + " | ".join(f"{r['median']:5.2f} ({r['p90']:5.1f})" for g in C.GASES for r in rows if r["gas"] == g and r["inputs"] == name and r["anchors"] == a))
