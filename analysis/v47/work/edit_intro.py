"""Version 47: abstract and Introduction. Reads /home/claude/x/v46/tex/b1_intro.tex, writes /home/claude/x/v47/tex/b1_intro.tex."""
import re
src = open("/home/claude/x/v46/tex/b1_intro.tex").read()
def sub1(old, new, s):
    assert s.count(old) == 1, (s.count(old), old[:60]); return s.replace(old, new)
i0 = src.index(r"\begin{abstract}"); i1 = src.index(r"\end{abstract}")
ABSTRACT = r"""\begin{abstract}
We report a method (IsoMPD) that predicts the macrostate probability distribution (MPD) of an adsorbed gas in a metal--organic framework (MOF) from two short simulations. One MPD gives the isotherm at any pressure by exact reweighting and, with the macrostate energies, at other temperatures, but its computation by transition-matrix Monte Carlo (TMMC) cost 262 core-hours per MOF for three gases. We write the MPD through $K(N)$, which is proportional to the ratio of successive macrostate probabilities and to the Widom insertion factor at loading $N$. The Henry coefficient from a Widom insertion fixes $K(0)$, the saturation loading from one grand canonical Monte Carlo (GCMC) simulation sets the range over which $K$ falls toward zero, and a regression trained on reference MPDs of 1,653 MOFs supplies the shape in between. For 201 test MOFs, the predicted isotherms between 0.05 and 100~bar have median root-mean-square relative errors of 6.7\% (\ce{CO2}), 4.7\% (\ce{CH4}), and 2.3\% (\ce{N2}) at 298~K relative to the reference MPDs, against 17.6\%, 12.2\%, and 6.4\% for the lattice (Langmuir) form of $K$ (12.7\%, 8.3\%, and 4.9\% with one fitted constant). From 250 to 350~K, the errors are at most 6.7\%, 4.8\%, and 2.5\%. @@ABS_TWIN@@ @@ABS_LEARNER@@ The inputs cost 8.4 core-hours per MOF, 3\% of the cost of TMMC and one quarter of the estimated cost of GCMC at eight pressures and three temperatures; the accuracy of the two routes was not compared. The models are available as a Python package.
"""
src = src[:i0] + ABSTRACT + src[i1:]
src = sub1("This abstract has 268 words", "This abstract has @@ABS_WORDS@@ words", src)
# paragraph order: the machine-learning paragraph before the paragraph on the two simulations
paras = src.split("\n\n")
k_two = [k for k, p in enumerate(paras) if p.startswith("Two simulations of an adsorbate in a framework are less expensive.")]
k_ml = [k for k, p in enumerate(paras) if p.startswith("Machine learning is widely used")]
k_aim = [k for k, p in enumerate(paras) if p.startswith("The aim of this work is to predict the MPD")]
assert len(k_two) == len(k_ml) == len(k_aim) == 1 and k_ml[0] == k_two[0] + 1 and k_aim[0] == k_ml[0] + 1
two = paras[k_two[0]]; mlp = paras[k_ml[0]]
two = sub1("Two simulations of an adsorbate in a framework are less expensive.", "Two simulations of an adsorbate in a framework cost far less than an MPD.", two)
AIM = r"""The aim of this work is to predict the MPD of a MOF from these two simulations. We write the MPD through the function $K(N)$, which is proportional to the ratio of successive macrostate probabilities and to the Widom insertion factor at loading $N$. The Henry coefficient gives $K(0)$ exactly, and $K$ falls toward zero as the loading approaches saturation. A linear decrease of $K$ to zero gives the Langmuir isotherm, so that the Langmuir model is one fixed shape between the two limits. We keep the exact relations between the MPD, the Widom insertion, and the isotherm and fit only the shape of $K$ between the two limits, to reference MPDs of \ce{CO2}, \ce{CH4}, and \ce{N2} that we computed by TMMC for 2,064 MOFs of the Computation-Ready, Experimental (CoRE) MOF 2024 database,\cite{Zhao2025core} of which 1,653 serve for training (Figure~\ref{fig:route}). The mean energies of the macrostates, which set the temperature dependence, are fitted in the same way between the adsorption energy at infinite dilution and the energy per molecule at saturation.

For 201 MOFs outside the training set, we report the errors of the isotherms at 298~K and from 250 to 350~K, the contributions of the inputs, of the target, and of the regression method, the isotherm models fitted for process simulators as an application, and the cost relative to TMMC and to GCMC. The trained models are provided as the package IsoMPD. The MPDs are for single components. Mixture adsorption enters only through the extended Langmuir model that is fitted to their isotherms; multicomponent MPDs\cite{ChenLin2023} are outside the scope of this work. Four numbers from two short simulations, which describe the two ends of the isotherm, determine the rest of it with median errors of 6.7\% (\ce{CO2}), 4.7\% (\ce{CH4}), and 2.3\% (\ce{N2}) at 298~K, and one prediction covers the temperatures from 250 to 350~K."""
paras[k_two[0]] = mlp; paras[k_ml[0]] = two; paras[k_aim[0]] = AIM
src = "\n\n".join(paras)
# process paragraph: one state point per GCMC simulation
src = sub1("A process model therefore needs the adsorption isotherm of each gas over the whole operating range, and not the uptake at one state point, to predict purity, recovery, productivity, and energy use.",
           "A process model therefore needs the adsorption isotherm of each gas over the whole operating range of pressure and temperature, and not the uptake at one state point, to predict purity, recovery, productivity, and energy use.", src)

# references added in version 47 (bibliographic data checked on the web by the lead agent on 23 Nov 2026)
src = sub1(r"and with the mean energies of the macrostates it can be extrapolated to other temperatures.\cite{Witman2018,Siderius2013,ChenLin2023}",
           r"and with the mean energies of the macrostates it can be extrapolated to other temperatures.\cite{Witman2018,Siderius2013,ChenLin2023,Mahynski2021}", src)
src = sub1(r"to predict purity, recovery, productivity, and energy use.\cite{Wang2021,Ward2023,Takakura2024,Henrotin2024,Charalambous2024,Cleeton2022}",
           r"to predict purity, recovery, productivity, and energy use.\cite{Wang2021,Ward2023,Takakura2024,Henrotin2024,Charalambous2024,Cleeton2022} With GCMC, each state point is a separate simulation, and isotherms at further temperatures have also been derived from a reference isotherm with the Clausius--Clapeyron relation.\cite{Moubarak2023}", src)
src = sub1(r"Energy histograms and related energy-based descriptors have improved such predictions.\cite{Bucior2019energy,Li2021,Deng2024,Shi2023}",
           r"Energy histograms and related energy-based descriptors have improved such predictions.\cite{Bucior2019energy,Li2021,Deng2024,Shi2023} For hydrogen, a semi-analytical model gives the uptake at any temperature and pressure from the energy distribution of the adsorption sites, with a Langmuir isotherm at each site.\cite{Gopalan2019} \fillin[M30]{Add the page range of ref~\citenum{Gopalan2019} (\emph{Mol. Phys.} 2019, 117, issue 23--24).}", src)
src = sub1(r"and distinguish the MPD from the spatial adsorbate probability distribution of DOI 10.1039/D6DD00027D}",
           r"and distinguish the MPD from the spatial adsorbate probability distribution of DOI 10.1039/D6DD00027D. A reviewer of version 46 also named Yu, Tang, Chng, and Sholl, \emph{J. Phys. Chem. C} 2023, 127, 19229, which was not checked}", src)
open("/home/claude/x/v47/tex/b1_intro.tex", "w").write(src)
print("intro written;", len(src.split()), "words")
