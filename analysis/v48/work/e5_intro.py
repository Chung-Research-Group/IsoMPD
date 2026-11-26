"""Version 48: abstract and Introduction."""
p = "/home/claude/x/v48/tex/b1_intro.tex"; s = open(p).read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a)); s = s.replace(a, b)
a0 = s.index("and a regression (gradient-boosted trees) trained on reference MPDs of 1,653 MOFs supplies the shape in between."); a1 = s.index("The inputs cost 8.4 core-hours per MOF, 3\\% of the cost of TMMC as run here,")
new = (r"and a regression (gradient-boosted trees) trained on reference MPDs supplies the shape in between. In a five-fold cross-validation over clusters of related structures (2,064 MOFs), the predicted isotherms between 0.05 and 100~bar have median root-mean-square relative errors of "
       r"7.9\% (\ce{CO2}), 5.5\% (\ce{CH4}), and 2.5\% (\ce{N2}) at 298~K relative to the reference MPDs, against 20.1\%, 12.0\%, and 6.5\% for the lattice (Langmuir) form of $K$. "
       r"For a test set of 201 MOFs whose related structures were removed from the training set, the errors are 7.4\%, 5.5\%, and 2.5\% at 298~K and at most 7.4\%, 5.9\%, and 2.9\% from 250 to 350~K; with the related structures in the training set, they are 7.0\%, 4.9\%, and 2.3\% at 298~K. "
       r"A quadratic polynomial in the four inputs gives similar median errors with larger extreme errors, and structure descriptors reach this accuracy only with the Henry coefficient as an input. ")
s = s[:a0] + new + s[a1:]
rep(r"The training MOFs cost 438,000 core-hours, and the accuracy was not compared with that of GCMC.", r"The 1,470 training MOFs cost 396,000 core-hours, and the accuracy was not compared with that of GCMC.")
rep(r"For 201 MOFs outside the training set, we report the errors of the isotherms at 298~K and from 250 to 350~K,", r"From a cross-validation over clusters of related structures and for 201 test MOFs, we report the errors of the isotherms at 298~K and from 250 to 350~K,")
rep(r"predict the rest of it with median errors of 6.7\% (\ce{CO2}), 4.7\% (\ce{CH4}), and 2.3\% (\ce{N2}) at 298~K, and one prediction covers the temperatures from 250 to 350~K.", r"predict the rest of it with median errors of 7.9\% (\ce{CO2}), 5.5\% (\ce{CH4}), and 2.5\% (\ce{N2}) at 298~K, and one prediction covers the temperatures from 250 to 350~K.")
open(p, "w").write(s)
import re
ab = s.split("\n")[1]; t = re.sub(r"\\ce\{([^}]*)\}", r"\1", ab); t = re.sub(r"\\[a-zA-Z]+|[{}$~]", " ", t); print("abstract words:", len(t.split()))
