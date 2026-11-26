"""Prediction routes for the v14 analysis. build(g) returns the reference data and, for every route, ln Pi and
macrostate energies (relative to N = 0) of the test MOFs.

Routes that start from the Widom run (Henry coefficient K_H, infinite-dilution energy U_W) and the saturation GCMC run
(saturation loading N_sat, energy per molecule at saturation U_sat):
  langmuir       lattice MPD K(N) = K(0)(1 - N/N_sat) with N_sat = N_max/1.1; constant energy per molecule U_W
  kn2            K(x) and u(x) = [eps(N) - eps(0)]/N at 14 fractional loadings from gradient-boosted trees on (ln K(0), ln N_max), both per mass
                 of the simulation cell (ln[K(0)/M] is the Henry coefficient up to a constant; version 37: the inputs no longer depend on the supercell)
  kn3_nousat     as kn2 with U_W as a third input; u(x) anchored at U_W (the K(x) model of the versions before 22 Nov 2026)
  kn3            the K(x) model: as kn3_nousat with U_sat as a fourth input (the route name is kept from the earlier versions)
  kn3_geo        as kn3_nousat with N_max per mass predicted from five geometric descriptors (no saturation GCMC run, hence no U_sat)
  kn3_geow8      as kn3_nousat with N_max per mass predicted from the geometric descriptors, K(0)/M and U_W (the Widom-only route of the versions up to v35)
  kn3_geow       the Widom-only model (the route name is kept from the earlier versions): no saturation run. ln N_max and U_sat of the three gases are predicted
                 from the Widom results of the three gases and the geometric descriptors (sat_predictions); the K(x) and u(x) regressors take
                 ln[K(0)/M], U_W, the predicted N_max/M and U_sat of the gas, the geometry, and the Widom results and predicted values of the other two gases
                 (11 input quantities), and are trained on the out-of-fold predictions of the training MOFs
The structures that contain Br were removed from the data tree (metadata/excluded_Br_structures.txt).
Other predictors: all_kh (all descriptors + K_H), nn_kh (nearest training MOF with K_H), all (all descriptors, no K_H),
nearest (nearest training MOF, no K_H: its nodes of ln K per mass of the simulation cell)."""
import csv, sys, pickle
from pathlib import Path
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor as HGB
sys.path.insert(0, "/home/claude/paper/scripts"); import kcurve_model as km, mpdlib as ml
D = Path("/home/claude/repo_v48/data"); TAB = Path("/home/claude/x/v14/c/tables"); GASES = ("CO2", "CH4", "N2")
GEO = ["PLD", "LCD", "ASA", "void_fraction", "density"]
META = {r["coreid"]: r for r in csv.DictReader((D / "metadata/MOF_metadata.txt").open(), delimiter="\t")}
GRP = {r["coreid"]: r["group_id"] for r in csv.DictReader(open(D / "metadata/split_assignment.csv"))}
cell_mass = lambda m: float(META[m]["unit_cell_molar_mass_g_mol"]) * int(META[m]["uc_x"]) * int(META[m]["uc_y"]) * int(META[m]["uc_z"]) / 1000.0
norm = lambda l: l - np.logaddexp.reduce(l)
fit = lambda Z, y: HGB(**km.GBT).fit(Z, y)

def lnpi_langmuir(lnk0, cap, n):
    """Lattice (Langmuir) MPD with cap sites on n macrostates: K(N) = K(0) max(1 - N/cap, 1e-12)."""
    N = np.arange(n - 1); return norm(np.r_[0.0, np.cumsum(lnk0 + np.log(np.maximum(1.0 - N / cap, 1e-12)) - np.log(N + 1.0))])

def u_nodes(e, n):
    N = np.arange(1, n); return np.interp(km.XN * (n - 2) + 1, N, (e[1:n] - e[0]) / N)
def eps_from_nodes(u, n):
    N = np.arange(1, n); return np.r_[0.0, np.interp(N, km.XN * (n - 2) + 1, u) * N]

