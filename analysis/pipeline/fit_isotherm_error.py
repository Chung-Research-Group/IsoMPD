"""Error of the whole isotherm of the fitted Langmuir models (workflow fits, tag P): for each test MOF and gas, the isotherm of the model
fitted to a predicted MPD against (a) the isotherm of the model fitted to the reference MPD and (b) the isotherm of the reference MPD.
RMSRE over the evaluation window (0.05 to 100 bar) at 278, 298 and 318 K; median over the 204 test MOFs, as in the table of the fits."""
import csv, sys, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
from metrics_c_const import EXCL
TAG = sys.argv[1] if len(sys.argv) > 1 else "P"
RG = 8.314462618; TREF = 278.0; TS = (278.0, 298.0, 318.0); P = np.geomspace(1e-5, 100.0, 100); W = P >= 0.05 - 1e-12; GASES = ("CO2", "N2", "CH4")
prm = {(r["mof"], r["set"], r["gas"]): r for r in csv.DictReader(open(R.TAB / f"c_extfitwf_{TAG}_params.csv"))}
B = {g: R.build(g) for g in GASES}; test = [m for m in B["CO2"]["test"] if m not in EXCL]; assert len(test) == 201
def model(r, T):
    f = np.exp(-(1 / T - 1 / TREF) / RG * 1e3 * float(r["dH_kJ"])); q = 0.0
    for k in ("1", "2"):
        qs = float(r["qs" + k] or 0.0); b = float(r[f"b{k}_278_per_bar"] or 0.0) * f
        if qs > 0 and b > 0: q = q + qs * b * P / (1 + b * P)
    return q
rmsre = lambda a, b: 100 * np.sqrt(np.mean(((a - b) / b)[W] ** 2))
rows = []
for s in [k for k in ("reference", "kn3", "kn3_geow", "langmuir", "kn3x") if (test[0], k, "CO2") in prm]:
    for g in GASES:
        for T in TS:
            a, c = [], []
            for m in test:
                l, e, _ = B[g]["ref"][m]; qref = R.loading(l, e - e[0] if False else e, T, P) / B[g]["Mc"][m]
                qfit = model(prm[(m, s, g)], T); c.append(rmsre(qfit, qref))
                if s != "reference": a.append(rmsre(qfit, model(prm[(m, "reference", g)], T)))
            rows.append(dict(set=s, gas=g, T=T, n=len(test), vs_reference_fit_median=(np.median(a) if a else ""), vs_reference_fit_p90=(np.percentile(a, 90) if a else ""), vs_reference_mpd_median=np.median(c), vs_reference_mpd_p90=np.percentile(c, 90)))
with open(R.TAB / f"c_extfitwf_{TAG}_isotherm_error.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    if r["T"] == 298.0: print(r["set"], r["gas"], "fit vs ref fit: %s | fit vs ref MPD: %.1f (p90 %.1f)" % (("%.1f (p90 %.1f)" % (r["vs_reference_fit_median"], r["vs_reference_fit_p90"])) if r["vs_reference_fit_median"] != "" else "-", r["vs_reference_mpd_median"], r["vs_reference_mpd_p90"]))
print("three temperatures (median over T of the medians):")
for s in [k for k in ("kn3", "kn3_geow", "langmuir", "kn3x") if (test[0], k, "CO2") in prm]:
    print(s, {g: [round(float(r["vs_reference_fit_median"]), 1) for r in rows if r["set"] == s and r["gas"] == g] for g in GASES})
