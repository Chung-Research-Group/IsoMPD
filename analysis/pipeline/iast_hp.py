"""Competitive selectivities from IAST applied directly to the isotherms of the MPDs (no fitted isotherm model), 298 K, for the reference MPDs and the
predicted MPDs of the 201 test MOFs. The spreading pressure of an MPD isotherm is exact: psi(P) = ln Xi(P) - ln Xi(0) = logsumexp_N[ln Pi_N + N ln(P/P0)] - ln Pi_0
(molecules per simulation cell, divided by the cell mass to give mol/kg). Mixtures as in Figure 5: CO2/N2 15/85 and CO2/CH4 50/50 at 0.1, 1, 5 and 10 bar.
A pure-component pressure of IAST at which the largest macrostate carries more than 1% of the probability is flagged (truncated MPD).
Compares (i) IAST on the predicted MPD with IAST on the reference MPD, and (ii) the fitted extended dual-site Langmuir model (ext_fit_hp.py) with IAST on the same MPD.
Writes tables/c_iast_hp_by_mof.csv and tables/c_iast_hp_metrics.csv."""
import csv, sys, pickle, numpy as np
from scipy.optimize import brentq
from scipy.special import logsumexp
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
from metrics_c_const import EXCL
sys.path.insert(0, "/home/claude/paper/scripts"); import mpdlib as ml
assert ml.T0 == 298.0
GASES = ("CO2", "N2", "CH4"); B = {g: R.build(g) for g in GASES}; PX = pickle.load(open(R.TAB / "routes_ext.pkl", "rb"))
test = [m for m in B["CO2"]["test"] if m not in EXCL]; assert len(test) == 201
SETS = ("reference", "langmuir", "kn3_geow", "kn3", "kn3x")
def mpd(g, s, m):
    if s == "reference": l = B[g]["ref"][m][0]
    elif s == "kn3x": l = PX[g][m][0]
    else: l = B[g]["routes"][s][m][0]
    return R.norm(np.asarray(l, float))
class Iso:
    """Isotherm of one MPD at 298 K; pressures as natural logarithms of bar, so that IAST can reach the extreme pure-component pressures of small cells."""
    def __init__(self, l, Mc): self.l, self.Mc, self.N = l, Mc, np.arange(len(l))
    def z(self, lnP): return self.l + self.N * (lnP - np.log(ml.P0))
    def psi(self, lnP): return (logsumexp(self.z(lnP)) - self.l[0]) / self.Mc
    def plast(self, lnP): z = self.z(lnP); return np.exp(z[-1] - logsumexp(z))
def iast(i1, i2, y, Pt):
    """Binary IAST in t = ln[x1/(1 - x1)]: pure-component pressures P1 = Pt y (1 + e^-t) and P2 = Pt (1 - y)(1 + e^t); returns the selectivity and the
    largest probability of the last macrostate at the two pure-component pressures."""
    l1 = lambda t: np.log(Pt * y) + np.logaddexp(0.0, -t); l2 = lambda t: np.log(Pt * (1 - y)) + np.logaddexp(0.0, t)
    t = brentq(lambda t: i1.psi(l1(t)) - i2.psi(l2(t)), -300.0, 300.0, xtol=1e-12, rtol=1e-12, maxiter=500)
    return np.exp(t) / (y / (1 - y)), max(i1.plast(l1(t)), i2.plast(l2(t)))
QS = {"s_n2_01": ("N2", 0.15, 0.1), "s_n2": ("N2", 0.15, 1.0), "s_n2_5": ("N2", 0.15, 5.0), "s_n2_10": ("N2", 0.15, 10.0),
      "s_ch4_01": ("CH4", 0.5, 0.1), "s_ch4": ("CH4", 0.5, 1.0), "s_ch4_5": ("CH4", 0.5, 5.0), "s_ch4_10": ("CH4", 0.5, 10.0)}
rows = []
for k, m in enumerate(test):
    for s in SETS:
        I = {g: Iso(mpd(g, s, m), B[g]["Mc"][m]) for g in GASES}; r = dict(mof=m, set=s)
        for q, (g2, y, Pt) in QS.items(): r[q], r[q + "_plast"] = iast(I["CO2"], I[g2], y, Pt)
        rows.append(r)
    if k % 50 == 0: print("MOF", k + 1, "of", len(test)); sys.stdout.flush()
ref = {r["mof"]: r for r in rows if r["set"] == "reference"}
fit = {(r["mof"], r["set"]): r for r in csv.DictReader(open(R.TAB / "c_extfitwf_hp_by_mof.csv"))}
out = []
for q in QS:
    trunc = {m for m in test if ref[m][q + "_plast"] > 0.01}
    t = np.array([ref[m][q] for m in test]); tf = np.array([float(fit[(m, "reference")][q]) for m in test])
    out.append(dict(set="reference", quantity=q, iast_pred_vs_iast_ref_pct="", fit_ref_vs_iast_ref_pct=100 * np.median(np.abs(tf / t - 1)), n_truncated_ref=len(trunc), median_value=np.median(t)))
    for s in SETS[1:]:
        d = {r["mof"]: r for r in rows if r["set"] == s}; p = np.array([d[m][q] for m in test]); e = np.abs(p / t - 1)
        keep = np.array([m not in trunc for m in test])
        out.append(dict(set=s, quantity=q, iast_pred_vs_iast_ref_pct=100 * np.median(e), iast_pred_vs_iast_ref_untruncated_pct=100 * np.median(e[keep]),
                        fit_pred_vs_fit_ref_pct=100 * np.median(np.abs(np.array([float(fit[(m, s)][q]) for m in test]) / tf - 1)), n_truncated_ref=len(trunc)))
for name, rr in (("c_iast_hp_by_mof.csv", rows), ("c_iast_hp_metrics.csv", out)):
    keys = list(dict.fromkeys(kk for r in rr for kk in r))
    with open(R.TAB / name, "w", newline="") as fh: w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rr)
print("median absolute relative error (%) of the selectivity: IAST on predicted vs IAST on reference MPD [fitted model vs fitted model]")
for q in QS:
    o = {r["set"]: r for r in out if r["quantity"] == q}
    print(f"{q:9s}", " ".join(f"{s}={o[s]['iast_pred_vs_iast_ref_pct']:.1f} [{o[s]['fit_pred_vs_fit_ref_pct']:.1f}]" for s in SETS[1:]),
          f"| fit(ref) vs IAST(ref) {o['reference']['fit_ref_vs_iast_ref_pct']:.1f} | truncated ref {o['reference']['n_truncated_ref']} | ref median {o['reference']['median_value']:.1f}")
