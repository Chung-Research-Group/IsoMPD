"""How many MOFs remain if the process comparison keeps only MOFs with good fits? Criteria per set, each against the own table (never model set against reference set):
  pure   CO2 and N2 fits within 10% at every table point in 0.01-10 bar and the six pressures, three temperatures
  mix    N2 loading of the 15/85 mixture from the competitive model within X% of IAST of the own tables at 1 and 5 bar, 298 K
A MOF is kept if all three sets meet the criteria. Delivered fits, and the test fits of N2 with the IAST term.
Usage: python3 -I count_good.py <unpacked archive> <output directory>"""
import sys, csv, pickle, numpy as np
src = open("/home/claude/x/v91/hassan_fit/work/check_split.py").read()
exec(src.split("# 1. share of the N2 Henry constant")[0]); exec("def maxdev(" + src.split("def maxdev(")[1].split("F1 = dict(F)")[0])
S = pickle.load(open(f"{OUT}/n2_rules.pkl", "rb")); IA = S["IA"]; VI = S["V"]["iast"]
N2 = {"delivered": {st: F[(st, "N2")] for st in SETS}, "IAST term": VI}
pc = {st: np.array([maxdev(F[(st, "CO2")][s], st, s, "CO2") <= 10 for s in S50]) for st in SETS}
def mixerr(n2, st, s): return max(abs(mix(F[(st, "CO2")][s], n2[st][s], P * 1e5, 0.15, 298.0)[1] / IA[(st, s, 298, P)][1] - 1) * 100 for P in (1.0, 5.0))
ALL = lambda d: np.all([d[st] for st in SETS], axis=0)
print(f"CO2 pure fit good in all three sets: {int(ALL(pc).sum())}/50, {int(ALL(pc)[in37].sum())}/37")
KEEP = {}
for name, n2 in N2.items():
    pn = {st: np.array([maxdev(n2[st][s], st, s, "N2") <= 10 for s in S50]) for st in SETS}; me = {st: np.array([mixerr(n2, st, s) for s in S50]) for st in SETS}
    print(f"\n== N2 fits: {name}")
    print(f"  N2 pure fit good in all three sets: {int(ALL(pn).sum())}/50, {int(ALL(pn)[in37].sum())}/37; CO2 and N2 pure fits good in all three sets: {int((ALL(pc) & ALL(pn)).sum())}/50, {int((ALL(pc) & ALL(pn))[in37].sum())}/37")
    for X in (20, 30, 50):
        mx = {st: me[st] <= X for st in SETS}; k = ALL(pc) & ALL(pn) & ALL(mx); KEEP[(name, X)] = k
        print(f"  mixture within {X}% of IAST in all three sets: {int(ALL(mx).sum())}/50, {int(ALL(mx)[in37].sum())}/37 | all criteria: {int(k.sum())}/50, {int(k[in37].sum())}/37 | pure criteria relaxed to CO2 only + mixture: {int((ALL(pc) & ALL(mx))[in37].sum())}/37 | mixture only, pure N2 only: {int((ALL(pn) & ALL(mx))[in37].sum())}/37")
# is the kept subset an easy subset for the ML model? error of the model tables against the reference tables, kept against dropped (the 37)
print("\nmodel tables against reference tables (median |ratio - 1| in %), kept against dropped MOFs of the 37: CO2 at 0.15 bar, N2 at 0.85 bar, N2 in the mixture by IAST at 5 bar (298 K)")
for key in (("delivered", 20), ("delivered", 30), ("IAST term", 20), ("IAST term", 30)):
    k = KEEP[key][in37]; out = []
    for st in ("Kx", "Kx_extended"):
        a = np.array([abs(data(st, s, "CO2", 0.15e5, 298) / data("reference", s, "CO2", 0.15e5, 298) - 1) * 100 for s in S37]); b = np.array([abs(data(st, s, "N2", 0.85e5, 298) / data("reference", s, "N2", 0.85e5, 298) - 1) * 100 for s in S37]); c = np.array([abs(IA[(st, s, 298, 5.0)][1] / IA[("reference", s, 298, 5.0)][1] - 1) * 100 for s in S37])
        out.append(f"{st}: CO2 {np.median(a[k]):.1f} / {np.median(a[~k]):.1f}, N2 {np.median(b[k]):.1f} / {np.median(b[~k]):.1f}, N2 mix {np.median(c[k]):.1f} / {np.median(c[~k]):.1f}")
    print(f"  {key[0]:10s} X = {key[1]}%: kept {int(k.sum())}, dropped {int((~k).sum())} | " + " | ".join(out))
# set consistency within the kept subsets (delivered fits): N2 in the mixture, model set against reference set
for key in (("delivered", 20), ("delivered", 30), ("IAST term", 20)):
    k = KEEP[key][in37]; n2 = N2[key[0]]
    for st in ("Kx", "Kx_extended"):
        r = np.array([abs(mix(F[(st, "CO2")][s], n2[st][s], 5e5, 0.15, 298.0)[1] / mix(F[("reference", "CO2")][s], n2["reference"][s], 5e5, 0.15, 298.0)[1] - 1) * 100 for s in np.array(S37)[k]])
        print(f"  kept subset {key}: {st} against reference, N2 in the mixture at 5 bar: median {np.median(r):.1f}%, max {r.max():.1f}%, above 30%: {int((r > 30).sum())}/{len(r)}")
np.save(f"{OUT}/keep_delivered_30.npy", KEEP[("delivered", 30)])
