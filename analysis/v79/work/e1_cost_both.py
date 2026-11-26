"""Version 79: the Cost section names the K(x) model and the extended K(x) model together (same inputs and cost; errors of both for 200 and 400 training MOFs from the learning table of the SI)."""
f = "/home/claude/x/v79/tex/b3_results_b.tex"; s = open(f).read()
for a, b in (
 (r"With such insertions, the inputs of the $K(x)$ model cost approximately 3.8 core-hours per MOF", r"With such insertions, the inputs of the $K(x)$ model and of the extended $K(x)$ model cost approximately 3.8 core-hours per MOF"),
 (r"This is 3.8 times the cost of the inputs of the $K(x)$ model. The two routes also differ", r"This is 3.8 times the cost of the inputs of the two models. The two routes also differ"),
 (r"followed by a fit is therefore more accurate than the extended $K(x)$ model, at 3.8 times the cost of its inputs (8.4 times with Widom insertions of 10,000 cycles).", r"followed by a fit is therefore more accurate than the $K(x)$ model and the extended $K(x)$ model, at 3.8 times the cost of their inputs (8.4 times with Widom insertions of 10,000 cycles)."),
 (r"which is 1.9 to 2.9 times the cost of the inputs of the extended $K(x)$ model.", r"which is 1.9 to 2.9 times the cost of the inputs of the two models."),
 (r"With 200 training MOFs, which cost 54,000 core-hours, the errors of the $K(x)$ model are 8.8\%, 7.0\%, and 3.2\%. The ratio then reaches", r"With 200 training MOFs, which cost 54,000 core-hours, the errors are 8.8\%, 7.0\%, and 3.2\% for the $K(x)$ model and 8.9\%, 6.8\%, and 3.0\% for the extended $K(x)$ model. The extended model is the more accurate of the two from 400 training MOFs upward, with 7.5\%, 5.3\%, and 2.6\% against 8.2\%, 6.0\%, and 2.9\% (Table~\SIref{tab:learning}). With 200 training MOFs, the ratio reaches"),
 (r"The prediction with the extended $K(x)$ model and Widom insertions of 10,000 cycles would cost 3.8 million core-hours", r"The prediction with the $K(x)$ model or the extended $K(x)$ model and Widom insertions of 10,000 cycles would cost 3.8 million core-hours")):
    assert s.count(a) == 1, a[:70]; s = s.replace(a, b)
open(f, "w").write(s)
