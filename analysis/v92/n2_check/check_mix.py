"""Second check of the refitted isotherm models: (1) the CO2 fits before this round under the same criterion, (2) loadings of the 15/85 CO2/N2 mixture from the competitive
dual-site Langmuir model that the process simulator uses, compared between the model sets and the reference set, (3) the MOFs with large capacities.
Usage: python3 -I check_mix.py <unpacked archive> <output directory>"""
import sys, csv, os, numpy as np
exec(open("/home/claude/x/v68/work/fit_compare2.py").read().split("D, OLD = sys.argv")[0]); exec(open("/home/claude/x/v89/work_n2/load5.py").read())
A, OUT = sys.argv[1], sys.argv[2]; ISO = "/home/claude/x/v48/student_request/IsoData_v48"; PREV = "/home/claude/x/v68/fits_zip"
SETS = ("reference", "Kx", "Kx_extended"); TT = (278, 298, 318); CK = (0.01, 0.1, 0.85, 1.0, 5.95, 10.0); Rg = 8.314462618
def anyload(f):
    try: return load5(f)
    except Exception: return load(f)
F = {(st, g): anyload(f"{A}/{g}_IsothermFits_IsoData_{st}.mat") for st in SETS for g in ("CO2", "N2")}
S50 = [l.strip() for l in open(f"{A}/50StrucList.txt", encoding="utf-8-sig") if l.strip()]; in37 = np.load(f"{OUT}/in37.npy"); S37 = list(np.array(S50)[in37])
_tab = {}
def table(st, s, g, T):
    k = (st, s, g, T)
    if k not in _tab: _tab[k] = np.loadtxt(f"{ISO}/IsoData_{st}/{s}/{g}/{T}/isotherms.csv", delimiter=",")[:, :2]
    return _tab[k]
def data(st, s, g, P, T):
    a = table(st, s, g, T); m = a[:, 1] > 0; return float(np.exp(np.interp(np.log(P), np.log(a[m, 0]), np.log(a[m, 1]))))
def maxdev(fit, st, s, g):
    out = []
    for T in TT:
        a = table(st, s, g, T); m = (a[:, 0] >= 1e3 * (1 - 1e-9)) & (a[:, 0] <= 1e6 * (1 + 1e-9)) & (a[:, 1] > 0)
        out += [100 * (q(fit, P, float(T)) / y - 1) for P, y in a[m]] + [100 * (q(fit, P * 1e5, float(T)) / data(st, s, g, P * 1e5, T) - 1) for P in CK]
    return np.abs(out).max()
# 1. CO2 fits before this round
print("CO2 fits before this round (x/v68/fits_zip), same criterion:")
for st in SETS:
    old = load(f"{PREV}/CO2_IsothermFits_IsoData_{st}.mat"); mo = np.array([maxdev(old[s], st, s, "CO2") for s in S50]); mn = np.array([maxdev(F[(st, "CO2")][s], st, s, "CO2") for s in S50])
    e15o = np.array([abs(q(old[s], 0.15e5, 298.0) / data(st, s, "CO2", 0.15e5, 298) - 1) * 100 for s in S37]); e15n = np.array([abs(q(F[(st, "CO2")][s], 0.15e5, 298.0) / data(st, s, "CO2", 0.15e5, 298) - 1) * 100 for s in S37])
    print(f"  {st:12s}: pass before {int((mo <= 10).sum())}/50 ({int((mo[in37] <= 10).sum())}/37), now {int((mn <= 10).sum())}/50 ({int((mn[in37] <= 10).sum())}/37); worst deviation per MOF, median before {np.median(mo):.1f}% now {np.median(mn):.1f}%; max before {mo.max():.0f}% now {mn.max():.0f}%; "
          f"CO2 at 0.15 bar, 298 K, the 37: median before {np.median(e15o):.1f}% now {np.median(e15n):.1f}%, max before {e15o.max():.1f}% now {e15n.max():.1f}%; better now for {int((mn < mo).sum())}/50, worse for {int((mn > mo).sum())}/50")
# 2. mixture loadings from the competitive model (equal site capacities, sites paired in the order of the files)
def bT(d, T): return d["p"][1::2] * np.exp(-d["dH"][0] / Rg * (1 / T - 1 / d["T"][0]))
def mix(c, n, P, y, T):
    qs = c["p"][0::2]; bc, bn = bT(c, T), bT(n, T); pc, pn = y * P, (1 - y) * P; den = 1 + bc * pc + bn * pn; return float((qs * bc * pc / den).sum()), float((qs * bn * pn / den).sum())
print("\nsites: same number of sites for CO2 and N2 in every fit:", all(len(F[(st, 'CO2')][s]["p"]) == len(F[(st, 'N2')][s]["p"]) for st in SETS for s in S50))
for st in SETS:
    k1 = sum(1 for s in S50 if len(F[(st, "CO2")][s]["p"]) == 4 and F[(st, "CO2")][s]["p"][1] < F[(st, "CO2")][s]["p"][3]); print(f"  {st}: dual-site fits with the first CO2 site weaker than the second: {k1}")
