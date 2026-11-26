"""Version 47, third pass over the SI parts: nearly identical structures across the split and the cross-validation over clusters (control A)."""
P = "/home/claude/x/v14/c/si/parts/"
s = open(P + "s04.tex").read(); assert "sec:twins" not in s
TW = r"""
\subsection{Test MOFs with a Nearly Identical Structure in the Training Set}
\label{sec:twins}

The parent groups are formed from the MOFid key, and \V{cl.gsingle} of the 1,633 groups hold one structure. Structures with nearly the same framework can therefore lie on both sides of the split, for example two entries of one framework or isostructural frameworks with different metals. To find them, each test MOF was compared with all training MOFs. A training MOF counts as nearly identical when its pore-limiting diameter and its largest-cavity diameter differ by at most 0.1~\AA{} and its void fraction and its density by at most 2\% from those of the test MOF. By this criterion, \V{nt.G.n} of the \V{sp.testused} test MOFs, in \V{nt.G.g} parent groups, have a nearly identical training MOF; with tolerances of 0.05~\AA{} and 1\%, \V{nt.S.n} have one, and with 0.2~\AA{} and 5\%, \V{nt.W.n}.

Table~\ref{tab:twins} gives the errors with and without these \V{nt.G.n} MOFs. Without them, the $K(x)$ model gives \V{nt.CO2.kn3.no}\% (95\% CI, \V{nt.CO2.kn3.nolo} to \V{nt.CO2.kn3.nohi}), \V{nt.CH4.kn3.no}\% (\V{nt.CH4.kn3.nolo} to \V{nt.CH4.kn3.nohi}), and \V{nt.N2.kn3.no}\% (\V{nt.N2.kn3.nolo} to \V{nt.N2.kn3.nohi}) for \ce{CO2}, \ce{CH4}, and \ce{N2}, the extended $K(x)$ model \V{nt.CO2.ext.no}\%, \V{nt.CH4.ext.no}\%, and \V{nt.N2.ext.no}\%, and the Widom-only model \V{nt.CO2.geow.no}\%, \V{nt.CH4.geow.no}\%, and \V{nt.N2.geow.no}\%. The Langmuir model has no fitted parameter, and its errors do not depend on the subset. With the stricter criterion, the $K(x)$ model gives \V{nt.CO2.kn3.noS}\%, \V{nt.CH4.kn3.noS}\%, and \V{nt.N2.kn3.noS}\% for the \V{nt.S.no} remaining MOFs, and with the looser criterion \V{nt.CO2.kn3.noW}\%, \V{nt.CH4.kn3.noW}\%, and \V{nt.N2.kn3.noW}\% for the \V{nt.W.no} remaining MOFs. At 250 and 350~K, the $K(x)$ model gives \V{nt.CO2.kn3.T250}\% and \V{nt.CO2.kn3.T350}\% (\ce{CO2}), \V{nt.CH4.kn3.T250}\% and \V{nt.CH4.kn3.T350}\% (\ce{CH4}), and \V{nt.N2.kn3.T250}\% and \V{nt.N2.kn3.T350}\% (\ce{N2}) without the \V{nt.G.n} MOFs. The model with structure descriptors and $\KH$ gains the most from nearly identical training structures. Without the \V{nt.G.n} MOFs, its median paired differences to the $K(x)$ model are \V{nt.CO2.kd} (\V{nt.CO2.kdlo} to \V{nt.CO2.kdhi}), \V{nt.CH4.kd} (\V{nt.CH4.kdlo} to \V{nt.CH4.kdhi}), and \V{nt.N2.kd} (\V{nt.N2.kdlo} to \V{nt.N2.kdhi}) percentage points ($K(x)$ model minus descriptor model), so that the CIs still include zero.

\begin{table}[H]
\caption{Median RMSRE of the Isotherms at 298 K for All Test MOFs, without the Test MOFs That Have a Nearly Identical Training MOF, and for These MOFs Alone (\%)\tn{a}}
\label{tab:twins}
\tablestyle\footnotesize\setlength{\tabcolsep}{3.4pt}
\begin{tabular}{l ccc ccc ccc}
\toprule
 & \multicolumn{3}{c}{\ce{CO2}} & \multicolumn{3}{c}{\ce{CH4}} & \multicolumn{3}{c}{\ce{N2}} \\
\cmidrule(lr){2-4}\cmidrule(lr){5-7}\cmidrule(lr){8-10}
Model & All & Without & Alone & All & Without & Alone & All & Without & Alone \\
\midrule
\tabinput{si_tables_v14/twins}
\bottomrule
\end{tabular}
\tablenotes{\tn{a}0.05 to 100~bar; medians over the parent-group means. All: \V{sp.testused} test MOFs in \V{sp.gtestused} parent groups. Without: the \V{nt.G.no} test MOFs, in \V{nt.G.nog} groups, for which no training MOF has a pore-limiting diameter and a largest-cavity diameter within 0.1~\AA{} and a void fraction and a density within 2\%. Alone: the other \V{nt.G.n} test MOFs.}
\end{table}

As a second control, the five-fold cross-validation of Section~\ref{sec:ext} was repeated with folds formed from clusters of structures. A cluster is a connected component of the graph that joins two MOFs when they belong to the same parent group or are nearly identical by the criterion above. The 2,064 MOFs form \V{cl.n} clusters, of which \V{cl.single} hold one structure. With the folds formed from the clusters, no MOF is predicted by a model that was trained on a nearly identical structure. The errors are higher by 0.2 to 0.6 percentage points than with folds formed from the parent groups (Table~\ref{tab:clustercv}): the $K(x)$ model gives \V{cl.CO2.kx}\%, \V{cl.CH4.kx}\%, and \V{cl.N2.kx}\%, and the extended $K(x)$ model \V{cl.CO2.ext}\%, \V{cl.CH4.ext}\%, and \V{cl.N2.ext}\%.

\begin{table}[H]
\caption{Median RMSRE of the Isotherms at 298 K in Five-Fold Cross-Validations with Folds Formed from Parent Groups and from Clusters of Nearly Identical Structures (\%)\tn{a}}
\label{tab:clustercv}
\tablestyle
\begin{tabular}{l ccc}
\toprule
 & \ce{CO2} & \ce{CH4} & \ce{N2} \\
\midrule
\tabinput{si_tables_v14/clustercv}
\bottomrule
\end{tabular}
\tablenotes{\tn{a}2,064 MOFs; 0.05 to 100~bar; medians over the 1,633 parent-group means, so that the two cross-validations are compared on the same statistic. The folds are drawn with a seed of 2025; the last row of each block is the mean over the seeds 2025, 2026, and 2027. Difference: median over the clusters minus median over the parent groups, with the 95\% CI from a paired bootstrap of the parent groups.}
\end{table}
"""
open(P + "s04.tex", "w").write(s.rstrip("\n") + "\n" + TW); print("s04: section on nearly identical structures added")
