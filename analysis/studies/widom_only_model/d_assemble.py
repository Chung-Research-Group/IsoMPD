"""Assembles d_results.csv (D1 to D4: one row per variant and gas) and d4_noise.csv (spread of the test-set medians of the stored variant under design-neutral changes,
and the comparison with the changes of D2 and D3) from d234_A.csv, d234_B.csv, d234_C.csv. No model is trained here."""
import csv, numpy as np
import dlib as L
rd = lambda f: list(csv.DictReader(open(f))); A, B, C = rd("d234_A.csv"), rd("d234_B.csv"), rd("d234_C.csv")
SEC = {"stored": "D1 stored model (reproduced)", "nested": "D2 nested (inner seed 11)", "nested_inner12": "D2 nested (inner seed 12, additional)", "nested_inner13": "D2 nested (inner seed 13, additional)", "nochain": "D3 no chain"}
for s in (1, 2, 3): SEC["stored_perm%d" % s] = "D4a row permutation (requested)"
for s in (4, 5): SEC["stored_perm%d" % s] = "D4a row permutation (additional)"
for s in (1, 2, 3): SEC["stored_fp%d" % s] = "D4b same arithmetic in another floating-point order (additional)"
for s in (8, 9, 10): SEC["stored_outer%d" % s] = "D4c other seed of the outer folds of the first stage (additional)"
rows = []
for r in A + B + C: rows.append(dict(section=SEC[r["variant"]], **r))
st = {r["gas"]: float(r["rmsre_median"]) for r in rows if r["variant"] == "stored"}
for r in rows: r["median_minus_stored_median"] = float(r["rmsre_median"]) - st[r["gas"]]
L.dump("d_results.csv", rows)
N = []; F = lambda r: float(r["rmsre_median"])
SETS = {"D4a row permutations 1-3 (requested)": ["stored_perm1", "stored_perm2", "stored_perm3"], "D4a row permutations 1-5": ["stored_perm%d" % s for s in range(1, 6)],
        "D4b floating-point order (fp1-fp3)": ["stored_fp%d" % s for s in (1, 2, 3)], "D4c outer fold seeds 8-10": ["stored_outer%d" % s for s in (8, 9, 10)],
        "all design-neutral retrainings (D4a-c, 11 runs)": ["stored_perm%d" % s for s in range(1, 6)] + ["stored_fp%d" % s for s in (1, 2, 3)] + ["stored_outer%d" % s for s in (8, 9, 10)]}
for g in L.GASES:
    for name, vs in SETS.items():
        rr = [r for r in rows if r["gas"] == g and r["variant"] in vs]; m = np.array([F(r) for r in rr]); pd = np.array([float(r["paired_diff_to_stored"]) for r in rr]); allm = np.r_[st[g], m]
        N.append(dict(gas=g, kind="noise floor", name=name, n_runs=len(rr), stored_median=st[g], medians=" ".join("%.3f" % x for x in m), min_median=float(allm.min()), max_median=float(allm.max()), spread_incl_stored=float(allm.max() - allm.min()),
                      max_abs_change_of_median=float(np.abs(m - st[g]).max()), paired_diff_min=float(pd.min()), paired_diff_max=float(pd.max())))
    fl = {n["name"]: n for n in N if n["gas"] == g}
    for v in ("nested", "nested_inner12", "nested_inner13", "nochain"):
        r = [r for r in rows if r["gas"] == g and r["variant"] == v][0]; d = F(r) - st[g]
        N.append(dict(gas=g, kind="variant", name=SEC[v], n_runs=1, stored_median=st[g], medians="%.3f" % F(r), change_of_median=d, paired_diff=float(r["paired_diff_to_stored"]), paired_lo=float(r["paired_lo"]), paired_hi=float(r["paired_hi"]),
                      exceeds_row_permutation_1to3=int(abs(d) > fl["D4a row permutations 1-3 (requested)"]["max_abs_change_of_median"]), exceeds_all_design_neutral=int(abs(d) > fl["all design-neutral retrainings (D4a-c, 11 runs)"]["max_abs_change_of_median"]),
                      paired_ci_excludes_zero=int(float(r["paired_lo"]) > 0 or float(r["paired_hi"]) < 0),
                      paired_outside_design_neutral_range=int(not fl["all design-neutral retrainings (D4a-c, 11 runs)"]["paired_diff_min"] <= float(r["paired_diff_to_stored"]) <= fl["all design-neutral retrainings (D4a-c, 11 runs)"]["paired_diff_max"])))
L.dump("d4_noise.csv", N)
for n in N:
    if n["kind"] == "noise floor": print("%-3s %-48s medians %s | spread %.3f | max |change| %.3f | paired %+.3f to %+.3f" % (n["gas"], n["name"], n["medians"], n["spread_incl_stored"], n["max_abs_change_of_median"], n["paired_diff_min"], n["paired_diff_max"]))
    else: print("%-3s %-48s median %s change %+.3f | paired %+.3f [%+.3f, %+.3f] | > row perm %d | > all neutral %d | paired CI excl. 0: %d | paired outside neutral range: %d" % (n["gas"], n["name"], n["medians"], n["change_of_median"], n["paired_diff"], n["paired_lo"], n["paired_hi"],
               n["exceeds_row_permutation_1to3"], n["exceeds_all_design_neutral"], n["paired_ci_excludes_zero"], n["paired_outside_design_neutral_range"]))
# does the floor of the denominator matter in the evaluation window (pooled definition with and without floor)?
for g in L.GASES:
    rf = L.reference(g); print(g, "test MOFs with a reference uptake below the floor inside the evaluation window:", sum(int((rf["ref"][m]["q0"][L.EV] < rf["ref"][m]["fl"]).any()) for m in rf["test"]))
