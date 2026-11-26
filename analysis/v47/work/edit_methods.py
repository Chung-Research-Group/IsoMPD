"""Version 47: Theory and Methods. Reads /home/claude/x/v46/tex/b4_methods.tex, writes /home/claude/x/v47/tex/b4_methods.tex."""
s = open("/home/claude/x/v46/tex/b4_methods.tex").read()
def sub1(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70]); s = s.replace(old, new)
# eq 1: normalized orientations
sub1(r"is the configuration integral over the positions and orientations $\mathbf{s}^N$ of the $N$ molecules in the cell, with $Z_0 = 1$.",
     r"is the configuration integral over the positions and orientations $\mathbf{s}^N$ of the $N$ molecules in the cell, with the integral over the orientations of a molecule normalized to one and $Z_0 = 1$.")
# eq 5: symbol and condition
sub1(r"""\begin{equation}
P_N = P_0\,\frac{N+1}{K(N)} .
\label{eq:pn}
\end{equation}
This is the isotherm of the most probable loading at $T_0$, written as the pressure at a given loading, the form that canonical simulations with Widom insertions give directly.\cite{Li2023} A model of $K(N)$ is therefore a model of the isotherm.""",
r"""\begin{equation}
P^{\ast}_N = P_0\,\frac{N+1}{K(N)} .
\label{eq:pn}
\end{equation}
Where $P^{\ast}_N$ increases with $N$, this is the isotherm of the most probable loading at $T_0$, written as the pressure at a given loading, the form that canonical simulations with Widom insertions give directly.\cite{Li2023} @@PN_COUNT@@ The isotherms of this work are mean loadings (eq~\ref{eq:loading}). A model of $K(N)$ is therefore a model of the isotherm.""")
# closed forms: N/Ns
sub1(r"the lattice gives $g = \ln(1 - N/N_{\mathrm{s}})$ for every framework: one fixed function of the fractional loading.",
     r"the lattice gives $g = \ln(1 - N/N_{\mathrm{s}})$ for every framework: one fixed function of $N/N_{\mathrm{s}}$.")
# K(x) model paragraph, shortened (details are in Models)
i0 = s.index(r"The $K(x)$ model of this work keeps eqs~\ref{eq:mpd} to \ref{eq:loading}"); i1 = s.index(r"\begin{figure}[H]", i0)
s = s[:i0] + r"""The $K(x)$ model of this work keeps eqs~\ref{eq:mpd} to \ref{eq:loading} and the two ends, $K(0)$ and the largest macrostate, and replaces the fixed function by a regression (Figure~\ref{fig:route}). It has four input quantities: $K(0)$ and the adsorption energy at infinite dilution, $\UW$, from the Widom insertion, and the saturation loading, $\Nsat$, and the energy per molecule at saturation, $\Usat$, from one GCMC simulation at 273~K and 100~bar (the saturation simulation). The regression predicts $g$ at fixed values of the fractional loading $x = N/(\Nmax - 1)$, where $\Nmax = \lfloor 1.1\,\Nsat \rfloor$ is the largest macrostate of the MPD and $K(\Nmax - 1)$ is the last value of $K$, at $x = 1$. Both terms of eq~\ref{eq:g} are intensive. In the limit of a large cell, $g$ at a given $x$ therefore does not depend on the size of the simulation cell, whereas $K(0)$ and $\Nmax$ are proportional to it, and these two quantities enter the regression per mass. The energy per molecule, from which $\varepsilon_N$ follows, is predicted in the same way between its two ends, $\UW$ and $\Usat$. This is an empirical closure. The model is physics-informed in the sense of an inductive bias:\cite{Karniadakis2021} the Henry limit and the range of loadings are imposed through $K(0)$ and $\Nmax$, and only the shape of $K$ between them is fitted. No physical law enters the loss function. Nothing in eqs~\ref{eq:mpd} to \ref{eq:loading} implies that the four quantities determine $g$; the errors for the test set measure to what extent they do.

""" + s[i1:]
# data split: singletons and near-duplicate structures
sub1(r"The groups were split at random 8:1:1 into training, validation, and test sets with 1,653, 205, and 206 structures in 1,633 groups (Figure~\ref{fig:dataset}).",
     r"The groups were split at random 8:1:1 into training, validation, and test sets with 1,653, 205, and 206 structures in 1,633 groups (Figure~\ref{fig:dataset}). Of these groups, 1,512 hold one structure, so that the split is close to a random split of the structures.")
