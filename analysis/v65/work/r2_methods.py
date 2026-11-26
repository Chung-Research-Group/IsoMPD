"""Version 65: Theory and Methods rewritten after the style guide (shorter sentences, one point per paragraph). Equations, numbers, citations, the figure, and the author notes are those of version 64;
one sentence on the GCMC simulations of the 20 test MOFs is new."""
import re
old = open("/home/claude/x/v64/tex/b4_methods.tex").read()
def note(lab):
    j = old.index(r"\fillin[%s]" % lab); k = old.index("]{", j) + 2; d = 1
    while d: d += {"{": 1, "}": -1}.get(old[k], 0); k += 1
    return old[j:k]
def eqn(lab):
    j = old.index(r"\label{eq:%s}" % lab); a = old.rindex(r"\begin{equation}", 0, j); b = old.index(r"\end{equation}", j) + len(r"\end{equation}"); return old[a:b]
fig = old[old.index(r"\begin{figure}[H]"):old.index(r"\end{figure}") + len(r"\end{figure}")]
new = r"""\section{Theory and Methods}

\subsection{MPD, Insertion Factor, and Isotherm}

The relations between the MPD, the insertion factor, and the isotherm (eqs~\ref{eq:mpd} to \ref{eq:pn}) are exact for a rigid framework in contact with an ideal-gas reservoir. The temperature dependence is a first-order expansion (last term of eq~\ref{eq:reweight}). Assumptions about the adsorbed phase enter only through the closure at the end of this section.

\paragraph{MPD.} Consider a rigid framework in a simulation cell of volume $V$ in contact with a gas reservoir at temperature $T$ and pressure $P$. A macrostate is the set of all configurations with the same number of adsorbed molecules $N$ in the cell. The MPD, $\Pi_N(T,P)$, is the probability of macrostate $N$ in the grand canonical ensemble. For rigid adsorbate molecules,\cite{Frenkel2002}
@mpd@
where $\beta = 1/k_{\mathrm{B}}T$, $\Xi$ normalizes the distribution, and $Z_N$ is the configuration integral over the positions and orientations $\mathbf{s}^N$ of the $N$ molecules in the cell. The integral over the orientations of a molecule is normalized to one, and $Z_0 = 1$. The potential energy $\mathcal{U}$ contains the interactions of the molecules with the framework and with each other.

The MPD was computed once for each gas and framework, at the reference state $T_0 = 298$~K and $P_0 = 0.1$~bar, for $N = 0$ to a largest macrostate $\Nmax$. Unless another state is given, $\Pi(N)$ and the function $K(N)$ defined below are those of the reference state.

\paragraph{The function $K(N)$.} The ratio of successive probabilities at a state $(T,P)$ defines
@K@
The last equality is the test-particle relation of Widom.\cite{Widom1963,Frenkel2002} Here $\Delta\mathcal{U}$ is the interaction energy of one additional molecule with the framework and with the $N$ adsorbed molecules when this molecule is placed at a random position and with a random orientation in the cell. The average runs over these insertions and over the canonical ensemble of the $N$ molecules. $K(N)$ is therefore the Widom insertion factor at loading $N$, multiplied by the number of ideal-gas molecules that the volume $V$ holds at the reservoir pressure, $\beta P V$. In terms of the excess chemical potential of the adsorbed phase at loading $N$, $\mu^{\mathrm{ex}}(N) = -k_{\mathrm{B}}T\ln\langle \mathrm{e}^{-\beta\,\Delta\mathcal{U}}\rangle_N$, eq~\ref{eq:K} reads $\ln K(N) = \ln(\beta P V) - \beta\mu^{\mathrm{ex}}(N)$.

Four results follow from eq~\ref{eq:K}. First, $K$ determines the MPD,
@fromK@
with $\lnPi(0)$ set by normalization. Second, the Henry coefficient fixes $K(0)$. At $N = 0$, the average in eq~\ref{eq:K} is that of a Widom insertion in the empty framework, which defines the Henry coefficient, so that
@K0@
where $\KH$ is the Henry coefficient in mol/(kg\,Pa), $P_0$ is in Pa, and $M$ is the mass of the framework atoms in one mole of simulation cells in kg/mol (the cell mass). $K(0)$ is the loading that Henry's law gives at the reference state. Third, $K(N)$ is proportional to $P$ and depends on the pressure in no other way, so that the MPD at one pressure gives the MPD at every pressure. Fourth, macrostates $N$ and $N+1$ are equally probable at the pressure
@pn@
Where $P^{\ast}_N$ increases with $N$, eq~\ref{eq:pn} is the isotherm of the most probable loading at $T_0$, written as the pressure at a given loading. Canonical simulations with Widom insertions give this form directly.\cite{Li2023} $P^{\ast}_N$ increases with $N$ over the whole range for all but 59 (\ce{CO2}), 11 (\ce{CH4}), and 1 (\ce{N2}) of the reference MPDs of the 2,064 MOFs (Section~\SIref{sec:mpderr}).

The isotherms of this work are instead the mean loadings of the MPD (eq~\ref{eq:loading}). Because $K$ determines the MPD at every pressure, a model of $K(N)$ is a model of the isotherm. The Henry coefficient fixes the first value, $K(0)$, and $K$ falls steeply as the loading approaches saturation.

\paragraph{Reweighting to other states.} The MPD at another state $(T,P)$ is obtained from that at the reference state by reweighting,\cite{Witman2018,Mahynski2017}
@reweight@
where $\varepsilon_N = \langle\mathcal{U}\rangle_N/k_{\mathrm{B}}$ is the mean potential energy of the configurations in macrostate $N$, in kelvin, and the tilde marks a distribution that is not yet normalized. The second and third terms on the right follow from the factor $(\beta P)^N$ in eq~\ref{eq:mpd} and are exact. Each of the $N$ adsorbed molecules contributes a factor $P/P_0$ and a factor $T_0/T$. A change of pressure at $T_0$ therefore needs the MPD only.

The last term is the first-order term of the expansion of $\ln Z_N$ in $1/T - 1/T_0$, which follows from $\partial\ln Z_N/\partial\beta = -\langle\mathcal{U}\rangle_N$. Only this term needs the macrostate energies. Equation~\ref{eq:reweight} as written is the first-order form. The second-order term is $\tfrac{1}{2}\sigma_N^2\,(1/T - 1/T_0)^2$, where $\sigma_N^2$ is the variance of the potential energy in macrostate $N$ in K$^2$. This term sets the temperature range over which the first-order form suffices, and eq~\ref{eq:reweight} with this term added is the second-order form.

The loading at $(T,P)$ is the mean of the reweighted distribution,
@loading@
which was converted to the uptake $q$ in mol/kg with the cell mass. Figure~\SIref{fig:concept} shows the two operations, reweighting and averaging. Increasing the pressure tilts $\lnPi(N)$ and moves the peak of $\Pi(N)$ to higher $N$, and the mean of each distribution is one point of the isotherm. The isotherm is valid only at pressures at which the reweighted distribution has no appreciable weight at $\Nmax$, because macrostates above $\Nmax$ were not sampled.

\paragraph{Closed forms and the empirical closure.} The relations above do not give $K(N)$ for $N > 0$, which depends on the interactions between the adsorbed molecules and on the heterogeneity of the sites. It must be simulated, as described below, or modeled. Classical isotherm models correspond to closed forms of $K(N)$. If the adsorbed molecules did not interact with each other, $K(N)$ would equal $K(0)$ for all $N$, $\Pi(N)$ would be a Poisson distribution, and Henry's law would hold at all pressures. For a lattice of $N_{\mathrm{s}}$ equal and independent sites, $K(N) = K(0)\,(1 - N/N_{\mathrm{s}})$ (the Langmuir form), $\Pi(N)$ is a binomial distribution, and its mean is the Langmuir isotherm.\cite{Hill1960} The statistical model of Ruthven for zeolite cages\cite{Ruthven1971} adds a free-volume factor for the volume of the adsorbed molecules (Section~\SIref{sec:models}).

The quantity that the regression predicts is the function
@g@
the negative of the change of the excess chemical potential with loading, in units of the thermal energy. The Langmuir form gives $g = \ln(1 - N/N_{\mathrm{s}})$ for every framework, which is one fixed function of $N/N_{\mathrm{s}}$. The free-volume form gives another fixed function. Deviations of $g$ from the Langmuir form reflect the heterogeneity of the sites and the interactions between the adsorbed molecules.

The $K(x)$ model of this work keeps eqs~\ref{eq:mpd} to \ref{eq:loading} and the two ends, $K(0)$ and the largest macrostate, and replaces the fixed function by a regression (Figure~\ref{fig:route}). It has four input quantities. The Widom insertion gives $K(0)$ and the adsorption energy at infinite dilution, $\UW$. One GCMC simulation at 273~K and 100~bar (the saturation simulation; saturation GCMC in the figures) gives the saturation loading, $\Nsat$, and the energy per molecule at saturation, $\Usat$.

A regression by gradient-boosted regression trees (GBT)\cite{Friedman2001} predicts $g$ at fixed values of the fractional loading $x = N/(\Nmax - 1)$. Here $\Nmax = \lfloor 1.1\,\Nsat \rfloor$ is the largest macrostate of the MPD, and $K(\Nmax - 1)$ is the last value of $K$, at $x = 1$. The two excess chemical potentials of eq~\ref{eq:g} are intensive. In the limit of a large cell, $g$ at a given $x$ therefore does not depend on the size of the simulation cell. The two quantities $K(0)$ and $\Nmax$ are proportional to this size and enter the regression per mass. The energy per molecule, from which $\varepsilon_N$ follows, is predicted in the same way between its two ends, $\UW$ and $\Usat$.

This regression is an empirical closure. The model is physics-informed in the sense of an inductive bias.\cite{Karniadakis2021} The Henry limit and the range of loadings are imposed through $K(0)$ and $\Nmax$, and only the shape of $K$ between them is fitted. No physical law enters the loss function. Nothing in eqs~\ref{eq:mpd} to \ref{eq:loading} implies that the four quantities determine $g$; the errors for the test set measure to what extent they do. The extended $K(x)$ model and the Widom-only model, which differ from the $K(x)$ model in their inputs, are defined under Models.

\subsection{Structures and Data Split}

Structures were taken from the 8,856 all-solvent-removed entries of the CoRE MOF 2024 database.\cite{Zhao2025core} Structures that failed one of four published validity checks\cite{Zhao2025clf,Jin2025,Gibaldi2025,ChenManz2020} or that have open metal sites, which generic force fields describe poorly,\cite{LiuS2024,Leem2023} were removed, which left 2,910 @M4@. Structures were then removed when $\Nsat \geq 200$ molecules per simulation cell for any gas, to limit the number of macrostates. Structures in which $\Nmax$ of \ce{CO2} is below 4, that is, whose simulation cell takes up fewer than four \ce{CO2} molecules at saturation, were removed as well. These two criteria left 2,095 structures. Of these, 31 contain bromine, for which the force-field file has no parameters, and were removed. The data set has 2,064 structures.

Closely related structures were joined into clusters, so that no structure is predicted by a model that was trained on a related structure. Two structures were linked when they belong to the same parent group, which is defined by the metal composition, the linker composition, and the topology of their MOFid\cite{Bucior2019mofid} entries. Two structures were also linked when their pore-limiting diameters and their largest-cavity diameters agree within 0.1~\AA{} and their void fractions and their densities agree within 2\%. The clusters are the sets of structures connected by these links. The 2,064 structures form 1,315 clusters, of which 1,072 hold one structure (Section~\SIref{sec:twins}).

The accuracy was measured in two ways. In the five-fold cross-validation, the clusters were divided at random into five folds, and every structure was predicted by models that were trained on the four folds that do not contain its cluster. For the second measure, the structures were divided into a training set, a validation set, and a test set of 206 structures (Figure~\ref{fig:dataset}). The 183 training and 23 validation structures that share a cluster with a test structure were not used, which left 1,470 training and 182 validation structures. Five test MOFs were excluded because a structure outside the test set has the same density, unit-cell mass, and empty-framework energy. This left 201 test MOFs in 165 clusters (Section~\SIref{sec:data}). The validation set was not used by the models of this work.

@FIG@

\subsection{Force Field and Simulations}

Interactions were modeled with Lennard-Jones (LJ) and Coulomb potentials. Framework LJ parameters were taken from DREIDING\cite{Mayo1990} and from the universal force field,\cite{Rappe1992} and framework charges were the PACMAN charges supplied with the database.\cite{Zhao2024pacman} \ce{CO2} was described by the TraPPE model.\cite{Potoff2001} \ce{N2} was a rigid three-site model with the LJ parameters of TraPPE\cite{Potoff2001} and point charges of $-0.4048\,e$ on the atoms and $+0.8096\,e$ at the center of mass. \ce{CH4} was a single LJ site\cite{Dubbeldam2004} (Tables~\SIref{tab:ff} and \SIref{tab:ffframework}).

LJ interactions were truncated at 10~\AA{} with tail corrections, Coulomb interactions were computed by Ewald summation, and the frameworks were rigid. The simulation cell was a supercell that spans at least twice the LJ cutoff in each direction. All simulations used RASPA~2;\cite{Dubbeldam2016} the TMMC simulations used the modified version of Mazur et al.\cite{Mazur2024} The fugacity coefficient was set to one, so that all pressures are fugacities, and all loadings are absolute.

For each gas and structure, a GCMC simulation at 273~K and 100~bar (10,000 initialization and 20,000 production cycles) gave the saturation loading $\Nsat$ in molecules per simulation cell, which is defined here as the loading at this state. The same simulation gave the energy per molecule at saturation, $\Usat$, in kelvin. $\Usat$ is not defined when the cell holds fewer than one molecule on average (56 structures for \ce{CH4} and 32 for \ce{N2}). A Widom insertion at 298~K (100,000 cycles) gave $\KH$ and the adsorption energy at infinite dilution, $\UW$, in kelvin. The statistical uncertainty of $\KH$ has a median of 0.3\% to 0.8\% and is above 10\% for 67 of the 2,064 structures for \ce{CO2} (Table~\SIref{tab:widom}).

\subsection{Reference MPDs}

The MPD of each gas and structure was computed at the reference state for $N = 0$ to $\Nmax = \lfloor 1.1\,\Nsat \rfloor$, with $\Nmax$ set to 4 where this value is smaller. The method was TMMC with a window of one macrostate, which is also called the NVT+W method\cite{Witman2018} or single-macrostate TMMC.\cite{Hatch2023} Each simulation is a canonical simulation at one $N$ (100,000 initialization and 100,000 production cycles) in which insertions and deletions of one molecule are attempted but never carried out. With the mean acceptance probabilities of these trials, $a_{\mathrm{ins}}(N)$ and $a_{\mathrm{del}}(N)$, detailed balance gives
@db@
Simulations were run at every fourth macrostate, approximately 119,000 in all. Equation~\ref{eq:db} needs the insertion probability at $N$ and the deletion probability at $N + 1$, and the two are not both available when only every fourth macrostate is simulated. The product $(N+1)\,a_{\mathrm{ins}}(N)$ was therefore interpolated log-linearly between the sampled macrostates, and $K(0)$ was taken from the Widom insertion (eq~\ref{eq:K0}). Between the resulting values, $\ln K$ was interpolated linearly in $N$ (Section~\SIref{sec:assembly}). The macrostate energy $\varepsilon_N$ and its variance are the mean and the variance of the potential energy over the production cycles, interpolated linearly in $N$.

The reference MPDs were compared with GCMC for two sets of MOFs. Isotherms of the three gases in UiO-66, ZIF-9, ZIF-20, and MFU-5, which belong to the training set, were computed at 278, 298, and 318~K at 22 pressures from $10^{-5}$ to 100~bar (Section~\SIref{sec:gcmc}). Isotherms of 20 test MOFs were computed at 250, 298, and 350~K at eight pressures from 0.05 to 100~bar (Section~\SIref{sec:gcmc20}).

\subsection{Models}

Each reference MPD is represented by $\ln K$ at 14 fractional loadings (nodes), $x = 0$, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, \ldots, 0.9, and 1, between which $\ln K$ is interpolated linearly in $N$. MPDs rebuilt from the nodes reproduce the reference isotherms with a median root-mean-square relative error (RMSRE; eq~\ref{eq:rmsre}) of at most 0.5\%.

In the $K(x)$ model, one GBT ensemble per node predicts $\ln K(x) - \ln K(0)$ from $\ln[K(0)/M]$, $\ln(\Nmax/M)$, their difference, $\UW$, and $\Usat$. $K(0)$ and $\Nmax$ thus enter per mass of the simulation cell, as the Henry coefficient and the largest loading per mass, so that the inputs of a MOF do not depend on its supercell. For a cell twice as large, the predicted isotherm changes by a median of 0.3\%, 0.4\%, and 0.3\% (\ce{CO2}, \ce{CH4}, and \ce{N2}), and this change comes from the number of macrostates alone (Section~\SIref{sec:access}). Reference MPDs in larger cells were not computed.

A $\Usat$ that is not defined is passed as a missing value. Each ensemble is a HistGradientBoostingRegressor of scikit-learn\cite{Pedregosa2011} with 300 iterations, a learning rate of 0.05, and the other settings at their defaults; the settings were not tuned. The energy per molecule, $u(N) = (\varepsilon_N - \varepsilon_0)/N$, is predicted at the same nodes in the form $u - \UW$, and the variance of the energy is predicted as the logarithm of the variance per molecule. The predicted $K$ and the predicted energies are not constrained to be consistent with each other.

The extended $K(x)$ model adds the same four quantities of the other two gases and five geometric descriptors of the database (pore-limiting diameter, largest-cavity diameter, accessible surface area, void fraction, and density). In the Widom-only model, GBT ensembles with the same settings first predict $\Nmax$ per pore volume and $\Usat$ of each gas from 11 quantities, namely the Henry coefficients and $\UW$ of the three gases and the geometric descriptors. The $K(x)$ regressors then take these 11 quantities and the predicted values as their inputs. The regressors are trained on out-of-fold predictions for the training MOFs, so that the predicted inputs have the same errors in training as for a new MOF (Section~\SIref{sec:widomonly}).

The other models are baselines and controls. The Langmuir model uses the Langmuir form with $N_{\mathrm{s}} = \Nmax/1.1$, which is within one molecule of $\Nsat$ except where $\Nmax$ was set to 4, and an energy of $\UW$ per molecule. The models with structure descriptors predict the nodes from the geometric descriptors, $\Nmax$ per mass, and energy histograms,\cite{Bucior2019energy,Li2021,Deng2024,Shi2023,Zheng2026} with and without $\ln K(0)$ (Section~\SIref{sec:models}). As a control for the regression method, the targets of the $K(x)$ model were also fitted by ridge regression with a polynomial of degree two in the four inputs, which has 15 coefficients per node. As a control for the target, GBT with the same inputs were also trained on the isotherm at 298~K itself, as the loading at fixed pressures relative to Henry's law and as the fractional loading at fixed reduced pressures (Section~\SIref{sec:poly}).

\subsection{Evaluation}

The error of an isotherm is the RMSRE of the uptake from the predicted MPD, $\widehat{q}_i(P_j)$, relative to that from the reference MPD, $q_i(P_j)$, at $N_P = 47$ logarithmically spaced pressures between 0.05 and 100~bar,
@rmsre@
with the floor $q_{i,\mathrm{floor}} = \max[10^{-8},\, 10^{-6}\max_j q_i(P_j)]$. The lower limit is at the low end of the evacuation pressures considered for vacuum swing adsorption, approximately 0.05~bar @M25@; below it the uptake approaches the Henry regime.

Isotherms at other temperatures were obtained from the predicted MPD and the predicted energies with eq~\ref{eq:reweight} and compared with those from the reference MPD and the simulated energies. Below 298~K, the errors were also computed over those pressures alone at which the largest macrostate of the reweighted reference MPD holds less than 1\% of the probability (Section~\SIref{sec:temp}). For the test MOFs with GCMC isotherms, the RMSRE was also computed relative to the GCMC loadings.

Errors were averaged over the structures of each cluster, and the median over the clusters is reported. The test set has 165 clusters, and the five-fold cross-validation covers the 1,315 clusters of the 2,064 MOFs. Confidence intervals (CIs) are 95\% intervals from 10,000 bootstrap resamples of the clusters, paired for differences between models.

The process-relevant quantities at 298~K are the \ce{CO2} working capacities between 1 and 0.1~bar and between 5 and 1~bar and the ideal \ce{CO2}/\ce{N2} and \ce{CO2}/\ce{CH4} selectivities at 1 and 0.1~bar. Each selectivity is the ratio of the single-component uptakes at the same pressure. Computational costs are central processing unit times in core-hours per MOF for the three gases; those of GCMC isotherms were estimated from the four benchmark MOFs (Section~\SIref{sec:cost}).

\subsection{Isotherm-Model Fits and Software}

Isotherms at 278, 298, and 318~K at 50 pressures spaced logarithmically from $10^{-5}$ to 100~bar were fitted with a single-site or dual-site Langmuir isotherm model,
@dsl@
with $n = 1$ or 2, $T_{\mathrm{f}} = 278$~K, the gas constant $R$, and one heat of adsorption $\Delta H$ per gas. The fit follows the isotherm-fitting procedure of the process simulations of this group (Section~\SIref{sec:extfit}). \ce{CO2} is fitted first, which selects the number of sites, and \ce{N2} and \ce{CH4} are then fitted with the saturation capacities $q_{\mathrm{s},k}$ of \ce{CO2}.

The fits of the three gases thus form an extended Langmuir model, in which the loading of component $i$ in a mixture with partial pressures $p_j$ is $q_i = \sum_k q_{\mathrm{s},k}\,b_{k,i}\,p_i/(1 + \sum_j b_{k,j}\,p_j)$. The result is called the fitted isotherm model of a MOF. The residuals have uniform weighting or relative weighting, in which each residual is multiplied by the mean loading divided by the loading. For each MOF, the fit to the predicted MPD was compared with the fit to the reference MPD through the \ce{CO2} working capacities and the competitive selectivities at total pressures of 1 and 0.1~bar (15\% \ce{CO2} in \ce{N2}; equimolar \ce{CO2}/\ce{CH4}) at 298~K.

The package IsoMPD contains the three models, the reweighting, the fit, and the export of the parameters. Predictions need NumPy only, and a script reproduces the errors of the test set. From the input quantities of a MOF, the package returns the MPD and the isotherms at requested temperatures and pressures. It fits the isotherm model, with relative weighting by default, and writes the parameters in the formats of Aspen Adsorption, gPROMS, and MATLAB. The exported files were not tested inside Aspen Adsorption or gPROMS; each file states the equation to which its parameters belong (Section~\SIref{sec:package}). For each prediction, the package reports the distance of the MOF to the training MOFs in the space of the input quantities and the probability of the largest macrostate at each state point.
"""
for lab in ("mpd", "K", "fromK", "K0", "pn", "reweight", "loading", "g", "db", "rmsre", "dsl"): assert new.count("@%s@" % lab) == 1, lab; new = new.replace("@%s@" % lab, eqn(lab))
new = new.replace("@M4@", note("M4")).replace("@M25@", note("M25")).replace("@FIG@", fig); assert "@" not in re.sub(r"@\{|\\@", "", new), re.findall(r"@\w+@", new)
open("/home/claude/x/v65/tex/b4_methods.tex", "w").write(new)
