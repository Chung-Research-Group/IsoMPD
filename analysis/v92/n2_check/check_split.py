"""Third check: how the N2 fits divide the N2 loading between the two sites, what this does to the N2 loading of the 15/85 mixture in the competitive model, and a comparison with
IAST computed from the isotherm tables. Also the fits before this round, and a test fit of N2 with one affinity for both sites (capacities of the delivered CO2 fits).
Usage: python3 -I check_split.py <unpacked archive> <output directory>"""
import sys, csv, numpy as np
from scipy.optimize import least_squares, brentq
exec(open("/home/claude/x/v68/work/fit_compare2.py").read().split("D, OLD = sys.argv")[0]); exec(open("/home/claude/x/v89/work_n2/load5.py").read())
A, OUT = sys.argv[1], sys.argv[2]; ISO = "/home/claude/x/v48/student_request/IsoData_v48"; PREV = "/home/claude/x/v68/fits_zip"
SETS = ("reference", "Kx", "Kx_extended"); TT = (278, 298, 318); CK = (0.01, 0.1, 0.85, 1.0, 5.95, 10.0); Rg = 8.314462618
def anyload(f):
    try: return load5(f)
    except Exception: return load(f)
F = {(st, g): anyload(f"{A}/{g}_IsothermFits_IsoData_{st}.mat") for st in SETS for g in ("CO2", "N2")}
FO = {(st, g): load(f"{PREV}/{g}_IsothermFits_IsoData_{st}.mat") for st in SETS for g in ("CO2", "N2")}
S50 = [l.strip() for l in open(f"{A}/50StrucList.txt", encoding="utf-8-sig") if l.strip()]; in37 = np.load(f"{OUT}/in37.npy"); S37 = list(np.array(S50)[in37])
_tab = {}
def table(st, s, g, T):
    k = (st, s, g, T)
    if k not in _tab: _tab[k] = np.loadtxt(f"{ISO}/IsoData_{st}/{s}/{g}/{T}/isotherms.csv", delimiter=",")[:, :2]
    return _tab[k]
def data(st, s, g, P, T):
    a = table(st, s, g, T); m = a[:, 1] > 0; return float(np.exp(np.interp(np.log(P), np.log(a[m, 0]), np.log(a[m, 1]))))
def bT(d, T): return d["p"][1::2] * np.exp(-d["dH"][0] / Rg * (1 / T - 1 / d["T"][0]))
def mix(c, n, P, y, T):
    qs = c["p"][0::2]; bc, bn = bT(c, T), bT(n, T); pc, pn = y * P, (1 - y) * P; den = 1 + bc * pc + bn * pn; return float((qs * bc * pc / den).sum()), float((qs * bn * pn / den).sum())
st3 = lambda x: f"{np.median(x):5.1f} {np.percentile(x, 90):6.1f} {np.max(x):7.1f}"; A_ = lambda x: 100 * np.abs(np.asarray(x) - 1)
# 1. share of the N2 Henry constant on the first site (the site with the larger CO2 affinity), 298 K
def share(c, n, T=298.0):
    qs = c["p"][0::2]; bn = bT(n, T); return float(qs[0] * bn[0] / (qs * bn).sum()) if len(qs) == 2 else np.nan
print("share of the N2 Henry constant on the first site, dual-site fits of the 37 MOFs (298 K)")
SH = {}
for name, FF in (("delivered", F), ("before this round", FO)):
    for st in SETS:
        SH[(name, st)] = np.array([share(FF[(st, "CO2")][s], FF[(st, "N2")][s]) for s in S37]); x = SH[(name, st)]; x = x[np.isfinite(x)]
        print(f"  {name:18s} {st:12s}: n {len(x)}; share below 0.02: {int((x < 0.02).sum())}, above 0.98: {int((x > 0.98).sum())}, between: {int(((x >= 0.02) & (x <= 0.98)).sum())}; median {np.median(x):.2f}")
    for st in ("Kx", "Kx_extended"):
        d = np.abs(SH[(name, st)] - SH[(name, "reference")]); d = d[np.isfinite(d)]; print(f"  {name:18s} {st:12s} against reference: |difference of the share| median {np.median(d):.2f}, above 0.3 for {int((d > 0.3).sum())}, above 0.6 for {int((d > 0.6).sum())} of {len(d)}")
# 2. the same mixture comparison for the fits before this round
print("\nN2 loading of the 15/85 mixture, competitive model, 298 K, 37 MOFs: |model set / reference set - 1| in %, median / 90th / max")
for name, FF in (("delivered", F), ("before this round", FO)):
    for st in ("Kx", "Kx_extended"):
        print(f"  {name:18s} {st:12s}: " + "; ".join(f"{P:g} bar {st3(A_([mix(FF[(st, 'CO2')][s], FF[(st, 'N2')][s], P * 1e5, 0.15, 298.0)[1] / mix(FF[('reference', 'CO2')][s], FF[('reference', 'N2')][s], P * 1e5, 0.15, 298.0)[1] for s in S37]))}" for P in (1.0, 5.0, 10.0)))
