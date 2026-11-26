"""Version 87: (1) Widom insertions of 10,000 cycles for all 2,064 MOFs, with the K(x) and extended K(x) models trained again (retrain10k_<gas>.csv): Cost section, abstract,
Conclusions, SI Section on the short insertions with a new table (literal numbers). (2) Processors and the effect of a normalization of the CPU times (cpu_check.py, node_speed.py):
Cost section, SI cost section, note Z1 shortened. (3) Note P2: the process evaluation keeps the isotherm tables IsoData_v48 (decision of the author); the numbers of the earlier, isothermal runs removed."""
T = "/home/claude/x/v87/tex/"; P = "/home/claude/x/v14/c/si/parts/"
def sub(f, pairs):
    s = open(f).read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, a[:60], s.count(a)); s = s.replace(a, b)
    open(f, "w").write(s)
def between(f, a, b, new):
    s = open(f).read(); i = s.index(a); j = s.index(b, i) + len(b); assert s.count(a) == 1; open(f, "w").write(s[:i] + new + s[j:])
sub(T + "b1_intro.tex", [("are shortened to 10,000 cycles, which does not change the errors.", "are shortened to 10,000 cycles, which changes the errors by approximately 0.1 percentage points or less.")])
R = T + "b3_results_b.tex"
between(R, "The costs are CPU times from a cluster with nodes of different speed, which were not normalized.", "hold for all structures (checked for ZIF-20).}",
 r"The costs are CPU times that were not normalized for the processor. Part of the simulations ran on faster nodes: 62\% of the CPU time of the saturation simulations, 25\% of that of TMMC, and none of that of the Widom insertions. "
 r"Like simulations of the four benchmark MOFs took 1.2 to 1.3 times longer on the slower nodes. A normalization to the slower nodes raises the cost of the inputs and the cost of TMMC by 6\% to 8\% each, so that their ratio does not change (Section~\SIref{sec:cost}). "
 r"\fillin[Z1]{The processor models of nodes SG09, SG15, and SG16 are pending (Section~\SIref{sec:cost}). The run table confirms that the benchmark runs at 298~K of \ce{CO2} and \ce{CH4} in UiO-66 and in ZIF-9 used RASPA 2.0.47, as those of ZIF-20 did. "
 r"Still to confirm: the definitions of $\Usat$ and of the macrostate energies in Sections~\SIref{sec:sim} and \SIref{sec:assembly} hold for all structures (checked for ZIF-20).}")
