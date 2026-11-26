"""Version 56: SI paragraphs divided and openers revised; one SI table moved to its first citation; Figures 1 and 3 of the main text moved to their first citations."""
import re
def edit(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:70], s.count(a)); s = s.replace(a, b)
    open(path, "w").write(s)
S = "/home/claude/x/v14/c/si/parts/"; T = "/home/claude/x/v56/tex/"
edit(S + "s02.tex", [
 (r" One simulation per macrostate is expensive, so that only every fourth macrostate was simulated.", "\n\n" + r"One simulation per macrostate is expensive, so that only every fourth macrostate was simulated."),
 (r" In this structure $K(N)$ changes fast and irregularly at low loading:", "\n\n" + r"In MFU-5, $K(N)$ of \ce{CO2} changes fast and irregularly at low loading:"),
 (r" Such cases are uncommon in the data set.", "\n\n" + r"Such cases are uncommon in the data set.")])
edit(S + "s05.tex", [
 (r"The models are defined in the Methods of the main text.", r"The models are defined in the Theory and Methods section of the main text."),
 (r" The inputs of the $K(x)$ model are $\ln[K(0)/M]$,", "\n\n" + r"The inputs of the $K(x)$ model are $\ln[K(0)/M]$,"),
 (r" All fitted models are gradient-boosted trees (GBT),", "\n\n" + r"All fitted models are gradient-boosted trees (GBT),"),
 (r" On the test set, the polynomial of degree two gives", "\n\n" + r"On the test set, the polynomial of degree two gives"),
 (r" The polynomial has larger extreme errors.", "\n\n" + r"The polynomial has larger extreme errors."),
 (r"The two preceding paragraphs use different statistics for the pressure ranges: the values of the test set are", r"The values by pressure range given above for the test set and for the cross-validation are different statistics: the values of the test set are")])
edit(S + "s09.tex", [(r"A control is given in the table.", r"Table~\ref{tab:extfitsens} contains two controls.")])
# SI Section on the temperature: the table of the second-order term goes to the paragraph that cites it first
s = open(S + "s08.tex").read(); m = [x for x in re.finditer(r"\\begin\{table\}.*?\\end\{table\}\n*", s, flags=re.S) if r"\label{tab:second}" in x.group(0)]; assert len(m) == 1
tab = m[0].group(0).strip(); s = s[:m[0].start()].rstrip("\n") + "\n" + s[m[0].end():]
i = s.index(r"Table~\ref{tab:second} gives the change of the isotherms"); j = s.index("\n\n", i); s = s[:j] + "\n\n" + tab + s[j:]; open(S + "s08.tex", "w").write(s.rstrip("\n") + "\n")
# main text: Figure 1 to the Introduction, Figure 3 to the paragraph that cites it first
me = open(T + "b4_methods.tex").read(); m = [x for x in re.finditer(r"\\begin\{figure\}.*?\\end\{figure\}\n*", me, flags=re.S) if r"\label{fig:route}" in x.group(0)]; assert len(m) == 1
fig1 = m[0].group(0).strip(); me = me[:m[0].start()].rstrip("\n") + "\n\n" + me[m[0].end():]; open(T + "b4_methods.tex", "w").write(me)
it = open(T + "b1_intro.tex").read(); i = it.index("In this work, we predict the MPD of a MOF from these two simulations."); j = it.index("\n\n", i); it = it[:j] + "\n\n" + fig1 + it[j:]; open(T + "b1_intro.tex", "w").write(it)
ra = open(T + "b2_results_a.tex").read(); m = [x for x in re.finditer(r"\\begin\{figure\}.*?\\end\{figure\}\n*", ra, flags=re.S) if r"\label{fig:accuracy}" in x.group(0)]; assert len(m) == 1
fig3 = m[0].group(0).strip(); ra = ra[:m[0].start()].rstrip("\n") + "\n\n" + ra[m[0].end():]
i = ra.index("The remaining analyses use the test set,"); j = ra.index("\n\n", i); ra = ra[:j] + "\n\n" + fig3 + ra[j:]; open(T + "b2_results_a.tex", "w").write(ra); print("ok")
