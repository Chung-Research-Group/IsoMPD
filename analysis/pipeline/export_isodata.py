"""Isotherm files in the input layout of the MATLAB fitting wrapper, for the reference MPDs and the predicted MPDs of the test MOFs:
<out>/IsoData_<set>/<structure>/<gas>/<T>/isotherms.csv with the columns pressure (Pa), loading (mol/kg), 0 (error column, not used); 50 pressures from 1e-5 to 100 bar.
usage: export_isodata.py OUTDIR"""
import sys, os, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
from metrics_c_const import EXCL
out = sys.argv[1]; TS = (278, 298, 318); PB = np.geomspace(1e-5, 100.0, 50); SETS = {"reference": None, "Kx": "kn3", "Kx_geometry": "kn3_geow", "Langmuir": "langmuir"}; GASES = ("CO2", "N2", "CH4")
B = {g: R.build(g) for g in GASES}; test = [m for m in B["CO2"]["test"] if m not in EXCL]; n = 0
for s, key in SETS.items():
    root = os.path.join(out, f"IsoData_{s}"); os.makedirs(root, exist_ok=True)
    with open(os.path.join(root, "strucList.txt"), "w") as fh: fh.write("\n".join(test) + "\n")
    for m in test:
        for g in GASES:
            l, e = (B[g]["ref"][m][:2] if key is None else B[g]["routes"][key][m]); l = R.norm(np.asarray(l, float)); e = np.asarray(e, float)
            for T in TS:
                d = os.path.join(root, m, g, str(T)); os.makedirs(d, exist_ok=True); q = R.loading(l, e, float(T), PB) / B[g]["Mc"][m]
                np.savetxt(os.path.join(d, "isotherms.csv"), np.column_stack([PB * 1e5, q, np.zeros_like(q)]), delimiter=",", fmt="%.10e"); n += 1
print("files written:", n, "| structures:", len(test))
