"""Compares the PNG previews of the figures with those of version 88 (fraction of pixels that differ by more than 24 gray levels) and writes side-by-side images for inspection."""
import sys, os, glob
from PIL import Image, ImageChops
out = "/home/claude/x/v89/figdiff"; os.makedirs(out, exist_ok=True)
for new_dir, old_dir in (("/home/claude/paper/figures_v14", "/home/claude/x/v89/backup/figures_v88"), ("/home/claude/paper/figures_si_v14", "/home/claude/x/v89/backup/si_figures_v88")):
    for f in sorted(glob.glob(new_dir + "/*.png")):
        o = os.path.join(old_dir, os.path.basename(f))
        if not os.path.exists(o): print(os.path.basename(f), "new file"); continue
        a = Image.open(f).convert("L"); b = Image.open(o).convert("L")
        if a.size != b.size: print(f"{os.path.basename(f):28s} size changed {b.size} -> {a.size}"); frac = 1.0
        else:
            d = ImageChops.difference(a, b); h = d.histogram(); frac = sum(h[25:]) / (a.size[0] * a.size[1]); print(f"{os.path.basename(f):28s} differing pixels {100 * frac:.3f}%  (mtime new {int(os.path.getmtime(f))}, old {int(os.path.getmtime(o))})")
        if frac > 0:
            w = a.size[0] + b.size[0] + 20; hh = max(a.size[1], b.size[1]); c = Image.new("RGB", (w, hh), "white"); c.paste(Image.open(o).convert("RGB"), (0, 0)); c.paste(Image.open(f).convert("RGB"), (b.size[0] + 20, 0)); c.save(os.path.join(out, "cmp_" + os.path.basename(f)))
