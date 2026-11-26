"""Test: does the pressure window of the CO2 fit (0.01-100 bar, as delivered, against 0.01-10 bar) decide the CO2 fits that miss the 10% target in 0.01-10 bar?
Own fit: same model type as the delivered fit (single or dual site), least squares on ln q, three temperatures, capacity of a site at most 50 mol/kg, several starts.
Usage: python3 -I test_co2_window.py <unpacked archive> <output directory>"""
import sys, pickle, numpy as np
from scipy.optimize import least_squares
src = open("/home/claude/x/v91/hassan_fit/work/check_split.py").read()
exec(src.split("# 1. share of the N2 Henry constant")[0]); exec("def maxdev(" + src.split("def maxdev(")[1].split("F1 = dict(F)")[0])
def obs(st, s, pmax):
    P_, T_, y_ = [], [], []
    for T in TT:
        a = table(st, s, "CO2", T); m = (a[:, 0] >= 1e3 * (1 - 1e-9)) & (a[:, 0] <= pmax * (1 + 1e-9)) & (a[:, 1] > 0); P_ += list(a[m, 0]); T_ += [float(T)] * int(m.sum()); y_ += list(a[m, 1])
    return np.array(P_), np.array(T_), np.array(y_)
def fit(st, s, pmax):
    ns = len(F[(st, "CO2")][s]["p"]) // 2; P_, T_, y_ = obs(st, s, pmax); qmax = max(table(st, s, "CO2", T)[:, 1].max() for T in TT); h = y_[0] / P_[0]
    def unpack(x): return np.exp(x[0:2 * ns:2]), np.exp(x[1:2 * ns:2]), x[-1] * 1e3
    def res(x):
        qs, b, dH = unpack(x); f = np.exp(-dH / Rg * (1 / T_ - 1 / 278.0)); return np.log(sum(qs[k] * b[k] * f * P_ / (1 + b[k] * f * P_) for k in range(ns))) - np.log(y_)
    lo = np.array([-30.0, -80.0] * ns + [-100.0]); hi = np.array([np.log(50.0), 0.0] * ns + [0.0]); best = None
    if ns == 1: starts = [[np.log(m * qmax), np.log(h / (m * qmax)), dh] for m in (1.1, 2.5) for dh in (-25.0, -35.0)]
    else: starts = [[np.log(fr * 1.1 * qmax), np.log(r1 * h / (fr * 1.1 * qmax)), np.log((1 - fr) * 1.1 * qmax * cm), np.log(r2 * h / ((1 - fr) * 1.1 * qmax * cm)), dh] for fr in (0.5, 0.8, 0.2) for r1, r2 in ((0.9, 0.1), (0.5, 0.5)) for cm in (1.0, 3.0) for dh in (-25.0, -35.0)]
    for x0 in starts:
        r = least_squares(res, np.clip(np.array(x0, float), lo + 1e-6, hi - 1e-6), bounds=(lo, hi), x_scale=[1.0, 1.0] * ns + [5.0]); best = r if best is None or r.cost < best.cost else best
    qs, b, dH = unpack(best.x); o = np.argsort(-b); p = np.empty(2 * ns); p[0::2] = qs[o]; p[1::2] = b[o]; return dict(p=p, dH=np.array([dH]), T=np.array([278.0])), float(np.sqrt(2 * best.cost / len(y_)))
OWN = {}
for pmax, tag in ((1e7, "0.01-100 bar"), (1e6, "0.01-10 bar")):
    print(f"\nown CO2 fit, window {tag}")
    for st in SETS:
        RES = {s: fit(st, s, pmax) for s in S50}; OWN[(tag, st)] = {s: RES[s][0] for s in S50}
        mo = np.array([maxdev(RES[s][0], st, s, "CO2") for s in S50]); md = np.array([maxdev(F[(st, "CO2")][s], st, s, "CO2") for s in S50]); qmax = np.array([max(table(st, s, "CO2", T)[:, 1].max() for T in TT) for s in S50]); cap = np.array([RES[s][0]["p"][0::2].sum() for s in S50]); cmx = np.array([RES[s][0]["p"][0::2].max() for s in S50])
        e100 = np.array([abs(q(RES[s][0], 1e7, 278.0) / table(st, s, "CO2", 278)[-1, 1] - 1) * 100 for s in S50])
        print(f"  {st:12s}: pass {int((mo <= 10).sum())}/50 ({int((mo[in37] <= 10).sum())}/37) [delivered {int((md <= 10).sum())}/50, {int((md[in37] <= 10).sum())}/37]; worst deviation per MOF in 0.01-10 bar: median {np.median(mo):.1f}% [delivered {np.median(md):.1f}%], 90th {np.percentile(mo, 90):.1f}% [{np.percentile(md, 90):.1f}%], max {mo.max():.1f}% [{md.max():.1f}%]; "
              f"own fit better than delivered for {int((mo < md - 0.05).sum())}, worse for {int((mo > md + 0.05).sum())}; total capacity / largest table loading: median {np.median(cap / qmax):.2f}, above 2 for {int((cap / qmax > 2).sum())}; a site at 50 mol/kg for {int((cmx > 49.9).sum())}; deviation at 100 bar, 278 K: median {np.median(e100):.1f}%, max {e100.max():.0f}%")
pickle.dump(OWN, open(f"{OUT}/co2_own.pkl", "wb"))
# the failing MOFs of the 37 in the delivered fits and what the narrow window does for them
print("\nMOFs of the 37 whose delivered CO2 fit misses the target in at least one set: worst deviation delivered / own 0.01-100 / own 0.01-10 (reference, K(x), extended)")
bad = [s for s in S37 if any(maxdev(F[(st, "CO2")][s], st, s, "CO2") > 10 for st in SETS)]
for s in bad: print(f"  {s:26s} " + " | ".join(f"{maxdev(F[(st, 'CO2')][s], st, s, 'CO2'):5.1f} / {maxdev(OWN[('0.01-100 bar', st)][s], st, s, 'CO2'):5.1f} / {maxdev(OWN[('0.01-10 bar', st)][s], st, s, 'CO2'):5.1f}" for st in SETS))
print(f"  {len(bad)} MOFs; failing in all three sets: {sum(all(maxdev(F[(st, 'CO2')][s], st, s, 'CO2') > 10 for st in SETS) for s in bad)}")
