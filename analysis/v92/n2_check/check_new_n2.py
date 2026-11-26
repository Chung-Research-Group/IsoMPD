"""Check of the N2 fits of 26 Nov 2026 (archive N2_Updated_Fits_20261126.zip; N2 with the IAST term, CO2 unchanged) against the isotherm tables IsoData_v48.
Usage: python3 -I check_new_n2.py <new archive> <previous archive> <output directory of the earlier checks> <output directory>
Compared: the delivered N2 fits of 25 Nov ("previous"), the new N2 fits ("new"), and the own test fits with the same rule ("own")."""
import sys, csv, pickle, numpy as np
ANEW, AOLD, OUTOLD, OUTNEW = sys.argv[1:5]
sys.argv = [sys.argv[0], AOLD, OUTOLD]
src = open("/home/claude/x/v91/hassan_fit/work/check_split.py").read()
exec(src.split("# 1. share of the N2 Henry constant")[0])                       # loaders, tables, F (previous archive), bT, mix, st3, A_
exec("class Iso:" + src.split("class Iso:")[1].split("I = {(st, s, g)")[0]); exec("def maxdev(" + src.split("def maxdev(")[1].split("F1 = dict(F)")[0])
S = pickle.load(open(f"{OUTOLD}/n2_rules.pkl", "rb")); IA = S["IA"]; OWN = S["V"]["iast"]
NEW = {st: anyload(f"{ANEW}/N2_IsothermFits_IsoData_{st}.mat") for st in SETS}; CN = {st: anyload(f"{ANEW}/CO2_IsothermFits_IsoData_{st}.mat") for st in SETS}
print("CO2 parameters identical to the previous archive:", all(np.array_equal(CN[st][s]["p"], F[(st, "CO2")][s]["p"]) and CN[st][s]["dH"][0] == F[(st, "CO2")][s]["dH"][0] for st in SETS for s in S50))
print("N2 capacities identical to CO2:", all(np.array_equal(NEW[st][s]["p"][0::2], CN[st][s]["p"][0::2]) for st in SETS for s in S50), "| every file holds the 50:", all(sorted(NEW[st]) == sorted(S50) for st in SETS))
VER = {"previous": {st: F[(st, "N2")] for st in SETS}, "new": NEW, "own": OWN}
def share(c, n, T=298.0):
    qs = c["p"][0::2]; bn = bT(n, T); return float(qs[0] * bn[0] / (qs * bn).sum()) if len(qs) == 2 else np.nan
# IAST at further states (not anchored in the fit)
IS = {(st, s, g): Iso(table(st, s, g, 298)) for st in SETS for s in S37 for g in ("CO2", "N2")}
EXTRA = ((0.15, 10.0), (0.5, 1.0), (0.9, 0.3), (0.9, 1.0), (0.05, 5.0)); IX = {(st, s, y, P): iast(IS[(st, s, "CO2")], IS[(st, s, "N2")], P * 1e5, y) for st in SETS for s in S37 for y, P in EXTRA}
def mixy(c, n, P, y, T): return mix(c, n, P, y, T)
for name, V in VER.items():
    print(f"\n== N2 fits: {name}")
    for st in SETS:
        m1 = np.array([maxdev(V[st][s], st, s, "N2") for s in S50]); dh = np.array([V[st][s]["dH"][0] for s in S50]) / 1e3
        e1, e5 = (A_([mix(F[(st, "CO2")][s], V[st][s], P * 1e5, 0.15, 298.0)[1] / IA[(st, s, 298, P)][1] for s in S37]) for P in (1.0, 5.0))
        eall = np.concatenate([A_([mix(F[(st, "CO2")][s], V[st][s], P * 1e5, 0.15, float(T))[1] / IA[(st, s, T, P)][1] for s in S50]) for T in TT for P in (1.0, 2.0, 5.0)])
        e85 = np.array([abs(q(V[st][s], 0.85e5, 298.0) / data(st, s, "N2", 0.85e5, 298) - 1) * 100 for s in S37])
        print(f"  {st:12s}: pure N2 pass {int((m1 <= 10).sum())}/50 ({int((m1[in37] <= 10).sum())}/37); worst deviation per MOF median {np.median(m1):.1f}%, 90th {np.percentile(m1, 90):.1f}%, max {m1.max():.1f}%, above 20%: {int((m1 > 20).sum())}; N2 at 0.85 bar, 298 K (37): median {np.median(e85):.1f}%, max {e85.max():.1f}%; dH {dh.min():.1f} to {dh.max():.1f} kJ/mol "
              f"| mixture N2 against IAST (37, 298 K): 1 bar {st3(e1)}; 5 bar {st3(e5)}; within 20% at both: {int(((e1 <= 20) & (e5 <= 20)).sum())}/37 | all 450 anchors: median {np.median(eall):.1f}%, within 10%: {int((eall <= 10).sum())}, within 30%: {int((eall <= 30).sum())}, max {eall.max():.0f}%")
    for st in ("Kx", "Kx_extended"):
        rr = lambda P, y=0.15: A_([mix(F[(st, "CO2")][s], V[st][s], P * 1e5, y, 298.0)[1] / mix(F[("reference", "CO2")][s], V["reference"][s], P * 1e5, y, 298.0)[1] for s in S37])
        d = np.abs(np.array([share(F[(st, "CO2")][s], V[st][s]) for s in S37]) - np.array([share(F[("reference", "CO2")][s], V["reference"][s]) for s in S37])); d = d[np.isfinite(d)]
        pf = A_([q(V[st][s], 0.85e5, 298.0) / q(V["reference"][s], 0.85e5, 298.0) / (data(st, s, "N2", 0.85e5, 298) / data("reference", s, "N2", 0.85e5, 298)) for s in S37])
        print(f"  {st:12s} against reference, mixture N2 above 30%: 1 bar {int((rr(1.0) > 30).sum())}, 5 bar {int((rr(5.0) > 30).sum())}, 10 bar {int((rr(10.0) > 30).sum())} of 37 (medians {np.median(rr(1.0)):.1f}, {np.median(rr(5.0)):.1f}, {np.median(rr(10.0)):.1f}%; max {rr(1.0).max():.0f}, {rr(5.0).max():.0f}, {rr(10.0).max():.0f}%) | share of N2 on the first site differs by more than 0.3 for {int((d > 0.3).sum())}/{len(d)} | pure N2 at 0.85 bar, error added by the fits: median {np.median(pf):.1f}%, max {pf.max():.1f}%")
    # states that the fit did not use
    for y, P in EXTRA:
        out = []
        for st in SETS: out.append(f"{st} {st3(A_([mix(F[(st, 'CO2')][s], V[st][s], P * 1e5, y, 298.0)[1] / IX[(st, s, y, P)][1] for s in S37]))}")
        cons = [int((A_([mix(F[(st, 'CO2')][s], V[st][s], P * 1e5, y, 298.0)[1] / mix(F[('reference', 'CO2')][s], V['reference'][s], P * 1e5, y, 298.0)[1] for s in S37]) > 30).sum()) for st in ("Kx", "Kx_extended")]
        ti = [int((A_([IX[(st, s, y, P)][1] / IX[("reference", s, y, P)][1] for s in S37]) > 30).sum()) for st in ("Kx", "Kx_extended")]
        print(f"  not fitted: y(CO2) = {y}, {P:g} bar: mixture N2 against IAST | " + " | ".join(out) + f" || sets differ by more than 30%: K(x) {cons[0]}, extended {cons[1]} (IAST of the tables: {ti[0]}, {ti[1]})")
