"""Version 72: the comparison with the routes from GCMC alone is given for the extended K(x) model (g1_ext.py); the values of the K(x) model follow in parentheses or in the SI."""
f = "/home/claude/x/v72/tex/b3_results_b.tex"; s = open(f).read()
for x, y in (
 (r"compared with 7.6\%, 6.4\%, and 3.3\% for the $K(x)$ model at the same pressures.", r"compared with 6.1\%, 6.1\%, and 2.4\% for the extended $K(x)$ model at the same pressures (7.6\%, 6.4\%, and 3.3\% for the $K(x)$ model)."),
 (r"gives 4.4\%, 3.6\%, and 1.9\%, compared with 7.4\%, 6.0\%, and 4.0\%.", r"gives 4.4\%, 3.6\%, and 1.9\%, compared with 6.3\%, 5.6\%, and 3.1\% (7.4\%, 6.0\%, and 4.0\%)."),
 (r"where the $K(x)$ model gives 7.0\%, 5.5\%, and 5.0\% and 8.1\%, 6.0\%, and 3.7\%.", r"where the extended $K(x)$ model gives 6.6\%, 4.8\%, and 3.2\% and 5.7\%, 5.2\%, and 3.1\%."),
 (r"followed by a fit is therefore more accurate than the $K(x)$ model, at 3.8 times the cost of its inputs", r"followed by a fit is therefore more accurate than the extended $K(x)$ model, at 3.8 times the cost of its inputs"),
 (r"which is 1.9 to 2.9 times the cost of the inputs of the $K(x)$ model.", r"which is 1.9 to 2.9 times the cost of the inputs of the extended $K(x)$ model."),
 (r"The $K(x)$ model costs less and gives the MPD, and these costs exclude", r"The prediction costs less and gives the MPD, and these costs exclude"),
 (r"The $K(x)$ route with Widom insertions of 10,000 cycles would cost 3.8 million core-hours", r"The prediction with the extended $K(x)$ model and Widom insertions of 10,000 cycles would cost 3.8 million core-hours"),
 (r"GCMC at three temperatures would cost 32 million core-hours and the $K(x)$ route 4.2 million", r"GCMC at three temperatures would cost 32 million core-hours and the prediction with the extended $K(x)$ model 4.2 million")):
    assert s.count(x) == 1, x[:70]; s = s.replace(x, y)
open(f, "w").write(s)
g = "/home/claude/x/v14/c/si/parts/s03.tex"; t = open(g).read().rstrip("\n"); assert t.endswith("which is part of all of these errors.")
t += r" The extended $K(x)$ model gives 6.1\%, 6.1\%, and 2.4\% over the eight pressures at 298~K, 6.3\%, 5.6\%, and 3.1\% with the errors pooled over the three temperatures, and 6.6\%, 4.8\%, and 3.2\% at 250~K and 5.7\%, 5.2\%, and 3.1\% at 350~K." + "\n"
open(g, "w").write(t)
