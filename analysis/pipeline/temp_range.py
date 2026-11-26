"""Temperature range of the first-order extrapolation (test set, evaluation window 0.05 to 100 bar):
(1) change of the isotherms of the reference MPDs when the second-order term is added, (2) RMSRE of the isotherms of the K(x) model and of the
extended K(x) model against the reference MPDs (first order on both sides), (3) truncation of the reference MPDs at N_max (all structures; truncation.py).
Writes tables/c_temp_range.csv."""
import csv, sys, collections, pickle, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km, mpdlib as ml
from metrics_c_const import EXCL
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); TS = (200.0, 210.0, 220.0, 230.0, 240.0, 250.0, 260.0, 270.0, 278.0, 298.0, 318.0, 330.0, 340.0, 350.0, 360.0, 373.0, 385.0, 398.0, 400.0)
PX = pickle.load(open(R.TAB / "routes_ext.pkl", "rb")); PXN = pickle.load(open(R.TAB / "routes_ext_nousat.pkl", "rb")); rows = []
def gmed(d): v = np.array([np.mean(d[k]) for k in sorted(d)]); return float(np.median(v)), float(np.quantile(v, 0.9))
for g in R.GASES:
    b = R.build(g); test = [m for m in b["test"] if m not in EXCL]
    X, names, ln, n, ids, split = km.load_gas(R.D, g); en = np.load(R.D / f"ml_package/data/reweighting_energy_{g}.npz")["energy_K"]
    for T in TS:
        so, ek, ex, eg, el, ekn, exn = (collections.defaultdict(list) for _ in range(7))
        for m in test:
            l0, e0, v0 = b["ref"][m]; q1 = R.loading(l0, e0, T, P); fl = max(1e-8, 1e-6 * q1.max()); grp = b["grp"][m]
            rm = lambda q: 100 * np.sqrt(np.mean((((q - q1) / np.maximum(q1, fl))[EV]) ** 2))
            so[grp].append(rm(R.loading(l0, e0, T, P, v0)))
            l, e = b["routes"]["kn3"][m]; ek[grp].append(rm(R.loading(R.norm(np.asarray(l, float)), e, T, P)))
            l, e = PX[g][m]; ex[grp].append(rm(R.loading(R.norm(np.asarray(l, float)), e, T, P)))
            l, e = b["routes"]["kn3_nousat"][m]; ekn[grp].append(rm(R.loading(R.norm(np.asarray(l, float)), e, T, P)))
            l, e = PXN[g][m]; exn[grp].append(rm(R.loading(R.norm(np.asarray(l, float)), e, T, P)))
            l, e = b["routes"]["kn3_geow"][m]; eg[grp].append(rm(R.loading(R.norm(np.asarray(l, float)), e, T, P)))
            l, e = b["routes"]["langmuir"][m]; el[grp].append(rm(R.loading(R.norm(np.asarray(l, float)), e, T, P)))
        # truncation at 100 bar and at 10 bar: probability of the last macrostate (all structures)
        pl = {}
        for Pc in (10.0, 30.0, 100.0):
            v = []
            for i in range(len(ids)):
                mm = int(n[i]); l = ln[i, :mm]; e = en[i, :mm] - en[i, 0]
                if not np.all(np.isfinite(l)): continue
                N = np.arange(mm); z = l + N * np.log(Pc / ml.P0) + N * np.log(ml.T0 / T) - e * (1.0 / T - 1.0 / ml.T0); w = np.exp(z - z.max()); v.append(w[-1] / w.sum())
            pl[Pc] = 100 * np.mean(np.array(v) > 0.01)
        a, a9 = gmed(so); k1, k9 = gmed(ek); x1, x9 = gmed(ex)
        rows.append(dict(gas=g, T=T, second_order_median=a, second_order_p90=a9, kn3_median=k1, kn3_p90=k9, kn3x_median=x1, kn3x_p90=x9, kn3_nousat_median=gmed(ekn)[0], kn3_nousat_p90=gmed(ekn)[1], kn3x_nousat_median=gmed(exn)[0], kn3x_nousat_p90=gmed(exn)[1], kn3_geow_median=gmed(eg)[0], langmuir_median=gmed(el)[0],
                         plast_gt1pct_10bar=pl[10.0], plast_gt1pct_30bar=pl[30.0], plast_gt1pct_100bar=pl[100.0]))
        print(g, T, "2nd order %.2f (p90 %.2f) | K(x) %.2f (without U_sat %.2f) | extended %.2f (without U_sat %.2f) | P(Nmax)>1%%: %.0f%% at 10 bar, %.0f%% at 30 bar, %.0f%% at 100 bar | geow %.1f langmuir %.1f" % (a, a9, k1, rows[-1]["kn3_nousat_median"], x1, rows[-1]["kn3x_nousat_median"], pl[10.0], pl[30.0], pl[100.0], rows[-1]["kn3_geow_median"], rows[-1]["langmuir_median"]), flush=True)
with open(R.TAB / "c_temp_range.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
