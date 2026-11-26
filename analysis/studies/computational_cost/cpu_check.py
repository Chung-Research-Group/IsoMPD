"""Delivery of 25 Nov: CPU time and hostname of each run (2,064 MOFs). Costs per MOF by calculation type, the nodes on which each type ran,
and a comparison of node classes with runs of the same kind (saturation GCMC against benchmark GCMC at the highest pressure for the four benchmark MOFs)."""
import csv, sys, collections, numpy as np
f, hw = sys.argv[1:3]
H = {r["node"]: r for r in csv.DictReader(open(hw))}
def cls(node):
    m = H.get(node, {}).get("cpu_model", "")
    return "E5-2650 v4" if "E5-2650" in m else "Silver 4116" if "4116" in m else "Silver 4214" if "4214" in m else "EPYC 7662" if "7662" in m else "EPYC 7702" if "7702" in m else f"unknown ({node})"
tot = collections.defaultdict(float); cnt = collections.defaultdict(int); bycls = collections.defaultdict(lambda: collections.defaultdict(float)); mofs = collections.defaultdict(set); permof = collections.defaultdict(lambda: collections.defaultdict(float))
sat = {}; bench = collections.defaultdict(list); n = 0
for r in csv.DictReader(open(f)):
    n += 1; k = (r["calculation_type"], r["protocol"]); h = float(r["cpu_core_hours"]); tot[k] += h; cnt[k] += 1; bycls[k][cls(r["node"])] += h; mofs[k].add(r["coreid"]); permof[k][r["coreid"]] += h
    if r["calculation_type"] == "saturation_GCMC": sat[(r["coreid"], r["gas"])] = (h, r["node"], r["temperature_K"], r["pressure_Pa"])
    if r["calculation_type"] == "benchmark_GCMC": bench[(r["coreid"], r["gas"])].append((float(r["pressure_Pa"]), float(r["temperature_K"]), h, r["node"]))
print("records", n)
for k in sorted(tot):
    v = np.array(list(permof[k].values())); sh = "; ".join(f"{c} {100 * x / tot[k]:.0f}%" for c, x in sorted(bycls[k].items(), key=lambda t: -t[1]))
    print(f"{k[0]:16s} {k[1]:32s} runs {cnt[k]:6d}, MOFs {len(mofs[k]):4d}, total {tot[k]:9.0f} core-hours, per MOF mean {v.mean():7.3f}, median {np.median(v):7.3f} | share of core-hours by processor: {sh}")
T = sum(tot[k] for k in tot if k[0] == "TMMC") / 2064; S = sum(tot[k] for k in tot if k[0] == "saturation_GCMC") / 2064; W1 = tot[("Widom", "original_Widom_100000")] / 2064; W2 = tot[("Widom", "three_gas_Widom_10000")] / 2064
print(f"per MOF, three gases: TMMC {T:.1f}; saturation GCMC {S:.2f}; Widom 100,000 cycles {W1:.2f}; Widom 10,000 cycles {W2:.3f}; inputs {S + W1:.2f} (as run) and {S + W2:.2f} (short Widom); ratios TMMC/inputs {T / (S + W1):.1f} and {T / (S + W2):.1f}; inputs/TMMC {100 * (S + W2) / T:.2f}%")
print("== saturation GCMC against benchmark GCMC at the highest pressure and the same temperature (same kind of run, four benchmark MOFs)")
for (m, g), rows in sorted(bench.items()):
    if (m, g) not in sat: continue
    hs, ns, Ts, Ps = sat[(m, g)]; same = [x for x in rows if abs(x[1] - float(Ts)) < 0.5]; other = [x for x in rows if abs(x[1] - float(Ts)) >= 0.5]
    top = max(x[0] for x in rows); a = [x for x in same if x[0] == top]; b = [x for x in other if x[0] == top]
    print(f"   {m:22s} {g}: saturation {hs:.3f} h on {ns} ({cls(ns)}), {Ts} K, {float(Ps):.0e} Pa | benchmark at {top:.0e} Pa: " + "; ".join(f"{x[1]:.0f} K {x[2]:.3f} h on {x[3]} ({cls(x[3])}), ratio {x[2] / hs:.2f}" for x in sorted(a + b, key=lambda t: t[1])))
