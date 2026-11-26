"""Pilot: do simple additional inputs lower the isotherm error of the K(x) model? Inputs are added to (ln K(0), ln N_max, their difference, U_W).
Selection on the validation set (210 MOFs, not used by the tree models); the test set (204 MOFs) is reported for every variant.
Error: RMSRE of the isotherm at 298 K, 0.05 to 100 bar, median over the parent-group means; paired difference to the K(x) model with a bootstrap CI."""
import csv, sys, collections, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
sys.path.insert(0, "/home/claude/paper/scripts"); import kcurve_model as km
EXCL = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 - 1e-12; GEO = R.GEO; D = R.D; rng = np.random.default_rng(7)
L = {}
for g in R.GASES:
    X, names, ln, n, ids, split = km.load_gas(D, g); c = {k: names.index(k) for k in names}
    en = np.load(D / f"ml_package/data/reweighting_energy_{g}.npz")["energy_K"]; W = np.load(D / f"ml_package/data/widom_{g}.npz")
    L[g] = dict(X=X, c=c, ln=ln, n=n, ids=ids, split=split, en=en, k0=W["lnK0"], uw=W["energy_K"], Mc=np.array([R.cell_mass(m) for m in ids]))
assert all(list(L[g]["ids"]) == list(L["CO2"]["ids"]) for g in R.GASES)
def boot(x, nb=10000, seed=0):
    r = np.random.default_rng(seed); s = np.median(x[r.integers(0, len(x), (nb, len(x)))], axis=1); return np.percentile(s, 2.5), np.percentile(s, 97.5)
rows = []
for g in ("CO2", "CH4", "N2"):
    d = L[g]; X, c, ln, n, ids, split, en, k0, uw, Mc = (d[k] for k in ("X", "c", "ln", "n", "ids", "split", "en", "k0", "uw", "Mc"))
    Nmax = (n - 1).astype(float); lnN = np.log(Nmax); tr = split == "train"; others = [h for h in R.GASES if h != g]
    Y = np.array([km.lnk_nodes(ln[i], n[i]) for i in range(len(ids))]); grp = np.array([R.GRP[str(m)] for m in ids])
    base = np.c_[k0, lnN, k0 - lnN, uw]; geo = X[:, [c[k] for k in GEO]]
    xw = np.column_stack([L[h]["k0"] for h in others] + [L[h]["uw"] for h in others]); xn = np.column_stack([np.log((L[h]["n"] - 1).astype(float)) for h in others])
    ns = np.maximum(1, np.round(Nmax / 1.1)).astype(int); usat = np.array([(en[i, min(ns[i], n[i] - 1)] - en[i, 0]) / min(ns[i], n[i] - 1) for i in range(len(ids))])     # energy per molecule at saturation (by-product of the saturation run; here from the reference energies)
    q0 = [R.loading(R.norm(ln[i, :n[i]]), en[i, :n[i]] - en[i, 0], 298.0, P) for i in range(len(ids))]
    q1 = np.array([np.interp(0.0, np.log(P), q0[i]) for i in range(len(ids))]) * np.exp(0.02 * rng.standard_normal(len(ids)))                                      # loading at 1 bar from one GCMC run, 2 percent noise
    V = {"K(x) model": base,
         "+ geometry (5)": np.c_[base, geo],
         "+ cell mass, density, void fraction": np.c_[base, np.log(Mc), geo[:, [GEO.index("density"), GEO.index("void_fraction")]]],
         "+ Widom of the other gases": np.c_[base, xw],
         "+ N_max of the other gases": np.c_[base, xn],
         "+ Widom and N_max of the other gases": np.c_[base, xw, xn],
         "+ energy at saturation": np.c_[base, usat],
         "+ geometry, other gases, energy at saturation": np.c_[base, geo, np.log(Mc), xw, xn, usat],
         "+ one GCMC point at 1 bar": np.c_[base, np.log(np.maximum(q1, 1e-12)), np.log(np.maximum(q1, 1e-12)) - lnN]}
    res = {}
    for name, Z in V.items():
        Kp = np.c_[k0, np.column_stack([R.fit(Z[tr], Y[tr, j] - k0[tr]).predict(Z) for j in range(1, 14)]) + k0[:, None]]; e = np.full(len(ids), np.nan)
        for i in np.where(split != "train")[0]:
            if str(ids[i]) in EXCL: continue
            q = R.loading(km.lnpi_from_nodes(Kp[i], n[i]), en[i, :n[i]] - en[i, 0], 298.0, P); fl = max(1e-8, 1e-6 * q0[i].max()); e[i] = 100 * np.sqrt(np.mean((((q - q0[i]) / np.maximum(q0[i], fl))[EV]) ** 2))
        res[name] = e
    for name in V:
        out = dict(gas=g, inputs=name, n_inputs=V[name].shape[1])
        for sp in ("validation", "test"):
            m = (split == sp) & np.isfinite(res[name]); G = sorted(set(grp[m])); a = np.array([res[name][m & (grp == x)].mean() for x in G]); b = np.array([res["K(x) model"][m & (grp == x)].mean() for x in G])
            lo, hi = boot(a - b); out.update({f"{sp}_median": np.median(a), f"{sp}_diff_median": np.median(a - b), f"{sp}_diff_lo": lo, f"{sp}_diff_hi": hi, f"{sp}_p90": np.percentile(a, 90)})
        rows.append(out); print(f"{g:4s} {name:48s} val {out['validation_median']:5.2f} ({out['validation_diff_median']:+.2f}) | test {out['test_median']:5.2f} (diff {out['test_diff_median']:+.2f}, CI {out['test_diff_lo']:+.2f} to {out['test_diff_hi']:+.2f}), p90 {out['test_p90']:.1f}", flush=True)
with open(R.TAB / "c_descriptor_pilot.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
