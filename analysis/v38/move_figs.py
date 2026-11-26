"""Version 38: SI Figures S5 (data set and split) and S8 (process-relevant quantities) move to the main text."""
import re
T = "/home/claude/x/v38/tex/"; P = "/home/claude/x/v14/c/si/parts/"

def sub1(t, old, new, name):
    assert t.count(old) == 1, (name, t.count(old)); return t.replace(old, new)

# ---- main text: Methods, data set figure -----------------------------------------------------------------------------
f = T + "b4_methods.tex"; t = open(f).read()
t = sub1(t, r"(Figure~\SIref{fig:dataset})", r"(Figure~\ref{fig:dataset})", "methods cite")
FIG_DS = r"""
\begin{figure}[H]
\centering
\includegraphics{fig_dataset.pdf}
\caption{Data set and split. (a) Selection of the structures. Structures were removed when a validity check failed or when they have open metal sites (5,946) and when $\Nsat$ of a gas is 200 or more, the structure contains Br, or for the reason that note M4 asks for (846); the width of each band is proportional to the number of structures. (b) Split of the parent groups. The structures are ordered by subset and by the size of their parent group; dark blocks are groups with two or more structures, and pale areas are groups with one structure. Five test structures were excluded afterward, which left 201 structures in 172 groups.}
\label{fig:dataset}
\end{figure}
"""
i = t.index(r"\subsection{Structures and Data Split}"); j = t.index(r"\subsection{Force Field and Simulations}")
body = t[i:j].rstrip("\n"); assert r"\begin{figure}" not in body
t = t[:i] + body + "\n" + FIG_DS + "\n" + t[j:]
open(f, "w").write(t)

# ---- main text: Results, process figure ------------------------------------------------------------------------------
f = T + "b3_results_b.tex"; t = open(f).read()
t = sub1(t, r"(Figure~\SIref{fig:processsi} and Table~\SIref{tab:process})", r"(Figure~\ref{fig:process} and Table~\SIref{tab:process})", "results cite")
FIG_PR = r"""
\begin{figure}[H]
\centering
\includegraphics{fig_process.pdf}
\caption{Process-relevant quantities at 298~K from the MPDs of the $K(x)$ model and of the Langmuir model against those from the reference MPDs (201 test MOFs). (a, d) \ce{CO2} working capacity. (b, e) Ideal \ce{CO2}/\ce{N2} selectivity. (c, f) Ideal \ce{CO2}/\ce{CH4} selectivity. The pressures are given in the panels, and $\rho$ is the Spearman rank correlation coefficient. Up to eight MOFs per panel lie outside the plotted ranges.}
\label{fig:process}
\end{figure}
"""
k = t.index("A process simulator does not take the isotherms point by point.")
t = t[:k].rstrip("\n") + "\n" + FIG_PR + "\n" + t[k:]
open(f, "w").write(t)

# ---- SI: Section S4 (data set) ----------------------------------------------------------------------------------------
f = P + "s04.tex"; t = open(f).read()
t = sub1(t, r"(Figure~\ref{fig:dataset}a)", r"(Figure~2a of the main text)", "s04 a")
t = sub1(t, r"(Figure~\ref{fig:dataset}b)", r"(Figure~2b of the main text)", "s04 b")
m = re.search(r"\n\\begin\{figure\}\[H\]\n\\centering\n\\includegraphics\{figS_dataset\.pdf\}.*?\\end\{figure\}\n", t, re.S); assert m
t = t[:m.start()] + t[m.end():]; assert "fig:dataset" not in t
open(f, "w").write(t.rstrip("\n") + "\n")

# ---- SI: Section S9 (process) -----------------------------------------------------------------------------------------
f = P + "s09.tex"; t = open(f).read()
t = sub1(t, r"Figure~\ref{fig:processsi} shows the six quantities for the $K(x)$ model and the Langmuir model, and Table~\ref{tab:process} gives the agreement for all models",
         r"Figure~5 of the main text shows the six quantities for the $K(x)$ model and the Langmuir model, and Table~\ref{tab:process} gives the agreement for all models", "s09 cite")
m = re.search(r"\n\\begin\{figure\}\[H\]\n\\centering\n\\includegraphics\{figS_process\.pdf\}.*?\\end\{figure\}\n", t, re.S); assert m
t = t[:m.start()] + t[m.end():]; assert "fig:processsi" not in t
open(f, "w").write(t)

# ---- SI: numbers of the main-text figures that moved by one or two ----------------------------------------------------
f = P + "s05.tex"; t = open(f).read()
t = sub1(t, "Figure~2 of the main text gives the median RMSRE of eight models", "Figure~3 of the main text gives the median RMSRE of eight models", "s05"); open(f, "w").write(t)
f = P + "s08.tex"; t = open(f).read()
t = sub1(t, "Figure~3 of the main text shows the range from 250 to 350~K", "Figure~4 of the main text shows the range from 250 to 350~K", "s08"); open(f, "w").write(t)
print("ok")
