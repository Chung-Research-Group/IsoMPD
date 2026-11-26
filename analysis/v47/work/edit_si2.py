"""Version 47, second pass over the SI parts: new subsections and tables for the controls B and C."""
P = "/home/claude/x/v14/c/si/parts/"
def insert_before(name, anchor, text, count=1):
    s = open(P + name).read(); assert s.count(anchor) == count, (name, s.count(anchor), anchor[:60]); i = s.index(anchor); open(P + name, "w").write(s[:i] + text + s[i:])
POLY = r"""\subsection{Regression Method and Target}
\label{sec:poly}

The $K(x)$ model uses GBT. To find how much of its accuracy depends on this choice, the same targets, $\ln K(x) - \ln K(0)$ at the 13 nodes, were fitted by ridge regression with a polynomial in the four inputs, $\ln[K(0)/M]$, $\ln(\Nmax/M)$, $\UW$, and $\Usat$; a $\Usat$ that is not defined was replaced by $\UW$. The inputs were standardized, and the regularization strength of each node was chosen from 13 values between $10^{-4}$ and $10^{2}$ by the leave-one-out error on the training MOFs (RidgeCV of scikit-learn). A polynomial of degree two has 15 coefficients per node. Table~\ref{tab:poly} gives the errors. On the test set, the polynomial of degree two gives \V{po.CO2.te}\%, \V{po.CH4.te}\%, and \V{po.N2.te}\%. The median paired differences to the $K(x)$ model are \V{po.CO2.d} (95\% CI, \V{po.CO2.dlo} to \V{po.CO2.dhi}), \V{po.CH4.d} (\V{po.CH4.dlo} to \V{po.CH4.dhi}), and \V{po.N2.d} (\V{po.N2.dlo} to \V{po.N2.dhi}) percentage points, so that the CIs include zero. In the five-fold cross-validation of Section~\ref{sec:ext}, it gives \V{po.CO2.cv}\%, \V{po.CH4.cv}\%, and \V{po.N2.cv}\%, with paired differences of \V{po.CO2.cvd} (\V{po.CO2.cvlo} to \V{po.CO2.cvhi}), \V{po.CH4.cvd} (\V{po.CH4.cvlo} to \V{po.CH4.cvhi}), and \V{po.N2.cvd} (\V{po.N2.cvlo} to \V{po.N2.cvhi}) percentage points: the GBT are the more accurate for \ce{CH4} and \ce{N2}. The polynomial has larger errors in the tail. Its 90th percentiles on the test set are \V{po.CO2.p90}\%, \V{po.CH4.p90}\%, and \V{po.N2.p90}\%, and in the cross-validation the largest error of a \ce{CO2} structure is \V{po.tail.poly}\%, against \V{po.tail.gbt}\% with the GBT, because a polynomial extrapolates steeply outside the range of the training inputs. With the energies per molecule fitted by the same polynomial, the errors at 250 and 350~K are \V{po.CO2.T250}\% and \V{po.CO2.T350}\% for \ce{CO2}, \V{po.CH4.T250}\% and \V{po.CH4.T350}\% for \ce{CH4}, and \V{po.N2.T250}\% and \V{po.N2.T350}\% for \ce{N2} (Table~\ref{tab:temprange} gives those of the $K(x)$ model). With few training MOFs, the polynomial is the more accurate of the two (Table~\ref{tab:polylearn}): 200 training MOFs give \V{po.CO2.n200}\%, \V{po.CH4.n200}\%, and \V{po.N2.n200}\%, against \V{po.CO2.gbt200}\%, \V{po.CH4.gbt200}\%, and \V{po.N2.gbt200}\% for the GBT. The coefficients of the polynomial of degree two are part of the analysis package.

The last row of Table~\ref{tab:poly} is a control for the target. GBT with the inputs of the $K(x)$ model predict $\ln[K(x)/M]$ at the 13 nodes, without the subtraction of $\ln K(0)$, and the node at $x = 0$ keeps the Widom value. The errors are \V{ua.CO2.te}\%, \V{ua.CH4.te}\%, and \V{ua.N2.te}\% on the test set and \V{ua.CO2.cv}\%, \V{ua.CH4.cv}\%, and \V{ua.N2.cv}\% in the cross-validation, where the paired differences to the $K(x)$ model are \V{ua.CO2.cvd} (\V{ua.CO2.cvlo} to \V{ua.CO2.cvhi}), \V{ua.CH4.cvd} (\V{ua.CH4.cvlo} to \V{ua.CH4.cvhi}), and \V{ua.N2.cvd} (\V{ua.N2.cvlo} to \V{ua.N2.cvhi}) percentage points. With the Henry coefficient among the inputs, the subtraction of $\ln K(0)$ thus lowers the errors by 0.1 to 0.2 percentage points; Table~\ref{tab:targetlearner} compares the nodes of $\ln K$ with basis coefficients of $\lnPi$ as the target.

\begin{table}[H]
\caption{Regression Method and Target for the Four Inputs of the $K(x)$ Model: RMSRE of the Isotherms at 298 K (\%)\tn{a}}
\label{tab:poly}
\tablestyle\scriptsize\setlength{\tabcolsep}{2.6pt}
\begin{tabular}{l c ccc ccc ccc}
\toprule
 & & \multicolumn{3}{c}{\ce{CO2}} & \multicolumn{3}{c}{\ce{CH4}} & \multicolumn{3}{c}{\ce{N2}} \\
\cmidrule(lr){3-5}\cmidrule(lr){6-8}\cmidrule(lr){9-11}
Model & Coefficients & Test & 90th & CV & Test & 90th & CV & Test & 90th & CV \\
\midrule
\tabinput{si_tables_v14/poly}
\bottomrule
\end{tabular}
\tablenotes{\tn{a}0.05 to 100~bar. Test: median over the \V{sp.gtestused} parent-group means of the \V{sp.testused} test MOFs, with the 95\% CI, and 90th percentile. CV: five-fold cross-validation over the parent groups of the 2,064 MOFs, median over the 1,633 parent-group means. Coefficients: fitted coefficients per node, with the intercept. \tn{b}300 trees with at most 31 leaves for each node. \tn{c}Inputs of the $K(x)$ model; the node at $x = 0$ keeps the Widom value.}
\end{table}

\begin{table}[H]
\caption{Median RMSRE of the Test MOFs at 298 K for the GBT and for the Polynomial of Degree Two Trained on Subsets of the Training Set (\%)\tn{a}}
\label{tab:polylearn}
\tablestyle
\begin{tabular}{r cc cc cc}
\toprule
Training & \multicolumn{2}{c}{\ce{CO2}} & \multicolumn{2}{c}{\ce{CH4}} & \multicolumn{2}{c}{\ce{N2}} \\
\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}
MOFs & GBT & Polynomial & GBT & Polynomial & GBT & Polynomial \\
\midrule
\tabinput{si_tables_v14/polylearn}
\bottomrule
\end{tabular}
\tablenotes{\tn{a}0.05 to 100~bar, \V{sp.testused} test MOFs. Mean of three random subsets of the training set, the subsets of Table~\ref{tab:learning}; the last row is the whole training set.}
\end{table}

"""
insert_before("s05.tex", "\\subsection{Errors of the Predicted MPDs}", POLY)
MONO = r"""Equation~5 of the main text is the isotherm of the most probable loading where $P^{\ast}_N$ increases with $N$. It does not increase over the whole range for \V{mo.CO2.ref} (\ce{CO2}), \V{mo.CH4.ref} (\ce{CH4}), and \V{mo.N2.ref} (\ce{N2}) of the reference MPDs of the 2,064 MOFs and for \V{mo.CO2.kn3}, \V{mo.CH4.kn3}, and \V{mo.N2.kn3} of the 201 MPDs predicted by the $K(x)$ model (extended $K(x)$ model, \V{mo.CO2.ext}, \V{mo.CH4.ext}, and \V{mo.N2.ext}; Widom-only model, \V{mo.CO2.geow}, \V{mo.CH4.geow}, and \V{mo.N2.geow}). For \V{mo.CO2.kn3.last}, \V{mo.CH4.kn3.last}, and \V{mo.N2.kn3.last} of these MPDs of the $K(x)$ model, the largest increase of $K(N)/(N+1)$ lies above $x = 0.9$, in the last interval between the nodes. The isotherm of the mean loading at 298~K increases with the pressure between 0.05 and 100~bar for every one of these MPDs.

"""
insert_before("s05.tex", "\\subsection{Widom-only Model}", MONO)
TRUNC = r"""Table~\ref{tab:trunc} repeats the errors below 298~K over those pressures alone at which the largest macrostate of the reweighted reference MPD holds less than 1\% of the probability. At 250~K, \V{tw.CO2.excl}\% (\ce{CO2}), \V{tw.CH4.excl}\% (\ce{CH4}), and \V{tw.N2.excl}\% (\ce{N2}) of the pressures of the \V{sp.testused} test MOFs are excluded, and \V{tw.CO2.nall}, \V{tw.CH4.nall}, and \V{tw.N2.nall} of the MOFs lose at least one pressure. The errors of the $K(x)$ model at 250~K are then \V{tw.CO2.b}\%, \V{tw.CH4.b}\%, and \V{tw.N2.b}\%, against \V{tw.CO2.a}\%, \V{tw.CH4.a}\%, and \V{tw.N2.a}\% over all pressures. At the other temperatures between 260 and 350~K, the two values of the $K(x)$ model differ by at most \V{tw.dmax} percentage points, and over the four models and the nine temperatures by at most \V{tw.dall}. The truncation at $\Nmax$ therefore does not lower the errors at low temperature.

\begin{table}[H]
\caption{Median RMSRE of the Isotherms of the Test Set below 298 K over All Pressures and without the Pressures at Which the Largest Macrostate Is Reached (\%)\tn{a}}
\label{tab:trunc}
\tablestyle
\begin{tabular}{l cc cc cc}
\toprule
 & \multicolumn{2}{c}{\ce{CO2}} & \multicolumn{2}{c}{\ce{CH4}} & \multicolumn{2}{c}{\ce{N2}} \\
\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}
Model & All & Without & All & Without & All & Without \\
\midrule
\tabinput{si_tables_v14/trunc}
\bottomrule
\end{tabular}
\tablenotes{\tn{a}Evaluation window from 0.05 to 100~bar, first-order extrapolation, medians over the parent-group means. Without: only the pressures at which the largest macrostate of the reweighted reference MPD holds less than 1\% of the probability; a MOF with fewer than 10 such pressures is left out (two MOFs for \ce{CH4}). Pressures excluded: share of the pressures of the \V{sp.testused} test MOFs, for \ce{CO2}, \ce{CH4}, and \ce{N2}.}
\end{table}

"""
insert_before("s08.tex", "\\begin{table}[H]\n\\caption{Change of the Isotherms of the Reference MPDs of the Test Set by the Second-Order Term (\\%)\\tn{a}}", TRUNC)
print("SI parts: sections for the polynomial, eq 5, and the truncation added")
