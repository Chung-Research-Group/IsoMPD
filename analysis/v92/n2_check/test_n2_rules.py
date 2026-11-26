"""Test of rules for the N2 fit that make the N2 loading of the mixture unique. Capacities and CO2 parameters: delivered CO2 fits. Objective: least squares on ln q, pure N2 in 0.01-10 bar at 278, 298, 318 K.
  free    delivered N2 fits (both affinities free)
  site1   N2 on the first site only (second affinity zero)
  iast    both affinities free, plus the N2 loading of the 15/85 mixture from IAST of the tables at 1, 2, 5 bar and the three temperatures (weight W per point)
Usage: python3 -I test_n2_rules.py <unpacked archive> <output directory>"""
import sys, csv, pickle, numpy as np
from scipy.optimize import least_squares
src = open("/home/claude/x/v91/hassan_fit/work/check_split.py").read()
exec(src.split("# 1. share of the N2 Henry constant")[0])                       # loaders, tables, bT, mix, st3, A_
exec("class Iso:" + src.split("class Iso:")[1].split("I = {(st, s, g)")[0])    # Iso, iast
exec("def maxdev(" + src.split("def maxdev(")[1].split("F1 = dict(F)")[0])
W = 2.0; PM = (1.0, 2.0, 5.0)
IS = {(st, s, g, T): Iso(table(st, s, g, T)) for st in SETS for s in S50 for g in ("CO2", "N2") for T in TT}
IA = {(st, s, T, P): iast(IS[(st, s, "CO2", T)], IS[(st, s, "N2", T)], P * 1e5, 0.15) for st in SETS for s in S50 for T in TT for P in PM + (10.0,)}
def pure(st, s):
    P_, T_, y_ = [], [], []
    for T in TT:
        a = table(st, s, "N2", T); m = (a[:, 0] >= 1e3 * (1 - 1e-9)) & (a[:, 0] <= 1e6 * (1 + 1e-9)) & (a[:, 1] > 0); P_ += list(a[m, 0]); T_ += [float(T)] * int(m.sum()); y_ += list(a[m, 1])
    return np.array(P_), np.array(T_), np.array(y_)
def fit(st, s, rule):
    c = F[(st, "CO2")][s]; qs = c["p"][0::2]; ns = len(qs); P_, T_, y_ = pure(st, s); Tm = np.array([float(T) for T in TT for P in PM]); Pm = np.array([P * 1e5 for T in TT for P in PM]); ym = np.array([IA[(st, s, T, P)][1] for T in TT for P in PM])
    bc = {T: bT(c, float(T)) for T in TT}
    def model(x):
        b = np.zeros(ns); b[0] = np.exp(x[0])
        if ns == 2 and rule != "site1": b[1] = np.exp(x[2])
        return b, x[1] * 1e3
    def res(x):
        b, dH = model(x); f = np.exp(-dH / Rg * (1 / T_ - 1 / 278.0)); qp = sum(qs[k] * b[k] * f * P_ / (1 + b[k] * f * P_) for k in range(ns)); r = np.log(np.maximum(qp, 1e-300)) - np.log(y_)
        if rule == "iast":
            fm = np.exp(-dH / Rg * (1 / Tm - 1 / 278.0)); bcm = np.array([bc[int(T)] for T in Tm]); qm = sum(qs[k] * b[k] * fm * 0.85 * Pm / (1 + bcm[:, k] * 0.15 * Pm + b[k] * fm * 0.85 * Pm) for k in range(ns)); r = np.concatenate([r, np.sqrt(W) * (np.log(np.maximum(qm, 1e-300)) - np.log(ym))])
        return r
    h = y_[0] / P_[0]; best = None; starts = [[np.log(h / qs[0]), -15.0]] if (ns == 1 or rule == "site1") else [[np.log(sh * h / qs[0]), dh, np.log((1 - sh) * h / qs[1])] for sh in (0.98, 0.7, 0.3, 0.02) for dh in (-12.0, -20.0)]
    for x0 in starts:
        lo_ = np.array([-80.0, -100.0] + [-80.0] * (len(x0) - 2)); hi_ = np.array([0.0, 0.0] + [0.0] * (len(x0) - 2)); x0 = np.clip(np.array(x0, float), lo_ + 1e-6, hi_ - 1e-6)
        r = least_squares(res, x0, x_scale=[1.0, 5.0] + [1.0] * (len(x0) - 2), bounds=(lo_, hi_)); best = r if best is None or r.cost < best.cost else best
    b, dH = model(best.x); p = np.empty(2 * ns); p[0::2] = qs; p[1::2] = b; return dict(p=p, dH=np.array([dH]), T=np.array([278.0]))