sub1(r"The validation set was used only for the early stopping of the neural networks of Section~\SIref{sec:networks}.",
     r"@@METH_TWIN@@ The validation set was used only for the early stopping of the neural networks of Section~\SIref{sec:networks}.")
# Figure 2 caption
sub1(r"Structures were removed when a validity check failed or when they have open metal sites (5,946) and when $\Nsat$ of a gas is 200 or more, an element has no force-field parameters, or for the reason that note M4 asks for (846); the width of each band is proportional to the number of structures.",
     r"Structures were removed when a validity check failed or when they have open metal sites (5,946), and when $\Nsat$ of a gas is 200 or more or an element has no force-field parameters (846; \fillin[M4]{40 of the 846 by the criterion that the note in the text asks for}); the width of each band is proportional to the number of structures.")
# force field: cell statement once
sub1(r"The simulation cell was a supercell that spans at least twice the LJ cutoff in each direction; $K(0)$ and $\Nmax$ are quantities of this cell and enter the models per mass (see Models).",
     r"The simulation cell was a supercell that spans at least twice the LJ cutoff in each direction.")
# reference MPDs: benchmark MOFs
sub1(r"For the comparison with GCMC, isotherms of the three gases in UiO-66, ZIF-9, ZIF-20, and MFU-5 were computed at 278, 298, and 318~K at 22 pressures from $10^{-5}$ to 100~bar (Section~\SIref{sec:gcmc}).",
     r"For the comparison with GCMC, isotherms of the three gases in UiO-66, ZIF-9, ZIF-20, and MFU-5 were computed at 278, 298, and 318~K at 22 pressures from $10^{-5}$ to 100~bar (Section~\SIref{sec:gcmc}). These four MOFs belong to the training set.")
# Models
sub1(r"MPDs rebuilt from the nodes reproduce the reference isotherms with a median RMSRE of at most 0.5\%.",
     r"MPDs rebuilt from the nodes reproduce the reference isotherms with a median root-mean-square relative error (RMSRE; eq~\ref{eq:rmsre}) of at most 0.5\%.")
sub1(r"$K(0)$ and $\Nmax$ thus enter per mass of the simulation cell, as the Henry coefficient and the largest loading per mass, so that the inputs of a MOF do not depend on its supercell; a $\Usat$ that is not defined is passed as a missing value.",
     r"$K(0)$ and $\Nmax$ thus enter per mass of the simulation cell, as the Henry coefficient and the largest loading per mass, so that the inputs of a MOF do not depend on its supercell. For a cell twice as large, the predicted isotherm changes by a median of 0.3\%, 0.4\%, and 0.3\% (\ce{CO2}, \ce{CH4}, and \ce{N2}), through the number of macrostates alone (Section~\SIref{sec:access}); reference MPDs in larger cells were not computed. A $\Usat$ that is not defined is passed as a missing value.")
sub1(r"The Langmuir model is the lattice form with $N_{\mathrm{s}} = \Nsat$ and an energy of $\UW$ per molecule. The models with structure descriptors predict the nodes from the geometric descriptors, $\Nmax$ per mass, and energy histograms,\cite{Bucior2019energy,Li2021,Deng2024,Shi2023,Zheng2026} with and without $\ln K(0)$ (Section~\SIref{sec:networks}).",
     r"The Langmuir model is the lattice form with $N_{\mathrm{s}} = \Nmax/1.1$, which is within one molecule of $\Nsat$ except where $\Nmax$ was set to 4, and an energy of $\UW$ per molecule. The models with structure descriptors predict the nodes from the geometric descriptors, $\Nmax$ per mass, and energy histograms,\cite{Bucior2019energy,Li2021,Deng2024,Shi2023,Zheng2026} with and without $\ln K(0)$ (Sections~\SIref{sec:models} and \SIref{sec:networks}). @@METH_POLY@@")