def sat_predictions(cache=True):
    """Widom-only model, first stage: predicted ln N_max and U_sat of the three gases for all structures. Inputs: five geometric descriptors,
    ln of the pore volume per mass, and ln[K(0)/M] and U_W of the three gases (no quantity depends on the supercell). Targets: ln N_max minus ln of the pore volume per cell,
    and U_sat - U_W (structures with a defined U_sat). For the training MOFs the predictions are out of fold (five folds over the parent groups, seed 7);
    for the other MOFs they come from the models of the whole training set, which are stored for the test with short Widom insertions."""
    f = TAB / "sat_pred.pkl"
    if cache and f.exists(): return pickle.load(open(f, "rb"))
    L = {}
    for h in GASES:
        X, names, ln, n, ids, split = km.load_gas(D, h); W = np.load(D / f"ml_package/data/widom_{h}.npz"); SG = np.load(D / f"ml_package/data/saturation_energy_{h}.npz")
        assert [str(x) for x in W["mof_ids"]] == [str(x) for x in ids] == [str(x) for x in SG["mof_ids"]]
        L[h] = dict(X=X, c={k: names.index(k) for k in names}, n=n, ids=[str(x) for x in ids], split=split, k0=W["lnK0"], uw=W["energy_K"], us=SG["usat_K"])
    ids = L["CO2"]["ids"]; split = L["CO2"]["split"]; assert all(L[h]["ids"] == ids for h in GASES)
    geo = L["CO2"]["X"][:, [L["CO2"]["c"][k] for k in GEO]]; PLD, LCD, ASA, VF, RHO = geo.T; Mc = np.array([cell_mass(m) for m in ids]); lnMc = np.log(Mc)
    lnVp = np.log(VF) + lnMc - np.log(RHO); lnVg = np.log(VF) - np.log(RHO); SAc = ASA * Mc
    F2 = np.c_[geo, lnVg, np.column_stack([L[h]["k0"] - lnMc for h in GASES] + [L[h]["uw"] for h in GASES])]
    lnN = {h: np.log(L[h]["n"] - 1.0) for h in GASES}; grp = np.array([GRP[m] for m in ids]); itr = np.where(split == "train")[0]
    def models(train_idx):
        out = {}
        for h in GASES:
            mN = fit(F2[train_idx], (lnN[h] - lnVp)[train_idx]); nhat = mN.predict(F2) + lnVp
            ok = train_idx[np.isfinite(L[h]["us"][train_idx])]; F3 = np.c_[F2, nhat - lnVp]; mU = fit(F3[ok], (L[h]["us"] - L[h]["uw"])[ok]); out[h] = (mN, mU, nhat, mU.predict(F3) + L[h]["uw"])
        return out
    Gt = np.unique(grp[itr]); perm = np.random.default_rng(7).permutation(len(Gt)); fo = {}
    for k, part in enumerate(np.array_split(Gt[perm], 5)):
        for x in part: fo[x] = k
    full = models(itr); NH = {h: full[h][2].copy() for h in GASES}; UH = {h: full[h][3].copy() for h in GASES}; fk = np.array([fo[grp[i]] for i in itr])
    for k in range(5):
        s = models(itr[fk != k]); held = itr[fk == k]
        for h in GASES: NH[h][held] = s[h][2][held]; UH[h][held] = s[h][3][held]
    out = dict(ids=ids, NH=NH, UH=UH, geo=geo, lnMc=lnMc, lnVp=lnVp, lnVg=lnVg, SAc=SAc, models={h: full[h][:2] for h in GASES})
    pickle.dump(out, open(f, "wb")); return out

def design_widom(g, k0, uw, NH, UH, geo, lnMc, lnVp):
    """Inputs of the K(x) and u(x) regressors of the Widom-only model. k0, uw, NH, UH: dicts with one array per gas (k0 and NH per cell; they enter per mass)."""
    oth = [h for h in GASES if h != g]
    return np.c_[k0[g] - lnMc, NH[g] - lnMc, k0[g] - NH[g], uw[g], UH[g], geo, lnVp - lnMc, np.column_stack([k0[h] - lnMc for h in oth] + [uw[h] for h in oth] + [NH[h] - lnMc for h in oth] + [UH[h] for h in oth])]

