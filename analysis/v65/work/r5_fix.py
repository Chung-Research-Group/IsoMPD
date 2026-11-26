"""Version 65: second pass over the longest sentences and paragraphs of the main text."""
D = "/home/claude/x/v65/tex/"
def sub(f, pairs):
    s = open(D + f).read()
    for a, b in pairs: assert s.count(a) == 1, (f, a[:60], s.count(a)); s = s.replace(a, b)
    open(D + f, "w").write(s)
sub("b1_intro.tex", [(r"given the loading of the whole cell,\cite{Sun2024} and a graph neural network predicts", r"given the loading of the whole cell.\cite{Sun2024} A graph neural network predicts")])
sub("b4_methods.tex", [("\\end{equation}\nSimulations were run at every fourth macrostate", "\\end{equation}\n\nSimulations were run at every fourth macrostate")])
s = open(D + "b3_results_b.tex").read(); a = s.index(r"\begin{figure}[H]" + "\n\\centering\n\\includegraphics{fig_fits.pdf}"); b = s.index(r"\end{figure}", a) + len(r"\end{figure}"); fig = s[a:b]
s = s[:a].rstrip("\n") + "\n\n" + s[b:].lstrip("\n"); cut = r" With the Langmuir model, the errors of the working capacities are 24\% and 22\%"; assert s.count(cut) == 1
s = s.replace(cut, "\n\n" + fig + "\n\n" + cut.strip()); open(D + "b3_results_b.tex", "w").write(s)
sub("b3_results_b.tex", [
 (r"Insertions with 10,000 cycles, tested for the test MOFs with the three gases in one simulation, give the same errors", r"Insertions with 10,000 cycles were tested for the test MOFs, with the three gases in one simulation. They give the same errors"),
 (r"from the Langmuir model, which retains 17 of the 20 MOFs", r"from the Langmuir model. The Langmuir model retains 17 of the 20 MOFs")])
