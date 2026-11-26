"""Isotherm files for the process re-evaluation: the 50 process MOFs (all in the test set), CO2 and N2, 278, 298, and 318 K, in the input layout of the
MATLAB fitting wrapper: <out>/IsoData_<set>/<structure>/<gas>/<T>/isotherms.csv with the columns pressure (Pa), loading (mol/kg), 0 (error column, not used);
50 pressures from 1e-5 to 100 bar. Sets: reference (TMMC MPDs), Kx (K(x) model, 4 inputs), Kx_extended (extended K(x) model, 17 inputs), Widom_only (Widom-only model, 11 inputs). Version 37: models with the inputs per mass.
usage: export_isodata_process.py OUTDIR"""
import sys, os, csv, pickle, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
out = sys.argv[1]; TS = (278, 298, 318); PB = np.geomspace(1e-5, 100.0, 50); GASES = ("CO2", "N2")
B = {g: R.build(g) for g in GASES}; PX = pickle.load(open(R.TAB / "routes_ext.pkl", "rb"))
mofs = [r["mof_id"] for r in csv.DictReader(open(R.D / "process/membership.csv")) if r["process_50"] == "True"]; assert len(mofs) == 50 and all(m in B["CO2"]["test"] for m in mofs)
order = [r["﻿mof_id"] if "﻿mof_id" in r else r["mof_id"] for r in csv.DictReader(open(R.D / "process/complete_50_MOF_process_results.csv"))]; assert sorted(order) == sorted(mofs); mofs = order
SETS = {"reference": lambda g, m: B[g]["ref"][m][:2], "Kx": lambda g, m: B[g]["routes"]["kn3"][m], "Kx_extended": lambda g, m: PX[g][m], "Widom_only": lambda g, m: B[g]["routes"]["kn3_geow"][m]}; n = 0
for s, get in SETS.items():
    root = os.path.join(out, f"IsoData_{s}"); os.makedirs(root, exist_ok=True)
    with open(os.path.join(root, "strucList.txt"), "w") as fh: fh.write("\n".join(mofs) + "\n")
    for m in mofs:
        for g in GASES:
            l, e = get(g, m); l = R.norm(np.asarray(l, float)); e = np.asarray(e, float)
            for T in TS:
                d = os.path.join(root, m, g, str(T)); os.makedirs(d, exist_ok=True); q = R.loading(l, e, float(T), PB) / B[g]["Mc"][m]
                np.savetxt(os.path.join(d, "isotherms.csv"), np.column_stack([PB * 1e5, q, np.zeros_like(q)]), delimiter=",", fmt="%.10e"); n += 1
print("files written:", n, "| structures:", len(mofs))
