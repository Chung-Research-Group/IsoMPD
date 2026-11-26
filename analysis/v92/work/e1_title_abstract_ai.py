"""Version 92: shorter title (11 words), shorter abstract (5 sentences), shorter statement on the AI tool (user, 26 Nov 2026, 14:31 KST)."""
from pathlib import Path
import re
T = "/home/claude/x/v92/tex/"
def sub(f, a, b, n=1):
    p = Path(f); s = p.read_text(); assert s.count(a) == n, (f, a[:70], s.count(a)); p.write_text(s.replace(a, b))
# abstract
p = Path(T + "b1_intro.tex"); s = p.read_text(); a = s.index("\\begin{abstract}") + len("\\begin{abstract}"); b = s.index("\\end{abstract}")
new = r"""
One macrostate probability distribution (MPD), with its macrostate energies, gives the adsorption isotherms of a gas over a range of pressures and temperatures, but transition-matrix Monte Carlo (TMMC) needed on average 262 core-hours per metal--organic framework (MOF) to compute it for three gases. We present IsoMPD, a model that predicts the MPD of \ce{CO2}, \ce{CH4}, and \ce{N2} in a MOF from two short simulations of each gas and five geometric descriptors. A Widom insertion and one grand canonical Monte Carlo (GCMC) simulation at saturation fix the two limits of the MPD, and gradient-boosted trees trained on the reference MPDs of 2,064 MOFs without open metal sites supply the shape between them. In a cross-validation over clusters of related structures, the predicted isotherms at 298~K reproduce those of the reference MPDs with median root-mean-square relative errors of 6.4\% (\ce{CO2}), 4.8\% (\ce{CH4}), and 2.3\% (\ce{N2}), and the errors against GCMC simulations of 20 MOFs outside the training set at 250, 298, and 350~K are 6.2\%, 5.7\%, and 3.1\%. The input simulations cost 3.8 core-hours per MOF, which is 1.5\% of the cost of TMMC, so that the temperature-dependent isotherms that a non-isothermal process model needs can be computed for one million structures with approximately 4 million core-hours.
"""
old = s[a:b]; p.write_text(s[:a] + new + s[b:])
w = lambda t: len(re.sub(r"\\ce\{[^}]*\}", "X", re.sub(r"[~$]", " ", t)).replace("\\%", "%").replace("--", "-").split())
print("abstract words: old", w(old), "new", w(new), "| sentences new:", len(re.findall(r"\.\s", new.replace("K~are", "K are") + " ")))
# AI tool
sub(T + "b5_back.tex", "The authors used Claude (Anthropic) in November 2026 to write and run the scripts for the data analysis, the training and evaluation of the regression models, and the figures, to develop the package IsoMPD, and to draft and revise the text of the manuscript and the Supporting Information. The simulations were run by the authors. The authors reviewed and edited all content and take full responsibility for it.",
    "The authors used an AI tool (Claude, Anthropic) to revise the manuscript and to develop the model code and the code repository. The authors reviewed all content and take full responsibility for it.")
sub(T + "b4_methods.tex", "The analysis scripts and the package IsoMPD were written with the assistance of an AI tool (see Acknowledgments).", "The model code and the package IsoMPD were developed with the assistance of an AI tool (see Acknowledgments).")
# title: main text and SI
A = "/home/claude/paper/assemble_main.py"
sub(A, r"NEW_T = r" + '"""' + r"\title{IsoMPD: Predicting Macrostate Probability Distributions of \texorpdfstring{\ce{CO2}}{CO2}, \texorpdfstring{\ce{CH4}}{CH4}, and \texorpdfstring{\ce{N2}}{N2} Adsorption in Metal--Organic Frameworks}" + '"""',
       r"NEW_T = r" + '"""' + r"\title{IsoMPD: Predicting Macrostate Probability Distributions of Gas Adsorption in Metal--Organic Frameworks}" + '"""')
sub(A, "/home/claude/x/v91/tex", "/home/claude/x/v92/tex", n=Path(A).read_text().count("/home/claude/x/v91/tex"))
S0 = "/home/claude/x/v14/c/si/parts/s00.tex"
sub(S0, r"IsoMPD: Predicting Macrostate Probability Distributions of \texorpdfstring{\ce{CO2}}{CO2}, \texorpdfstring{\ce{CH4}}{CH4}, and \texorpdfstring{\ce{N2}}{N2} Adsorption in Metal--Organic Frameworks", "IsoMPD: Predicting Macrostate Probability Distributions of Gas Adsorption in Metal--Organic Frameworks")
print("ok")
