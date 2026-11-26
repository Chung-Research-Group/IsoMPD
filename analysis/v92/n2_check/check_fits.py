"""Independent check of the refitted CO2 and N2 isotherm models (archive CO2_N2_Updated_Fits_Log_Residual.zip, 25 Nov 2026) against the isotherm tables IsoData_v48.
Usage: python3 -I check_fits.py <unpacked archive> <output directory>
Deviation = fit / table - 1. Table loading at a pressure that is not in the table: log-log interpolation. Nothing is written outside the output directory."""
import sys, csv, os, hashlib, numpy as np
exec(open("/home/claude/x/v68/work/fit_compare2.py").read().split("D, OLD = sys.argv")[0])   # load() for v7.3 files, q(d, P, T)
exec(open("/home/claude/x/v89/work_n2/load5.py").read())                                      # load5() for v5 files
A, OUT = sys.argv[1], sys.argv[2]
ISO = "/home/claude/x/v48/student_request/IsoData_v48"; PREV = "/home/claude/x/v68/fits_zip"; N2PREV = "/home/claude/x/v89/n2fits_in"
SETS = ("reference", "Kx", "Kx_extended"); GASES = ("CO2", "N2"); TT = (278, 298, 318); CK = (0.01, 0.1, 0.85, 1.0, 5.95, 10.0)
def anyload(f):
    try: return load5(f)
    except Exception as e1:
        return load(f)
F = {(st, g): anyload(f"{A}/{g}_IsothermFits_IsoData_{st}.mat") for st in SETS for g in GASES}
S50 = [l.strip() for l in open(f"{A}/50StrucList.txt", encoding="utf-8-sig") if l.strip()]; S37 = [l.strip() for l in open(f"{A}/37StrucList.txt", encoding="utf-8-sig") if l.strip()]
S37own = sorted(set(r[0] for r in list(csv.reader(open("/home/claude/x/v86/proc_up/reference.csv", newline="", encoding="utf-8-sig")))[1:] if r))
print(f"lists: {len(S50)} and {len(S37)} names; the 37 of the archive equal the 37 of the process files: {sorted(S37) == S37own}; every fit file holds exactly the 50: {all(sorted(F[k]) == sorted(S50) for k in F)}")
in37 = np.array([s in S37own for s in S50])
# 1. tables of the archive against IsoData_v48
nd = nsame = 0; miss = []
for st in SETS:
    for s in S50:
        for g in GASES:
            for T in TT:
                a = f"{A}/Data/IsoData_{st}/{s}/{g}/{T}/isotherms.csv"; b = f"{ISO}/IsoData_{st}/{s}/{g}/{T}/isotherms.csv"
                if not (os.path.exists(a) and os.path.exists(b)): miss.append((st, s, g, T)); continue
                nd += 1; nsame += open(a, "rb").read() == open(b, "rb").read()
print(f"tables: {nd} compared, {nsame} byte-identical to IsoData_v48, missing {len(miss)} {miss[:2]}")
_tab = {}
def table(st, s, g, T):
    k = (st, s, g, T)
    if k not in _tab: _tab[k] = np.loadtxt(f"{ISO}/IsoData_{st}/{s}/{g}/{T}/isotherms.csv", delimiter=",")[:, :2]
    return _tab[k]
def data(st, s, g, P, T):
    a = table(st, s, g, T); m = a[:, 1] > 0; return float(np.exp(np.interp(np.log(P), np.log(a[m, 0]), np.log(a[m, 1]))))
