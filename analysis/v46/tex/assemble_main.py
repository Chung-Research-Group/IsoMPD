"""Assemble main.tex from the preamble of the v35 source and the sections in /home/claude/x/v99/tex (version for J. Chem. Theory Comput.):
Introduction, Theory and Methods, Results and Discussion, Conclusions, back matter. The title of the v35 preamble is replaced."""
old = open("/home/claude/backup_v35_paper/main.tex").read().split("\n")
pre = "\n".join(old[:57]).replace("% Manuscript for ACS Engineering Au (", "% Manuscript for J. Chem. Theory Comput. (").replace("% Figures: figures_v14/ (scripts in the analysis package, figs/). Table bodies: tables_v14/ (written by make_tables.py from the result files).", "% Figures: figures_v14/ (scripts in the analysis package, figs/). Table body: tables_v14/tab_models.tex (written by make_tables.py from the result files).")
T = "/home/claude/x/v99/tex/"
OLD_T = r"""\title{Physics-Informed Machine Learning of Macrostate Probability Distributions for \ce{CO2}, \ce{CH4}, and \ce{N2} Adsorption in Metal--Organic Frameworks}"""
NEW_T = r"""\title{IsoMPD: Predicting Macrostate Probability Distributions of Gas Adsorption in Metal--Organic Frameworks}"""
assert sum(l == OLD_T for l in old[57:70]) == 1
body = "".join(open(T + f).read() for f in ("b1_intro.tex", "b4_methods.tex", "b2_results_a.tex", "b3_results_b.tex", "b5_back.tex")); assert "@@" not in body, sorted(set(__import__("re").findall(r"@@[A-Z_]+@@", body)))
open("/home/claude/paper/main.tex", "w").write(pre + "\n" + "\n".join(old[57:70]).replace(OLD_T, NEW_T) + "\n" + "".join(open(T + f).read() for f in ("b1_intro.tex", "b4_methods.tex", "b2_results_a.tex", "b3_results_b.tex", "b5_back.tex")))
_m = open("/home/claude/paper/main.tex").read()   # equal contribution of the first two authors (version 91)
for _a, _b in (("\\author[1]{Thong Siah}", "\\author[1,$\\ddagger$]{Thong Siah}"), ("\\author[1]{Muhammad Hassan}", "\\author[1,$\\ddagger$]{Muhammad Hassan}"), ("\\date{*Email: drygchung@gmail.com}", "\\affil[$\\ddagger$]{These authors contributed equally to this work.}\n\\date{*Email: drygchung@gmail.com}")):
    assert _m.count(_a) == 1, _a; _m = _m.replace(_a, _b)
open("/home/claude/paper/main.tex", "w").write(_m)
import subprocess, sys; subprocess.run([sys.executable, "-I", "/home/claude/paper/linkify.py", "/home/claude/paper/main.tex"], check=True)   # figure and table references as blue links
