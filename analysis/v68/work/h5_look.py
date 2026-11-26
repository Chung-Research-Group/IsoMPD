import sys, h5py, numpy as np
def walk(g, depth=0, maxn=14):
    n = 0
    for k in g:
        if k.startswith("#"): continue
        v = g[k]; n += 1
        if n > maxn: print("  " * depth + "..."); break
        if isinstance(v, h5py.Dataset):
            s = ""
            if v.dtype.kind in "fiu" and v.size <= 12: s = str(np.array(v).ravel()[:12])
            elif v.dtype == np.uint16 and v.size < 80: s = "".join(chr(c) for c in np.array(v).ravel())
            print("  " * depth + f"{k}: shape={v.shape} dtype={v.dtype} {s}")
        else: print("  " * depth + f"{k}/"); walk(v, depth + 1, maxn)
for f in sys.argv[1:]:
    with h5py.File(f, "r") as h: print("==", f.split("/")[-1], list(h.keys())[:8]); walk(h)
