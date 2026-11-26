"""Errors of the extended K(x) model against GCMC for the 20 test MOFs with the definitions of g1.py (RMSRE per MOF, median over the MOFs)."""
import csv, sys, collections, pickle, warnings
import numpy as np
sys.path[:0] = ["/home/claude/x/v14/c", "/home/claude/x/v48/calc_B"]
import routes as R
warnings.filterwarnings("ignore"); G = collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])): G[(r["coreid"], r["gas"], float(r["temperature_K"]))].append((float(r["pressure_bar"]), float(r["mean_loading_mol_kg"])))
mofs = sorted({k[0] for k in G}); TS = (250.0, 298.0, 350.0); PX = pickle.load(open(R.TAB / "routes_ext.pkl", "rb")); rms = lambda x: 100 * np.sqrt(np.mean(np.square(x))); out = collections.defaultdict(dict)
for g in R.GASES:
    b = R.build(g); res = collections.defaultdict(list)
    for m in mofs:
        Mc = b["Mc"][m]; rel = {}
        for key, (l, e) in (("ext", PX[g][m]), ("kx", b["routes"]["kn3"][m])):
            l = R.norm(np.asarray(l, float)); e = np.asarray(e, float)
            for T in TS: D = np.array(sorted(G[(m, g, T)])); rel[(key, T)] = (R.loading(l, e, T, D[:, 0]) / Mc - D[:, 1]) / np.maximum(D[:, 1], 1e-12)
        for key in ("ext", "kx"):
            res[(key, "298 all")].append(rms(rel[(key, 298.0)])); res[(key, "298 inner")].append(rms(rel[(key, 298.0)][1:-1])); res[(key, "250")].append(rms(rel[(key, 250.0)])); res[(key, "350")].append(rms(rel[(key, 350.0)])); res[(key, "3T")].append(rms(np.concatenate([rel[(key, T)] for T in TS])))
    for k, v in res.items(): out[k][g] = np.median(v)
for k in sorted(out): print(f"{k[0]:4s} {k[1]:10s} " + " ".join(f"{out[k][g]:5.1f}" for g in R.GASES))