# 3. IAST from the tables (298 K). Reduced spreading pressure psi(P) = integral of q dln p; Henry's law below the first table point; power law between points and beyond the last point.
class Iso:
    def __init__(self, a):
        m = a[:, 1] > 0; self.lp = np.log(a[m, 0]); self.lq = np.log(a[m, 1]); sl = np.diff(self.lq) / np.diff(self.lp); self.sl = sl
        seg = np.where(np.abs(sl) > 1e-12, (np.exp(self.lq[1:]) - np.exp(self.lq[:-1])) / np.where(np.abs(sl) > 1e-12, sl, 1.0), np.exp(self.lq[:-1]) * np.diff(self.lp)); self.psi = np.concatenate([[np.exp(self.lq[0])], np.exp(self.lq[0]) + np.cumsum(seg)])
        self.mend = max(sl[-1], 0.02)
    def q(self, P):
        l = np.log(P)
        if l <= self.lp[0]: return float(np.exp(self.lq[0] + (l - self.lp[0])))
        if l >= self.lp[-1]: return float(np.exp(self.lq[-1] + self.mend * (l - self.lp[-1])))
        return float(np.exp(np.interp(l, self.lp, self.lq)))
    def Psi(self, P):
        l = np.log(P)
        if l <= self.lp[0]: return self.q(P)
        if l >= self.lp[-1]: return float(self.psi[-1] + (self.q(P) - np.exp(self.lq[-1])) / self.mend)
        i = int(np.searchsorted(self.lp, l) - 1); m = self.sl[i]; q0 = np.exp(self.lq[i]); qq = self.q(P); return float(self.psi[i] + ((qq - q0) / m if abs(m) > 1e-12 else q0 * (l - self.lp[i])))
    def Pof(self, psi): return float(np.exp(brentq(lambda l: self.Psi(np.exp(l)) - psi, self.lp[0] - 40, self.lp[-1] + 200, xtol=1e-12)))
def iast(ic, in_, P, y):
    f = lambda lpsi: y * P / ic.Pof(np.exp(lpsi)) + (1 - y) * P / in_.Pof(np.exp(lpsi)) - 1
    lo, hi = np.log(min(ic.Psi(y * P), in_.Psi((1 - y) * P))), np.log(max(ic.Psi(P), in_.Psi(P))); assert f(lo) >= 0 >= f(hi), (f(lo), f(hi)); lpsi = brentq(f, lo, hi, xtol=1e-12); pc0, pn0 = ic.Pof(np.exp(lpsi)), in_.Pof(np.exp(lpsi)); xc, xn = y * P / pc0, (1 - y) * P / pn0
    qt = 1 / (xc / ic.q(pc0) + xn / in_.q(pn0)); return xc * qt, xn * qt, pn0
I = {(st, s, g): Iso(table(st, s, g, 298)) for st in SETS for s in S37 for g in ("CO2", "N2")}
# test of the IAST code: a single gas, and two identical gases
t = I[("reference", S37[0], "CO2")]; a = iast(t, t, 1e5, 0.3); print(f"\nIAST test, two identical gases at 1 bar: total loading {a[0] + a[1]:.6f}, pure loading {t.q(1e5):.6f}, share {a[0] / (a[0] + a[1]):.4f} (expected 0.3)")
IA = {}
for st in SETS:
    for s in S37:
        for P in (1.0, 5.0, 10.0): IA[(st, s, P)] = iast(I[(st, s, "CO2")], I[(st, s, "N2")], P * 1e5, 0.15)
for P in (1.0, 5.0, 10.0):
    ex = sum(IA[("reference", s, P)][2] > 1e7 for s in S37); sup = np.array([IA[("reference", s, P)][1] / I[("reference", s, "N2")].q(0.85 * P * 1e5) for s in S37])
    print(f"IAST, reference tables, {P:g} bar: N2 loading mixture/pure median {np.median(sup):.2f} (10th to 90th percentile {np.percentile(sup, 10):.2f} to {np.percentile(sup, 90):.2f}); pure-N2 pressure of the IAST state above 100 bar (extrapolated table) for {ex} of 37")
print("\nN2 and CO2 loading of the mixture: competitive model with the fits against IAST of the same tables, |ratio - 1| in %, median / 90th / max (37 MOFs, 298 K)")
def cmp_iast(FF, label, sets=SETS):
    for st in sets:
        print(f"  {label:26s} {st:12s}: " + "; ".join(f"{P:g} bar N2 {st3(A_([mix(FF[(st, 'CO2')][s], FF[(st, 'N2')][s], P * 1e5, 0.15, 298.0)[1] / IA[(st, s, P)][1] for s in S37]))} CO2 {st3(A_([mix(FF[(st, 'CO2')][s], FF[(st, 'N2')][s], P * 1e5, 0.15, 298.0)[0] / IA[(st, s, P)][0] for s in S37]))}" for P in (1.0, 5.0)))