# new against own: the same rule, two implementations
print("\nnew fits against the own test fits (same rule): N2 in the mixture at 5 bar, 298 K, |new/own - 1| median / 90th / max, and pure N2 at 0.85 bar")
for st in SETS:
    a = A_([mix(F[(st, "CO2")][s], NEW[st][s], 5e5, 0.15, 298.0)[1] / mix(F[(st, "CO2")][s], OWN[st][s], 5e5, 0.15, 298.0)[1] for s in S50]); b = A_([q(NEW[st][s], 0.85e5, 298.0) / q(OWN[st][s], 0.85e5, 298.0) for s in S50])
    print(f"  {st:12s}: mixture {st3(a)} | pure {st3(b)}")
# his report against this calculation
R = list(csv.DictReader(open(f"{ANEW}/mixture_anchor_deviations.csv", newline="", encoding="utf-8-sig"))); dmax = 0.0
for r in R:
    st = r["Model"].replace("IsoData_", ""); s = r["Structure"]; T = int(r["Temperature_K"]); P = float(r["TotalPressure_bar"]); mine = mix(F[(st, "CO2")][s], NEW[st][s], P * 1e5, 0.15, float(T))[1]; dmax = max(dmax, abs(mine / float(r["N2_Competitive_mol_kg"]) - 1))
print(f"\nhis mixture_anchor_deviations.csv: {len(R)} rows; largest relative difference of the N2 loading in the mixture to this calculation {dmax:.2e}")
ex = [s for s in S37 if s == "2016[Dy][pcu]3[ASR]1"][0]
print("example", ex, ": N2 in the mixture at 5 bar, 298 K:", " | ".join(f"{st} new {mix(F[(st, 'CO2')][ex], NEW[st][ex], 5e5, 0.15, 298.0)[1]:.4f}, IAST {IA[(st, ex, 298, 5.0)][1]:.4f}" for st in ("reference", "Kx")))
bad = [(st, s) for st in ("Kx", "Kx_extended") for s in S37 if abs(mix(F[(st, "CO2")][s], NEW[st][s], 5e5, 0.15, 298.0)[1] / mix(F[("reference", "CO2")][s], NEW["reference"][s], 5e5, 0.15, 298.0)[1] - 1) > 0.30]
for st, s in bad:
    print(f"  still above 30% at 5 bar: {st} {s}: fits {mix(F[(st, 'CO2')][s], NEW[st][s], 5e5, 0.15, 298.0)[1]:.4f} against reference {mix(F[('reference', 'CO2')][s], NEW['reference'][s], 5e5, 0.15, 298.0)[1]:.4f}; IAST {IA[(st, s, 298, 5.0)][1]:.4f} against {IA[('reference', s, 298, 5.0)][1]:.4f}; N2 table needed above 100 bar: {IA[(st, s, 298, 5.0)][2] > 1e7} / {IA[('reference', s, 298, 5.0)][2] > 1e7}")