def build(g, cache=True):
    f = TAB / f"routes_{g}.pkl"
    if cache and f.exists(): return pickle.load(open(f, "rb"))
    X, names, ln, n, ids, split = km.load_gas(D, g); c = {k: names.index(k) for k in names}
    en = np.load(D / f"ml_package/data/reweighting_energy_{g}.npz")["energy_K"]; var = np.load(D / f"ml_package/data/reweighting_variance_{g}.npz")["variance_K2"]
    W = np.load(D / f"ml_package/data/widom_{g}.npz"); k0 = W["lnK0"]; uw = W["energy_K"]; Mc = np.array([cell_mass(m) for m in ids])
    SG = np.load(D / f"ml_package/data/saturation_energy_{g}.npz"); assert [str(x) for x in SG["mof_ids"]] == [str(x) for x in ids] == [str(x) for x in W["mof_ids"]]; us = SG["usat_K"]   # NaN below one molecule
    KZ = np.load(TAB / "kcurve_nodes.npz", allow_pickle=True); assert [str(x) for x in KZ[f"{g}|ids"]] == list(ids)
    Y = np.array([km.lnk_nodes(ln[i], n[i]) for i in range(len(ids))]); assert np.median(np.abs(Y[:, 0] - k0)) < 0.02   # version 89: K(0) of the inputs from Widom insertions of 10,000 cycles; the reference keeps 100,000
    U = np.array([u_nodes(en[i], n[i]) for i in range(len(ids))])
    tr = split == "train"; te = np.where(split == "test")[0]; Nmax = X[:, c["Nmax"]]; lnN = np.log(Nmax); assert np.allclose(Nmax, n - 1)
    lnM = np.log(Mc)                                                                     # inputs per mass of the simulation cell
    Z2 = lambda N: np.c_[k0 - lnM, np.log(N) - lnM, k0 - np.log(N)]; Z3n = lambda N: np.c_[Z2(N), uw]; Z3 = lambda N: np.c_[Z2(N), uw, us]
    mK2 = [fit(Z2(Nmax)[tr], Y[tr, j] - k0[tr]) for j in range(1, 14)]; mU2 = [fit(Z2(Nmax)[tr], U[tr, j]) for j in range(14)]
    mK3 = [fit(Z3(Nmax)[tr], Y[tr, j] - k0[tr]) for j in range(1, 14)]; mU3 = [fit(Z3(Nmax)[tr], U[tr, j] - uw[tr]) for j in range(14)]
    mK3n = [fit(Z3n(Nmax)[tr], Y[tr, j] - k0[tr]) for j in range(1, 14)]; mU3n = [fit(Z3n(Nmax)[tr], U[tr, j] - uw[tr]) for j in range(14)]
    geo = X[:, [c[k] for k in GEO]]; geow = np.c_[geo, k0 - lnM, uw]
    Ngeo = np.exp(fit(geo[tr], (lnN - lnM)[tr]).predict(geo) + lnM); Ngeow = np.exp(fit(geow[tr], (lnN - lnM)[tr]).predict(geow) + lnM)
    def kn(mK, mU, Zf, Nest, anchor_u):
        Z = Zf(Nest); Kp = np.c_[k0, np.column_stack([m.predict(Z) for m in mK]) + k0[:, None]]
        Up = np.column_stack([m.predict(Z) for m in mU]) + (uw[:, None] if anchor_u else 0.0)
        return Kp, Up
    R = {}
    for name, (Kp, Up), Nest in (("kn2", kn(mK2, mU2, Z2, Nmax, False), Nmax), ("kn3_nousat", kn(mK3n, mU3n, Z3n, Nmax, True), Nmax), ("kn3", kn(mK3, mU3, Z3, Nmax, True), Nmax),
                                 ("kn3_geo", kn(mK3n, mU3n, Z3n, Ngeo, True), Ngeo), ("kn3_geow8", kn(mK3n, mU3n, Z3n, Ngeow, True), Ngeow)):
        R[name] = {}
        for i in te:
            nn = max(3, int(round(Nest[i])) + 1); R[name][ids[i]] = (km.lnpi_from_nodes(Kp[i], nn), eps_from_nodes(Up[i], nn))
    # Widom-only model (route name kn3_geow): predicted N_max and U_sat, regressors trained on the predicted values
    SP = sat_predictions(); assert SP["ids"] == [str(x) for x in ids]; Wd = {h: np.load(D / f"ml_package/data/widom_{h}.npz") for h in GASES}
    k0d = {h: Wd[h]["lnK0"] for h in GASES}; uwd = {h: Wd[h]["energy_K"] for h in GASES}; Zw = design_widom(g, k0d, uwd, SP["NH"], SP["UH"], SP["geo"], SP["lnMc"], SP["lnVp"])
    mKw = [fit(Zw[tr], Y[tr, j] - k0[tr]) for j in range(1, 14)]; mUw = [fit(Zw[tr], U[tr, j] - uw[tr]) for j in range(14)]
    Kw = np.c_[k0, np.column_stack([m.predict(Zw) for m in mKw]) + k0[:, None]]; Uw = np.column_stack([m.predict(Zw) for m in mUw]) + uw[:, None]; Nw = np.exp(SP["NH"][g]); R["kn3_geow"] = {}
    for i in te:
        nn = max(3, int(round(Nw[i])) + 1); R["kn3_geow"][ids[i]] = (km.lnpi_from_nodes(Kw[i], nn), eps_from_nodes(Uw[i], nn))
    # z-scored descriptor space for the nearest training MOF
    Xm = X.copy(); Xm[:, c["Nmax"]] = Nmax / Mc                                          # N_max per mass in the descriptor space
    mu, sd = Xm[tr].mean(0), Xm[tr].std(0); sd[sd == 0] = 1; Zs = (Xm - mu) / sd; itr = np.where(tr)[0]
    for name in ("langmuir", "all_kh", "nn_kh", "all", "nearest"): R[name] = {}
    for i in te:
        m = ids[i]; nn = n[i]; e_sim = en[i, :nn] - en[i, 0]
        R["langmuir"][m] = (lnpi_langmuir(k0[i], (nn - 1) / 1.1, nn), np.arange(nn) * uw[i])
        for s in ("all_kh", "nn_kh", "all"): R[s][m] = (km.lnpi_from_nodes(KZ[f"{g}|{s}"][i], nn), e_sim)
        j = itr[int(np.argmin(((Zs[itr] - Zs[i]) ** 2).sum(1)))]                       # nearest training MOF: its nodes of ln K per mass, ln[K(x)/M], with the N_max of the target
        R["nearest"][m] = (km.lnpi_from_nodes(Y[j] - lnM[j] + lnM[i], nn), e_sim)
    out = dict(gas=g, ids=[str(x) for x in ids], test=[str(ids[i]) for i in te], split=split, n={str(ids[i]): int(n[i]) for i in range(len(ids))},
               ref={str(ids[i]): (norm(ln[i, :n[i]]), en[i, :n[i]] - en[i, 0], var[i, :n[i]]) for i in range(len(ids))},
               Mc={str(ids[i]): Mc[i] for i in range(len(ids))}, k0=dict(zip(map(str, ids), k0)), uw=dict(zip(map(str, ids), uw)),
               rel=dict(zip(map(str, ids), W["rel_err"])), us=dict(zip(map(str, ids), us)), Nmax=dict(zip(map(str, ids), Nmax)), Ngeo=dict(zip(map(str, ids), Ngeo)), Ngeow=dict(zip(map(str, ids), Nw)), Ngeow8=dict(zip(map(str, ids), Ngeow)),
               Usat_pred=dict(zip(map(str, ids), SP["UH"][g])),
               routes=R, models=dict(mK3=mK3, mU3=mU3, mK3n=mK3n, mU3n=mU3n, mK2=mK2, mU2=mU2, mKw=mKw, mUw=mUw), grp={str(m): GRP[str(m)] for m in ids})
    pickle.dump(out, open(f, "wb")); return out

def loading(l, e, T, P, var=None):
    """Mean N at T and pressures P (bar). With var, the second-order term of the temperature extrapolation is added."""
    N = np.arange(len(l)); P = np.atleast_1d(np.asarray(P, float)); db = 1.0 / T - 1.0 / ml.T0
    z = l[None, :] + N[None, :] * np.log(P[:, None] / ml.P0) + N[None, :] * np.log(ml.T0 / T) - e[None, :] * db
    if var is not None: z = z + 0.5 * var[None, :] * db * db
    z -= z.max(axis=1, keepdims=True); w = np.exp(z); return (w * N).sum(axis=1) / w.sum(axis=1)

if __name__ == "__main__":
    for g in GASES:
        b = build(g, cache=False); print(g, "test MOFs", len(b["test"]), "routes", list(b["routes"]))
