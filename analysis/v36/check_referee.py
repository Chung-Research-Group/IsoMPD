"""Checks prompted by the mock referee report (A4): (A) dependence of the K(x) prediction on the supercell and a K(x) model with per-mass inputs,
(B) GCMC at eight pressures and 298 K with isosteric heats as a route to other temperatures (emulated from the reference MPDs),
(C) share of test MOFs with a pore-limiting diameter below the kinetic diameter of the gas, and errors of the subsets.
Evaluation as in metrics_c.py (47 pressures from 0.05 to 100 bar, parent-group means, median over the test groups). Writes tables/c_referee_checks.csv."""
import sys, csv, collections
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9)
EXCL = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}
KD = {"CO2": 3.30, "N2": 3.64, "CH4": 3.80}
med = lambda d: float(np.median([np.mean(d[k]) for k in sorted(d)]))
def rm(q, q0): fl = max(1e-8, 1e-6 * q0.max()); return 100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2))
dsl = lambda x, p: x[0] * x[1] * p / (1 + x[1] * p) + x[2] * x[3] * p / (1 + x[3] * p)
def fit_dsl(pts, qk):
    fl = max(1e-8, 1e-6 * qk.max()); best = None; x0 = [qk.max(), 5.0, qk.max() / 2, 0.05]
    for s in (1.0, 0.1, 10.0, 0.01):
        x = np.array(x0, float); x[1] *= s; x[3] *= s
        r = least_squares(lambda x: (dsl(x, pts) - qk) / np.maximum(qk, fl), x, bounds=([0, 1e-10, 0, 1e-10], [1e5, 1e8, 1e5, 1e8]))
        if best is None or r.cost < best[0]: best = (r.cost, r.x)
    return lambda p: dsl(best[1], p)
