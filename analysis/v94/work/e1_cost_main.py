"""Version 94, step 1: one term for the computing expense in the main text, "computational cost".
Every noun "cost" becomes "computational cost" (or "that of ..." directly after it); the verb "cost" is replaced by
"the computational cost of ... is" or by "need" with core-hours. Numbers, citations, and labels are not changed."""
import pathlib
T = pathlib.Path("/home/claude/x/v94/tex")
E = {
"b1_intro.tex": [
 ("The input simulations cost 3.8 core-hours per MOF, which is 1.5\\% of the cost of TMMC, so that",
  "The computational cost of the input simulations is 3.8 core-hours per MOF, which is 1.5\\% of that of TMMC, so that"),
 ("so that the cost of one isotherm decides", "so that the computational cost of one isotherm decides"),
 ("in screening is its cost, because TMMC", "in screening is its computational cost, because TMMC"),
 ("which had 200,000 cycles per sampled macrostate, cost on average 262 core-hours per MOF for three gases.",
  "which had 200,000 cycles per sampled macrostate, needed on average 262 core-hours per MOF for three gases."),
 ("needs inputs that cost far less than the MPD itself.", "needs inputs whose computational cost is far below that of the MPD itself."),
 ("at infinite dilution, at a cost that does not depend on the state point.", "at infinite dilution, at a computational cost that does not depend on the state point."),
 ("and the costs are for the three gases.", "and the computational costs are for the three gases."),
],
"b4_methods.tex": [
 ("these insertions cost one tenth of those of the first set.", "the computational cost of these insertions is one tenth of that of the first set."),
 ("Computational costs are central processing unit times in core-hours", "Computational costs are central processing unit (CPU) times in core-hours"),
],
"b2_results_a.tex": [
 ("\\caption{Simulations, Cost per MOF for the Three Gases,", "\\caption{Simulations, Computational Cost per MOF for the Three Gases,"),
 (" & & & & \\multicolumn{3}{c}{Cross-validation} & \\multicolumn{6}{c}{Test set} \\\\",
  " & & & {Computational} & \\multicolumn{3}{c}{Cross-validation} & \\multicolumn{6}{c}{Test set} \\\\"),
 (" & & & {Cost} & \\multicolumn{3}{c}{298 K}", " & & & {cost} & \\multicolumn{3}{c}{298 K}"),
 ("Costs are means over the 2,064 MOFs", "Computational costs are means over the 2,064 MOFs"),
],
"b3_results_b.tex": [
 ("$\\Usat$ adds no cost, because", "$\\Usat$ adds no computational cost, because"),
 ("The reference MPDs cost on average 262 core-hours per MOF for the three gases (Figure~\\ref{fig:cost}a). The computational cost grows",
  "The computational cost of the reference MPDs is on average 262 core-hours per MOF for the three gases (Figure~\\ref{fig:cost}a). This computational cost grows"),
 ("The inputs of the $K(x)$ model and of the extended $K(x)$ model cost on average 3.8 core-hours, which is 1.5\\% of the mean cost of the TMMC simulations.",
  "The computational cost of the inputs of the $K(x)$ model and of the extended $K(x)$ model is on average 3.8 core-hours, which is 1.5\\% of the mean computational cost of the TMMC simulations."),
 ("(a) Cost of the simulations per MOF for the three gases,", "(a) Computational cost of the simulations per MOF for the three gases,"),
 ("give the cost of GCMC at eight pressures and three temperatures. (b) Cost of TMMC for all MOFs divided by the cost of the prediction",
  "give the computational cost of GCMC at eight pressures and three temperatures. (b) Computational cost of TMMC for all MOFs divided by that of the prediction"),
 ("The horizontal line marks equal cost,", "The horizontal line marks equal computational cost,"),
 ("With 30,000 cycles, TMMC would cost approximately 39 core-hours per MOF, which is close to the estimated cost of GCMC",
  "With 30,000 cycles, TMMC would need approximately 39 core-hours per MOF, which is close to the estimated computational cost of GCMC"),
 ("The costs are CPU times that were not normalized", "The computational costs are CPU times that were not normalized"),
 ("raises the cost of the inputs to 4.2 to 4.5 core-hours and the cost of TMMC by 6\\% to 8\\%, so that the inputs cost 1.5\\% to 1.6\\% of TMMC",
  "raises the computational cost of the inputs to 4.2 to 4.5 core-hours and that of TMMC by 6\\% to 8\\%, so that the ratio is 1.5\\% to 1.6\\%"),
 ("with the three gases in one simulation, and cost 0.5 core-hours per MOF.", "with the three gases in one simulation, and need 0.5 core-hours per MOF."),
 ("which give $K(0)$ of the reference MPDs, cost 5.1 core-hours per MOF; inputs with these insertions would cost 8.4 core-hours.",
  "which give $K(0)$ of the reference MPDs, need 5.1 core-hours per MOF; inputs with these insertions would need 8.4 core-hours."),
 ("The cost of the inputs is 12\\% of the estimated cost of GCMC at eight pressures and three temperatures.",
  "The computational cost of the inputs is 12\\% of the estimated computational cost of GCMC at eight pressures and three temperatures."),
 ("From the cost of the benchmark simulations, GCMC for the three gases at eight pressures would cost an estimated 10.6 core-hours",
  "From the computational cost of the benchmark simulations, GCMC for the three gases at eight pressures would need an estimated 10.6 core-hours"),
 ("This is 8.4 times the cost of the inputs of the two models.", "This is 8.4 times the computational cost of the inputs of the two models."),
 ("A comparison of the costs also needs the accuracy", "A comparison of the computational costs also needs the accuracy"),
 ("at 8.4 times the cost of their inputs.", "at 8.4 times the computational cost of their inputs."),
 ("which is 2.9 times the cost of the inputs of the two models.", "which is 2.9 times the computational cost of the inputs of the two models."),
 ("The prediction costs less and gives the MPD, and these costs exclude the TMMC simulations",
  "The prediction has the lower computational cost and gives the MPD, and these computational costs exclude the TMMC simulations"),
 ("The costs above exclude the TMMC simulations of the 1,470 training MOFs, which cost 396,000 core-hours. The cost of the regression is negligible",
  "The computational costs above exclude the TMMC simulations of the 1,470 training MOFs, which needed 396,000 core-hours. The computational cost of the regression is negligible"),
 ("Whether the cost of the training set is recovered", "Whether the computational cost of the training set is recovered"),
 ("For $n$ MOFs, TMMC for all of them costs $n(c_{\\mathrm{TMMC}} + c_{\\mathrm{in}})$, and the $K(x)$ route costs $C_{\\mathrm{train}} + n c_{\\mathrm{in}}$. Here $c_{\\mathrm{TMMC}}$ and $c_{\\mathrm{in}}$ are the costs of TMMC and of the inputs per MOF, and $C_{\\mathrm{train}}$ is the cost of TMMC for the training MOFs.",
  "For $n$ MOFs, the computational cost of TMMC for all of them is $n(c_{\\mathrm{TMMC}} + c_{\\mathrm{in}})$, and that of the $K(x)$ route is $C_{\\mathrm{train}} + n c_{\\mathrm{in}}$. Here $c_{\\mathrm{TMMC}}$ and $c_{\\mathrm{in}}$ are the computational costs of TMMC and of the inputs per MOF, and $C_{\\mathrm{train}}$ is the computational cost of TMMC for the training MOFs."),
 ("the ratio of the first cost to the second is 1.4", "the ratio of the first computational cost to the second is 1.4"),
 ("With 200 training MOFs, which cost 54,000 core-hours,", "With 200 training MOFs, which need 54,000 core-hours,"),
 ("the training cost is recovered after approximately 14,000 MOFs", "the computational cost of the training set is recovered after approximately 14,000 MOFs"),
 ("The difference in cost decides for large numbers of structures.", "The difference in computational cost decides for large numbers of structures."),
 ("GCMC at eight pressures and three temperatures would cost 32 million core-hours, and TMMC more than 260 million. The prediction with the $K(x)$ model or the extended $K(x)$ model would cost 3.8 million core-hours",
  "GCMC at eight pressures and three temperatures would need 32 million core-hours, and TMMC more than 260 million. The prediction with the $K(x)$ model or the extended $K(x)$ model would need 3.8 million core-hours"),
 ("is 13\\% of the cost of GCMC at three temperatures. This example assumes the mean costs of this data set",
  "is 13\\% of the computational cost of GCMC at three temperatures. This example assumes the mean computational costs of this data set"),
 ("With such a potential, a Widom insertion may be affordable where an isotherm is not.",
  "With such a potential, the computational cost of a Widom insertion may be acceptable where that of an isotherm is not."),
 ("The inputs of the model cost on average 3.8 core-hours per MOF for the three gases, which is 1.5\\% of the cost of the transition-matrix Monte Carlo (TMMC) simulations that give the reference MPDs and one eighth of the estimated cost of GCMC",
  "The computational cost of the inputs of the model is on average 3.8 core-hours per MOF for the three gases, which is 1.5\\% of that of the transition-matrix Monte Carlo (TMMC) simulations that give the reference MPDs and one eighth of the estimated computational cost of GCMC"),
 ("and the predicted MPD is the less costly one.", "and the predicted MPD is the route with the lower computational cost."),
 ("GCMC at three temperatures would cost 32 million core-hours and the prediction", "GCMC at three temperatures would need 32 million core-hours and the prediction"),
],
}
n = 0
for f, pairs in E.items():
    s = (T / f).read_text()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:70])
        s = s.replace(a, b); n += 1
    (T / f).write_text(s)
print("replacements:", n)
