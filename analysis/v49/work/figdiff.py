import subprocess, sys, numpy as np
from PIL import Image
W = "/home/claude/x/v49/work/cmp/"
for name, old, new in [l.split() for l in open(sys.argv[1])]:
    for tag, p in (("old", old), ("new", new)): subprocess.run(["pdftoppm", "-r", "150", "-png", "-singlefile", p, W + name + "_" + tag], check=True)
    a = np.asarray(Image.open(W + name + "_old.png").convert("L"), float); b = np.asarray(Image.open(W + name + "_new.png").convert("L"), float)
    if a.shape != b.shape: print(name, "SIZE DIFFERS", a.shape, b.shape); continue
    d = np.abs(a - b) > 40; ys, xs = np.nonzero(d)
    print(name, "changed pixels:", int(d.sum()), "" if not d.sum() else f"box x {xs.min()}-{xs.max()} of {a.shape[1]}, y {ys.min()}-{ys.max()} of {a.shape[0]}")
