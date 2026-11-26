"""Independent re-implementation of the pilot pipeline for the check (v25).
Reused from the project: data paths and loader (km.load_gas, R.D), R.GRP, R.cell_mass, R.GEO and the regressor R.fit
(same GBT settings). Re-implemented here: ln K nodes, MPD rebuild, isotherm at 298 K, RMSRE, feature blocks, group statistics."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")          # one thread per worker process (2 cores, 2 workers)
import sys, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
sys.path.insert(0, "/home/claude/paper/scripts"); import kcurve_model as km

OUT = "/home/claude/x/v14/c/ext_cv"
EXCL = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}
GASES = ("CO2", "CH4", "N2")
XN = np.array([0.0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
T0, P0 = 298.0, 0.1                                     # reference state of the stored MPDs (K, bar)
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 - 1e-12; LP = np.log(P / P0)

def nodes_from_lnpi(lnpi, n):
    """ln K(N) = ln[(N+1) Pi(N+1)/Pi(N)], N = 0..n-2, interpolated to the 14 fractional loadings."""
    N = np.arange(n - 1); lnK = lnpi[1:n] - lnpi[:n - 1] + np.log(N + 1.0); return np.interp(XN * (n - 2), N, lnK)

def lnpi_from_nodes(y, n):
    N = np.arange(n - 1); lnK = np.interp(N, XN * (n - 2), y); return np.concatenate([[0.0], np.cumsum(lnK - np.log(N + 1.0))])

def isotherm(l, lp=LP):
    """Mean N at 298 K (the temperature of the stored MPD; no energy enters) at pressures exp(lp) * P0."""
    N = np.arange(len(l)); z = l[None, :] + lp[:, None] * N[None, :]; z -= z.max(1, keepdims=True); w = np.exp(z); return (w * N).sum(1) / w.sum(1)

def rmsre(q, q0):
    fl = max(1e-8, 1e-6 * q0.max()); return 100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2))

def load():
    L = {}
    for g in GASES:
        X, names, ln, n, ids, split = km.load_gas(R.D, g); ids = np.array([str(m) for m in ids])
        E = np.load(R.D / f"ml_package/data/reweighting_energy_{g}.npz", allow_pickle=True); V = np.load(R.D / f"ml_package/data/reweighting_variance_{g}.npz", allow_pickle=True)
        W = np.load(R.D / f"ml_package/data/widom_{g}.npz", allow_pickle=True); SG = np.load(R.D / f"ml_package/data/saturation_energy_{g}.npz", allow_pickle=True)
        for Z in (E, V, W, SG): assert [str(m) for m in Z["mof_ids"]] == list(ids), "row order differs"
        en = E["energy_K"]; var = V["variance_K2"]
        Y = np.array([nodes_from_lnpi(ln[i], n[i]) for i in range(len(ids))]); q0 = [isotherm(ln[i, :n[i]]) for i in range(len(ids))]
        U = np.array([R.u_nodes(en[i], n[i]) for i in range(len(ids))])                      # energy per molecule at the 14 nodes (model of the macrostate energies)
        L[g] = dict(X=X, names=names, ln=ln, n=n, ids=ids, split=split, en=en, var=var, k0=W["lnK0"], uw=W["energy_K"], us=SG["usat_K"], Y=Y, U=U, q0=q0)
    ids = L["CO2"]["ids"]
    for g in GASES: assert np.array_equal(L[g]["ids"], ids) and np.array_equal(L[g]["split"], L["CO2"]["split"])
    L["ids"] = ids; L["split"] = L["CO2"]["split"]; L["grp"] = np.array([R.GRP[m] for m in ids]); L["Mc"] = np.array([R.cell_mass(m) for m in ids])
    L["excl"] = np.array([m in EXCL for m in ids])
    return L

def usat_at(d, Ns):
    """[e(Ns) - e(0)]/Ns from the reference macrostate energies (298 K); Ns: integer array."""
    Ns = np.minimum(np.maximum(1, Ns), d["n"] - 1).astype(int); r = np.arange(len(Ns)); return (d["en"][r, Ns] - d["en"][r, 0]) / Ns
def usat_pilot(d): return usat_at(d, np.round((d["n"] - 1.0) / 1.1))
def usat_09(d): return usat_at(d, np.round(0.9 * (d["n"] - 1.0) / 1.1))
def usat_nmax(d): return usat_at(d, d["n"] - 1)
def usat_gc(d, T=273.0, Pbar=100.0):
    """Emulation of what the saturation GCMC run reports: grand-canonical <U>/<N> at T, Pbar from the reference MPD,
    reweighted in temperature with the macrostate energies and variances (second-order cumulant expansion)."""
    db = 1.0 / T - 1.0 / T0; u = np.zeros(len(d["n"])); nb = np.zeros(len(d["n"]))
    for i, n in enumerate(d["n"]):
        N = np.arange(n); e = d["en"][i, :n] - d["en"][i, 0]; v = d["var"][i, :n]
        z = d["ln"][i, :n] + N * np.log(Pbar / P0) + N * np.log(T0 / T) - e * db + 0.5 * v * db * db; z -= z.max(); w = np.exp(z); w /= w.sum()
        nb[i] = (w * N).sum(); u[i] = (w * (e - v * db)).sum() / nb[i]
    return u, nb

def blocks(L, g):
    """Input blocks in the column order of the pilot."""
    d = L[g]; oth = [h for h in GASES if h != g]; lnN = np.log(d["n"] - 1.0)
    lnM = np.log(L["Mc"]); base3 = np.c_[d["k0"] - lnM, lnN - lnM, d["k0"] - lnN, d["uw"]]                 # per mass of the simulation cell (version 37)
    return dict(base3=base3, base=np.c_[base3, d["us"]], geo=d["X"][:, [d["names"].index(k) for k in R.GEO]], mass=np.log(L["Mc"])[:, None],
                xw=np.column_stack([L[h]["k0"] - lnM for h in oth] + [L[h]["uw"] for h in oth]), xn=np.column_stack([np.log(L[h]["n"] - 1.0) - lnM for h in oth]),
                xu=np.column_stack([L[h]["us"] for h in oth]), usat=d["us"][:, None])
# baseline: the K(x) model (K_H, U_W, N_sat, U_sat); A: the extended model (18 input quantities); *_nousat: the same without the saturation energies (3 and 15 input quantities)
VARIANTS = {"baseline": ["base"], "nousat": ["base3"], "A": ["base", "geo", "xw", "xn", "xu"], "A_nousat": ["base3", "geo", "xw", "xn"]}        # the cell mass is not an input
def design(B, keys): return np.column_stack([B[k] for k in keys])

def fit_nodes(Z, d, tr):
    return [R.fit(Z[tr], d["Y"][tr, j] - d["k0"][tr]) for j in range(1, 14)]
def predict_nodes(models, Z, d, idx):
    return np.c_[d["k0"][idx], np.column_stack([m.predict(Z[idx]) for m in models]) + d["k0"][idx, None]]
def errors(d, Kp, idx):
    return np.array([rmsre(isotherm(lnpi_from_nodes(Kp[k], d["n"][i])), d["q0"][i]) for k, i in enumerate(idx)])

def fit_u(Z, d, tr):
    return [R.fit(Z[tr], d["U"][tr, j] - d["uw"][tr]) for j in range(14)]
def predict_u(models, Z, d, idx):
    return np.column_stack([m.predict(Z[idx]) for m in models]) + d["uw"][idx, None]
def errors_T(d, Kp, Up, idx, T):
    """RMSRE at temperature T of the isotherm from the predicted K nodes and energy nodes against the reference MPD (first-order extrapolation on both sides)."""
    out = []
    for k, i in enumerate(idx):
        n = d["n"][i]; q0 = R.loading(R.norm(d["ln"][i, :n]), d["en"][i, :n] - d["en"][i, 0], T, P); q = R.loading(R.norm(lnpi_from_nodes(Kp[k], n)), R.eps_from_nodes(Up[k], n), T, P); out.append(rmsre(q, q0))
    return np.array(out)

def group_means(e, g):
    G = np.unique(g); return G, np.array([e[g == x].mean() for x in G])
def boot_median(x, nb=10000, seed=0):
    r = np.random.default_rng(seed); s = np.array([np.median(x[r.integers(0, len(x), len(x))]) for _ in range(nb)]); return np.percentile(s, 2.5), np.percentile(s, 97.5)
