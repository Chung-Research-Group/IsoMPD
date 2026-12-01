"""Total cost of the MPDs of N MOFs when TMMC is run for the training MOFs only, from the learning curve (learning_curve.py).

All-TMMC route:  N (c_TMMC + c_in).           Model route:  C_train + N c_in + regression,
with c_TMMC and c_in the mean costs per MOF for the three gases (TMMC; Widom insertion and saturation GCMC) and C_train the measured TMMC cost of the
training MOFs. Both routes include the inputs, because the TMMC simulations use the saturation loading and the Widom Henry coefficient.
Random subsets: mean over the three subsets. Writes tables/c_learning_cost.csv."""
import csv, collections, numpy as np
from pathlib import Path
TAB = Path("/home/claude/x/v14/c/tables"); GASES = ("CO2", "CH4", "N2")
C = {}
for line in open(TAB / "c_cost.csv"):
    if line.startswith('"'): name, rest = line[1:].split('",', 1); C[name] = float(rest.split(",")[0])
c_tm, c_in, c_in_long = C["TMMC, every fourth macrostate (reference MPDs)"], C["Widom (10,000 cycles) + saturation GCMC"], C["Widom (100,000 cycles) + saturation GCMC"]   # version 88: the inputs have Widom insertions of 10,000 cycles
GS = next(csv.DictReader(open(TAB / "c_gcmc20_summary.csv")))                           # version 137: GCMC at eight pressures, measured for the 20 test MOFs
g3T, g1T = float(GS["gcmc_3T_mean"]), float(GS["gcmc_298_mean"])                         # three temperatures; 298 K
ML = {r["model"]: r for r in csv.DictReader(open(TAB / "c_ml_time.csv"))}
LC = list(csv.DictReader(open(TAB / "c_learning_curve.csv"))); grp = collections.defaultdict(list)
for r in LC: grp[(r["sampling"], int(r["n_train"]))].append(r)
rows = []
for (samp, n), rs in sorted(grp.items(), key=lambda kv: (kv[0][1], kv[0][0] != "random")):
    seeds = sorted({r["seed"] for r in rs}); ctrain = float(np.mean([float(next(r for r in rs if r["seed"] == s)["tmmc_core_hours"]) for s in seeds]))
    row = dict(sampling=samp, n_train=n, n_subsets=len(seeds), tmmc_train_core_hours=round(ctrain, 0))
    for mdl in ("kx", "kx_ext"):
        for g in GASES:
            v = [float(r["rmsre_median"]) for r in rs if r["model"] == mdl and r["gas"] == g]; assert len(v) == len(seeds)
            row[f"{mdl}_{g}"] = round(float(np.mean(v)), 4); row[f"{mdl}_{g}_min"] = min(v); row[f"{mdl}_{g}_max"] = max(v)       # four decimals: the tables round once, to one decimal
    fit = float(ML["kx"]["fit_core_hours_three_gases"])
    for N in (2064, 13512, 137953):                                                          # this data set, ToBaCCo database, hMOF database
        pred = N * float(ML["kx"]["predict_core_hours_per_mof_three_gases"]); tot = ctrain + N * c_in + fit + pred
        row[f"total_model_N{N}"] = round(tot, 0); row[f"total_tmmc_N{N}"] = round(N * (c_tm + c_in), 0); row[f"ratio_N{N}"] = round(N * (c_tm + c_in) / tot, 4)
    for r_ in (5, 10, 20): row[f"n_for_gain_{r_}"] = round(r_ * ctrain / (c_tm + c_in - r_ * c_in), 0)      # number of MOFs at which the cost is r times below that of TMMC for all MOFs
    # number of MOFs after which the TMMC cost of the training set is recovered, relative to GCMC at eight pressures (inputs with 100,000 and with 10,000 Widom cycles)
    row["breakeven_gcmc8_3T_lo"] = round(ctrain / (g3T - c_in), 0); row["breakeven_gcmc8_3T_hi"] = round(ctrain / (g3T - c_in_long), 0)
    row["breakeven_gcmc8_1T_lo"] = round(ctrain / (g1T - c_in), 0); row["breakeven_gcmc8_1T_hi"] = round(ctrain / (g1T - c_in_long), 0)
    rows.append(row)
with open(TAB / "c_learning_cost.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"c_TMMC {c_tm:.2f}, c_in {c_in:.3f} (long Widom {c_in_long:.3f}), GCMC at eight pressures {g3T:.2f} (three temperatures) and {g1T:.2f} (298 K) core-hours per MOF; limit of the ratio {(c_tm + c_in) / c_in:.1f}")
print(f"regression: fit {float(ML['kx']['fit_core_seconds']):.0f} (K(x)) and {float(ML['kx_ext']['fit_core_seconds']):.0f} (extended) core-seconds; prediction {float(ML['kx']['predict_core_seconds_per_mof']):.4f} core-seconds per MOF")
print(f"{'selection':15s} {'n':>5s} {'TMMC train':>10s} | K(x) CO2 CH4 N2 | ext CO2 CH4 N2 | ratio N=2,064 13,512 137,953 | break-even GCMC8 3T, 1T")
for r in rows:
    print(f"{r['sampling']:15s} {r['n_train']:5d} {r['tmmc_train_core_hours']:10.0f} | {r['kx_CO2']:5.1f} {r['kx_CH4']:4.1f} {r['kx_N2']:4.1f} | {r['kx_ext_CO2']:5.1f} {r['kx_ext_CH4']:4.1f} {r['kx_ext_N2']:4.1f} | "
          f"{r['ratio_N2064']:6.2f} {r['ratio_N13512']:6.2f} {r['ratio_N137953']:6.2f} | {r['breakeven_gcmc8_3T_lo']:.0f}-{r['breakeven_gcmc8_3T_hi']:.0f}, {r['breakeven_gcmc8_1T_lo']:.0f}-{r['breakeven_gcmc8_1T_hi']:.0f}"
          f" | totals N=2,064: {r['total_model_N2064']:.0f} vs {r['total_tmmc_N2064']:.0f} | N for 5x, 10x, 20x: {r['n_for_gain_5']:.0f} {r['n_for_gain_10']:.0f} {r['n_for_gain_20']:.0f}")
