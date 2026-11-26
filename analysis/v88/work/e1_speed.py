"""Version 88: every statement of cost and speed uses the inputs with Widom insertions of 10,000 cycles (3.8 core-hours per MOF). The models of record are unchanged
(inputs from 100,000 cycles); the cost of the inputs as run (8.4 core-hours) is stated once in the Cost section and in the SI. Numbers from cost10k.py, learning_cost.py, and the SI generator."""
T = "/home/claude/x/v88/tex/"; P = "/home/claude/x/v14/c/si/parts/"
def sub(f, pairs):
    s = open(f).read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, a[:70], s.count(a)); s = s.replace(a, b)
    open(f, "w").write(s)
def between(f, a, b, new):
    s = open(f).read(); assert s.count(a) == 1, (f, a[:60]); i = s.index(a); j = s.index(b, i) + len(b); open(f, "w").write(s[:i] + new + s[j:])
R = T + "b3_results_b.tex"
sub(R, [
 ("The inputs of the $K(x)$ model and of the extended $K(x)$ model cost on average 8.4 core-hours, which is 3\\% of the mean cost of the TMMC simulations. Of the 8.4 core-hours, 3.3 are for the saturation simulations and 5.1 for the Widom insertions; the median of the sum is 7.9 core-hours. The Widom-only model needs the 5.1 core-hours of the insertions alone.",
  "The inputs of the $K(x)$ model and of the extended $K(x)$ model cost on average 3.8 core-hours when the Widom insertions have 10,000 cycles, which is 1.5\\% of the mean cost of the TMMC simulations. Of the 3.8 core-hours, 3.3 are for the saturation simulations and 0.5 for the Widom insertions; the median of the sum is 3.3 core-hours. The Widom-only model needs the 0.5 core-hours of the insertions alone."),
 ("The ratio of 3\\% is specific to the protocol used here.", "The ratio of 1.5\\% is specific to the protocol used here."),
 ("A normalization to the slower nodes raises the cost of the inputs and the cost of TMMC by 6\\% to 8\\% each, so that their ratio does not change (Section~\\SIref{sec:cost}).",
  "A normalization to the slower nodes raises the cost of the inputs to 4.2 to 4.5 core-hours and the cost of TMMC by 6\\% to 8\\%, so that the inputs cost 1.5\\% to 1.6\\% of TMMC (Section~\\SIref{sec:cost})."),
 ("This is 3.8 times the cost of the inputs of the two models. The two routes also differ", "This is 8.4 times the cost of the inputs of the two models. The two routes also differ"),
 ("at 3.8 times the cost of their inputs (8.4 times with Widom insertions of 10,000 cycles). GCMC at one temperature with the heat of adsorption from a Widom insertion needs 11 to 16 core-hours per MOF, which is 1.9 to 2.9 times the cost of the inputs of the two models.",
  "at 8.4 times the cost of their inputs. GCMC at one temperature with the heat of adsorption from a Widom insertion needs approximately 11 core-hours per MOF, which is 2.9 times the cost of the inputs of the two models."),
 ("The ratio reaches 5, 10, and 20 at approximately 8,700, 21,000, and 77,000 MOFs and approaches 32 for large $n$ (Figure~\\ref{fig:cost}b). For databases of the size of ToBaCCo (13,512 structures)\\cite{Colon2017} and hMOF (137,953),\\cite{Wilmer2012} the ratio would be 7.2 and 24.",
  "The ratio reaches 5, 10, and 20 at approximately 8,000, 17,000, and 42,000 MOFs and approaches 70 for large $n$ (Figure~\\ref{fig:cost}b). For databases of the size of ToBaCCo (13,512 structures)\\cite{Colon2017} and hMOF (137,953),\\cite{Wilmer2012} the ratio would be 8.0 and 40."),
 ("it would be approximately 28. These ratios hold only", "it would be approximately 51. These ratios hold only"),
 ("With 200 training MOFs, the ratio reaches the same values at 1,200, 2,900, and 11,000 MOFs (Section~\\SIref{sec:learning}). Relative to GCMC at eight pressures and three temperatures, the training cost is recovered after approximately 17,000 MOFs, or 2,300 MOFs with 200 training MOFs.",
  "With 200 training MOFs, the ratio reaches the same values at 1,100, 2,400, and 5,700 MOFs (Section~\\SIref{sec:learning}). Relative to GCMC at eight pressures and three temperatures, the training cost is recovered after approximately 14,000 MOFs, or 1,900 MOFs with 200 training MOFs."),
 ("The prediction with the $K(x)$ model or the extended $K(x)$ model and Widom insertions of 10,000 cycles would cost 3.8 million core-hours", "The prediction with the $K(x)$ model or the extended $K(x)$ model would cost 3.8 million core-hours"),
 ("With the simulation protocols of this work, the inputs of the model cost on average 8.4 core-hours per MOF for the three gases. Widom insertions that are ten times shorter change the errors by approximately 0.1 percentage points or less and lower this cost to 3.8 core-hours, which is 1.5\\%",
  "With Widom insertions of 10,000 cycles, the inputs of the model cost on average 3.8 core-hours per MOF for the three gases, which is 1.5\\%"),
])
# the paragraph on the short insertions: it now gives the basis of the costs and the cost of the inputs as run
between(R, "The Widom insertions, which had 100,000 cycles, can be shortened.", "which is 1.5\\% to 1.6\\% of the cost of TMMC.",
 "The models of this work were trained with inputs from Widom insertions of 100,000 cycles, which cost 5.1 core-hours per MOF, so that the inputs as run cost 8.4 core-hours. The costs given here are those of insertions with 10,000 cycles, with the three gases in one simulation, which were run for all 2,064 MOFs (0.5 core-hours per MOF). "
 "The $K(x)$ and extended $K(x)$ models were trained again with these inputs. In the cross-validation, the errors of the extended $K(x)$ model are then 6.4\\%, 4.8\\%, and 2.3\\%, against 6.4\\%, 4.7\\%, and 2.2\\% with the long insertions, and the median paired differences are at most 0.07 percentage points for both models (Tables~\\SIref{tab:shortwidom} and \\SIref{tab:shortwidomall}). "
 "The cost of the inputs is 12\\% of the estimated cost of GCMC at eight pressures and three temperatures.")
