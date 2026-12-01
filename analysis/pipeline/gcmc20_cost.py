"""Version 137: measured computational cost of GCMC at eight pressures and three temperatures for the 20 test MOFs with GCMC isotherms (1,440 simulations,
10,000 initialization and 20,000 production cycles; Item 1 of 23 Nov 2026, core hours per run), checked against Item 10 of 1 Dec 2026 (per MOF), and the
inputs of the same MOFs (saturation GCMC simulations and Widom insertions of 10,000 cycles, from the timings of the data set).
Writes tables/c_gcmc20_cost.csv (one row per MOF) and tables/c_gcmc20_summary.csv."""
import csv, sys, collections, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); import load_c as lc, routes as R
ITEM1, ITEM10 = "/home/claude/x/v64/item1_zip/item1_GCMC_results.csv", "/home/claude/thong_1201/item10_gcmc_timing_by_mof.csv"
runs = list(csv.DictReader(open(ITEM1))); assert len(runs) == 1440
g = collections.defaultdict(lambda: collections.defaultdict(float)); n = collections.Counter()
for r in runs: g[r["coreid"]][float(r["temperature_K"])] += float(r["core_hours"]); n[r["coreid"]] += 1
assert set(n.values()) == {72} and len(g) == 20
T = lc.timings(); W = {r["coreid"]: float(r["core_hours"]) for r in csv.DictReader(open("/home/claude/x/v87/widom_in/run_core_hours.csv"))}
I10 = {r["coreid"]: r for r in csv.DictReader(open(ITEM10))}; assert set(I10) == set(g)
rows = []
for m in sorted(g, key=lambda m: sum(g[m].values())):
    sat = sum(T[(x, "saturation_GCMC")][m] for x in lc.GASES); w = W[m]; tot = sum(g[m].values())
    assert abs(tot - float(I10[m]["gcmc_core_hours"])) < 1e-9 and abs(sat - float(I10[m]["saturation_core_hours"])) < 1e-9 and abs(w - float(I10[m]["widom_core_hours"])) < 1e-9, m
    rows.append(dict(coreid=m, gcmc_3T=tot, gcmc_250=g[m][250.0], gcmc_298=g[m][298.0], gcmc_350=g[m][350.0], saturation=sat, widom10k=w, inputs=sat + w))
a = {k: np.array([r[k] for r in rows]) for k in rows[0] if k != "coreid"}
S = dict(n_mof=20, n_runs=1440, gcmc_3T_sum=a["gcmc_3T"].sum(), gcmc_3T_mean=a["gcmc_3T"].mean(), gcmc_3T_median=float(np.median(a["gcmc_3T"])),
         gcmc_298_mean=a["gcmc_298"].mean(), share_250=a["gcmc_250"].sum() / a["gcmc_3T"].sum(), share_298=a["gcmc_298"].sum() / a["gcmc_3T"].sum(), share_350=a["gcmc_350"].sum() / a["gcmc_3T"].sum(),
         inputs_mean=a["inputs"].mean(), inputs_median=float(np.median(a["inputs"])), widom_mean=a["widom10k"].mean(),
         ratio_gcmc_inputs=a["gcmc_3T"].mean() / a["inputs"].mean(), pct_inputs_of_gcmc=100 * a["inputs"].mean() / a["gcmc_3T"].mean(),
         gcmc298_plus_widom=a["gcmc_298"].mean() + a["widom10k"].mean(), ratio_1T_inputs=(a["gcmc_298"].mean() + a["widom10k"].mean()) / a["inputs"].mean(),
         ratio_3T_298=a["gcmc_3T"].mean() / a["gcmc_298"].mean(),
         tmmc_mean=float(np.mean([sum(T[(x, "TMMC")][r["coreid"]] for x in lc.GASES) for r in rows])))
S["tmmc30_mean"] = S["tmmc_mean"] * 30000 / 200000
# version 137 (1 Dec): the 1,440 GCMC simulations ran on nodes SG01 to SG10 (slower group, information of T. Siah); the saturation GCMC simulations of the same MOFs
# ran partly on the faster group (SG12 to SG16). Inputs on the scale of the slower group, with the factor 1.2 to 1.3 of Section S10.
FAST = {"SG12", "SG13", "SG14", "SG15", "SG16"}; sf = collections.defaultdict(lambda: [0.0, 0.0])
for r in csv.DictReader(open("/home/claude/x/v87/cpu_in/run_cpu_timings.csv")):
    if r["coreid"] in g and r["run_role"] == "selected_database_run" and r["calculation_type"] == "saturation_GCMC": sf[r["coreid"]][r["node"] in FAST] += float(r["cpu_core_hours"])
assert all(abs(sum(sf[r["coreid"]]) - r["saturation"]) < 1e-9 for r in rows)
S["sat_fast_share"] = sum(sf[m][1] for m in sf) / sum(sum(v) for v in sf.values())
for tag, f in (("lo", 1.2), ("hi", 1.3)):
    inn = np.mean([sf[r["coreid"]][0] + f * sf[r["coreid"]][1] + r["widom10k"] for r in rows]); S[f"inputs_slow_{tag}"] = inn; S[f"pct_norm_{tag}"] = 100 * inn / S["gcmc_3T_mean"]
for name, rr in (("c_gcmc20_cost.csv", rows), ("c_gcmc20_summary.csv", [S])):
    with open(R.TAB / name, "w", newline="") as fh: w_ = csv.DictWriter(fh, fieldnames=list(rr[0])); w_.writeheader(); w_.writerows(rr)
print({k: round(v, 4) for k, v in S.items()})