# Evaluation
sub1(r"Errors were averaged over the structures of each parent group and summarized over the 172 test groups. CIs are 95\% intervals from 10,000 bootstrap resamples of the groups, paired for differences between models.",
     r"Errors were averaged over the structures of each parent group and summarized over the 172 test groups. Confidence intervals (CIs) are 95\% intervals from 10,000 bootstrap resamples of the groups, paired for differences between models. @@METH_WINDOW@@")
# fits and software: fitted isotherm models; package details moved here from the Results
sub1(r"so that the fits form an extended Langmuir model, in which the loading of component $i$ in a mixture with partial pressures $p_j$ is $q_i = \sum_k q_{\mathrm{s},k}\,b_{k,i}\,p_i/(1 + \sum_j b_{k,j}\,p_j)$.",
     r"so that the fits of the three gases form an extended Langmuir model, in which the loading of component $i$ in a mixture with partial pressures $p_j$ is $q_i = \sum_k q_{\mathrm{s},k}\,b_{k,i}\,p_i/(1 + \sum_j b_{k,j}\,p_j)$. We call the result the fitted isotherm model of a MOF.")
sub1(r"The package IsoMPD contains the three models, the reweighting, the fit, and the export of the parameters; predictions need NumPy only, and a script reproduces the errors of the test set.",
     r"The package IsoMPD contains the three models, the reweighting, the fit, and the export of the parameters; predictions need NumPy only, and a script reproduces the errors of the test set. From the input quantities of a MOF, the package returns the MPD and the isotherms at requested temperatures and pressures, fits the isotherm model, with relative weighting by default, and writes the parameters in the formats of Aspen Adsorption, gPROMS, and MATLAB. The exported files were not tested inside Aspen Adsorption or gPROMS; each file states the equation to which its parameters belong (Section~\SIref{sec:package}). For each prediction, the package reports the distance of the MOF to the training MOFs in the space of the input quantities and the probability of the largest macrostate at each state point.")
open("/home/claude/x/v47/tex/b4_methods.tex", "w").write(s); print("methods written;", len(s.split()), "words")
# second pass (same run): GBT defined in Models; pointer to the two further models
s = open("/home/claude/x/v47/tex/b4_methods.tex").read()
sub1(r"In the $K(x)$ model, one GBT ensemble per node (HistGradientBoostingRegressor of scikit-learn;\cite{Pedregosa2011} 300 iterations, learning rate of 0.05, other settings at their defaults, not tuned)",
     r"In the $K(x)$ model, one ensemble of gradient-boosted regression trees (GBT)\cite{Friedman2001} per node (HistGradientBoostingRegressor of scikit-learn;\cite{Pedregosa2011} 300 iterations, learning rate of 0.05, other settings at their defaults, not tuned)")
sub1(r"Nothing in eqs~\ref{eq:mpd} to \ref{eq:loading} implies that the four quantities determine $g$; the errors for the test set measure to what extent they do.",
     r"Nothing in eqs~\ref{eq:mpd} to \ref{eq:loading} implies that the four quantities determine $g$; the errors for the test set measure to what extent they do. The extended $K(x)$ model and the Widom-only model, which differ from the $K(x)$ model in their inputs, are defined under Models.")
open("/home/claude/x/v47/tex/b4_methods.tex", "w").write(s); print("methods, second pass;", len(s.split()), "words")
# third pass (same run)
s = open("/home/claude/x/v47/tex/b4_methods.tex").read()
sub1(r"from one GCMC simulation at 273~K and 100~bar (the saturation simulation).", r"from one GCMC simulation at 273~K and 100~bar (the saturation simulation; saturation GCMC in the figures).")
sub1(r"Of these groups, 1,512 hold one structure, so that the split is close to a random split of the structures.",
     r"Of these groups, 1,512 hold one structure, among them the 964 structures whose key has no topology or that have no MOFid entry, so that the split is close to a random split of the structures.")
open("/home/claude/x/v47/tex/b4_methods.tex", "w").write(s); print("methods, third pass;", len(s.split()), "words")
