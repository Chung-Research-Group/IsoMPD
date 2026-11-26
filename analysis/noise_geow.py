"""Widom-only model with K_H at the statistical error expected for 10,000 cycles: the perturbed K_H of the three gases enter the models of N_max and U_sat
and the K(x) regressors. Five noise realizations; the first pass without noise must reproduce the stored route."""
import csv, sys, collections, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
from metrics_c_const import EXCL
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9); out = []
SP = R.sat_predictions(); ids = SP["ids"]; idx = {m: i for i, m in enumerate(ids)}; B = {g: R.build(g) for g in R.GASES}
test = [m for m in B["CO2"]["test"] if m not in EXCL]; it = np.array([idx[m] for m in test])
k0 = {g: np.array([B[g]["k0"][m] for m in test]) for g in R.GASES}; uw = {g: np.array([B[g]["uw"][m] for m in test]) for g in R.GASES}; rel = {g: np.array([B[g]["rel"][m] for m in test]) for g in R.GASES}
geo, lnMc, lnVp, lnVg, SAc = (SP[k][it] for k in ("geo", "lnMc", "lnVp", "lnVg", "SAc"))
def predict(k0n):
    F2 = np.c_[geo, lnVg, np.column_stack([k0n[h] - lnMc for h in R.GASES] + [uw[h] for h in R.GASES])]; NH, UH = {}, {}
    for h in R.GASES:
        mN, mU = SP["models"][h]; NH[h] = mN.predict(F2) + lnVp; UH[h] = mU.predict(np.c_[F2, NH[h] - lnVp]) + uw[h]
    res = {}
    for g in R.GASES:
        Z = R.design_widom(g, k0n, uw, NH, UH, geo, lnMc, lnVp); Kp = np.c_[k0n[g], np.column_stack([m.predict(Z) for m in B[g]["models"]["mKw"]]) + k0n[g][:, None]]; res[g] = (Kp, np.exp(NH[g]))
    return res
def errors(res):
    med = {}
    for g in R.GASES:
        Kp, Nh = res[g]; d = collections.defaultdict(list)
        for j, m in enumerate(test):
            l0, e0, _ = B[g]["ref"][m]; q0 = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max()); nn = max(3, int(round(Nh[j])) + 1)
            q = R.loading(km.lnpi_from_nodes(Kp[j], nn), np.zeros(nn), 298.0, P); d[B[g]["grp"][m]].append(100 * np.sqrt(np.mean((((q - q0) / np.maximum(q0, fl))[EV]) ** 2)))
        med[g] = float(np.median([np.mean(v) for v in d.values()]))
    return med
base = errors(predict(k0)); S = {(r["gas"], r["route"]): float(r["rmsre_median"]) for r in csv.DictReader(open(R.TAB / "c_summary.csv"))}
print("without noise:", base, "| stored route:", {g: S.get((g, "kn3_geow")) for g in R.GASES})
rng = np.random.default_rng(7); reps = [errors(predict({g: k0[g] + np.sqrt(10) * rel[g] * rng.standard_normal(len(test)) for g in R.GASES})) for _ in range(5)]
for g in R.GASES:
    v = [r[g] for r in reps]; out.append(dict(gas=g, route="kn3_geow", rmsre_median_mean=float(np.mean(v)), rmsre_median_min=float(min(v)), rmsre_median_max=float(max(v)), rmsre_median_no_noise=base[g])); print(out[-1])
with open(R.TAB / "c_widom_noise_geow.csv", "w", newline="") as fh: w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
