"""Cost per MOF of each route (core-hours of CPU time), from the full-dataset timings, the Widom runs and the benchmark runs."""
import csv, sys, collections, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); import load_c as lc, routes as R
T = lc.timings(); W = {g: lc.widom(g) for g in lc.GASES}; ids = R.build("CO2")["ids"]
bench = collections.defaultdict(dict)
for r in csv.DictReader(open("/home/claude/thong_1119/a4/A4_cpu_hours.csv")):
    if r["stage"].startswith("benchmark"): bench[(r["gas"], r["stage"])][r["coreid"]] = float(r["core_hours"])
BEN = {"2014[Zr][fcu]3[ASR]3": "UiO-66", "2015[Co][sod]3[ASR]1": "ZIF-9", "2007[Zn][lta]3[ASR]1": "ZIF-20", "2010[Cu][nan]3[ASR]17": "MFU-5"}
rows = []; out = {}
for g in lc.GASES:
    tm = np.array([T[(g, "TMMC")][m] for m in ids]); sg = np.array([T[(g, "saturation_GCMC")][m] for m in ids])
    out[g] = dict(tmmc=tm.mean(), tmmc_median=np.median(tm), sat=sg.mean(), sat_median=np.median(sg))
wc = np.array([W["CO2"][m]["cpu"] for m in ids]) / 3600; wmn = np.array([W["CH4"][m]["cpu"] for m in ids]) / 3600
print("database means (core-h per MOF):"); [print(f"  {g}: TMMC {out[g]['tmmc']:.1f} (median {out[g]['tmmc_median']:.1f}); saturation GCMC {out[g]['sat']:.2f}") for g in lc.GASES]
print(f"  three gases: TMMC {sum(out[g]['tmmc'] for g in lc.GASES):.1f}; saturation GCMC {sum(out[g]['sat'] for g in lc.GASES):.2f}; Widom at 100,000 cycles: CO2 {wc.mean():.2f}, CH4+N2 (one job) {wmn.mean():.2f}, total {wc.mean() + wmn.mean():.2f}")
# benchmark structures: like-for-like
print("\nbenchmark structures (core-h): GCMC 22 pressures at 298 K | three temperatures | TMMC every 4th | TMMC all | saturation GCMC | Widom 100k | ratio GCMC(298 K)/saturation GCMC")
ratio = collections.defaultdict(list); iso = collections.defaultdict(list); t4 = collections.defaultdict(list); g3s = collections.defaultdict(list)
for g in lc.GASES:
    for m, nm in BEN.items():
        g1 = bench[(g, "benchmark_GCMC_298K")][m]; g3 = sum(bench[(g, f"benchmark_GCMC_{t}K")][m] for t in (278, 298, 318)); a = bench[(g, "benchmark_TMMC_planned_dN4")][m]; f = bench[(g, "benchmark_TMMC_full_dN1")][m]
        s = T[(g, "saturation_GCMC")][m]; w = W[g][m]["cpu"] / 3600; ratio[g].append(g1 / s); iso[g].append(g1); t4[g].append(a); g3s[g].append(g3)
        print(f"  {nm:7s} {g:4s} {g1:6.2f} | {g3:6.2f} | {a:7.2f} | {f:8.2f} | {s:5.2f} | {w:5.2f}{' (CH4+N2)' if g != 'CO2' else ''} | {g1 / s:5.1f} | database TMMC for this structure {T[(g, 'TMMC')][m]:.1f}")
est = {}
for g in lc.GASES:
    r = np.array(ratio[g]); est[g] = np.exp(np.mean(np.log(r))) * out[g]["sat"]
    print(f"{g}: GCMC isotherm (22 P) / saturation GCMC run: {np.round(r, 1).tolist()}, geometric mean {np.exp(np.mean(np.log(r))):.1f} -> database estimate of one 22-pressure isotherm {est[g]:.1f} core-h (benchmark mean {np.mean(iso[g]):.1f}); TMMC(dN4)/isotherm on benchmarks {np.mean(t4[g]) / np.mean(iso[g]):.1f}; database TMMC / estimated isotherm {out[g]['tmmc'] / est[g]:.1f}")
tot_iso_b = sum(np.mean(iso[g]) for g in lc.GASES); tot_iso_e = sum(est.values())
print(f"\nthree gases, one temperature, 22 pressures: benchmark mean {tot_iso_b:.1f}; database estimate {tot_iso_e:.1f} core-h")
print(f"three gases, three temperatures (benchmark mean): {sum(np.mean(g3s[g]) for g in lc.GASES):.1f}; TMMC every 4th (benchmark mean): {sum(np.mean(t4[g]) for g in lc.GASES):.1f}")
W100 = wc.mean() + wmn.mean(); SAT = sum(out[g]["sat"] for g in lc.GASES); TM = sum(out[g]["tmmc"] for g in lc.GASES)
table = [("TMMC, every fourth macrostate (reference MPDs)", TM, "measured, 2,064 MOFs"),
         ("GCMC, 22 pressures, one temperature", tot_iso_e, "estimated from the benchmark structures"),
         ("GCMC, 5 pressures, one temperature", tot_iso_e * 5 / 22, "estimated"),
         ("GCMC, 3 pressures, one temperature", tot_iso_e * 3 / 22, "estimated"),
         ("Widom (100,000 cycles) + saturation GCMC", W100 + SAT, "measured"),
         ("Widom (10,000 cycles) + saturation GCMC", W100 / 10 + SAT, "Widom cost scaled"),
         ("Widom (100,000 cycles), N_sat from geometry", W100, "measured"),
         ("Widom (10,000 cycles), N_sat from geometry", W100 / 10, "scaled")]
with open(R.TAB / "c_cost.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["route", "core_hours_per_MOF_three_gases", "basis"]); [w.writerow([a, f"{b:.3f}", c]) for a, b, c in table]
    w.writerow([]); w.writerow(["gas", "TMMC_mean", "saturation_GCMC_mean", "isotherm_22P_estimate", "isotherm_22P_benchmark_mean", "widom_100k_mean"])
    for g in lc.GASES: w.writerow([g, f"{out[g]['tmmc']:.3f}", f"{out[g]['sat']:.4f}", f"{est[g]:.3f}", f"{np.mean(iso[g]):.3f}", f"{wc.mean() if g == 'CO2' else wmn.mean():.3f}"])
print(); [print(f"  {a:50s} {b:8.2f}   ({c})") for a, b, c in table]
