"""Version 98: the second-order form at 400 K also exists for the extended K(x) model (SI table of the second-order form, column Ext.);
the sentence now gives the extended K(x) model first, as the rest of the Results. Values from the SI table: extended 5.2, 4.1, 2.0."""
import pathlib
p = pathlib.Path("/home/claude/x/v98/tex/b2_results_a.tex"); s = p.read_text()
a = "With energy variances predicted by the same regression, the second-order form gives, for the $K(x)$ model, 6.8\\%, 4.7\\%, and 2.3\\% at 400~K, against 9.7\\%, 5.7\\%, and 4.0\\% with the first-order form (Figure~\\SIref{fig:tempsi})."
b = ("With energy variances predicted by the same regression, the second-order form gives 5.2\\%, 4.1\\%, and 2.0\\% at 400~K with the extended $K(x)$ model and 6.8\\%, 4.7\\%, and 2.3\\% with the $K(x)$ model. "
     "The $K(x)$ model with the first-order form gives 9.7\\%, 5.7\\%, and 4.0\\% (Figure~\\SIref{fig:tempsi}).")
assert s.count(a) == 1
p.write_text(s.replace(a, b)); print("ok")
