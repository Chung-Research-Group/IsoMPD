"""Control for ext_fit.py: the reference isotherms with 3% log-normal noise are refitted, and the extended-model quantities are
compared with those of the fit to the noise-free reference isotherms. This measures how much of the disagreement between two
fits comes from the fit itself (the dual-site parameters are not unique)."""
import csv, sys, numpy as np
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/x/v14/c")
import ext_fit_lib as E
rng = np.random.default_rng(11); ref = {r["mof"]: r for r in csv.DictReader(open(E.R.TAB / "c_extfit_by_mof.csv")) if r["set"] == "reference"}; rows = []
for k, m in enumerate(E.test):
    q = {g: E.iso(g, "reference", m) * np.exp(0.03 * rng.standard_normal(len(E.Pp))) for g in E.GASES}; x, e = E.fit_co2(q["CO2"]); par = {"CO2": tuple(x)}
    for g in ("N2", "CH4"):
        y, e = E.fit_shared(q[g], x[0], x[2]); par[g] = (x[0], y[0], x[2], y[1], y[2])
    pure = lambda P: E.ext({"CO2": par["CO2"]}, {"CO2": P})["CO2"]
    def smix(g2, y, P):
        v = E.ext({g: par[g] for g in ("CO2", g2)}, {"CO2": y * P, g2: (1 - y) * P}); return (v["CO2"] / v[g2]) / (y / (1 - y)), v["CO2"]
    s1, q1 = smix("N2", 0.15, 1.0); s01, _ = smix("N2", 0.15, 0.1); c1, _ = smix("CH4", 0.5, 1.0); c01, _ = smix("CH4", 0.5, 0.1)
    rows.append(dict(mof=m, wc=pure(1.0) - pure(0.1), wc_psa=pure(5.0) - pure(1.0), s_n2=s1, s_n2_01=s01, s_ch4=c1, s_ch4_01=c01, q_co2_mix=q1))
n = len(E.test); k10 = int(round(0.1 * n)); k20 = int(round(0.2 * n)); out = []
for key in ("wc", "wc_psa", "s_n2", "s_n2_01", "s_ch4", "s_ch4_01", "q_co2_mix"):
    p = np.array([r[key] for r in rows]); t = np.array([float(ref[m][key]) for m in E.test]); top = set(np.argsort(-t)[:k10])
    out.append(dict(set="reference with 3% noise", quantity=key, spearman=spearmanr(p, t)[0], median_abs_rel_err_pct=100 * np.median(np.abs(p / t - 1)), recall_top10_in_top20=len(top & set(np.argsort(-p)[:k20])) / k10)); print(out[-1])
with open(E.R.TAB / "c_extfit_control.csv", "w", newline="") as fh: w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
