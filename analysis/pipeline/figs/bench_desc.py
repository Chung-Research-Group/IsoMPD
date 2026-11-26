import numpy as np
D = "/home/claude/repo_v48/data/ml_package/data/"
z = np.load(D + "CO2/feature_values.npz", allow_pickle=False); fn = [str(s) for s in z["feature_names"]]; X = z["features"]
ids0 = [l.strip().split(",")[0] for l in open(D + "CO2/mof_ids.csv")][1:]
print(fn)
for m in ("2014[Zr][fcu]3[ASR]3", "2015[Co][sod]3[ASR]1", "2007[Zn][lta]3[ASR]1", "2010[Cu][nan]3[ASR]17"):
    i = ids0.index(m); print(m, {n: round(float(X[i, j]), 4) for j, n in enumerate(fn) if any(s in n.lower() for s in ("pld", "lcd", "density", "void", "asa", "volume", "vf", "gsa", "vsa"))})
