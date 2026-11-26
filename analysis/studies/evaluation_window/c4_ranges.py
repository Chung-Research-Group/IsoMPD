"""C4: RMSRE of the isotherms of the test MOFs restricted to three pressure ranges of the evaluation window, at 250, 298, and 350 K.
Ranges (pressures of the grid np.geomspace(1e-5, 100, 100)): 0.05 <= P < 1 bar (18 pressures, 0.0559 to 0.890 bar), 1 <= P < 10 bar (14 pressures, 1.05 to 8.70 bar),
10 <= P <= 100 bar (15 pressures, 10.2 to 100 bar). Relative errors and floor as in temp_range.py (first order, energies of each side).
Filters: none; b = only the pressures at which the reweighted reference MPD holds less than 1% in its largest macrostate, a MOF being dropped for a range when fewer than
5 pressures of the range remain; b_all = only the MOFs for which every pressure of the range passes. Median over the parent-group means, 95% bootstrap CI.
Writes c4_ranges.csv. Usage: OMP_NUM_THREADS=1 python3 -B c4_ranges.py"""
import numpy as np
from lib_c import *
TS = (250.0, 298.0, 350.0); MINR = 5
RANGES = (("0.05-1", (PW >= 0.05 * (1 - 1e-9)) & (PW < 1.0)), ("1-10", (PW >= 1.0) & (PW < 10.0)), ("10-100", PW >= 10.0), ("0.05-100", np.ones(len(PW), bool)))
assert [int(m.sum()) for _, m in RANGES] == [18, 14, 15, 47]
rows = []
for g in R.GASES:
    d = load(g); grp = np.array(d["grp"]); nm = len(grp)
    for T in TS:
        qr, er, q, ed = isotherms(g, T); MB = er[:, EV] < EDGE
        for r in ROUTES:
            rel = relerr(q[r], qr)[:, EV]
            for name, rm in RANGES:
                base = np.broadcast_to(rm, (nm, len(PW))); minp = MINP if name == "0.05-100" else MINR
                for flt, mask, keep in (("none", base, np.ones(nm, bool)), ("b", base & MB, (base & MB).sum(axis=1) >= minp), ("b_all", base, (base & MB).sum(axis=1) == rm.sum())):
                    v = rms(rel, mask); med, lo, hi, ng = summary(v[keep], grp[keep])
                    rows.append(dict(gas=g, T_K=T, route=r, range_bar=name, n_pressures=int(rm.sum()), filter=flt, n_mof=int(keep.sum()), n_group=ng, frac_points_pass=float((base & MB).sum() / base.sum()),
                                     frac_points_used=float(mask[keep].sum() / base.sum()), rmsre_median=med, rmsre_lo=lo, rmsre_hi=hi))
        print(g, T, " | ".join(f"{r}: " + " ".join("%s %.2f/%.2f" % (name, *[x["rmsre_median"] for x in rows if x["gas"] == g and x["T_K"] == T and x["route"] == r and x["range_bar"] == name and x["filter"] in ("none", "b")]) for name, _ in RANGES) for r in ROUTES), flush=True)
dump("c4_ranges.csv", rows)
