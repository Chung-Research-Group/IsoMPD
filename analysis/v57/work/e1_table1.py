"""Version 57: Table 1 gives the medians of the cross-validation (accuracy of record) in columns of their own and stands at the paragraph on the cross-validation."""
import re
T = "/home/claude/x/v57/tex/"
b = open(T + "b3_results_b.tex").read(); m = re.search(r"\\begin\{table\}.*?\\end\{table\}\n*", b, flags=re.S); t = m.group(0).strip(); b = b[:m.start()].rstrip("\n") + "\n\n" + b[m.end():]; open(T + "b3_results_b.tex", "w").write(b)
def rep(s, a, c):
    assert s.count(a) == 1, (a[:60], s.count(a)); return s.replace(a, c)
t = rep(t, r"\caption{Simulations, Cost per MOF for the Three Gases, and Median RMSRE of the Isotherms by Route\tn{a}}", r"\caption{Simulations, Cost per MOF for the Three Gases, and Median RMSRE (\%) of the Isotherms by Route\tn{a}}")
t = rep(t, r"\tablestyle\footnotesize\setlength{\tabcolsep}{3.2pt}", r"\tablestyle\footnotesize\setlength{\tabcolsep}{2.6pt}")
t = rep(t, r"\begin{tabular}{l l c S[table-format=3.1] ccc ccc}", r"\begin{tabular}{l l c S[table-format=3.1] ccc ccc ccc}")
t = rep(t, r" & & & {Cost} & \multicolumn{3}{c}{RMSRE at 298 K (\%)} & \multicolumn{3}{c}{RMSRE, 250 to 350 K (\%)} \\", r" & & & {Cost} & \multicolumn{3}{c}{298 K, cross-validation} & \multicolumn{3}{c}{298 K, test set} & \multicolumn{3}{c}{250 to 350 K, test set} \\")
t = rep(t, r"\cmidrule(lr){5-7}\cmidrule(lr){8-10}", r"\cmidrule(lr){5-7}\cmidrule(lr){8-10}\cmidrule(lr){11-13}")
t = rep(t, r"Route & Simulations\tn{b} & Inputs & {(core-h)} & \ce{CO2} & \ce{CH4} & \ce{N2} & \ce{CO2} & \ce{CH4} & \ce{N2} \\", r"Route & Simulations\tn{b} & Inputs & {(core-h)} & \ce{CO2} & \ce{CH4} & \ce{N2} & \ce{CO2} & \ce{CH4} & \ce{N2} & \ce{CO2} & \ce{CH4} & \ce{N2} \\")
a = t.index(r"\tablenotes{\tn{a}"); c = t.index(r"The costs are means over the 2,064 MOFs")
t = t[:a] + (r"\tablenotes{\tn{a}Errors of the isotherms between 0.05 and 100~bar relative to those of the reference MPDs. Cross-validation, five-fold cross-validation over the clusters of the 2,064 MOFs (nested for the Widom-only model), which gives the accuracy of record; test set, 201 test MOFs. ") + t[c:]
open("/home/claude/x/v57/work/table1.tex", "w").write(t)
r = open(T + "b2_results_a.tex").read()
a = r"The $K(x)$ model reproduces the reference isotherms with median RMSREs of 7.9\% for \ce{CO2} (95\% CI, 7.6 to 8.3), 5.5\% for \ce{CH4} (5.3 to 6.0), and 2.5\% for \ce{N2} (2.4 to 2.7)."
r = rep(r, a, a[:-1] + r" (Table~\ref{tab:models}).")
i = r.index("How well the $K(x)$ model accounts for this deviation"); j = r.index("\n\n", i); r = r[:j] + "\n\n" + t + r[j:]; open(T + "b2_results_a.tex", "w").write(r); print("ok")
