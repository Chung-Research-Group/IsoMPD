"""Version 63: Scope and Limitations and Conclusions rewritten in short sentences, one point per paragraph."""
import re
p = "/home/claude/x/v63/tex/b3_results_b.tex"; s = open(p).read()
a = s.index(r"\subsection{Scope and Limitations}"); b = s.index(r"\section{Conclusions}"); assert r"\fillin" not in s[a:]
scope = r"""\subsection{Scope and Limitations}

The predictions inherit the limits of the reference MPDs. The reference MPDs were computed with a generic force field and rigid frameworks, for structures without open metal sites and with fewer than 200 molecules per simulation cell at saturation. For \ce{CO2} and \ce{CH4}, the errors of the predictions are approximately four to five times the median difference between the reference MPDs and GCMC (1.5\%). A prediction therefore does not replace the simulation of a selected MOF.

The reference MPDs have limits of their own. First, their agreement with GCMC was tested for four MOFs only, all from the training set. Second, they were assembled from every fourth macrostate. This interval fails for frameworks with a few strong sites per simulation cell, such as MFU-5 for \ce{CO2} (Table~\SIref{tab:gcmc} and Section~\SIref{sec:interval}). Third, they end at $\Nmax = \lfloor 1.1\,\Nsat \rfloor$, so that an isotherm at 250~K needs a check of the largest macrostate above approximately 10~bar (Sections~\SIref{sec:trunc} and \SIref{sec:temp}). Fourth, the TMMC code does not count the insertion trials in which every trial position overlaps. An estimate for the macrostates at which this effect can be detected changes the isotherms at 298~K by at most 1.7\% (Section~\SIref{sec:norm}).

All pressures are fugacities of an ideal-gas reservoir. For \ce{CO2} below 304~K, the upper end of the pressure range lies above the saturation pressure of the bulk fluid.

The models are specific to the adsorbate. When the $K(x)$ model is trained on two of the gases, it predicts the third with 1.3 to 2.2 times the errors of the model trained on that gas (Table~\SIref{tab:transfer}). A new adsorbate therefore needs reference MPDs of its own.

The models were tested on one database only. The distance of a MOF to the training MOFs in the space of the input quantities is a weak indicator of its error (Table~\SIref{tab:domain}). Before the models are applied to another database, TMMC simulations for a random sample of its structures need to be run as a check. The data set was not filtered by pore access (Section~\SIref{sec:access}).

Mixtures are outside this work. The MPDs are for single components, so that mixture adsorption needs a mixing rule, such as the extended Langmuir model used here, or multicomponent MPDs.\cite{ChenLin2023} Inputs from machine-learned interatomic potentials\cite{Yang2022,Goeminne2023,Sriram2026,Li2024graspa} were not tested either. With such a potential, a Widom insertion may be affordable where an isotherm is not.

"""
concl = r"""\section{Conclusions}

IsoMPD predicts the macrostate probability distribution (MPD) of \ce{CO2}, \ce{CH4}, or \ce{N2} in a metal--organic framework (MOF) from two short simulations: a Widom insertion and one grand canonical Monte Carlo (GCMC) simulation at saturation. One predicted MPD gives the isotherms over a range of pressures and temperatures.

The predicted isotherms are close to those of the reference MPDs. In a cross-validation over clusters of related structures, the median errors of the isotherms of the 2,064 MOFs at 298~K, between 0.05 and 100~bar, are 7.9\% for \ce{CO2}, 5.5\% for \ce{CH4}, and 2.5\% for \ce{N2}. A Langmuir model built from the same two simulations has more than twice these errors. For 201 test MOFs without related structures in the training set, the errors stay within 7.4\%, 5.9\%, and 2.9\% from 250 to 350~K. The accuracy comes from the simulated inputs and from a target that is scaled by the two limits of the isotherm. The regression method matters little. Isotherm models fitted to the predicted isotherms reproduce the \ce{CO2} working capacities of the fits to the reference MPDs with median errors of 10\% and 14\%.

With the simulation protocols of this work, the inputs of the model cost on average 8.4 core-hours per MOF for the three gases. This cost is 3\% of that of the transition-matrix Monte Carlo (TMMC) simulations that give the reference MPDs, and one quarter of the estimated cost of GCMC at eight pressures and three temperatures. The TMMC simulations of the 1,470 training MOFs cost 396,000 core-hours.

All errors are relative to the reference MPDs, which agree with GCMC with a median error of 1.5\% for four MOFs between 278 and 318~K. The predictions have not yet been compared with GCMC, and they do not replace the simulation of a selected MOF. The trained models and the fit of the isotherm models are provided in the package IsoMPD.
"""
open(p, "w").write(s[:a] + scope + concl)
sent = lambda t: [x for x in re.split(r"(?<=[.])\s+(?=[A-Z\\$])", re.sub(r"\\cite\{[^}]*\}", "", " ".join(t.split()))) if len(x.split()) > 2]
for name, t in (("scope", scope), ("conclusions", concl)):
    L = [len(x.split()) for x in sent(t)]; print(name, "| words", sum(L), "| sentences", len(L), "| mean words per sentence", round(sum(L) / len(L), 1), "| longest", max(L))
