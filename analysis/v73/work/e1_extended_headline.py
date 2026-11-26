"""Version 73: abstract, thesis sentence, and Conclusions lead with the extended K(x) model (inputs of the three gases and five geometric descriptors); the values of the K(x) model follow.
Extended model: cross-validation 6.4/4.7/2.2; test 5.0-5.8, 3.9-4.5, 2.0-2.5 at 250, 298, 350 K (benchmark script of the package); against GCMC 6.1/5.0/2.8; working capacities of the fitted models 7% and 12% (Figure 5d)."""
import re
D = "/home/claude/x/v73/tex/"
def sub(f, pairs):
    s = open(D + f).read()
    for a, b in pairs: assert s.count(a) == 1, (f, a[:70], s.count(a)); s = s.replace(a, b)
    open(D + f, "w").write(s); return s
s = sub("b1_intro.tex", [
 (r"and gradient-boosted trees trained on reference MPDs supply the shape in between. In a five-fold", r"and gradient-boosted trees trained on reference MPDs supply the shape in between. The extended $K(x)$ model takes these quantities of the three gases and five geometric descriptors as its inputs. In a five-fold"),
 (r"at 298~K are 7.9\% (\ce{CO2}), 5.5\% (\ce{CH4}), and 2.5\% (\ce{N2}). A Langmuir model", r"at 298~K are 6.4\% (\ce{CO2}), 4.7\% (\ce{CH4}), and 2.2\% (\ce{N2}) with the extended model and 7.9\%, 5.5\%, and 2.5\% with the inputs of one gas alone. A Langmuir model"),
 (r"the median errors stay within 7.4\%, 5.9\%, and 2.9\% from 250 to 350~K. Against GCMC simulations of 20 of these MOFs at 250, 298, and 350~K, the median errors are 7.7\%, 6.0\%, and 4.1\%.", r"the median errors of the extended model are at most 5.8\%, 4.5\%, and 2.5\% at 250, 298, and 350~K. Against GCMC simulations of 20 of these MOFs at the same temperatures, they are 6.1\%, 5.0\%, and 2.8\%."),
 (r"at 298~K relative to the reference MPDs, and one prediction covers the temperatures from 250 to 350~K.", r"at 298~K relative to the reference MPDs, and one prediction covers the temperatures from 250 to 350~K. With the same quantities of the other two gases and five geometric descriptors, the errors fall to 6.4\%, 4.7\%, and 2.2\%.")])
ab = s[s.index(r"\begin{abstract}") + 16:s.index(r"\end{abstract}")]; nw = len(re.sub(r"\\ce\{[^}]*\}", "X", ab).split()); m = re.search(r"This abstract has (\d+) words", s)
open(D + "b1_intro.tex", "w").write(s.replace(m.group(0), "This abstract has %d words" % nw)); print("abstract words", m.group(1), "->", nw)
sub("b3_results_b.tex", [
 (r"In a cross-validation over clusters of related structures, the median errors of the isotherms of the 2,064 MOFs at 298~K, between 0.05 and 100~bar, are 7.9\% for \ce{CO2}, 5.5\% for \ce{CH4}, and 2.5\% for \ce{N2}.", r"In a cross-validation over clusters of related structures, the extended $K(x)$ model, which takes the inputs of the three gases and five geometric descriptors, gives median errors of the isotherms of the 2,064 MOFs at 298~K, between 0.05 and 100~bar, of 6.4\% for \ce{CO2}, 4.7\% for \ce{CH4}, and 2.2\% for \ce{N2}. With the inputs of one gas alone, the errors are 7.9\%, 5.5\%, and 2.5\%."),
 (r"the errors stay within 7.4\%, 5.9\%, and 2.9\% from 250 to 350~K. Both sets of errors are relative to the reference MPDs. Against GCMC simulations of 20 test MOFs in the same temperature range, the errors are 7.7\%, 6.0\%, and 4.1\%.", r"the errors of the extended model are at most 5.8\%, 4.5\%, and 2.5\% at 250, 298, and 350~K. Both sets of errors are relative to the reference MPDs. Against GCMC simulations of 20 test MOFs at the same temperatures, the errors are 6.1\%, 5.0\%, and 2.8\%."),
 (r"reproduce the \ce{CO2} working capacities of the fits to the reference MPDs with median errors of 10\% and 14\%. The trained models", r"reproduce the \ce{CO2} working capacities of the fits to the reference MPDs with median errors of 7\% and 12\% with the extended model. The trained models")])
