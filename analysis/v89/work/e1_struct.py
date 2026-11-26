"""Version 89, structural edits: the inputs of all models come from the Widom insertions of 10,000 cycles; the insertions of 100,000 cycles give K(0) of the reference MPDs.
Statement that the models were first trained with the inputs from 100,000 cycles and that the process evaluation used those models."""
T = "/home/claude/x/v89/tex/"
def edit(fn, pairs):
    p = T + fn; s = open(p).read()
    for a, b in pairs:
        assert s.count(a) == 1, (fn, a[:80], s.count(a)); s = s.replace(a, b)
    open(p, "w").write(s)
edit("b4_methods.tex", [
 (r"A Widom insertion at 298~K (100,000 cycles) gave $\KH$ and the adsorption energy at infinite dilution, $\UW$, in kelvin. The statistical uncertainty of $\KH$ has a median of 0.3\% to 0.8\% and is above 10\% for 67 of the 2,064 structures for \ce{CO2} (Table~\SIref{tab:widom}).",
  r"Widom insertions at 298~K gave $\KH$ and the adsorption energy at infinite dilution, $\UW$, in kelvin. Two sets of insertions were run. The first set had 100,000 cycles and gave $K(0)$ of the reference MPDs. The second set had 10,000 cycles, with the three gases in one simulation, and gave $K(0)$ and $\UW$ of the inputs of all models, because a model is useful only if its inputs are cheap. The statistical uncertainty of $\KH$ has a median of 1.1\% to 2.5\% in the second set and of 0.3\% to 0.8\% in the first set, and it is above 10\% for 225 and for 67 of the 2,064 structures for \ce{CO2} (Table~\SIref{tab:widom})."),
 (r"and $K(0)$ was taken from the Widom insertion (eq~\ref{eq:K0}).", r"and $K(0)$ was taken from the Widom insertion with 100,000 cycles (eq~\ref{eq:K0})."),
 (r"Reference MPDs in larger cells were not computed.",
  r"Reference MPDs in larger cells were not computed. $K(0)$ and $\UW$ of the inputs come from the Widom insertions with 10,000 cycles, for the training MOFs and for the predicted MOFs alike, so that the first node of a predicted MPD is the Henry coefficient of the short insertion. The models were first trained with the inputs from the insertions with 100,000 cycles. In the cross-validation, the median errors of those models are within approximately 0.2 percentage points of the errors reported here, and the median paired differences are at most 0.07 percentage points (Section~\SIref{sec:shortwidom})."),
 (r"The result is called the fitted isotherm model of a MOF.",
  r"The result is called the fitted isotherm model of a MOF. The isotherm files of the process evaluation were written before the insertions with 10,000 cycles were available, so that they come from the models trained with the inputs from the insertions with 100,000 cycles."),
])
edit("b3_results_b.tex", [
 (r"The isotherm files come from the models of this article, which were trained with the inputs from Widom insertions of 100,000 cycles (files IsoData\_v48); state this with the result.",
  r"The isotherm files (IsoData\_v48) come from the models that were trained with the inputs from Widom insertions of 100,000 cycles, not from the models of record (10,000 cycles); the Methods state this, and the result needs to state it again."),
])
print("ok")
