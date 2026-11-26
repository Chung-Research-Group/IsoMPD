"""Version 88: the cost of the inputs is that of Widom insertions of 10,000 cycles (three gases in one simulation, measured for the 2,064 MOFs on 25 Nov) plus the saturation simulations.
Rewrites the derived cost tables on this basis: c_cost.csv (basis text of two rows), c_cost_by_nsat.csv, v59/cost_extra.csv, and adds the row of the short insertions to si_timing.csv.
The TMMC and saturation costs and the costs of the long insertions are unchanged. Originals in x/v88/backup/tables."""
import sys, csv, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/x/v14/c/ext_cv")
import routes as R, load_c as lc
TAB = R.TAB; SHORT = "/home/claude/x/v87/widom_in/run_core_hours.csv"
sys.path.insert(0, "/home/claude/x/v48/calc_B"); import blib as B; L = {"CO2": B.load("CO2")}; ids = L["CO2"]["ids"]; T = lc.timings(); W = {r["coreid"]: float(r["core_hours"]) for r in csv.DictReader(open(SHORT))}
assert len(ids) == 2064 and set(ids) == set(W)
tm = np.array([sum(T[(g, "TMMC")][m] for g in R.GASES) for m in ids]); sat = np.array([sum(T[(g, "saturation_GCMC")][m] for g in R.GASES) for m in ids]); w10 = np.array([W[m] for m in ids]); inp = sat + w10
C = list(csv.reader(open(TAB / "c_cost.csv"))); cost = {r[0]: float(r[1]) for r in C[1:9]}
assert abs(cost["Widom (10,000 cycles), N_sat from geometry"] - w10.mean()) < 5e-4 and abs(cost["Widom (10,000 cycles) + saturation GCMC"] - inp.mean()) < 2e-3 and abs(cost["TMMC, every fourth macrostate (reference MPDs)"] - tm.mean()) < 1e-2, (w10.mean(), inp.mean(), tm.mean())
s = open(TAB / "c_cost.csv").read(); a1 = '"Widom (10,000 cycles) + saturation GCMC",3.808,Widom cost scaled'; a2 = '"Widom (10,000 cycles), N_sat from geometry",0.512,scaled'; assert s.count(a1) == 1 and s.count(a2) == 1
open(TAB / "c_cost.csv", "w").write(s.replace(a1, '"Widom (10,000 cycles) + saturation GCMC",3.808,"measured, 2,064 MOFs"').replace(a2, '"Widom (10,000 cycles), N_sat from geometry",0.512,"measured, 2,064 MOFs"'))
c_tm, c_in = cost["TMMC, every fourth macrostate (reference MPDs)"], cost["Widom (10,000 cycles) + saturation GCMC"]
# cost against the saturation loading
ns = np.array([L["CO2"]["n"][i] - 1 for i in range(len(ids))], float) / 1.1; e = np.quantile(ns, [0, .25, .5, .75, 1]); old = list(csv.DictReader(open(TAB / "c_cost_by_nsat.csv"))); crow = []
for j in range(4):
    m_ = (ns >= e[j]) & ((ns <= e[j + 1]) if j == 3 else (ns < e[j + 1])); crow.append(dict(quartile=j + 1, nsat_co2_lo=round(float(e[j]), 1), nsat_co2_hi=round(float(e[j + 1]), 1), n=int(m_.sum()), tmmc=round(float(tm[m_].mean()), 1), inputs=round(float(inp[m_].mean()), 2), ratio=round(float(tm[m_].mean() / inp[m_].mean()), 1)))
    assert int(old[j]["n"]) == crow[-1]["n"] and abs(float(old[j]["tmmc"]) - crow[-1]["tmmc"]) < 0.05, (old[j], crow[-1]); print(crow[-1])
with open(TAB / "c_cost_by_nsat.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(crow[0])); w.writeheader(); w.writerows(crow)
# statistics per MOF and ratios for the databases
X = {r["quantity"]: float(r["value"]) for r in csv.DictReader(open(TAB / "v59/cost_extra.csv"))}; Ct = X["train_cost"]; assert abs(X["tmmc_median"] - np.median(tm)) < 0.01
X.update(inputs_mean=inp.mean(), inputs_median=np.median(inp), inputs_q25=np.quantile(inp, .25), inputs_q75=np.quantile(inp, .75))
for n in (13512, 137953, 280000, 300000, 325000): X[f"ratio_{n}"] = n * (c_tm + c_in) / (Ct + n * c_in)
with open(TAB / "v59/cost_extra.csv", "w", newline="") as fh:
    fh.write("quantity,value\n"); [fh.write(f"{k},{v:.4f}\n") for k, v in X.items()]
print({k: round(v, 3) for k, v in X.items()})
# row of the short insertions in the table of the cost by kind of simulation
rows = list(csv.DictReader(open(TAB / "si_timing.csv"))); rows = [r for r in rows if r["stage"] != "Widom, 10,000 cycles"]
rows.append(dict(gas="all", stage="Widom, 10,000 cycles", n=len(w10), mean=w10.mean(), median=np.median(w10), p90=np.quantile(w10, .9), max=w10.max()))
with open(TAB / "si_timing.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
g8 = cost["GCMC, 22 pressures, one temperature"] * 8 / 22
print(f"c_TMMC {c_tm:.3f}, c_in {c_in:.3f} (median {np.median(inp):.2f}, IQR {np.quantile(inp, .25):.2f} to {np.quantile(inp, .75):.2f}), Widom short mean {w10.mean():.3f} median {np.median(w10):.3f} p90 {np.quantile(w10, .9):.3f} max {w10.max():.2f}")
print(f"ratio TMMC/inputs {c_tm / c_in:.1f}, inputs/TMMC {100 * c_in / c_tm:.2f}%, limit {(c_tm + c_in) / c_in:.1f}, GCMC 8 pressures {g8:.2f}, three temperatures {3 * g8:.2f}, GCMC3T/inputs {3 * g8 / c_in:.2f}, inputs/GCMC3T {100 * c_in / (3 * g8):.1f}%, (GCMC 1T + short Widom)/inputs {(g8 + w10.mean()) / c_in:.2f}")
