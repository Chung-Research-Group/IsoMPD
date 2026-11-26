import sys, json, warnings, numpy as np
warnings.filterwarnings("ignore")
key = sys.argv[5]; ov = sys.argv[6] if len(sys.argv) > 6 else "{}"
sys.argv = ["x", "render", "struct_work"] + sys.argv[1:5] + [ov]
src = open("/home/claude/x/v14/c/figs/fig_structures.py").read().split('if MODE == "render":')[0]
ns = {}; exec(compile(src, "fs", "exec"), ns)
p = ns["PANELS"][key]; p["thick"] = 60.0; p["shift_range"] = 0.0; p["frame"] = min(p["frame"], 46.0)
pos, s, pairs, cc = ns["block"](key); ism = np.isin(s, ns["METALS"])
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
org = ~(ism[pairs[:, 0]] | ism[pairs[:, 1]]); g = coo_matrix((np.ones(org.sum()), (pairs[org, 0], pairs[org, 1])), shape=(len(s), len(s))); nc, lab = connected_components(g, directed=False)
cnt = np.bincount(lab, minlength=nc); zc = np.bincount(lab, weights=pos[:, 2], minlength=nc) / cnt; big = cnt >= cnt.max()
inner = (np.abs(pos[:, 0]) < 20) & (np.abs(pos[:, 1]) < 20)
h, e = np.histogram(pos[ism & inner, 2], bins=np.arange(-24, 24.01, 1.0)); print("metal heights (1 A bins from -24):", h.tolist())
li = np.unique(lab[inner & ~ism]); li = li[big[li]]; h2, e = np.histogram(zc[li], bins=np.arange(-24, 24.01, 1.0)); print("linker centroid heights:        ", h2.tolist())
