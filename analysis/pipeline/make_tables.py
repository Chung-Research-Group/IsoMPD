"""LaTeX body of Table 1 of the main text (models: simulations for a new MOF, input quantities, cost, median RMSRE at 298 K and between 250 and 350 K),
written from the CSV tables so that the numbers cannot drift. tab_benchmark.tex (medians and maxima of the comparison with GCMC) is kept for the
checks of the Supporting Information. The tables of the versions up to v35 (make_tables_v35.py.bak) are now tables of the Supporting Information."""
import csv, sys, numpy as np
from pathlib import Path
TAB = Path("/home/claude/x/v14/c/tables"); OUT = Path("/home/claude/paper/tables_v14"); G = ("CO2", "CH4", "N2")
R = lambda n: list(csv.DictReader(open(TAB / n)))
f1 = lambda x: f"{float(x):.1f}"
B = R("c_benchmark_gcmc.csv"); L = []
for g in G:
    c = []
    for T in ("278", "298", "318"):
        v = [float(r["first_order"]) for r in B if r["gas"] == g and r["T"] == T]; assert len(v) == 4
        c += [f1(np.median(v)), f1(max(v))]
    L.append(f"\\ce{{{g}}} & " + " & ".join(c) + r" \\")
(OUT / "tab_benchmark.tex").write_text("\n".join(L) + "\n")
sys.path.insert(0, "/home/claude/x/v14/c/figs"); import features as FT
S = {(r["gas"], r["route"]): r for r in R("c_summary.csv")}; TR = {(r["gas"], float(r["T"])): r for r in R("c_temp_range.csv")}
TS = [t for t in sorted({t for _, t in TR}) if 250.0 <= t <= 350.0]; assert TS == [250.0, 260.0, 270.0, 278.0, 298.0, 318.0, 330.0, 340.0, 350.0], TS
C = {}
for line in open(TAB / "c_cost.csv"):
    if line.startswith('"'): name, rest = line[1:].split('",', 1); C[name] = float(rest.split(",")[0])
KG = 8
# version 89: the inputs of the models have Widom insertions of 10,000 cycles
c_in = C["Widom (10,000 cycles) + saturation GCMC"]; c_w = C["Widom (10,000 cycles), N_sat from geometry"]; c_t = C["TMMC, every fourth macrostate (reference MPDs)"]; c_g = C["GCMC, 22 pressures, one temperature"] * KG / 22
NIN = lambda k: FT.NFEAT[k][1]
def rng(g, col):
    v = [float(TR[(g, t)][col]) for t in TS]; return f"{min(v):.1f}--{max(v):.1f}"
for g in G:
    for k, col in (("kn3", "kn3_median"), ("kn3x", "kn3x_median"), ("kn3_geow", "kn3_geow_median"), ("langmuir", "langmuir_median")): assert abs(float(TR[(g, 298.0)][col]) - float(S[(g, k)]["rmsre_median"])) < 1e-9, (g, k)
# version 57: medians of the cross-validation over the clusters (accuracy of record) in columns of their own, before those of the test set
CVM = {(r["gas"], r["model"]): float(r["median"]) for r in R("v48/s3_cv_models.csv")}; WCV = {(r["gas"], r["route"]): float(r["rmsre"]) for r in csv.DictReader(open("/home/claude/x/v37/widom_only_cv.csv"))}
CV = {"langmuir": lambda g: CVM[(g, "langmuir")], "kn3": lambda g: CVM[(g, "kx")], "kn3x": lambda g: CVM[(g, "ext")], "kn3_geow": lambda g: WCV[(g, "b1")]}
assert [[f1(CV[k](g)) for g in G] for k in ("langmuir", "kn3_geow", "kn3", "kn3x")] == [["20.0", "12.0", "6.6"], ["11.2", "8.9", "4.8"], ["8.1", "5.7", "2.6"], ["6.4", "4.8", "2.3"]], "cross-validation medians of Table 1"
def pred(lab, sim, nin, cost, key, col): return f"{lab} & {sim} & {nin} & {cost:.1f} & " + " & ".join(f1(CV[key](g)) for g in G) + " & " + " & ".join(f1(S[(g, key)]["rmsre_median"]) for g in G) + " & " + " & ".join(rng(g, col) for g in G) + r" \\"
# version 119: TMMC row names TMMC only, cost with one decimal
# version 37: only simulated inputs and results (the rows with emulated short insertions and emulated GCMC at a few pressures were removed)
L = [pred("Langmuir model", "Widom, GCMC", NIN("langmuir") + r"\tn{c}", c_in, "langmuir", "langmuir_median"),
     pred(r"Widom-only model\tn{d}", "Widom", NIN("kn3_geow"), c_w, "kn3_geow", "kn3_geow_median"),
     pred(r"$K(x)$ model", "Widom, GCMC", NIN("kn3"), c_in, "kn3", "kn3_median"),
     pred(r"Extended $K(x)$ model\tn{d}", "Widom, GCMC", NIN("kn3x"), c_in, "kn3x", "kn3x_median"),
     r"\addlinespace",
     r"TMMC (reference MPD)\tn{e} & TMMC & {--} & " + f"{c_t:.1f}" + r" & \multicolumn{3}{c}{reference} & \multicolumn{3}{c}{reference} & \multicolumn{3}{c}{reference} \\"]
(OUT / "tab_models.tex").write_text("\n".join(L) + "\n")
for f in ("tab_models.tex", "tab_benchmark.tex"): print("==", f); print((OUT / f).read_text())
print("costs: inputs %.3f, Widom %.3f, TMMC %.2f, TMMC with inputs %.2f, GCMC at 8 pressures %.2f" % (c_in, c_w, c_t, c_t + c_in, c_g))
