"""Version 61: Scope and Limitations and Conclusions reduced to the main points."""
import re
p = "/home/claude/x/v61/tex/b3_results_b.tex"; s = open(p).read()
a = s.index(r"\subsection{Scope and Limitations}"); b = s.index(r"\section{Conclusions}")
assert r"\fillin" not in s[a:], "notes in the two sections must be kept by hand"
scope = r"""\subsection{Scope and Limitations}

The predicted MPDs reproduce the reference MPDs and share their limits: a generic force field, rigid frameworks, no structures with open metal sites, and fewer than 200 molecules per simulation cell at saturation. The errors for \ce{CO2} and \ce{CH4} are approximately four to five times the median difference between the reference MPDs and GCMC (1.5\%), so that the predictions do not replace the simulation of a selected MOF.

The reference MPDs were tested against GCMC for four MOFs of the training set. They were assembled from every fourth macrostate, which fails for frameworks with a few strong sites per simulation cell, such as MFU-5 for \ce{CO2} (Table~\SIref{tab:gcmc} and Section~\SIref{sec:interval}). They end at $\Nmax = \lfloor 1.1\,\Nsat \rfloor$, so that an isotherm at 250~K needs a check of the largest macrostate above approximately 10~bar (Sections~\SIref{sec:trunc} and \SIref{sec:temp}). The TMMC code does not count the insertion trials in which every trial position overlaps; an estimate for the macrostates at which the effect can be detected changes the isotherms at 298~K by at most 1.7\% (Section~\SIref{sec:norm}). All pressures are fugacities of an ideal-gas reservoir, and for \ce{CO2} below 304~K the upper end of the pressure range lies above the saturation pressure of the bulk fluid.

The models are specific to the adsorbate and to the kind of structure. Trained on two of the gases, the $K(x)$ model predicts the third with 1.3 to 2.2 times the errors of the model trained on that gas, so that a new adsorbate needs reference MPDs of its own (Table~\SIref{tab:transfer}). The transfer to another database was not tested, and the distance of a MOF to the training MOFs in the space of the input quantities is a weak indicator of its error (Table~\SIref{tab:domain}); TMMC for a random sample of the new structures is the check before such use. The data set was not filtered by pore access (Section~\SIref{sec:access}).

The MPDs are for single components, so that mixture adsorption needs a mixing rule, such as the extended Langmuir model used here, or multicomponent MPDs.\cite{ChenLin2023} The models were not tested with inputs from machine-learned interatomic potentials,\cite{Yang2022,Goeminne2023,Sriram2026,Li2024graspa} with which a Widom insertion may be affordable where an isotherm is not.

"""
concl = r"""\section{Conclusions}

Four quantities from two short simulations, which describe the two limits of the isotherm, predict the macrostate probability distribution (MPD) of \ce{CO2}, \ce{CH4}, or \ce{N2} in a metal--organic framework (MOF) closely enough that one prediction gives the isotherms over a range of pressures and temperatures. In a cross-validation over clusters of related structures, the median errors of the isotherms of the 2,064 MOFs between 0.05 and 100~bar at 298~K are 7.9\% (\ce{CO2}), 5.5\% (\ce{CH4}), and 2.5\% (\ce{N2}), less than half of those of the Langmuir model with the same limits. For 201 test MOFs without related structures in the training set, the errors stay within 7.4\%, 5.9\%, and 2.9\% from 250 to 350~K. The accuracy comes from the simulated inputs and from a target that is scaled by the two limits, and little from the regression method. Isotherm models fitted to the predicted isotherms reproduce the \ce{CO2} working capacities of the models fitted to the reference MPDs with median errors of 10\% and 14\%.

The errors are relative to the reference MPDs, which agree with grand canonical Monte Carlo (GCMC) simulations with a median error of 1.5\% for four MOFs between 278 and 318~K. The predictions have not yet been compared with GCMC, and they do not replace the simulation of a selected MOF. With the simulation protocols of this work, the inputs of the model cost on average 8.4 core-hours per MOF for the three gases, which is 3\% of the cost of transition-matrix Monte Carlo (TMMC) and one quarter of the estimated cost of GCMC at eight pressures and three temperatures; the TMMC simulations of the 1,470 training MOFs cost 396,000 core-hours. The trained models and the fit of the isotherm models are provided in the package IsoMPD.
"""
tail = s[b:]; rest = tail[tail.index("\n\n", tail.index("provided in the package IsoMPD.")):] if "\n\n" in tail[tail.index("provided in the package IsoMPD."):] else ""
print("text after the Conclusions kept:", repr(rest[:80]))
open(p, "w").write(s[:a] + scope + concl.rstrip("\n") + (rest if rest.strip() else "\n"))
w = lambda t: len(re.sub(r"\\cite\{[^}]*\}", "", t).split()); print("words: scope", w(scope), "| conclusions", w(concl))
