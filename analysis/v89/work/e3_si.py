"""Version 89, SI: two sets of Widom insertions (100,000 cycles: K(0) of the reference MPDs; 10,000 cycles: inputs of all models). Section S5 on the length of the insertions rewritten;
the table of the test MOFs with replaced inputs (mixed protocol) is removed."""
P = "/home/claude/x/v14/c/si/parts/"
def edit(fn, pairs):
    s = open(P + fn).read()
    for a, b in pairs:
        assert s.count(a) == 1, (fn, a[:80], s.count(a)); s = s.replace(a, b)
    open(P + fn, "w").write(s)
edit("s01.tex", [
 (r"One Widom insertion simulation in the empty framework at 298~K gave the Henry coefficient $\KH$ and the adsorption energy at infinite dilution $\UW$ of each gas in each metal--organic framework (MOF). Each simulation had 100,000 cycles and no initialization cycles. The force field, the framework charges, the LJ cutoff of 10~\AA{}, and the Ewald summation were those of the TMMC simulations. \ce{CH4} and \ce{N2} were inserted in one simulation.",
  r"Widom insertion simulations in the empty framework at 298~K gave the Henry coefficient $\KH$ and the adsorption energy at infinite dilution $\UW$ of each gas in each metal--organic framework (MOF). Two sets of simulations were run, both without initialization cycles. The first set had 100,000 cycles, with \ce{CO2} in one simulation and \ce{CH4} and \ce{N2} in another, and gave $K(0)$ of the reference MPDs (Section~\ref{sec:assembly}). The second set had 10,000 cycles, with the three gases in one simulation, and gave $K(0)$ and $\UW$ of the inputs of all models (Section~\ref{sec:shortwidom}). The force field, the framework charges, the LJ cutoff of 10~\AA{}, and the Ewald summation were those of the TMMC simulations."),
 (r"Table~\ref{tab:widom} gives the statistics of the \V{w.n} simulations per gas. The relative uncertainty of $\KH$ is the uncertainty reported by the code divided by $\KH$. For \ce{CO2}, \V{w.CO2.n10} structures have a relative uncertainty above 10\% and \V{w.CO2.n30} structures have one above 30\%; these values were kept.",
  r"Table~\ref{tab:widom} gives the statistics of the two sets for the \V{w.n} structures. The relative uncertainty of $\KH$ is the uncertainty reported by the code divided by $\KH$. For \ce{CO2}, \V{ws.CO2.n10} structures have a relative uncertainty above 10\% in the set with 10,000 cycles and \V{w.CO2.n10} in the set with 100,000 cycles; \V{ws.CO2.n30} and \V{w.CO2.n30} structures have one above 30\%. These values were kept."),
 (r"\caption{Statistics of the Widom Insertion Simulations (100,000 Cycles) for the \V{w.n} Structures}", r"\caption{Statistics of the Two Sets of Widom Insertion Simulations for the \V{w.n} Structures}"),
 (r"\begin{tabular}{l S[table-format=1.2] S[table-format=1.1] S[table-format=2.0] S[table-format=2.0] S[table-format=+4.0] S[table-format=1.2]}", r"\begin{tabular}{l l S[table-format=1.2] S[table-format=2.1] S[table-format=3.0] S[table-format=2.0] S[table-format=+4.0] S[table-format=1.2]}"),
 (r" & \multicolumn{2}{c}{Relative uncertainty of $\KH$ (\%)} & \multicolumn{2}{c}{Structures above} & & \\" + "\n" + r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}" + "\n" + r"Gas & {Median}", r" & & \multicolumn{2}{c}{Relative uncertainty of $\KH$ (\%)} & \multicolumn{2}{c}{Structures above} & & \\" + "\n" + r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}" + "\n" + r"Cycles & Gas & {Median}"),
 (r"\tablenotes{\tn{a}\ce{CH4} and \ce{N2} share one simulation; its cost is given in both rows and counts once per structure. The mean cost for the three gases is \V{w.cpu.tot} core-hours per structure.}",
  r"\tablenotes{\tn{a}Set with 10,000 cycles: the three gases share one simulation, whose cost is given in the three rows and counts once per structure (\V{ws.cpu.tot} core-hours). Set with 100,000 cycles: \ce{CH4} and \ce{N2} share one simulation; its cost is given in both rows and counts once per structure. The mean cost for the three gases is \V{w.cpu.tot} core-hours per structure.}"),
])
edit("s02.tex", [(r"\item The node at $N = 0$ is taken from the Widom simulation (Section~\ref{sec:widom}),", r"\item The node at $N = 0$ is taken from the Widom simulation with 100,000 cycles (Section~\ref{sec:widom}),")])
s = open(P + "s05.tex").read(); a0 = s.index(r"\subsection{Shorter Widom Insertions}"); a1 = s.index(r"\multicolumn{5}{l}{Five-fold cross-validation over clusters (2,064 MOFs)} \\")
new = r"""\subsection{Length of the Widom Insertions}
\label{sec:shortwidom}

The inputs $K(0)$ and $\UW$ of all models come from the Widom insertions with 10,000 cycles, and $K(0)$ of the reference MPDs comes from the insertions with 100,000 cycles (Section~\ref{sec:widom}). Between the two sets, $\ln K(0)$ differs by medians of \V{ws.CO2.dln} (\ce{CO2}), \V{ws.CH4.dln} (\ce{CH4}), and \V{ws.N2.dln} (\ce{N2}), and by more than 0.5 for \V{ws.CO2.n05} MOFs (\ce{CO2}). The \V{w.n} simulations with 10,000 cycles cost \V{ws.cpu.total} core-hours, on average \V{ws.cpu.tot} core-hours per MOF for the three gases, against \V{w.cpu.tot1} core-hours for the insertions with 100,000 cycles. \fillin[W2]{The raw outputs of the insertions with 10,000 cycles were not supplied, so that the tables of their results could not be checked against them. Add them to the data record.}

The $K(x)$ and extended $K(x)$ models were first trained with $K(0)$ and $\UW$ from the insertions with 100,000 cycles for every structure. Table~\ref{tab:shortwidomall} compares these models with the models of this article in the five-fold cross-validation over clusters and for the test MOFs. The folds, the training sets, the settings of the regressors, and the reference MPDs are the same for the two sets of models. The median paired differences are at most 0.07 percentage points, and their CIs include zero except for \ce{N2} in the cross-validation. The medians of the test MOFs differ by up to 0.5 percentage points between the two sets of models, which is within their CIs. The isotherm files of the process evaluation were computed with the models trained with the inputs from 100,000 cycles.

\begin{table}[H]
\caption{Median RMSRE (\%) of the Models of This Article (Inputs from Widom Insertions of 10,000 Cycles) and of Models Trained with Inputs from Insertions of 100,000 Cycles\tn{a}}
\label{tab:shortwidomall}
\tablestyle
\begin{tabular}{l l c c c}
\toprule
Model & Cycles & \ce{CO2} & \ce{CH4} & \ce{N2} \\
\midrule
"""
s = s[:a0] + new + s[a1:]
# rows: the set of this article (10,000 cycles) first
import re
blocks = [(r"$K(x)$ model & 100,000 & \cv{7.9} & \cv{5.5} & \cv{2.5} \\" + "\n" + r" & 10,000 & \cv{8.2} & \cv{5.7} & \cv{2.6} \\", r"$K(x)$ model & 10,000 & \cv{8.2} & \cv{5.7} & \cv{2.6} \\" + "\n" + r" & 100,000 & \cv{7.9} & \cv{5.5} & \cv{2.5} \\"),
          (r"Extended $K(x)$ model & 100,000 & \cv{6.4} & \cv{4.7} & \cv{2.2} \\" + "\n" + r" & 10,000 & \cv{6.4} & \cv{4.8} & \cv{2.3} \\", r"Extended $K(x)$ model & 10,000 & \cv{6.4} & \cv{4.8} & \cv{2.3} \\" + "\n" + r" & 100,000 & \cv{6.4} & \cv{4.7} & \cv{2.2} \\"),
          (r"$K(x)$ model & 100,000 & \cv{7.4} & \cv{5.5} & \cv{2.5} \\" + "\n" + r" & 10,000 & \cv{6.9} & \cv{5.6} & \cv{2.6} \\", r"$K(x)$ model & 10,000 & \cv{6.9} & \cv{5.6} & \cv{2.6} \\" + "\n" + r" & 100,000 & \cv{7.4} & \cv{5.5} & \cv{2.5} \\"),
          (r"Extended $K(x)$ model & 100,000 & \cv{5.8} & \cv{4.4} & \cv{2.3} \\" + "\n" + r" & 10,000 & \cv{5.8} & \cv{4.9} & \cv{2.2} \\", r"Extended $K(x)$ model & 10,000 & \cv{5.8} & \cv{4.9} & \cv{2.2} \\" + "\n" + r" & 100,000 & \cv{5.8} & \cv{4.4} & \cv{2.3} \\")]
for a, b in blocks:
    assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
open(P + "s05.tex", "w").write(s); i = s.index(r"\label{tab:shortwidomall}"); print(s[i:i + 2600][-1100:])
