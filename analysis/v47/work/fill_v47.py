"""Version 47: sentences that depend on the calculations of 23 Nov 2026 (subagents A to D; checked by the lead agent). Applied to the files in /home/claude/x/v47/tex
after edit_intro.py and edit_methods.py; the Results files hold the placeholders. Each number is asserted against the tables in si_v47.py."""
import re, sys
T = "/home/claude/x/v47/tex/"
FILL = {
 # C: eq 5, truncation
 "@@PN_COUNT@@": r"$P^{\ast}_N$ increases with $N$ over the whole range for all but 59 (\ce{CO2}), 11 (\ce{CH4}), and 1 (\ce{N2}) of the reference MPDs of the 2,064 MOFs (Section~\SIref{sec:mpderr}).",
 "@@METH_WINDOW@@": r"Below 298~K, the errors were also computed over those pressures alone at which the largest macrostate of the reweighted reference MPD holds less than 1\% of the probability (Section~\SIref{sec:temp}).",
 "@@RES_WINDOW@@": r"At low temperature and high pressure, the reweighted MPD reaches its largest macrostate, and the reference isotherm and the predicted isotherm are then cut off alike. At 250~K, this affects 4\% (\ce{CO2}), 5\% (\ce{CH4}), and 9\% (\ce{N2}) of the pressures of the test MOFs. Without these pressures, the errors of the $K(x)$ model at 250~K are 5.7\%, 4.8\%, and 2.6\%, against 5.9\%, 4.8\%, and 2.5\% with them, and at the other temperatures the two values differ by less than 0.1 percentage points (Table~\SIref{tab:trunc}). The truncation therefore does not lower the errors at low temperature.",
 # B: regression method and target
 "@@METH_POLY@@": r"As a control for the regression method, the targets of the $K(x)$ model were also fitted by ridge regression with a polynomial of degree two in the four inputs, which has 15 coefficients per node (Section~\SIref{sec:poly}).",
 "@@RES_POLY@@": r"For the four inputs of the $K(x)$ model, the regression method matters little for the median error. Ridge regression with a polynomial of degree two, which has 15 coefficients per node, gives 6.9\%, 5.3\%, and 2.3\% on the test set, where the CIs of the paired differences to the $K(x)$ model include zero, and 7.5\%, 5.6\%, and 2.6\% in the cross-validation, in which the GBT are the more accurate for \ce{CH4} and \ce{N2} (Section~\SIref{sec:poly}). The polynomial has the larger errors in the tail, up to 718\% for one \ce{CO2} structure in the cross-validation, against 131\% with the GBT, and it is the more accurate of the two when few training MOFs are available. GBT without the subtraction of $\ln K(0)$ from the target give 6.9\%, 5.0\%, and 2.7\%.",
 "@@RES_LEARN@@": r"With the polynomial of degree two in place of the GBT, 200 training MOFs give 7.5\%, 5.7\%, and 2.5\% (Section~\SIref{sec:poly}).",
 "@@CON_POLY@@": r"Ridge regression with a polynomial of degree two in the four inputs gives 6.9\%, 5.3\%, and 2.3\%, against 6.7\%, 4.7\%, and 2.3\% for the gradient-boosted trees.",
 "@@ABS_LEARNER@@": r"A quadratic polynomial in the four inputs is nearly as accurate as the gradient-boosted trees used here, and regressions on structure descriptors reach this accuracy only with the Henry coefficient as an input.",
}
FILL.update(eval(open("/home/claude/x/v47/work/fill_ad.txt").read()) if __import__("os").path.exists("/home/claude/x/v47/work/fill_ad.txt") else {})
left = set()
for f in ("b1_intro.tex", "b4_methods.tex", "b2_results_a.tex", "b3_results_b.tex"):
    s = open(T + f).read()
    for k, v in FILL.items(): s = s.replace(k, v)
    left |= set(re.findall(r"@@[A-Z_]+@@", s)); open(T + f, "w").write(s)
print("placeholders left:", sorted(left))
# abstract length for the note J1
import os
if os.path.exists("/home/claude/x/v47/work/abs_words.txt"):
    n = open("/home/claude/x/v47/work/abs_words.txt").read().strip(); p = T + "b1_intro.tex"; s = open(p).read(); s = s.replace("@@ABS_WORDS@@", n); open(p, "w").write(s)
