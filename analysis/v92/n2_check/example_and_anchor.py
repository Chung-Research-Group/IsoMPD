"""(1) Examples of MOFs whose N2 loading in the mixture differs most between the K(x) set and the reference set (delivered fits), with the IAST values of the tables.
(2) Cross-check of the IAST code with pyIAST for a few MOFs. (3) Table of IAST anchor points for the N2 fit (all 50 MOFs, three sets, three temperatures).
Usage: python3 -I example_and_anchor.py <unpacked archive> <output directory>"""
import sys, csv, pickle, numpy as np
src = open("/home/claude/x/v91/hassan_fit/work/check_split.py").read()
exec(src.split("# 1. share of the N2 Henry constant")[0]); exec("class Iso:" + src.split("class Iso:")[1].split("I = {(st, s, g)")[0])
S = pickle.load(open(f"{OUT}/n2_rules.pkl", "rb")); IA = S["IA"]; V = S["V"]
def share(c, n, T=298.0):
    qs = c["p"][0::2]; bn = bT(n, T); return float(qs[0] * bn[0] / (qs * bn).sum()) if len(qs) == 2 else np.nan
r = np.array([mix(F[("Kx", "CO2")][s], F[("Kx", "N2")][s], 5e5, 0.15, 298.0)[1] / mix(F[("reference", "CO2")][s], F[("reference", "N2")][s], 5e5, 0.15, 298.0)[1] for s in S37])
print("largest differences of the N2 loading in the 15/85 mixture at 5 bar, 298 K (delivered fits), K(x) set against reference set")
for i in np.argsort(-np.abs(np.log(r)))[:5]:
    s = S37[i]; print(f"\n{s}")
    for st in ("reference", "Kx"):
        c, n = F[(st, "CO2")][s], F[(st, "N2")][s]; m = mix(c, n, 5e5, 0.15, 298.0); ia = IA[(st, s, 298, 5.0)]; n2 = V["iast"][st][s]; m2 = mix(c, n2, 5e5, 0.15, 298.0)
        print(f"  {st:10s} capacities {np.round(c['p'][0::2], 2)} mol/kg; CO2 affinities at 278 K {np.round(c['p'][1::2] * 1e5, 3)} 1/bar; N2 affinities {np.round(n['p'][1::2] * 1e5, 5)} 1/bar; share of N2 on the first site {share(c, n):.2f}")
        print(f"  {'':10s} pure N2 at 4.25 bar: table {data(st, s, 'N2', 4.25e5, 298):.3f}, fit {q(n, 4.25e5, 298.0):.3f} | N2 in the mixture: fit {m[1]:.3f}, IAST of the table {ia[1]:.3f}, fit with the IAST anchor {m2[1]:.3f} mol/kg | CO2 in the mixture: fit {m[0]:.3f}, IAST {ia[0]:.3f}")
# 2. pyIAST
try:
    import pandas as pd, pyiast
    print("\ncross-check with pyIAST (interpolated isotherms, linear in pressure), 15/85 at 1 bar, 298 K: N2 loading this code / pyIAST, CO2 loading this code / pyIAST")
    for s in S37[:6]:
        iso = {}
        for g in ("CO2", "N2"):
            a = table("reference", s, g, 298); iso[g] = pyiast.InterpolatorIsotherm(pd.DataFrame({"P": a[:, 0], "q": a[:, 1]}), loading_key="q", pressure_key="P", fill_value=a[-1, 1])
        qq = pyiast.iast(np.array([0.15e5, 0.85e5]), [iso["CO2"], iso["N2"]], verboseflag=False, warningoff=True); ia = IA[("reference", s, 298, 1.0)]
        print(f"  {s:26s} N2 {ia[1]:.4f} / {qq[1]:.4f} ({100 * (ia[1] / qq[1] - 1):+.1f}%)   CO2 {ia[0]:.4f} / {qq[0]:.4f} ({100 * (ia[0] / qq[0] - 1):+.1f}%)")
except Exception as e: print("pyIAST not available:", repr(e)[:200])
# 3. anchor table
rows = [("Model", "Structure", "In37", "Temperature_K", "TotalPressure_bar", "yCO2", "qCO2_IAST_mol_kg", "qN2_IAST_mol_kg", "PureN2PressureOfIASTState_bar", "N2TableExtrapolated")]
for st in SETS:
    for s in S50:
        for T in TT:
            for P in (1.0, 2.0, 5.0): ia = IA[(st, s, T, P)]; rows.append((f"IsoData_{st}", s, int(s in S37), T, f"{P:g}", 0.15, f"{ia[0]:.8g}", f"{ia[1]:.8g}", f"{ia[2] / 1e5:.6g}", int(ia[2] > 1e7)))
csv.writer(open(f"{OUT}/IAST_N2_anchor_points.csv", "w", newline="", encoding="utf-8")).writerows(rows); ex = sum(r[-1] for r in rows[1:]); print(f"\nanchor table: {len(rows) - 1} rows; rows with an extrapolated N2 table: {ex} ({100 * ex / (len(rows) - 1):.1f}%)")
for P in ("1", "2", "5"): print(f"  {P} bar: extrapolated rows {sum(r[-1] for r in rows[1:] if r[4] == P)} of {sum(1 for r in rows[1:] if r[4] == P)}")