a = table("reference", S50[0], "CO2", 298); print(f"table example: {len(a)} points, {a[0, 0]:g} to {a[-1, 0]:g} Pa; points in 0.01-10 bar: {int(((a[:, 0] >= 1e3 * (1 - 1e-9)) & (a[:, 0] <= 1e6 * (1 + 1e-9))).sum())}, in 0.01-100 bar: {int(((a[:, 0] >= 1e3 * (1 - 1e-9)) & (a[:, 0] <= 1e7 * (1 + 1e-9))).sum())}")
# 2. parameters
for st in SETS:
    c, n = F[(st, "CO2")], F[(st, "N2")]
    capeq = sum(np.array_equal(c[s]["p"][0::2], n[s]["p"][0::2]) for s in S50); nsite = [len(c[s]["p"]) // 2 for s in S50]
    caps = np.array([c[s]["p"][0::2].sum() for s in S50]); capmax = np.array([c[s]["p"][0::2].max() for s in S50]); dhc = np.array([c[s]["dH"][0] for s in S50]) / 1e3; dhn = np.array([n[s]["dH"][0] for s in S50]) / 1e3
    qmax = np.array([max(table(st, s, "CO2", T)[:, 1].max() for T in TT) for s in S50])     # largest CO2 loading of the table (100 bar, 278 K)
    print(f"{st:12s}: capacities of N2 identical to CO2 for {capeq}/50; sites: single {nsite.count(1)}, dual {nsite.count(2)}; refT CO2 {sorted(set(float(c[s]['T'][0]) for s in S50))} N2 {sorted(set(float(n[s]['T'][0]) for s in S50))}; "
          f"dH CO2 {dhc.min():.1f} to {dhc.max():.1f}, N2 {dhn.min():.1f} to {dhn.max():.1f} kJ/mol; |dH N2| > |dH CO2| for {int((np.abs(dhn) > np.abs(dhc)).sum())}; "
          f"total capacity / largest table loading: median {np.median(caps / qmax):.2f}, max {np.max(caps / qmax):.1f}, > 2 for {int((caps / qmax > 2).sum())}, > 5 for {int((caps / qmax > 5).sum())}; a site capacity >= 49.9 mol/kg for {int((capmax >= 49.9).sum())}")
# 3. deviations at the original table points in 0.01-10 bar and at the six pressures
def devs(fit, st, s, g):
    out = []
    for T in TT:
        a = table(st, s, g, T); m = (a[:, 0] >= 1e3 * (1 - 1e-9)) & (a[:, 0] <= 1e6 * (1 + 1e-9)) & (a[:, 1] > 0)
        out += [(T, P / 1e5, 100 * (q(fit, P, float(T)) / y - 1), 1) for P, y in a[m]]
        out += [(T, P, 100 * (q(fit, P * 1e5, float(T)) / data(st, s, g, P * 1e5, T) - 1), 0) for P in CK]
    return np.array(out)
D = {(st, g, s): devs(F[(st, g)][s], st, s, g) for st in SETS for g in GASES for s in S50}
print("\npass = |deviation| <= 10% at every original table point in 0.01-10 bar and at the six pressures, three temperatures")
rows = [("set", "gas", "structure", "in37", "max_abs_dev_pct", "worst_P_bar", "worst_T_K", "pass")]
for g in GASES:
    for st in SETS:
        mx = np.array([np.abs(D[(st, g, s)][:, 2]).max() for s in S50]); ps = mx <= 10
        for i, s in enumerate(S50):
            d = D[(st, g, s)]; j = np.argmax(np.abs(d[:, 2])); rows.append((st, g, s, int(in37[i]), f"{d[j, 2]:.2f}", f"{d[j, 1]:g}", int(d[j, 0]), int(ps[i])))
        print(f"  {g:3s} {st:12s}: pass {int(ps.sum())}/50 (of the 37: {int(ps[in37].sum())}/37); worst deviation per MOF: median {np.median(mx):.1f}%, 90th {np.percentile(mx, 90):.1f}%, max {mx.max():.1f}%; above 15%: {int((mx > 15).sum())}, above 20%: {int((mx > 20).sum())}")
csv.writer(open(f"{OUT}/own_pass.csv", "w", newline="")).writerows(rows)
# his summary
H = list(csv.DictReader(open(f"{A}/fit_summary.csv", newline="", encoding="utf-8-sig"))); own = {(r[0], r[1], r[2]): r for r in rows[1:]}
agree = sum(int(h["TargetMet"]) == int(own[(h["Model"].replace("IsoData_", ""), h["Gas"], h["Structure"])][7]) for h in H); dmx = max(abs(float(h["MaxAbsoluteDeviation_pct"]) - abs(float(own[(h["Model"].replace("IsoData_", ""), h["Gas"], h["Structure"])][4]))) for h in H)
print(f"  his fit_summary.csv: pass/fail agrees with this calculation for {agree}/{len(H)} fits; largest difference of the worst deviation {dmx:.3f} points")
# 4. deviation by pressure, 298 K and all temperatures, the 37 MOFs
print("\n|fit/table - 1| in % by pressure, the 37 MOFs: median / 90th percentile / max / signed median  (298 K) | median, max over the three temperatures")
for g in GASES:
    for st in SETS:
        line = []
        for P in CK:
            e = np.array([[100 * (q(F[(st, g)][s], P * 1e5, float(T)) / data(st, s, g, P * 1e5, T) - 1) for T in TT] for s in np.array(S50)[in37]]); e298 = e[:, 1]
            line.append(f"{P:g} bar: {np.median(abs(e298)):.1f}/{np.percentile(abs(e298), 90):.1f}/{abs(e298).max():.1f}/{np.median(e298):+.1f} | {np.median(abs(e)):.1f}, {abs(e).max():.1f}")
        print(f"  {g:3s} {st:12s}: " + ";  ".join(line))
# 5. consistency of the sets: difference of the fitted models against the difference of the tables
print("\nmodel set against reference set, the 37 MOFs, 298 K: median |fit ratio - 1| / median |table ratio - 1| / median and 90th percentile and max of |fit ratio / table ratio - 1| (error that the fits add)")
PTS = (("N2", 0.85), ("N2", 0.1), ("N2", 5.95), ("CO2", 0.15), ("CO2", 0.01), ("CO2", 1.0))
for st in ("Kx", "Kx_extended"):
    for g, P in PTS:
        fr = np.array([q(F[(st, g)][s], P * 1e5, 298.0) / q(F[("reference", g)][s], P * 1e5, 298.0) for s in np.array(S50)[in37]]); tr = np.array([data(st, s, g, P * 1e5, 298) / data("reference", s, g, P * 1e5, 298) for s in np.array(S50)[in37]])
        add = abs(fr / tr - 1) * 100; print(f"  {st:12s} {g:3s} {P:5.2f} bar: {np.median(abs(fr - 1)) * 100:5.1f}% / {np.median(abs(tr - 1)) * 100:5.1f}% / {np.median(add):4.1f}%, {np.percentile(add, 90):4.1f}%, {add.max():5.1f}%")
    # proxies of the process: CO2 working capacity 0.15 -> 0.03 bar and CO2/N2 selectivity (0.15 bar CO2, 0.85 bar N2), 298 K
    wcf = lambda k, s: q(F[(k, "CO2")][s], 0.15e5, 298.0) - q(F[(k, "CO2")][s], 0.03e5, 298.0); wct = lambda k, s: data(k, s, "CO2", 0.15e5, 298) - data(k, s, "CO2", 0.03e5, 298)
    self_ = lambda k, s: q(F[(k, "CO2")][s], 0.15e5, 298.0) / q(F[(k, "N2")][s], 0.85e5, 298.0); selt = lambda k, s: data(k, s, "CO2", 0.15e5, 298) / data(k, s, "N2", 0.85e5, 298)
    for nm, ff, ft in (("working capacity", wcf, wct), ("selectivity", self_, selt)):
        fr = np.array([ff(st, s) / ff("reference", s) for s in np.array(S50)[in37]]); tr = np.array([ft(st, s) / ft("reference", s) for s in np.array(S50)[in37]]); add = abs(fr / tr - 1) * 100
        print(f"  {st:12s} {nm:16s}: {np.median(abs(fr - 1)) * 100:5.1f}% / {np.median(abs(tr - 1)) * 100:5.1f}% / {np.median(add):4.1f}%, {np.percentile(add, 90):4.1f}%, {add.max():5.1f}%")
np.save(f"{OUT}/in37.npy", in37)
