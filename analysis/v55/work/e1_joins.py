"""Version 55: connections between paragraphs (eight places) and division of three long paragraphs of the Theory and Methods section. No number, citation, or note changes."""
def edit(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:70], s.count(a)); s = s.replace(a, b)
    open(path, "w").write(s)
T = "/home/claude/x/v55/tex/"
# 1 Introduction: from the gap to the two simulations
edit(T + "b1_intro.tex", [(r"Two simulations of an adsorbate in a framework cost far less than an MPD, and they fix the two ends of the isotherm.",
                           r"A model that predicts the MPD needs inputs that cost far less than the MPD itself. Two simulations of an adsorbate in a framework meet this requirement, and they fix the two ends of the isotherm.")])
# 2 to 4 Results, part A
s = open(T + "b2_results_a.tex").read()
a = r"The accuracy of record comes from the cross-validation over the clusters, in which each of the 2,064 structures is predicted by models that were not trained on its cluster. The $K(x)$ model reproduces"
assert s.count(a) == 1; s = s.replace(a, r"How well the $K(x)$ model accounts for this deviation is measured first in the cross-validation over the clusters, in which each of the 2,064 structures is predicted by models that were not trained on its cluster. These results are the accuracy of record. The $K(x)$ model reproduces")
g0 = s.index(r" Part of this gain requires no property of the MOF beyond the two limits."); g1 = s.index(r"(Section~\SIref{sec:models}).", g0) + len(r"(Section~\SIref{sec:models}).")
gain = s[g0:g1].strip(); s = s[:g0] + s[g1:]
gain = gain.replace(r"Part of this gain requires no property of the MOF beyond the two limits.", r"Part of the gain of the $K(x)$ model over the Langmuir model requires no property of the MOF beyond the two limits.")
gain = gain.replace(r"fitted on the training set, gives 12.8\%, 8.3\%, and 5.0\%,", r"fitted on the training set, gives 12.8\%, 8.3\%, and 5.0\% for the test MOFs,"); assert "for the test MOFs," in gain
t0 = s.index("The errors have a tail."); s = s[:t0] + gain + "\n\n" + s[t0:]
a = r"At low temperature and high pressure, the reweighted MPD reaches its largest macrostate,"; assert s.count(a) == 1
s = s.replace(a, r"The low end of this range needs one check. At low temperature and high pressure, the reweighted MPD reaches its largest macrostate,"); open(T + "b2_results_a.tex", "w").write(s)
# 5 to 8 Results, part B, and Conclusions
s = open(T + "b3_results_b.tex").read()
for a, b in [(r"The saturation simulation can be replaced by a prediction, at a loss of accuracy.", r"In the opposite direction, one of the two simulations can be omitted: the saturation simulation can be replaced by a prediction, at a loss of accuracy."),
             (r"The common low-cost route to the isotherm of one MOF at one temperature is GCMC at a few pressures followed by an isotherm fit.", r"In practice, the alternative to the model is not TMMC: the common low-cost route to the isotherm of one MOF at one temperature is GCMC at a few pressures followed by an isotherm fit."),
             (r"These errors are relative to the reference MPDs, which agree with grand canonical Monte Carlo (GCMC) simulations", r"All errors above are relative to the reference MPDs, which agree with grand canonical Monte Carlo (GCMC) simulations")]:
    assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
mix = r" The MPDs are for single components, so that mixture adsorption must be estimated with a mixing rule, such as the extended Langmuir model used here, or computed from multicomponent MPDs.\cite{ChenLin2023}"
assert s.count(mix) == 1; s = s.replace(mix, "")
ml = r"Machine-learned interatomic potentials are now used to compute adsorption energies,"; assert s.count(ml) == 1
s = s.replace(ml, "Two extensions lie outside this work." + mix + " " + ml); open(T + "b3_results_b.tex", "w").write(s)
# Theory and Methods: three long paragraphs divided by topic
s = open(T + "b4_methods.tex").read()
for a, lead in [(r"Closely related structures were joined into clusters,", ""), (r"The accuracy was measured in two ways.", ""), (r"In the $K(x)$ model, one GBT ensemble per node", ""),
                (r"The extended $K(x)$ model adds the same four quantities", ""), (r"The Langmuir model uses the Langmuir form with", "The other models are baselines and controls. "), (r"The package IsoMPD contains the three models,", "")]:
    assert s.count(" " + a) == 1, (a, s.count(" " + a)); s = s.replace(" " + a, "\n\n" + lead + a)
open(T + "b4_methods.tex", "w").write(s); print("ok")