cmp_iast(F, "delivered"); cmp_iast(FO, "before this round")
print("IAST, model tables against reference tables (what the tables themselves say): N2 " + "; ".join(f"{st} {P:g} bar {st3(A_([IA[(st, s, P)][1] / IA[('reference', s, P)][1] for s in S37]))}" for st in ("Kx", "Kx_extended") for P in (1.0, 5.0)))
# 4. test: N2 with one affinity for both sites (capacities of the delivered CO2 fits), ln q least squares, 0.01-10 bar, three temperatures
def fit_one(st, s):
    c = F[(st, "CO2")][s]; Q = c["p"][0::2].sum(); P_, T_, y_ = [], [], []
    for T in TT:
        a = table(st, s, "N2", T); m = (a[:, 0] >= 1e3 * (1 - 1e-9)) & (a[:, 0] <= 1e6 * (1 + 1e-9)) & (a[:, 1] > 0); P_ += list(a[m, 0]); T_ += [float(T)] * int(m.sum()); y_ += list(a[m, 1])
    P_, T_, y_ = np.array(P_), np.array(T_), np.array(y_)
    def res(x):
        b = np.exp(x[0]) * np.exp(-x[1] * 1e3 / Rg * (1 / T_ - 1 / 278.0)); return np.log(Q * b * P_ / (1 + b * P_)) - np.log(y_)
    best = None
    for x0 in ([np.log(y_[0] / Q / P_[0]), -12.0], [np.log(y_[0] / Q / P_[0]), -20.0]):
        r = least_squares(res, x0, x_scale=[1.0, 5.0]);  best = r if best is None or r.cost < best.cost else best
    nsite = len(c["p"]) // 2; p = np.empty(2 * nsite); p[0::2] = c["p"][0::2]; p[1::2] = np.exp(best.x[0]); return dict(p=p, dH=np.array([best.x[1] * 1e3]), T=np.array([278.0]))
def maxdev(fit, st, s, g):
    out = []
    for T in TT:
        a = table(st, s, g, T); m = (a[:, 0] >= 1e3 * (1 - 1e-9)) & (a[:, 0] <= 1e6 * (1 + 1e-9)) & (a[:, 1] > 0)
        out += [100 * (q(fit, P, float(T)) / y - 1) for P, y in a[m]] + [100 * (q(fit, P * 1e5, float(T)) / data(st, s, g, P * 1e5, T) - 1) for P in CK]
    return np.abs(out).max()
F1 = dict(F)
for st in SETS: F1[(st, "N2")] = {s: fit_one(st, s) for s in S50}
print("\ntest fit of N2 with one affinity for both sites (capacities of the delivered CO2 fits):")
for st in SETS:
    m1 = np.array([maxdev(F1[(st, "N2")][s], st, s, "N2") for s in S50]); m0 = np.array([maxdev(F[(st, "N2")][s], st, s, "N2") for s in S50]); e = np.array([abs(q(F1[(st, 'N2')][s], 0.85e5, 298.0) / data(st, s, 'N2', 0.85e5, 298) - 1) * 100 for s in S37])
    print(f"  {st:12s}: pass {int((m1 <= 10).sum())}/50 ({int((m1[in37] <= 10).sum())}/37) [delivered {int((m0 <= 10).sum())}/50, {int((m0[in37] <= 10).sum())}/37]; worst deviation per MOF median {np.median(m1):.1f}% [delivered {np.median(m0):.1f}%], max {m1.max():.1f}%; N2 at 0.85 bar, 298 K, the 37: median {np.median(e):.1f}%, max {e.max():.1f}%; dH {min(F1[(st, 'N2')][s]['dH'][0] for s in S50) / 1e3:.1f} to {max(F1[(st, 'N2')][s]['dH'][0] for s in S50) / 1e3:.1f} kJ/mol")
for st in ("Kx", "Kx_extended"):
    print(f"  one affinity, {st:12s} against reference, N2 in the mixture: " + "; ".join(f"{P:g} bar {st3(A_([mix(F1[(st, 'CO2')][s], F1[(st, 'N2')][s], P * 1e5, 0.15, 298.0)[1] / mix(F1[('reference', 'CO2')][s], F1[('reference', 'N2')][s], P * 1e5, 0.15, 298.0)[1] for s in S37]))}" for P in (1.0, 5.0, 10.0)))
cmp_iast(F1, "one N2 affinity")
import pickle; pickle.dump({"IA": IA, "F1N2": {k: v for k, v in F1.items() if k[1] == "N2"}}, open(f"{OUT}/split_state.pkl", "wb"))