rows = []; TS = (250.0, 278.0, 298.0, 318.0, 350.0); PK = np.geomspace(0.05, 100, 8)
for g in R.GASES:
    b = R.build(g); ids = b["ids"]; split = np.asarray(b["split"]); tr = split == "train"; idx = {m: i for i, m in enumerate(ids)}
    X, names, ln, n, ids2, _ = km.load_gas(R.D, g); assert list(ids2) == list(ids); pld = X[:, names.index("PLD")]
    k0 = np.array([b["k0"][m] for m in ids]); uw = np.array([b["uw"][m] for m in ids]); us = np.array([b["us"][m] for m in ids]); Nm = np.array([b["Nmax"][m] for m in ids]); Mc = np.array([b["Mc"][m] for m in ids])
    test = [m for m in b["test"] if m not in EXCL]; mK, mU = b["models"]["mK3"], b["models"]["mU3"]
    # ---------- (A) supercell: inputs of a cell twice or half as large, same per-mass quantities
    def pred(i, f):
        k = k0[i] + np.log(f); N = Nm[i] * f; Z = np.array([[k, np.log(N), k - np.log(N), uw[i], us[i]]])
        Kp = np.r_[k, np.array([m.predict(Z)[0] for m in mK]) + k]; Up = np.array([m.predict(Z)[0] for m in mU]) + uw[i]; nn = max(3, int(round(N)) + 1)
        return R.loading(R.norm(km.lnpi_from_nodes(Kp, nn)), R.eps_from_nodes(Up, nn), 298.0, P) / (Mc[i] * f)
    for f, lab in ((2.0, "cell doubled"), (0.5, "cell halved")):
        d = collections.defaultdict(list); d2 = collections.defaultdict(list)
        for m in test:
            i = idx[m]; q1 = pred(i, 1.0); q2 = pred(i, f); d[b["grp"][m]].append(rm(q2, q1))
            if 20 <= Nm[i] <= 200 and 20 <= Nm[i] * f <= 200: d2[b["grp"][m]].append(rm(q2, q1))
        rows.append(dict(check="A supercell", gas=g, case=lab, value=med(d), n=sum(map(len, d.values())), note="median change of the predicted isotherm per mass (%), all test MOFs"))
        rows.append(dict(check="A supercell", gas=g, case=lab + ", 20 <= N_max <= 200 before and after", value=med(d2), n=sum(map(len, d2.values())), note="as above, subset"))
    # per-mass inputs: ln K_H (per mass), ln N_max per mass, their difference, U_W, U_sat
    Zm = np.c_[k0 - np.log(Mc), np.log(Nm) - np.log(Mc), k0 - np.log(Nm), uw, us]
    Y = np.array([km.lnk_nodes(b["ref"][m][0], b["n"][m]) for m in ids]); U = np.array([R.u_nodes(b["ref"][m][1], b["n"][m]) for m in ids])
    mKm = [R.fit(Zm[tr], Y[tr, j] - k0[tr]) for j in range(1, 14)]; mUm = [R.fit(Zm[tr], U[tr, j] - uw[tr]) for j in range(14)]
    d = {T: collections.defaultdict(list) for T in TS}; d0 = {T: collections.defaultdict(list) for T in TS}
    for m in test:
        i = idx[m]; nn = b["n"][m]; Kp = np.r_[k0[i], np.array([mm.predict(Zm[i:i + 1])[0] for mm in mKm]) + k0[i]]; Up = np.array([mm.predict(Zm[i:i + 1])[0] for mm in mUm]) + uw[i]
        l = R.norm(km.lnpi_from_nodes(Kp, nn)); e = R.eps_from_nodes(Up, nn); l0, e0, _ = b["ref"][m]; lk, ek = b["routes"]["kn3"][m]
        for T in TS:
            q0 = R.loading(l0, e0, T, P); d[T][b["grp"][m]].append(rm(R.loading(l, e, T, P), q0)); d0[T][b["grp"][m]].append(rm(R.loading(R.norm(np.asarray(lk, float)), ek, T, P), q0))
    for T in TS:
        rows.append(dict(check="A per-mass inputs", gas=g, case=f"K(x) regression with per-mass inputs, {T:.0f} K", value=med(d[T]), n=len(test), note="median RMSRE (%)"))
        rows.append(dict(check="A per-mass inputs", gas=g, case=f"K(x) model, {T:.0f} K", value=med(d0[T]), n=len(test), note="median RMSRE (%)"))
    # ---------- (B) GCMC at eight pressures and 298 K with isosteric heats
    for noise_q, noise_h, lab in ((0.0, 0.0, "no noise"), (0.02, 120.3, "2% noise in the loadings, 1 kJ/mol in the heats")):   # 1 kJ/mol = 120.3 K
        rng = np.random.default_rng(3); d = {T: collections.defaultdict(list) for T in TS}
        for m in test:
            l0, e0, _ = b["ref"][m]; N = np.arange(len(l0))
            z = l0[None, :] + N[None, :] * np.log(PK[:, None] / 0.1); z -= z.max(axis=1, keepdims=True); w = np.exp(z); w /= w.sum(axis=1, keepdims=True)
            Nav = (w * N).sum(1); Eav = (w * e0).sum(1); cov = (w * e0 * N).sum(1) - Eav * Nav; var = (w * N * N).sum(1) - Nav ** 2
            qst = 298.0 - cov / np.maximum(var, 1e-300)                         # isosteric heat in K (k_B units)
            qk = Nav * np.exp(noise_q * rng.standard_normal(8)); qst = qst + noise_h * rng.standard_normal(8)
            for T in TS:
                pk = PK * np.exp(-qst * (1.0 / T - 1.0 / 298.0)); f = fit_dsl(pk, qk); d[T][b["grp"][m]].append(rm(f(P), R.loading(l0, e0, T, P)))
        for T in TS: rows.append(dict(check="B GCMC with isosteric heats", gas=g, case=f"{lab}, {T:.0f} K", value=med(d[T]), n=len(test), note="median RMSRE (%) against the reference MPD with the first-order form"))
    # ---------- (C) pore-limiting diameter
    pt = np.array([pld[idx[m]] for m in test]); rows.append(dict(check="C pore-limiting diameter", gas=g, case=f"test MOFs with PLD below {KD[g]:.2f} A", value=float((pt < KD[g]).sum()), n=len(test), note="count"))
    for sel, lab in ((lambda p: p >= KD[g], "PLD at or above the kinetic diameter"), (lambda p: p < KD[g], "PLD below the kinetic diameter")):
        for route in ("kn3", "langmuir", "kn3_geow"):
            d = collections.defaultdict(list)
            for m in test:
                if sel(pld[idx[m]]):
                    l0, e0, _ = b["ref"][m]; l, e = b["routes"][route][m]; d[b["grp"][m]].append(rm(R.loading(R.norm(np.asarray(l, float)), e, 298.0, P), R.loading(l0, e0, 298.0, P)))
            rows.append(dict(check="C pore-limiting diameter", gas=g, case=f"{route}, {lab}", value=med(d), n=sum(map(len, d.values())), note="median RMSRE (%) at 298 K"))
with open(R.TAB / "c_referee_checks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(f"{r['check']:28s} {r['gas']:4s} {r['case']:75s} {r['value']:8.2f}  n={r['n']}")
