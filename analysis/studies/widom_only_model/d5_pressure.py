"""D5, test set (201 MOFs, 172 parent groups), 298 K, stored routes kn3 (K(x) model), kn3_geow (Widom-only model), langmuir.
(a) definition of pressure_split.py (copied): median over all (MOF, pressure) pairs of |q - q0|/q0 in the range; reproduces tables/c_pressure_split.csv.
(b) definition of /home/claude/x/v37/widom_only_cv.py: per MOF the median over the pressures of the range of |q - q0|/max(q0, fl), mean over the MOFs of a parent group,
    median over the groups; CI and paired difference to the K(x) model by the bootstrap over groups (10,000 resamples, default_rng(0)).
Writes d5_pressure_test.csv (ranges of the manuscript and the range between them) and d5_pressure_bands_test.csv (seven bands)."""
import csv, numpy as np
import dlib as L
R = L.R; PW = L.PW
RANGES = {"below_1bar": PW < 1, "1_to_10bar": (PW >= 1) & (PW < 10), "from_10bar": PW >= 10}
edges = [0.05 * (1 - 1e-9), 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0 * (1 + 1e-9)]; BANDS = {"%g_to_%g_bar" % (round(a, 2), round(b, 0) if b > 99 else b): (PW >= a) & (PW < b) for a, b in zip(edges[:-1], edges[1:])}
print("pressures in the evaluation window:", len(PW), "| per range:", {k: int(v.sum()) for k, v in RANGES.items()}, "| per band:", {k: int(v.sum()) for k, v in BANDS.items()})
stored = {(r["gas"], r["route"]): r for r in csv.DictReader(open(R.TAB / "c_pressure_split.csv"))}; rows = []; bands = []; maxdiff = 0.0
for g in L.GASES:
    rf = L.reference(g); E = {}
    for route in ("kn3", "kn3_geow", "langmuir"):
        rel0 = []; relf = []
        for m in rf["test"]:
            r = rf["ref"][m]; q = L.isotherm298(rf["routes"][route][m]); rel0.append(((q - r["q0"]) / r["q0"])[L.EV]); relf.append(((q - r["q0"]) / np.maximum(r["q0"], r["fl"]))[L.EV])
        E[route] = (np.array(rel0), np.abs(np.array(relf)))
    grp = [rf["ref"][m]["group"] for m in rf["test"]]
    def gstat(a, b=None):
        """a, b: per-MOF values. Median over groups of the group mean of a (or of a - b), with CI."""
        v = L.gagg([dict(group=k, d=x) for k, x in zip(grp, a if b is None else a - b)], "d"); lo, hi = L.boot(v); return float(np.median(v)), lo, hi
    for route in ("kn3", "kn3_geow", "langmuir"):
        rel0, relf = E[route]; lo_, hi_ = L.pressure_split(rel0); s = stored[(g, route)]
        maxdiff = max(maxdiff, abs(lo_ - float(s["abs_err_pct_below_1bar"])), abs(hi_ - float(s["abs_err_pct_from_10bar"])))
        for name, sel in RANGES.items():
            a = 100 * np.median(relf[:, sel], axis=1); med, lo, hi = gstat(a); row = dict(gas=g, route=route, pressure_range=name, n_pressures=int(sel.sum()), n_mof=len(grp), n_group=len(set(grp)),
                pooled_median_abs_err_pct=float(100 * np.median(np.abs(rel0[:, sel]))), group_median_abs_err_pct=med, group_lo=lo, group_hi=hi)
            if route != "kn3":
                d, dlo, dhi = gstat(a, 100 * np.median(E["kn3"][1][:, sel], axis=1)); row.update(paired_diff_to_kn3=d, paired_lo=dlo, paired_hi=dhi)
            rows.append(row)
    for name, sel in BANDS.items():
        a = 100 * np.median(E["kn3_geow"][1][:, sel], axis=1); b = 100 * np.median(E["kn3"][1][:, sel], axis=1); d, dlo, dhi = gstat(a, b)
        bands.append(dict(gas=g, band=name, n_pressures=int(sel.sum()), kn3_geow_group_median=gstat(a)[0], kn3_group_median=gstat(b)[0], paired_diff_geow_minus_kn3=d, paired_lo=dlo, paired_hi=dhi,
                          kn3_geow_pooled=float(100 * np.median(np.abs(E["kn3_geow"][0][:, sel]))), kn3_pooled=float(100 * np.median(np.abs(E["kn3"][0][:, sel])))))
print("reproduction of tables/c_pressure_split.csv: largest absolute difference of the 18 values %.3g" % maxdiff); assert maxdiff < 1e-9
L.dump("d5_pressure_test.csv", rows); L.dump("d5_pressure_bands_test.csv", bands)
for r in rows:
    print("%-3s %-9s %-11s pooled %6.2f | groups %6.2f [%5.2f, %5.2f]" % (r["gas"], r["route"], r["pressure_range"], r["pooled_median_abs_err_pct"], r["group_median_abs_err_pct"], r["group_lo"], r["group_hi"])
          + ("" if "paired_diff_to_kn3" not in r else " | paired to K(x) %+.2f [%+.2f, %+.2f]" % (r["paired_diff_to_kn3"], r["paired_lo"], r["paired_hi"])))
for r in bands: print("%-3s %-14s n=%d Widom-only %5.2f K(x) %5.2f paired %+.2f [%+.2f, %+.2f] | pooled %5.2f vs %5.2f" % (r["gas"], r["band"], r["n_pressures"], r["kn3_geow_group_median"], r["kn3_group_median"], r["paired_diff_geow_minus_kn3"], r["paired_lo"], r["paired_hi"], r["kn3_geow_pooled"], r["kn3_pooled"]))
