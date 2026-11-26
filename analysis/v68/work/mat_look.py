import sys, numpy as np
from scipy.io import loadmat
for f in sys.argv[1:]:
    try: m = loadmat(f, squeeze_me=True, struct_as_record=False)
    except Exception as e: print(f.split("/")[-1], "ERROR", repr(e)[:200]); continue
    print("==", f.split("/")[-1])
    for k, v in m.items():
        if k.startswith("__"): continue
        d = f"{type(v).__name__} shape={getattr(v, 'shape', None)} dtype={getattr(v, 'dtype', None)}"
        print("  ", k, d)
        x = v.flat[0] if isinstance(v, np.ndarray) and v.size else v
        if hasattr(x, "_fieldnames"):
            for fn in x._fieldnames: y = getattr(x, fn); print("      .", fn, type(y).__name__, getattr(y, "shape", ""), str(y)[:110].replace("\n", " "))
