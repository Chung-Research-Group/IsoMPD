"""Item 1: GCMC of 20 test MOFs (three gases; 250, 298, 350 K; eight pressures from 0.05 to 100 bar) against the reference MPDs and the predicted MPDs.
RMSRE over the eight pressures relative to GCMC. Isotherms at 250 and 350 K: first-order extrapolation (reference: simulated energies; models: predicted energies).
Writes gcmc20_by_case.csv (one row per MOF, gas, temperature) and gcmc20_summary.csv."""
import csv, sys, pickle, collections
import numpy as np
sys.path.insert(0, "/home/claude/paper/scripts"); sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/x/v48/calc_B")
import routes as R, blib as B
table, outdir = sys.argv[1:3]
G = collections.defaultdict(list)
for r in csv.DictReader(open(table)): G[(r["coreid"], r["gas"], float(r["temperature_K"]))].append((float(r["pressure_bar"]), float(r["mean_loading_mol_kg"]), float(r["error_mol_kg"]), float(r["mean_loading_molecules_simulation_cell"])))
mofs = sorted({k[0] for k in G}); print("MOFs:", len(mofs), "| cases:", len(G), "| pressures per case:", sorted({len(v) for v in G.values()}))
PX = pickle.load(open(R.TAB / "routes_ext.pkl", "rb")); rows = []
MODELS = (("ref", "reference MPD"), ("kn3", "K(x) model"), ("kn3x", "extended K(x) model"), ("kn3_geow", "Widom-only model"), ("langmuir", "Langmuir model"))
for g in R.GASES:
    d = B.load(g); b = R.build(g); test = {d["ids"][i] for i in d["te"]}; grp = b["grp"]
    if g == "CO2": print("in the test set of 201:", sum(m in test for m in mofs), "of", len(mofs), "| clusters:", len({grp[m] for m in mofs}))
    for m in mofs:
        for T in (250.0, 298.0, 350.0):
            v = sorted(G[(m, g, T)]); P = np.array([x[0] for x in v]); q = np.array([x[1] for x in v]); er = np.array([x[2] for x in v]); nc = np.array([x[3] for x in v]); Mc = b["Mc"][m]
            cell = np.median(nc[q > 0] / q[q > 0]) if (q > 0).any() else np.nan
            l0, e0, v0 = b["ref"][m]; row = dict(gas=g, mof=m, group=grp[m], T=T, cell_mass_ratio=cell / Mc, gcmc_rel_unc_median=float(np.median(er[q > 0] / q[q > 0])) * 100, q_min=q.min(), q_max=q.max(), top_fraction=float(np.exp(R.norm(np.asarray(l0, float)) [-1])))
            pred = {"ref": (l0, e0), "kn3": b["routes"]["kn3"][m], "kn3x": PX[g][m], "kn3_geow": b["routes"]["kn3_geow"][m], "langmuir": b["routes"]["langmuir"][m]}
            for key, (l, e) in pred.items():
                l = R.norm(np.asarray(l, float)); qm = R.loading(l, np.asarray(e, float), T, P) / Mc; rel = (qm - q) / np.maximum(q, 1e-12)
                row[key] = 100 * np.sqrt(np.mean(rel ** 2)); row[key + "_bias"] = 100 * np.mean(rel)
                if key != "ref": qr = R.loading(l0, e0, T, P) / Mc; row[key + "_vs_ref"] = 100 * np.sqrt(np.mean(((qm - qr) / np.maximum(qr, 1e-12)) ** 2))
            row["ref2"] = 100 * np.sqrt(np.mean(((R.loading(l0, e0, T, P, var=v0) / Mc - q) / np.maximum(q, 1e-12)) ** 2))       # reference with the second-order term
            rows.append(row)
with open(outdir + "/gcmc20_by_case.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("cell mass of the GCMC cell / cell mass of the data set: min %.4f max %.4f" % (min(r["cell_mass_ratio"] for r in rows), max(r["cell_mass_ratio"] for r in rows)))
S = []
for g in R.GASES:
    for T in (250.0, 298.0, 350.0, "all"):
        rr = [r for r in rows if r["gas"] == g and (T == "all" or r["T"] == T)]; s = dict(gas=g, T=T, n=len(rr), gcmc_rel_unc_median=np.median([r["gcmc_rel_unc_median"] for r in rr]))
        for key, _ in MODELS: s[key] = float(np.median([r[key] for r in rr])); s[key + "_p90"] = float(np.quantile([r[key] for r in rr], 0.9)); s[key + "_bias"] = float(np.median([r[key + "_bias"] for r in rr]))
        for key in ("kn3", "kn3x", "kn3_geow", "langmuir"): s[key + "_vs_ref"] = float(np.median([r[key + "_vs_ref"] for r in rr]))
        s["ref2"] = float(np.median([r["ref2"] for r in rr])); S.append(s)
        print(f"{g:3s} {str(T):5s} n {len(rr):2d} | GCMC unc {s['gcmc_rel_unc_median']:4.1f} | vs GCMC: ref {s['ref']:5.1f} (2nd order {s['ref2']:5.1f}) K(x) {s['kn3']:5.1f} ext {s['kn3x']:5.1f} Widom-only {s['kn3_geow']:5.1f} Langmuir {s['langmuir']:5.1f} | vs ref: K(x) {s['kn3_vs_ref']:5.1f} ext {s['kn3x_vs_ref']:5.1f} W-only {s['kn3_geow_vs_ref']:5.1f} Lang {s['langmuir_vs_ref']:5.1f} | bias K(x) {s['kn3_bias']:+5.1f} ref {s['ref_bias']:+5.1f}")
with open(outdir + "/gcmc20_summary.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(S[0].keys())); w.writeheader(); w.writerows(S)
