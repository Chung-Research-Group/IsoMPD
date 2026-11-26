"""Version 77: SI subsection on a third simulated quantity at intermediate loading (pilot of x/v75/work; literal numbers) and one pointer in the main text."""
g = "/home/claude/x/v14/c/si/parts/s05.tex"; s = open(g).read(); a = r"\subsection{Saturation Energy as an Input}"; assert s.count(a) == 1
new = r"""\subsection{A Third Simulated Quantity at Intermediate Loading}
\label{sec:third}

The models of the article take two simulations for each gas. To estimate what a third simulated quantity at intermediate loading would add, GBT with the settings of the article were trained with one further input for each gas, which was taken from the reference MPD of each MOF in place of a new simulation (Table~\ref{tab:third}). The first input is the mean loading at 1~bar and 298~K relative to Henry's law, with a random relative error of 2\%, as for a GCMC simulation at this state. The second input is $\ln K$ at half of the largest loading relative to $\ln K(0)$, with a random error of 0.05, as for one canonical simulation with trial insertions at this loading. The model without a further input has the inputs of the $K(x)$ model of the three gases and no geometric descriptors, so that its errors are close to but not equal to those of the extended $K(x)$ model.

\begin{table}[H]
\caption{Median RMSRE (\%) of the Isotherms with a Third Simulated Quantity of Each Gas as an Additional Input\tn{a}}
\label{tab:third}
\tablestyle
\begin{tabular}{l ccc ccc ccc}
\toprule
 & \multicolumn{3}{c}{Test set} & \multicolumn{3}{c}{Cross-validation} & \multicolumn{3}{c}{Against GCMC} \\
\cmidrule(lr){2-4}\cmidrule(lr){5-7}\cmidrule(lr){8-10}
Inputs & \ce{CO2} & \ce{CH4} & \ce{N2} & \ce{CO2} & \ce{CH4} & \ce{N2} & \ce{CO2} & \ce{CH4} & \ce{N2} \\
\midrule
Inputs of the three gases & 6.7 & 4.7 & 2.4 & 6.5 & 5.0 & 2.3 & 7.2 & 5.7 & 3.2 \\
With the loading at 1~bar & 5.1 & 3.3 & 1.6 & 5.1 & 3.5 & 1.6 & 5.3 & 5.1 & 2.6 \\
With $K$ at half loading & 3.3 & 2.4 & 1.2 & 3.6 & 2.5 & 1.3 & 4.4 & 4.2 & 2.4 \\
\bottomrule
\end{tabular}
\tablenotes{\tn{a}Test set and cross-validation: isotherms at 298~K between 0.05 and 100~bar against the reference MPDs, for the 201 test MOFs and for the 2,064 MOFs (five folds over the clusters, with other folds than in the article). Against GCMC: 20 test MOFs, with the errors of a MOF pooled over 250, 298, and 350~K and the energies of the $K(x)$ model.}
\end{table}

With the loading at 1~bar, the errors in the cross-validation fall from 6.5\%, 5.0\%, and 2.3\% to 5.1\%, 3.5\%, and 1.6\%, and with $K$ at half loading they fall to 3.6\%, 2.5\%, and 1.3\%. Against GCMC for the 20 test MOFs, the errors with $K$ at half loading are 4.4\%, 4.2\%, and 2.4\%, close to those of a fit to GCMC at eight pressures and three temperatures (4.4\%, 3.6\%, and 1.9\%; Section~\ref{sec:gcmc20}). These numbers are upper estimates of the gain. The additional input comes from the same reference MPD against which the errors are measured, and the statistical error and the cost of a short simulation at half loading were not determined.

"""
open(g, "w").write(s.replace(a, new + a))
f = "/home/claude/x/v77/tex/b3_results_b.tex"; t = open(f).read(); b = r"For \ce{CO2}, its advantage appears only from 400 training MOFs upward (Table~\SIref{tab:learning})."; assert t.count(b) == 1
open(f, "w").write(t.replace(b, b + r" A third simulated quantity at intermediate loading would lower the errors further. With $K$ at half of the largest loading as an additional input, taken here from the reference MPDs, the errors in a cross-validation fall to 3.6\%, 2.5\%, and 1.3\% (Section~\SIref{sec:third}); this input was not simulated separately."))
