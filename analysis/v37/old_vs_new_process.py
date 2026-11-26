"""Process MOFs (50, all in the test set): isotherms of the models with per-cell inputs (version 36; files sent on 22 Nov) against those of the models with
per-mass inputs (version 37). CO2 and N2 at 278, 298, 318 K, 50 pressures from 1e-5 to 100 bar; differences over 0.05 to 100 bar."""
import sys, csv, pickle
import numpy as np
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
PB = np.geomspace(1e-5, 100.0, 50); EV = PB >= 0.05 * (1 - 1e-9); TS = (278.0, 298.0, 318.0)
mofs = [r["mof_id"] for r in csv.DictReader(open(R.D / "process/membership.csv")) if r["process_50"] == "True"]
PXn = pickle.load(open(R.TAB / "routes_ext.pkl", "rb")); PXo = pickle.load(open(R.TAB / "backup_v36/routes_ext.pkl", "rb"))
def rm(q, q0): fl = max(1e-8, 1e-6 * q0.max()); return 100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2))
Q = {}
for g in ("CO2", "N2"):
    b = R.build(g); ids = b["ids"]; split = np.asarray(b["split"]); tr = split == "train"; idx = {m: i for i, m in enumerate(ids)}
    k0 = np.array([b["k0"][m] for m in ids]); uw = np.array([b["uw"][m] for m in ids]); us = np.array([b["us"][m] for m in ids]); Nm = np.array([b["Nmax"][m] for m in ids])
    Zc = np.c_[k0, np.log(Nm), k0 - np.log(Nm), uw, us]; Y = np.array([km.lnk_nodes(b["ref"][m][0], b["n"][m]) for m in ids]); U = np.array([R.u_nodes(b["ref"][m][1], b["n"][m]) for m in ids])
    cK = [R.fit(Zc[tr], Y[tr, j] - k0[tr]) for j in range(1, 14)]; cU = [R.fit(Zc[tr], U[tr, j] - uw[tr]) for j in range(14)]
    for m in mofs:
        i = idx[m]; nn = b["n"][m]; Kp = np.r_[k0[i], np.array([mm.predict(Zc[i:i + 1])[0] for mm in cK]) + k0[i]]; Up = np.array([mm.predict(Zc[i:i + 1])[0] for mm in cU]) + uw[i]
        sets = {"ref": b["ref"][m][:2], "kx_old": (R.norm(km.lnpi_from_nodes(Kp, nn)), R.eps_from_nodes(Up, nn)), "kx_new": b["routes"]["kn3"][m], "ext_old": PXo[g][m], "ext_new": PXn[g][m]}
        for s, (l, e) in sets.items():
            for T in TS: Q[(g, m, s, T)] = R.loading(R.norm(np.asarray(l, float)), np.asarray(e, float), T, PB) / b["Mc"][m]
med = lambda v: float(np.median(v))
print("median RMSRE (%) over the 50 process MOFs, all three temperatures pooled")
for g in ("CO2", "N2"):
    for a, b_ in (("kx_old", "kx_new"), ("ext_old", "ext_new"), ("kx_old", "ref"), ("kx_new", "ref"), ("ext_old", "ref"), ("ext_new", "ref")):
        v = [rm(Q[(g, m, a, T)], Q[(g, m, b_, T)]) for m in mofs for T in TS]; print(f"  {g:4s} {a:8s} against {b_:8s}: median {med(v):5.1f}  p90 {np.quantile(v, .9):5.1f}")
i1 = int(np.argmin(np.abs(PB - 1.0))); i01 = int(np.argmin(np.abs(PB - 0.1)))
def at(g, m, s, p): return float(np.interp(np.log(p), np.log(PB), Q[(g, m, s, 298.0)]))
print("\nprocess-relevant quantities at 298 K (from the isotherms): median |difference| (%) and Spearman")
for lab, f in (("CO2 working capacity 1 to 0.1 bar", lambda m, s: at("CO2", m, s, 1.0) - at("CO2", m, s, 0.1)), ("CO2/N2 ideal selectivity at 1 bar", lambda m, s: at("CO2", m, s, 1.0) / at("N2", m, s, 1.0)), ("CO2/N2 ideal selectivity at 0.1 bar", lambda m, s: at("CO2", m, s, 0.1) / at("N2", m, s, 0.1))):
    for a, b_ in (("kx_old", "kx_new"), ("ext_old", "ext_new"), ("kx_old", "ref"), ("kx_new", "ref"), ("ext_old", "ref"), ("ext_new", "ref")):
        x = np.array([f(m, a) for m in mofs]); y = np.array([f(m, b_) for m in mofs]); d = 100 * np.abs(x / y - 1)
        print(f"  {lab:36s} {a:8s} against {b_:8s}: median {med(d):5.1f}  share above 10% {100 * np.mean(d > 10):4.0f}%  Spearman {spearmanr(x, y)[0]:.3f}")