sub(R, [
 ("Insertions with 10,000 cycles were tested for the test MOFs, with the three gases in one simulation. They give the same errors for the three models (median paired differences of at most 0.02 percentage points) and cost 0.5 instead of 5.3 core-hours per MOF (Table~\\SIref{tab:shortwidom}).",
  "Insertions with 10,000 cycles, with the three gases in one simulation, were run for all 2,064 MOFs, and the $K(x)$ and extended $K(x)$ models were trained again with these inputs. In the cross-validation, the errors of the extended $K(x)$ model are then 6.4\\%, 4.8\\%, and 2.3\\%, against 6.4\\%, 4.7\\%, and 2.2\\% with the long insertions, and the median paired differences are at most 0.07 percentage points for both models (Tables~\\SIref{tab:shortwidom} and \\SIref{tab:shortwidomall}). The short insertions cost 0.5 instead of 5.1 core-hours per MOF."),
 ("This cost is 1.5\\% of the mean cost of the TMMC simulations and 12\\% of the estimated cost of GCMC at eight pressures and three temperatures.",
  "This cost is 1.5\\% of the mean cost of the TMMC simulations and 12\\% of the estimated cost of GCMC at eight pressures and three temperatures. On the scale of the slower nodes, the inputs cost 4.2 to 4.5 core-hours, which is 1.5\\% to 1.6\\% of the cost of TMMC."),
 ("Widom insertions that are ten times shorter give the same errors and lower this cost to 3.8 core-hours,", "Widom insertions that are ten times shorter change the errors by approximately 0.1 percentage points or less and lower this cost to 3.8 core-hours,"),
 ("The isotherm files must come from the models of this version, which were trained without the structures related to the test MOFs (files IsoData\\_v48); the files sent earlier came from earlier models. The earlier predictor gave 64\\%, 0.52, and 21\\%. Report the result here whatever it shows.}",
  "The isotherm files come from the models of this article, which were trained with the inputs from Widom insertions of 100,000 cycles (files IsoData\\_v48); state this with the result. The process model is non-isothermal; the operating points of the earlier, isothermal optimization are starting points only. Report the result here whatever it shows.}"),
])
# SI, short insertions
s5 = P + "s05.tex"; s = open(s5).read(); a = "\\subsection{Transfer between Adsorbates}"; assert s.count(a) == 1
new = r"""The insertions with 10,000 cycles were then run for all 2,064 MOFs, and the $K(x)$ and extended $K(x)$ models were trained again with $K(0)$ and $\UW$ from these insertions for every structure. The reference MPDs were not changed; their first step uses the Henry coefficient from 100,000 cycles. Between the two sets of insertions, $\ln K(0)$ differs by medians of 0.007 (\ce{CO2}), 0.004 (\ce{CH4}), and 0.003 (\ce{N2}), and by more than 0.5 for four MOFs (\ce{CO2}). Table~\ref{tab:shortwidomall} gives the errors in the five-fold cross-validation over clusters and for the test MOFs. The median paired differences are at most 0.07 percentage points, and their CIs include zero except for \ce{N2} in the cross-validation. The medians of the test MOFs move by up to 0.5 percentage points between the two sets of models, which is within their CIs. The 2,064 simulations cost 1,058 core-hours, on average 0.51 core-hours per MOF for the three gases, against 5.1 core-hours for the insertions with 100,000 cycles.

\begin{table}[H]
\caption{Median RMSRE (\%) with Models Trained on Inputs from Widom Insertions of 100,000 and of 10,000 Cycles\tn{a}}
\label{tab:shortwidomall}
\tablestyle
\begin{tabular}{l l c c c}
\toprule
Model & Cycles & \ce{CO2} & \ce{CH4} & \ce{N2} \\
\midrule
\multicolumn{5}{l}{Five-fold cross-validation over clusters (2,064 MOFs)} \\
$K(x)$ model & 100,000 & \cv{7.9} & \cv{5.5} & \cv{2.5} \\
 & 10,000 & \cv{8.2} & \cv{5.7} & \cv{2.6} \\
 & Difference\tn{b} & \ci{0.00}{$-$0.07}{0.06} & \ci{0.02}{$-$0.02}{0.09} & \ci{0.04}{0.01}{0.07} \\
\addlinespace
Extended $K(x)$ model & 100,000 & \cv{6.4} & \cv{4.7} & \cv{2.2} \\
 & 10,000 & \cv{6.4} & \cv{4.8} & \cv{2.3} \\
 & Difference\tn{b} & \ci{0.03}{$-$0.03}{0.11} & \ci{0.03}{$-$0.01}{0.06} & \ci{0.07}{0.05}{0.10} \\
\addlinespace
\multicolumn{5}{l}{Test MOFs (training on 1,470 MOFs)} \\
$K(x)$ model & 100,000 & \cv{7.4} & \cv{5.5} & \cv{2.5} \\
 & 10,000 & \cv{6.9} & \cv{5.6} & \cv{2.6} \\
 & Difference\tn{b} & \ci{$-$0.02}{$-$0.15}{0.15} & \ci{$-$0.04}{$-$0.19}{0.08} & \ci{0.08}{$-$0.03}{0.18} \\
\addlinespace
Extended $K(x)$ model & 100,000 & \cv{5.8} & \cv{4.4} & \cv{2.3} \\
 & 10,000 & \cv{5.8} & \cv{4.9} & \cv{2.2} \\
 & Difference\tn{b} & \ci{0.07}{$-$0.07}{0.30} & \ci{0.05}{$-$0.05}{0.14} & \ci{0.08}{$-$0.02}{0.12} \\
\bottomrule
\end{tabular}
\tablenotes{\tn{a}298~K, medians over cluster means. Inputs of all structures, in training and in prediction, from the insertions with the stated number of cycles. \tn{b}Median paired difference in percentage points (10,000 minus 100,000 cycles), with the 95\% CI.}
\end{table}

"""
open(s5, "w").write(s.replace(a, new + a))
sub(s5, [("The Widom insertions of the data set had 100,000 cycles. To test shorter insertions, the insertions were repeated with 10,000 cycles for the test MOFs, with the three gases in one simulation.",
          "The Widom insertions of the data set had 100,000 cycles. To test shorter insertions, the insertions were repeated with 10,000 cycles, with the three gases in one simulation, first for the test MOFs.")])
# SI, cost section: processors
between(P + "s10.tex", "The simulations ran on a cluster whose nodes differ in speed and with two versions of RASPA", "The costs were not normalized to one node type.",
 r"The simulations ran with two versions of RASPA (Section~\ref{sec:sim}) on nodes with different processors: Intel Xeon E5-2650 v4, Xeon Silver 4116, and Xeon Silver 4214 on nodes SG01 to SG10, and AMD EPYC 7662 on nodes SG12 to SG14. \fillin[Z1]{Add the processor models of nodes SG09, SG15, and SG16.} "
 r"The costs are measured CPU times and were not normalized. Neighboring macrostates of one MOF that ran on different nodes give the relative speed within SG01 to SG10: the CPU time on the Xeon Silver 4116 is 1.00 times and that on the Xeon Silver 4214 is 0.89 times the CPU time on the Xeon E5-2650 v4. "
 r"No such pairs link these nodes with SG12 to SG16. For the four benchmark structures, GCMC simulations of the same kind (saturation simulations and benchmark simulations at 278~K and 100~bar) took 1.2 to 1.3 times as long on SG01 to SG10 as on SG12 to SG16. "
 r"Nodes SG12 to SG16 carried 62\% of the CPU time of the saturation simulations, 25\% of that of the TMMC simulations, and none of that of the Widom insertions. "
 r"With a factor of 1.2 to 1.3, the costs on the scale of the Xeon E5-2650 v4 are 277 to 284 core-hours for TMMC (262 as measured), 3.7 to 3.9 core-hours for the saturation simulations (3.3), and 8.9 to 9.1 core-hours for the inputs as run (8.4), so that the ratio of the cost of TMMC to the cost of the inputs stays at 31. "
 r"With Widom insertions of 10,000 cycles, the inputs cost 4.2 to 4.5 core-hours on this scale (3.8 as measured), which is 1.5\% to 1.6\% of the cost of TMMC (1.45\% as measured).")
print("edited")