print("\n15/85 CO2/N2, 298 K, competitive model, the 37 MOFs. Columns: median, 90th percentile, max of |model set / reference set - 1| in %")
st3 = lambda x: f"{np.median(x):5.1f} {np.percentile(x, 90):5.1f} {x.max():6.1f}"
rows = [("set", "structure", "P_bar", "qCO2_mix_ratio", "qN2_mix_ratio", "qCO2_pure_fit_ratio", "qN2_pure_fit_ratio", "qCO2_table_ratio", "qN2_table_ratio", "N2_mix_over_pure_set", "N2_mix_over_pure_ref")]
for st in ("Kx", "Kx_extended"):
    for P in (1.0, 5.0, 10.0):
        rc, rn, pc, pn, tc, tn, sup_s, sup_r = [], [], [], [], [], [], [], []
        for s in S37:
            a = mix(F[(st, "CO2")][s], F[(st, "N2")][s], P * 1e5, 0.15, 298.0); b = mix(F[("reference", "CO2")][s], F[("reference", "N2")][s], P * 1e5, 0.15, 298.0)
            rc.append(a[0] / b[0]); rn.append(a[1] / b[1]); pc.append(q(F[(st, "CO2")][s], 0.15 * P * 1e5, 298.0) / q(F[("reference", "CO2")][s], 0.15 * P * 1e5, 298.0)); pn.append(q(F[(st, "N2")][s], 0.85 * P * 1e5, 298.0) / q(F[("reference", "N2")][s], 0.85 * P * 1e5, 298.0))
            tc.append(data(st, s, "CO2", 0.15 * P * 1e5, 298) / data("reference", s, "CO2", 0.15 * P * 1e5, 298)); tn.append(data(st, s, "N2", 0.85 * P * 1e5, 298) / data("reference", s, "N2", 0.85 * P * 1e5, 298))
            sup_s.append(a[1] / q(F[(st, "N2")][s], 0.85 * P * 1e5, 298.0)); sup_r.append(b[1] / q(F[("reference", "N2")][s], 0.85 * P * 1e5, 298.0))
            rows.append((st, s, P, f"{rc[-1]:.4f}", f"{rn[-1]:.4f}", f"{pc[-1]:.4f}", f"{pn[-1]:.4f}", f"{tc[-1]:.4f}", f"{tn[-1]:.4f}", f"{sup_s[-1]:.4f}", f"{sup_r[-1]:.4f}"))
        rc, rn, pc, pn, tc, tn, sup_s, sup_r = (np.array(x) for x in (rc, rn, pc, pn, tc, tn, sup_s, sup_r)); pc_ = 100 * abs(pc - 1); A_ = lambda x: 100 * abs(x - 1)
        print(f"  {st:12s} {P:4.0f} bar | CO2 in the mixture {st3(A_(rc))} | CO2 pure fits {st3(A_(pc))} | CO2 tables {st3(A_(tc))} || N2 in the mixture {st3(A_(rn))} | N2 pure fits {st3(A_(pn))} | N2 tables {st3(A_(tn))} "
              f"|| N2 mixture ratio against pure-fit ratio (effect of the site assignment) {st3(A_(rn / pn))} | N2 loading mixture/pure: set median {np.median(sup_s):.2f}, reference median {np.median(sup_r):.2f}; MOFs where the two differ by more than 0.10: {int((abs(sup_s - sup_r) > 0.10).sum())}")
csv.writer(open(f"{OUT}/mix_ratios.csv", "w", newline="")).writerows(rows)
# 3. large capacities
print("\nMOFs of the 37 with total capacity above twice the largest CO2 loading of the table (100 bar, 278 K): set, structure, capacities, CO2 affinities at 278 K (1/bar), worst CO2 deviation, worst N2 deviation")
for st in SETS:
    for s in S37:
        c = F[(st, "CO2")][s]; qm = max(table(st, s, "CO2", T)[:, 1].max() for T in TT)
        if c["p"][0::2].sum() > 2 * qm: print(f"  {st:12s} {s:26s} qs {np.round(c['p'][0::2], 2)} (table max {qm:.2f}) b {np.round(c['p'][1::2] * 1e5, 4)} | CO2 {maxdev(c, st, s, 'CO2'):.1f}% N2 {maxdev(F[(st, 'N2')][s], st, s, 'N2'):.1f}%")
big = {st: {s for s in S37 if F[(st, "CO2")][s]["p"][0::2].sum() > 2 * max(table(st, s, "CO2", T)[:, 1].max() for T in TT)} for st in SETS}
print("  large capacity in the reference set only:", sorted(big["reference"] - big["Kx"] - big["Kx_extended"]), "| in all three sets:", sorted(big["reference"] & big["Kx"] & big["Kx_extended"]), "| in a model set only:", sorted((big["Kx"] | big["Kx_extended"]) - big["reference"]))
