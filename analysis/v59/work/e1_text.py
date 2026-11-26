"""Version 59: control with the isotherm as the target; statistics of the cost per MOF; shorter notes of Table 1; two larger databases in the cost section."""
def edit(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(path, "w").write(s)
T = "/home/claude/x/v59/tex/"
edit(T + "b3_results_b.tex", [
 (r"The accuracy therefore comes from the four simulated quantities and from the representation of the MPD through $K$ at fixed fractional loadings.",
  r"The representation of the MPD through $K$ is not the only target that reaches this accuracy. When GBT with the same inputs predict the isotherm at 298~K itself, as the fractional loading at fixed reduced pressures, in which the loading and the pressure are scaled by the two limits, the errors in the cross-validation are 8.0\%, 5.4\%, and 2.4\%, and the median paired differences relative to the $K(x)$ model are 0.06 percentage points or less in magnitude. With the loading at fixed pressures as the target, which is scaled by the Henry coefficient alone, the errors are 8.7\%, 5.9\%, and 2.6\%, and the CIs of the paired differences exclude zero (Table~\SIref{tab:isotarget}). The accuracy therefore comes from the four simulated quantities and from a target that is scaled by the two limits. The $K(x)$ model has the further property that it gives the MPD, from which the isotherms at other temperatures follow, whereas an isotherm target gives one temperature."),
 (r"The accuracy comes from the simulated inputs and from the representation of the MPD through $K$, and little from the regression method.",
  r"The accuracy comes from the simulated inputs and from a target that is scaled by the two limits, and little from the regression method: a regression of the isotherm itself at fixed reduced pressures is as accurate at 298~K, although it gives one temperature only."),
 (r"The reference MPDs cost 262 core-hours per MOF for the three gases (Figure~\ref{fig:cost}a).",
  r"The reference MPDs cost on average 262 core-hours per MOF for the three gases (Figure~\ref{fig:cost}a). The cost grows with the number of macrostates and varies widely between the structures: the median is 177 core-hours, and the interquartile range is 77 to 375 core-hours."),
 (r"the ratio would be 7.2 and 24 if the model transfers to these structures, which was not tested (Figure~\SIref{fig:scaling}).",
  r"the ratio would be 7.2 and 24, and for ARC-MOF (approximately 280,000 structures)\cite{Burner2023} or the library of more than 300,000 hypothetical MOFs of Boyd et al.\cite{Boyd2019} it would be approximately 28, if the model transfers to these structures, which was not tested (Figure~\SIref{fig:scaling}). \fillin[R1]{Add volume and pages to the entry of ref~\citenum{Burner2023} (Chem. Mater. 2023, doi 10.1021/acs.chemmater.2c02485), and confirm the numbers of structures of the two databases in the full texts (approximately 280,000 and more than 300,000 according to the abstracts).}")])
s = open(T + "b3_results_b.tex").read()
for a, b in [(r"cost 8.4 core-hours (3.3 for the saturation simulations and 5.1 for the Widom insertions), which is 3\% of the cost of the TMMC simulations.", r"cost on average 8.4 core-hours (3.3 for the saturation simulations and 5.1 for the Widom insertions; median of the sum, 7.9 core-hours), which is 3\% of the mean cost of the TMMC simulations.")]:
    assert s.count(a) == 1, (a[:60], s.count(a)); s = s.replace(a, b)
open(T + "b3_results_b.tex", "w").write(s)
edit(T + "b4_methods.tex", [])
m = open(T + "b4_methods.tex").read(); a = "As a control for the regression method, the targets of the $K(x)$ model were also fitted by ridge regression with a polynomial of degree two in the four inputs"; assert m.count(a) == 1
i = m.index(a); j = m.index("\n", i); line = m[i:j]; k = line.rindex(".") + 1 if line.rstrip().endswith(".") else len(line)
m = m[:i] + line.rstrip() + r" As a control for the representation, GBT with the same inputs were also trained on the isotherm at 298~K itself, as the loading at fixed pressures relative to Henry's law and as the fractional loading at fixed reduced pressures (Section~\SIref{sec:poly})." + m[j:]
open(T + "b4_methods.tex", "w").write(m)
r = open(T + "b2_results_a.tex").read(); a = r.index(r"\tablenotes{\tn{a}"); b = r.index(r"\end{table}", a)
note = (r"\tablenotes{\tn{a}Errors relative to the reference MPDs between 0.05 and 100~bar; cross-validation over the clusters of the 2,064 MOFs (nested for the Widom-only model) and 201 test MOFs. Costs are means over the 2,064 MOFs without the TMMC simulations of the training MOFs. Last three columns: range of the medians at nine temperatures. Inputs, number of input quantities. "
        r"\tn{b}Widom, Widom insertion; GCMC, saturation simulation. \tn{c}And $\UW$ at temperatures other than 298~K. \tn{d}Needs the simulations of the three gases. \tn{e}TMMC simulations alone.}" + "\n")
print("old note words:", len(r[a:b].split()), "new:", len(note.split())); r = r[:a] + note + r[b:]; open(T + "b2_results_a.tex", "w").write(r)
edit(T + "b1_intro.tex", [(r"The two simulations cost 8.4 core-hours per MOF for the three gases:", r"The two simulations cost on average 8.4 core-hours per MOF for the three gases:"),
                          (r"cost 262 core-hours per MOF for three gases.", r"cost on average 262 core-hours per MOF for three gases.")])
edit(T + "b3_results_b.tex", [(r"the inputs of the model cost 8.4 core-hours per MOF for the three gases.", r"the inputs of the model cost on average 8.4 core-hours per MOF for the three gases.")])
print("text edits applied")
