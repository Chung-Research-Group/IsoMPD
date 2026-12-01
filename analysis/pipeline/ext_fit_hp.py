"""Competitive selectivities at 5 and 10 bar from the fitted extended dual-site Langmuir models of Figure 5 (the fits of ext_fit_port.py Pb and
ext_fit_port_x.py Pxb; isotherms at 278, 298 and 318 K from 1e-5 to 100 bar, relative weighting). The selectivities at 0.1 and 1 bar are recomputed
from the stored parameters and must agree with the stored values. Mixtures as in Figure 5: CO2/N2 15/85 and CO2/CH4 50/50, 298 K.
Writes tables/c_extfitwf_hp_by_mof.csv and tables/c_extfitwf_hp_metrics.csv."""
import csv, sys, numpy as np
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
RG, TREF, TE = 8.3144, 278.0, 298.0                                            # RG of wf/wrapper_port.py, as in the fits
def rd(n): return list(csv.DictReader(open(R.TAB / n)))
P = {}
for n, sets in (("c_extfitwf_Pb_params.csv", ("reference", "kn3", "kn3_geow", "langmuir")), ("c_extfitwf_Pxb_params.csv", ("kn3x",))):
    for r in rd(n):
        if r["set"] in sets: P[(r["mof"], r["set"], r["gas"])] = tuple(float(r[k]) for k in ("qs1", "b1_278_per_bar", "qs2", "b2_278_per_bar", "dH_kJ"))
STORED = {(r["mof"], r["set"]): r for n in ("c_extfitwf_Pb_by_mof.csv", "c_extfitwf_Pxb_by_mof.csv") for r in rd(n)}
def ext(par, p, T=TE):
    f = {g: np.exp(-v[4] * 1e3 / RG * (1 / T - 1 / TREF)) for g, v in par.items()}; b1 = {g: par[g][1] * f[g] for g in p}; b2 = {g: par[g][3] * f[g] for g in p}
    d1 = 1 + sum(b1[g] * p[g] for g in p); d2 = 1 + sum(b2[g] * p[g] for g in p)
    return {g: par[g][0] * b1[g] * p[g] / d1 + par[g][2] * b2[g] * p[g] / d2 for g in p}
def sel(m, s, g2, y, Pt):
    par = {g: P[(m, s, g)] for g in ("CO2", g2)}; v = ext(par, {"CO2": y * Pt, g2: (1 - y) * Pt}); return (v["CO2"] / v[g2]) / (y / (1 - y))
mofs = sorted({k[0] for k in P if k[1] == "reference"}); assert len(mofs) == 201
SETS = ("reference", "langmuir", "kn3_geow", "kn3", "kn3x"); QS = {"s_n2_01": ("N2", 0.15, 0.1), "s_n2": ("N2", 0.15, 1.0), "s_n2_5": ("N2", 0.15, 5.0), "s_n2_10": ("N2", 0.15, 10.0),
                                                                 "s_ch4_01": ("CH4", 0.5, 0.1), "s_ch4": ("CH4", 0.5, 1.0), "s_ch4_5": ("CH4", 0.5, 5.0), "s_ch4_10": ("CH4", 0.5, 10.0)}
rows, worst = [], 0.0
for m in mofs:
    for s in SETS:
        r = dict(mof=m, set=s)
        for q, (g2, y, Pt) in QS.items():
            r[q] = sel(m, s, g2, y, Pt)
            if q in ("s_n2", "s_n2_01", "s_ch4", "s_ch4_01"): worst = max(worst, abs(r[q] / float(STORED[(m, s)][q]) - 1))
        rows.append(r)
assert worst < 1e-8, worst                                                                  # same values as the stored selectivities at 0.1 and 1 bar
print("recomputed 0.1 and 1 bar selectivities agree with the stored values; max relative difference %.1e" % worst)
ref = {r["mof"]: r for r in rows if r["set"] == "reference"}; out = []
for s in SETS[1:]:
    d = {r["mof"]: r for r in rows if r["set"] == s}
    for q in QS:
        p = np.array([d[m][q] for m in mofs]); t = np.array([ref[m][q] for m in mofs]); e = np.abs(p / t - 1)
        out.append(dict(set=s, quantity=q, median_abs_rel_err_pct=100 * np.median(e), p90_abs_rel_err_pct=100 * np.quantile(e, 0.9), spearman=spearmanr(p, t)[0], n=len(mofs)))
for q in QS:                                                                                # spread of the reference values
    t = np.array([ref[m][q] for m in mofs]); out.append(dict(set="reference", quantity=q, median_abs_rel_err_pct="", p90_abs_rel_err_pct="", spearman="", n=len(mofs), median_value=np.median(t), q10=np.quantile(t, 0.1), q90=np.quantile(t, 0.9)))
for name, rr in (("c_extfitwf_hp_by_mof.csv", rows), ("c_extfitwf_hp_metrics.csv", out)):
    keys = list(dict.fromkeys(k for r in rr for k in r))
    with open(R.TAB / name, "w", newline="") as fh: w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rr)
for q in QS:
    print(f"{q:9s}", " ".join(f"{s}={next(o for o in out if o['set'] == s and o['quantity'] == q)['median_abs_rel_err_pct']:.1f}" for s in SETS[1:]),
          "| rho", " ".join(f"{next(o for o in out if o['set'] == s and o['quantity'] == q)['spearman']:.3f}" for s in ("langmuir", "kn3x")),
          "| ref median %.1f (q10 %.1f, q90 %.1f)" % tuple(next(o for o in out if o["set"] == "reference" and o["quantity"] == q)[k] for k in ("median_value", "q10", "q90")))