V = {"free": {st: F[(st, "N2")] for st in SETS}}
for rule in ("site1", "iast"): V[rule] = {st: {s: fit(st, s, rule) for s in S50} for st in SETS}
pickle.dump({"V": {k: v for k, v in V.items() if k != "free"}, "IA": IA}, open(f"{OUT}/n2_rules.pkl", "wb"))
def share(c, n, T=298.0):
    qs = c["p"][0::2]; bn = bT(n, T); return float(qs[0] * bn[0] / (qs * bn).sum()) if len(qs) == 2 else np.nan
print("columns for the mixture: median / 90th percentile / max of |ratio - 1| in %; 15/85 CO2/N2; the 37 MOFs")
for rule in ("free", "site1", "iast"):
    print(f"\n== rule {rule}")
    for st in SETS:
        m1 = np.array([maxdev(V[rule][st][s], st, s, "N2") for s in S50]); dh = np.array([V[rule][st][s]["dH"][0] for s in S50]) / 1e3
        ia = lambda P, T=298: A_([mix(F[(st, "CO2")][s], V[rule][st][s], P * 1e5, 0.15, float(T))[1] / IA[(st, s, T, P)][1] for s in S37]); allT = np.concatenate([ia(P, T) for T in TT for P in PM])
        print(f"  {st:12s}: pure N2 pass {int((m1 <= 10).sum())}/50 ({int((m1[in37] <= 10).sum())}/37), worst deviation per MOF median {np.median(m1):.1f}%, 90th {np.percentile(m1, 90):.1f}%, max {m1.max():.1f}%; above 20%: {int((m1 > 20).sum())}; dH {dh.min():.1f} to {dh.max():.1f}; at a dH bound: {int(((dh > -0.1) | (dh < -99.9)).sum())} "
              f"| N2 in the mixture against IAST: 1 bar {st3(ia(1.0))}; 5 bar {st3(ia(5.0))}; all 9 fitted states {st3(allT)}; 10 bar {st3(ia(10.0))}; within 20% at 1 and 5 bar: {int(((ia(1.0) <= 20) & (ia(5.0) <= 20)).sum())}/37")
    for st in ("Kx", "Kx_extended"):
        rr = lambda P: A_([mix(F[(st, "CO2")][s], V[rule][st][s], P * 1e5, 0.15, 298.0)[1] / mix(F[("reference", "CO2")][s], V[rule]["reference"][s], P * 1e5, 0.15, 298.0)[1] for s in S37])
        d = np.abs(np.array([share(F[(st, "CO2")][s], V[rule][st][s]) for s in S37]) - np.array([share(F[("reference", "CO2")][s], V[rule]["reference"][s]) for s in S37])); d = d[np.isfinite(d)]
        print(f"  {st:12s} against reference, N2 in the mixture: 1 bar {st3(rr(1.0))} (above 30%: {int((rr(1.0) > 30).sum())}/37); 5 bar {st3(rr(5.0))} (above 30%: {int((rr(5.0) > 30).sum())}/37); 10 bar {st3(rr(10.0))} | share of N2 on the first site differs by more than 0.3 for {int((d > 0.3).sum())}/{len(d)}")
print("\nIAST, model tables against reference tables, N2 in the mixture: " + "; ".join(f"{st} {P:g} bar {st3(A_([IA[(st, s, 298, P)][1] / IA[('reference', s, 298, P)][1] for s in S37]))} (above 30%: {int((A_([IA[(st, s, 298, P)][1] / IA[('reference', s, 298, P)][1] for s in S37]) > 30).sum())})" for st in ("Kx", "Kx_extended") for P in (1.0, 5.0)))
