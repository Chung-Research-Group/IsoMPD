"""Delivery of 25 Nov: Widom insertions of 10,000 cycles (three gases in one run, 298 K) for the 2,064 MOFs. Checks of completeness and of the values against the
inputs of 100,000 cycles in the data set and against the earlier table of the 206 test MOFs (Item 3). Writes widom10k.npz (ln K(0) and U_W in the conventions of the data set)."""
import os, sys, csv, numpy as np
os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, "/home/claude/x/v48/calc_B"); sys.path.insert(0, "/home/claude/x/v14/c")
import blib as B
from blib import R
src, old, out = sys.argv[1:4]; P0 = 1.0e4
SH = {g: list(csv.DictReader(open(f"{src}/widom_298K_10000_{g}.csv"))) for g in R.GASES}; D = {g: B.load(g) for g in R.GASES}; ids = D["CO2"]["ids"]; lnM = D["CO2"]["lnM"]
RUN = list(csv.DictReader(open(f"{src}/run_core_hours.csv"))); res = {}
for g in R.GASES:
    rows = SH[g]; by = {r["coreid"]: r for r in rows}; d = D[g]
    assert len(rows) == len(by) == 2064 and set(by) == set(ids), (g, len(rows), len(by), len(set(by) ^ set(ids)))
    assert all(r["gas"] == g and float(r["temperature_K"]) == 298 and int(r["production_cycles"]) == 10000 for r in rows)
    kh = np.array([float(by[m]["K_H_mol_kg_Pa"]) for m in ids]); ke = np.array([float(by[m]["K_H_error_mol_kg_Pa"]) for m in ids]); uw = np.array([float(by[m]["widom_adsorption_energy_K"]) for m in ids]); ue = np.array([float(by[m]["energy_error_K"]) for m in ids])
    assert np.isfinite(kh).all() and (kh > 0).all() and np.isfinite(uw).all()
    k0 = np.log(kh * P0 * np.exp(lnM)); dk = k0 - d["k0"]; du = uw - d["uw"]; rel = ke / kh; batch = np.array([by[m]["batch"] for m in ids]); res[g] = (k0, uw, rel)
    print(f"== {g}: rows {len(rows)}, batches {dict(zip(*np.unique(batch, return_counts=True)))}")
    print(f"   ln K(0), 10,000 minus 100,000 cycles: median {np.median(dk):+.4f}, median |d| {np.median(abs(dk)):.4f}, 90th percentile {np.quantile(abs(dk), .9):.3f}, 99th {np.quantile(abs(dk), .99):.3f}, largest {abs(dk).max():.2f}; |d| above 0.1: {int((abs(dk) > 0.1).sum())}, above 0.5: {int((abs(dk) > 0.5).sum())}")
    print(f"   U_W (K): median {np.median(du):+.1f}, median |d| {np.median(abs(du)):.1f}, 90th percentile {np.quantile(abs(du), .9):.0f}, largest {abs(du).max():.0f}; reported relative uncertainty of K_H: median {100 * np.median(rel):.1f}%, above 10%: {int((rel > 0.1).sum())}, above 50%: {int((rel > 0.5).sum())}")
    for sp in ("train", "test"):
        m = d["split"] == sp; print(f"   {sp}: {int(m.sum())} MOFs, median |d ln K(0)| {np.median(abs(dk[m])):.4f}, 90th percentile {np.quantile(abs(dk[m]), .9):.3f}")
    w = np.argsort(-abs(dk))[:4]; print("   largest differences:", "; ".join(f"{ids[i]} ({d['split'][i]}) d={dk[i]:+.2f}, K_H={kh[i]:.2e}, rel. unc. {100 * rel[i]:.0f}%, N_max={int(d['n'][i]) - 1}" for i in w))
    o = {r["coreid"]: r for r in csv.DictReader(open(f"{old}/widom_298K_10000_{g}.csv"))}; same = sum(o[m]["K_H_mol_kg_Pa"] == by[m]["K_H_mol_kg_Pa"] and o[m]["widom_adsorption_energy_K"] == by[m]["widom_adsorption_energy_K"] for m in o)
    print(f"   earlier table of Item 3: {len(o)} MOFs, identical K_H and energy in the new table: {same}; all of them in the batch of 206: {all(by[m]['batch'] != 'remaining_1858' for m in o)}")
ch = np.array([float(r["core_hours"]) for r in RUN]); nodes, cnt = np.unique([r["node"] for r in RUN], return_counts=True); assert len(RUN) == 2064 and set(r["coreid"] for r in RUN) == set(ids)
print(f"== runs {len(RUN)}: total {ch.sum():.1f} core-hours, mean {ch.mean():.3f}, median {np.median(ch):.3f}, largest {ch.max():.2f} per MOF; nodes {dict(zip(nodes, cnt))}")
by = {r["coreid"]: float(r["core_hours"]) for r in RUN}; te = D["CO2"]["te"]; print(f"   test MOFs (201): mean {np.mean([by[ids[i]] for i in te]):.3f} core-hours")
np.savez(out, ids=np.array(ids), **{f"lnK0_{g}": res[g][0] for g in R.GASES}, **{f"uw_{g}": res[g][1] for g in R.GASES}, **{f"rel_{g}": res[g][2] for g in R.GASES}); print("written", out)