s = open(R).read(); a = "GCMC followed by a fit is the more accurate route for a single MOF, and the predicted MPD is the less costly one."; assert s.count(a) == 1
open(R, "w").write(s.replace(a, "The models were trained with insertions that were ten times longer, and the shorter insertions change the errors by approximately 0.1 percentage points or less. " + a))
# SI cost section
S = P + "s10.tex"
sub(S, [
 ("Table~\\ref{tab:coststage} gives the cost of each kind of simulation for the \\V{w.n} structures, and Table~\\ref{tab:costbench} gives the costs for the benchmark structures.",
  "Table~\\ref{tab:coststage} gives the cost of each kind of simulation for the \\V{w.n} structures, and Table~\\ref{tab:costbench} gives the costs for the benchmark structures. The cost of the inputs in this section and in the main text is that of the saturation simulations and of Widom insertions of 10,000 cycles, with the three gases in one simulation (\\V{c.ws10} core-hours per MOF; Section~\\ref{sec:shortwidom}). The models of this work were trained with inputs from the insertions of 100,000 cycles, with which the inputs cost \\V{c.ws100} core-hours."),
 ("Widom: 100,000 cycles; \\ce{CH4} and \\ce{N2} share one simulation.}", "Widom, 100,000 cycles: \\ce{CH4} and \\ce{N2} share one simulation. \\tn{a}The three gases in one simulation.}"),
 ("$c_{\\mathrm{in}} = \\V{c.ws100}$ core-hours per MOF.", "$c_{\\mathrm{in}} = \\V{c.ws10}$ core-hours per MOF."),
 ("would have cost 413,000 instead of 559,000 core-hours, and with 200 training MOFs 72,000 core-hours.", "would have cost 404,000 instead of 549,000 core-hours, and with 200 training MOFs 62,000 core-hours."),
 ("the $K(x)$ model saves 23 core-hours per MOF, so that the training cost is recovered after approximately 17,000 MOFs with \\V{sp.train} training MOFs and after 2,300 MOFs with 200.", "the $K(x)$ model saves 28 core-hours per MOF, so that the training cost is recovered after approximately 14,000 MOFs with \\V{sp.train} training MOFs and after 1,900 MOFs with 200."),
 ("it saves 2.2 core-hours per MOF, and the training cost is recovered only after approximately 180,000 MOFs, or 25,000 MOFs with 200 training MOFs.", "it saves 6.8 core-hours per MOF, and the training cost is recovered after approximately 58,000 MOFs, or 8,000 MOFs with 200 training MOFs."),
 ("TMMC would cost 3.7 million core-hours and the $K(x)$ route with the training set of this work 0.51 million.", "TMMC would cost 3.6 million core-hours and the $K(x)$ route with the training set of this work 0.45 million."),
 ("unless the training set is reduced to 200 MOFs (0.17 million) or the trained model is reused (0.11 million).", "unless the training set is reduced to 200 MOFs (0.11 million) or the trained model is reused (0.05 million)."),
 ("and the $K(x)$ route with the full training set 1.6 million. GCMC at one temperature would cost 1.5 million core-hours, between the costs of the $K(x)$ route with 200 training MOFs (1.2 million) and with \\V{sp.train}.",
  "and the $K(x)$ route with the full training set 0.92 million. GCMC at one temperature would cost 1.5 million core-hours, more than the $K(x)$ route with 200 training MOFs (0.58 million) and with \\V{sp.train}."),
 ("and 8.9 to 9.1 core-hours for the inputs as run (8.4), so that the ratio of the cost of TMMC to the cost of the inputs stays at 31. With Widom insertions of 10,000 cycles, the inputs cost 4.2 to 4.5 core-hours on this scale (3.8 as measured), which is 1.5\\% to 1.6\\% of the cost of TMMC (1.45\\% as measured).",
  "and 4.2 to 4.5 core-hours for the inputs (3.8), which is 1.5\\% to 1.6\\% of the cost of TMMC (1.45\\% as measured). With the Widom insertions of 100,000 cycles, the inputs cost 8.9 to 9.1 core-hours on this scale (8.4 as measured)."),
])
sub(P + "s05.tex", [("on average 0.51 core-hours per MOF for the three gases, against 5.1 core-hours for the insertions with 100,000 cycles.", "on average 0.51 core-hours per MOF for the three gases, against 5.1 core-hours for the insertions with 100,000 cycles. The costs of the inputs in Section~\\ref{sec:cost} and in the main text are those with the short insertions.")])
print("text edited")
