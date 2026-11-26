"""Version 66: polynomial regression removed from the main text and the SI (the control for the regression target stays); SI table of MAE, bias, and steps reduced to the models of the main text; MAE block of the table of paired differences removed."""
import re
S = "/home/claude/x/v14/c/si/"; M = "/home/claude/x/v66/tex/"
def sub(f, pairs):
    s = open(f).read()
    for a, b in pairs: assert s.count(a) == 1, (f.split("/")[-1], a[:70], s.count(a)); s = s.replace(a, b)
    open(f, "w").write(s)
def cut(s, a, b, keep_b=True):                      # remove from the start of a to the start of b
    i = s.index(a); j = s.index(b, i); assert s.count(a) == 1, a[:50]; return s[:i] + s[j:]
# main text
sub(M + "b1_intro.tex", [(r"of the inputs, of the regression target, and of the regression method.", r"of the inputs and of the regression target.")])
sub(M + "b4_methods.tex", [(r" As a control for the regression method, the targets of the $K(x)$ model were also fitted by ridge regression with a polynomial of degree two in the four inputs, which has 15 coefficients per node.", r"")])
sub(M + "b5_back.tex", [(r"errors of the models and of the predicted MPDs, regression with a polynomial, Widom-only model", r"errors of the models and of the predicted MPDs, regression target, Widom-only model")])
f = M + "b3_results_b.tex"; s = open(f).read()
s = cut(s, r"For the four inputs of the $K(x)$ model, the regression method has little effect", r"The function $K$ is not the only target that reaches this accuracy.")
open(f, "w").write(s)
sub(f, [
 (r"\subsection{Inputs, Target, and Regression Method}", r"\subsection{Inputs and Regression Target}"),
 (r"and the CIs of the paired differences exclude zero (Table~\SIref{tab:isotarget}). The accuracy therefore comes", r"and the CIs of the paired differences exclude zero (Table~\SIref{tab:isotarget}). GBT that predict $\ln K$ without the subtraction of $\ln K(0)$ give 7.7\%, 5.8\%, and 3.0\% for the test MOFs (Section~\SIref{sec:poly}). The accuracy therefore comes"),
 (r"8.8\%, 7.0\%, and 3.2\% (7.3\%, 5.9\%, and 2.8\% with the polynomial of degree two). The ratio then reaches the same values at 1,200, 2,900, and 11,000 MOFs (Sections~\SIref{sec:learning} and \SIref{sec:poly}).", r"8.8\%, 7.0\%, and 3.2\%. The ratio then reaches the same values at 1,200, 2,900, and 11,000 MOFs (Section~\SIref{sec:learning})."),
 (r"scaled by the two limits of the isotherm, and the regression method matters little.", r"scaled by the two limits of the isotherm.")])
# SI: section on the regression target
f = S + "parts/s05.tex"; s = open(f).read()
a = s.index(r"\subsection{Regression Method and Target}"); b = s.index(r"The last row of Table~\ref{tab:poly} is a control for the target. GBT with the inputs"); assert a < b
s = s[:a] + "\\subsection{Regression Target}\n\\label{sec:poly}\n\nTwo controls test the choice of the regression target. In the first control, GBT with the inputs" + s[b + len(r"The last row of Table~\ref{tab:poly} is a control for the target. GBT with the inputs"):]
assert s.count(r"A second control replaces the representation of the MPD by the isotherm.") == 1; s = s.replace(r"A second control replaces the representation of the MPD by the isotherm.", r"The second control replaces the representation of the MPD by the isotherm.")
# SI: table of paired differences without the MAE block
blk = "\\addlinespace\n\\multicolumn{4}{l}{\\emph{Mean difference of the MAE (mol/kg)}} \\\\\n\\tabinput{si_tables_v14/paired_mae}\n"; assert s.count(blk) == 1; s = s.replace(blk, "")
# SI: note of the table of MAE, bias, and steps
m = re.search(r" \$\\Nmax\$ from geometry, with or without Widom inputs: simpler routes without a saturation simulation \(Section~\\ref\{sec:widomonly\}\)\.", s); assert m, "note"; s = s.replace(m.group(0), "")
open(f, "w").write(s)
f = S + "si_tables.py"; s = open(f).read()
a = 'for r in ORDER[:4] + ["kn3x_nousat", "kn3x", "kn3_geow", "kn3_geow8", "kn3_geo"] + ORDER[6:-1]])'; assert s.count(a) == 1
open(f, "w").write(s.replace(a, 'for r in ["langmuir", "kn3", "kn3x", "kn3_geow", "all_kh"]])'))
print("ok")
