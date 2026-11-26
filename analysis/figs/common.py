import sys, csv, numpy as np
sys.path.insert(0, "/home/claude/paper/scripts"); sys.path.insert(0, "/home/claude/x/v14/c")
import figstyle as fs, routes as R
import matplotlib.pyplot as plt
OUT = "/home/claude/paper/figures_v14/"; TAB = R.TAB
C = dict(kn3=fs.BLUE, kn2=fs.BLUE, langmuir=fs.ORANGE, geo=fs.AQUA, ref=fs.INK, base=fs.MUTED)
def setup():
    fs.setup(); plt.rcParams.update({"legend.frameon": True, "legend.edgecolor": fs.INK, "legend.fancybox": False, "legend.framealpha": 1.0, "legend.borderpad": 0.45, "legend.borderaxespad": 0.5, "patch.linewidth": 0.6})
def read(name): return list(csv.DictReader(open(TAB / name)))
def boxed(leg):
    leg.get_frame().set_linewidth(0.6); leg.get_frame().set_edgecolor(fs.INK); return leg
