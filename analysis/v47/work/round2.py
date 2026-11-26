"""Version 47, corrections after the two independent checks of the draft (consistency of numbers; claims against evidence).
Run after edit_intro.py, edit_methods.py, and fill_v47.py. Patches the files in /home/claude/x/v47/tex and the SI parts."""
import re
T = "/home/claude/x/v47/tex/"; P = "/home/claude/x/v14/c/si/parts/"
def patch(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, s.count(a), a[:90]); s = s.replace(a, b)
    open(path, "w").write(s)

# ---------------------------------------------------------------- abstract and Introduction
patch(T + "b1_intro.tex", [
 (r"A quadratic polynomial in the four inputs is nearly as accurate as the gradient-boosted trees used here, and regressions on structure descriptors reach this accuracy only with the Henry coefficient as an input.",
  r"A quadratic polynomial in the four inputs gives similar median errors to the gradient-boosted trees used here and larger errors in the tail, and regressions on structure descriptors reach this accuracy only with the Henry coefficient as an input."),
 (r"The inputs cost 8.4 core-hours per MOF, 3\% of the cost of TMMC and one quarter of the estimated cost of GCMC at eight pressures and three temperatures; the accuracy of the two routes was not compared.",
  r"The inputs cost 8.4 core-hours per MOF, 3\% of the cost of TMMC as run here, approximately the estimated cost of GCMC at six pressures and one temperature, and one quarter of that of GCMC at eight pressures and three temperatures. The training MOFs cost 438,000 core-hours, and the accuracy was not compared with that of GCMC."),
 (r"determine the rest of it with median errors of 6.7\% (\ce{CO2}), 4.7\% (\ce{CH4}), and 2.3\% (\ce{N2}) at 298~K, and one prediction covers the temperatures from 250 to 350~K.",
  r"predict the rest of it with median errors of 6.7\% (\ce{CO2}), 4.7\% (\ce{CH4}), and 2.3\% (\ce{N2}) at 298~K, and one prediction covers the temperatures from 250 to 350~K."),
])
# ---------------------------------------------------------------- Theory and Methods
patch(T + "b4_methods.tex", [
 (r"This section collects the relations between the MPD, the Widom insertion, and the isotherm on which the rest of the work rests. Equations~\ref{eq:mpd} to \ref{eq:pn} are exact",
  r"Equations~\ref{eq:mpd} to \ref{eq:pn} are exact"),
 (r"The regression predicts $g$ at fixed values of the fractional loading", r"A regression by gradient-boosted regression trees (GBT)\cite{Friedman2001} predicts $g$ at fixed values of the fractional loading"),
 (r"one ensemble of gradient-boosted regression trees (GBT)\cite{Friedman2001} per node (HistGradientBoostingRegressor", r"one GBT ensemble per node (HistGradientBoostingRegressor"),
 (r"with $n = 1$ or 2, $T_{\mathrm{f}} = 278$~K, and one heat of adsorption $\Delta H$ per gas,", r"with $n = 1$ or 2, $T_{\mathrm{f}} = 278$~K, the gas constant $R$, and one heat of adsorption $\Delta H$ per gas,"),
])
# ---------------------------------------------------------------- Results, first part
patch(T + "b2_results_a.tex", [
 (r"This behavior is typical in direction, and the deviation of this MOF is larger than the median: for 71\% to 74\%", r"The direction of the deviation is typical, and its size is above the median: for 71\% to 74\%"),
 (r"and for the other 161 they are 7.2\%, 5.2\%, and 2.8\%, whereas those of the Langmuir model, which has no fitted parameter, do not depend on the subset (17.5\%, 12.3\%, and 6.4\% for the 161 MOFs). In a cross-validation",
  r"and for the other 161 they are 7.2\%, 5.2\%, and 2.8\%; the Langmuir model gives 17.5\%, 12.3\%, and 6.4\% for the 161 MOFs. A $K(x)$ model trained without the 78 training MOFs that are nearly identical to a test MOF gives 7.2\%, 5.5\%, and 2.5\% for the 201 test MOFs. In a cross-validation"),
 (r"For a MOF without a nearly identical training structure, the errors of the $K(x)$ model are thus 0.2 to 0.5 percentage points above those of the whole test set.",
  r"In these three controls, the median errors of the $K(x)$ model are 0.2 to 0.8 percentage points higher than with the nearly identical structures."),
 (r"For one test group in ten, the RMSRE exceeds 17\% (\ce{CO2}), 13\% (\ce{CH4}), and 7.2\% (\ce{N2}), and two of the 201 predicted MPDs for \ce{CO2} and one for \ce{N2} give an isotherm with a spurious step. The MPDs themselves are predicted less accurately than the isotherms, because the errors of $\ln K$ are largest near saturation, where the loading depends weakly on the pressure (Table~\SIref{tab:mpderr}).",
  r"For one test group in ten, the RMSRE exceeds 16.5\% (\ce{CO2}), 12.7\% (\ce{CH4}), and 7.2\% (\ce{N2}), and two of the 201 predicted MPDs for \ce{CO2} and one for \ce{N2} give an isotherm with a spurious step. The MPDs themselves are predicted less accurately than the isotherms. The median root-mean-square difference between the predicted and the reference $\ln K$ is 0.50, 0.39, and 0.08, against 1.30, 0.80, and 0.46 for the Langmuir model, and $P^{\ast}_N$ of eq~\ref{eq:pn} does not increase over the whole range for 10, 17, and 6 of the 201 predicted MPDs. The errors of $\ln K$ are largest near saturation, where the loading depends weakly on the pressure (Table~\SIref{tab:mpderr})."),
 (r"Process models need isotherms at more than one temperature, and with GCMC each temperature is a new set of simulations. With eq~\ref{eq:reweight}, the isotherms at other temperatures follow from the predicted MPD at 298~K and the predicted macrostate energies without a further simulation (Figure~\ref{fig:temperature}).",
  r"Process models need isotherms at more than one temperature. With GCMC, they come from simulations at each temperature or from one temperature and the isosteric heat. With eq~\ref{eq:reweight}, they follow from the predicted MPD at 298~K and the predicted macrostate energies without a further simulation (Figure~\ref{fig:temperature})."),
 (r"(Table~\SIref{tab:trunc}). The truncation therefore does not lower the errors at low temperature.",
  r"(Table~\SIref{tab:trunc}). The truncation therefore does not lower the errors at low temperature; at the excluded pressures, where the reference isotherm is cut off, the predictions are not tested."),
 (r"Structure descriptors, GBT model of the same nodes of $\ln K$ from the geometric descriptors, $\Nsat$, and energy histograms.", r"Structure descriptors, GBT model of the same nodes of $\ln K$ from the geometric descriptors, $\Nmax$ per mass, and energy histograms."),
])
# ---------------------------------------------------------------- Results, second part, and Conclusions
patch(T + "b3_results_b.tex", [
 (r"A GBT model that predicts the same nodes of $\ln K$ from five geometric descriptors, $\Nsat$, and energy histograms (20 to 34 input quantities)", r"A GBT model that predicts the same nodes of $\ln K$ from five geometric descriptors, $\Nmax$ per mass, and energy histograms (20 to 34 input quantities)"),
 (r"It gains more from nearly identical training structures than the $K(x)$ model: without the 40 test MOFs that have one,", r"For \ce{CO2} and \ce{CH4}, it gains more from nearly identical training structures than the $K(x)$ model: without the 40 test MOFs that have one,"),
 (r"The representation of the MPD matters more than the regression method. With the structure descriptors and the Henry coefficient, GBT that predict the nodes of $\ln K$ give 7.2\%, 4.8\%, and 2.0\%, and a multilayer perceptron",
  r"With structure descriptors, the representation of the MPD decides the accuracy. With the descriptors and the Henry coefficient, GBT that predict the nodes of $\ln K$ give 7.2\%, 4.8\%, and 2.0\% in this control, in which $K(0)$ and $\Nmax$ enter per simulation cell, and a multilayer perceptron"),
 (r"and it is the more accurate of the two when few training MOFs are available. GBT without the subtraction", r"and it is the more accurate of the two when few training MOFs are available (7.5\%, 5.7\%, and 2.5\% against 9.0\%, 6.3\%, and 3.0\% with 200 training MOFs). GBT without the subtraction"),
 (r"The accuracy therefore comes from the four simulated quantities and from the representation of the MPD through $K$; among the regression methods tested, the median errors differ by 0.6 percentage points or less.",
  r"The accuracy therefore comes from the four simulated quantities and from the representation of the MPD through $K$ at fixed fractional loadings. Between the GBT and the polynomials of degree two and three, the median errors differ by 0.6 percentage points or less."),
 (r"In the Widom-only model, GBT ensembles predict $\Nsat$ and $\Usat$ of the three gases from their Henry coefficients", r"In the Widom-only model, GBT ensembles predict $\Nmax$ and $\Usat$ of the three gases from their Henry coefficients"),
 (r"and $+4.2$, $+4.0$, and $+2.0$ at and above 10~bar (Section~\SIref{sec:widomonly}). ",
  r"and $+4.2$, $+4.0$, and $+2.0$ at and above 10~bar (Section~\SIref{sec:widomonly}). At and above 10~bar, the errors of the uptake of the Widom-only model over all MOFs and pressures (medians of 7.4\%, 8.7\%, and 5.4\%) approach those of the Langmuir model with the simulated saturation loading (9.9\%, 9.1\%, and 6.9\%). "),
 (r"One predicted MPD gives the isotherms from 250 to 350~K and from 0.05 to 100~bar and the fitted isotherm model, without a grid of pressures and temperatures chosen in advance, whereas a GCMC simulation gives one state point.",
  r"One predicted MPD gives the isotherms from 250 to 350~K and from 0.05 to 100~bar, within the limit of the largest macrostate at low temperature (Scope and Limitations), and the fitted isotherm model, without a grid of pressures and temperatures chosen in advance, whereas a GCMC simulation gives one state point."),
 (r"Two reservations apply to this comparison. First, it is one of cost alone. The loadings", r"Three reservations apply. First, the comparison covers the cost and not the accuracy. The loadings"),
 (r"and the accuracy of an isotherm fitted to a few GCMC pressures was not determined for the MOFs of this work. Second, a GCMC simulation",
  r"and the accuracy of an isotherm fitted to a few GCMC pressures was not determined for the MOFs of this work. A GCMC simulation that needs only the accuracy of the $K(x)$ model could be shorter, so that the factor of 3.8 is an upper estimate. Second, a GCMC simulation"),
 (r"this route needs GCMC at one temperature only, and it was not tested here either. For the isotherm of a selected MOF, GCMC remains the reference.",
  r"this route needs GCMC at one temperature only, and it was not tested here. Third, these costs exclude the TMMC simulations of the training MOFs (see below). For the isotherm of a selected MOF, GCMC remains the reference."),
 (r"the errors of the $K(x)$ model are 9.0\%, 6.3\%, and 3.0\%, and the ratio reaches the same values at 1,200, 3,000, and 11,000 MOFs (Section~\SIref{sec:learning}). With the polynomial of degree two in place of the GBT, 200 training MOFs give 7.5\%, 5.7\%, and 2.5\% (Section~\SIref{sec:poly}). Relative to GCMC",
  r"the errors of the $K(x)$ model are 9.0\%, 6.3\%, and 3.0\% (7.5\%, 5.7\%, and 2.5\% with the polynomial of degree two), and the ratio reaches the same values at 1,200, 3,000, and 11,000 MOFs (Sections~\SIref{sec:learning} and \SIref{sec:poly}). Relative to GCMC"),
 (r"so that mixture adsorption has to be estimated with a mixing rule,", r"so that mixture adsorption must be estimated with a mixing rule,"),
 (r"Ridge regression with a polynomial of degree two in the four inputs gives 6.9\%, 5.3\%, and 2.3\%, against 6.7\%, 4.7\%, and 2.3\% for the gradient-boosted trees.",
  r"Ridge regression with a polynomial of degree two in the four inputs gives 6.9\%, 5.3\%, and 2.3\%, against 6.7\%, 4.7\%, and 2.3\% for the gradient-boosted trees, with larger errors in the tail."),
 (r"Without the 40 test MOFs that have a nearly identical structure in the training set, the errors at 298~K are 7.2\%, 5.2\%, and 2.8\%.",
  r"In three controls for nearly identical structures in the training set, the errors at 298~K are 0.2 to 0.8 percentage points higher (7.2\%, 5.2\%, and 2.8\% without the 40 test MOFs that have such a structure)."),
 (r"3\% of the cost of TMMC, approximately the estimated cost of GCMC at six pressures and one temperature, and one quarter of that of GCMC at eight pressures and three temperatures.",
  r"3\% of the cost of transition-matrix Monte Carlo (TMMC) as run here, approximately the estimated cost of GCMC at six pressures and one temperature, and one quarter of that of GCMC at eight pressures and three temperatures; the TMMC simulations of the 1,653 training MOFs cost 438,000 core-hours."),
])
# ---------------------------------------------------------------- SI
s = open(P + "s05.tex").read()
i0 = s.index("The two preceding paragraphs use different statistics for the pressure ranges"); i1 = s.index("In the first stage, the regressor of $\\Usat$ takes the predicted")
para = s[i0:i1]; s = s[:i0] + s[i1:]
j = s.index("In a nested five-fold cross-validation over the \\V{cvt.n} MOFs"); k = s.index("\n\n", j) + 2
s = s[:k] + para + s[k:]
a = r"The isotherm of the mean loading at 298~K increases with the pressure between 0.05 and 100~bar for every one of these MPDs."
assert s.count(a) == 1; s = s.replace(a, r"The isotherm of the mean loading (eq~7 of the main text) increases with the pressure for every MPD, because its derivative with respect to $\ln P$ is the variance of $N$; the steps that some of these MPDs give in the isotherm are counted in Table~\ref{tab:routes}.")
open(P + "s05.tex", "w").write(s)
patch(P + "s04.tex", [(r"The errors are higher by 0.2 to 0.6 percentage points than with folds formed from the parent groups", r"The errors are higher by 0.2 to 0.5 percentage points than with folds formed from the parent groups")])
patch(P + "s09.tex", [
 (r"with the loadings $q$ of the extended Langmuir model and the gas-phase mole fractions $y$", r"with the loadings $q$ of the fitted isotherm model and the gas-phase mole fractions $y$"),
 (r"The fitted extended Langmuir model was not compared with a mixture simulation.", r"The fitted isotherm model was not compared with a mixture simulation."),
 (r"\caption{Extended Langmuir Models Fitted to Predicted Isotherms against Those Fitted to the Isotherms of the Reference MPDs\tn{a}", r"\caption{Isotherm Models Fitted to Predicted Isotherms against Those Fitted to the Isotherms of the Reference MPDs\tn{a}"),
 (r"competitive selectivities from the extended Langmuir model at the stated total pressure", r"competitive selectivities from the fitted isotherm model at the stated total pressure"),
 (r"The fit of the extended Langmuir model follows the procedure described above;", r"The fit of the isotherm model follows the procedure described above;"),
 (r"so that the fits form an extended Langmuir model.", r"so that the fits form an extended Langmuir model (the fitted isotherm model of the main text)."),
])
patch(P + "s02.tex", [
 (r"with $g$ extrapolated to $k_1 - 1$,", r"with $\ln w$ extrapolated to $k_1 - 1$,"),
 (r"and at 10~bar, for less than 1\% at the three temperatures.", r"and at 10~bar, for less than 1\% at 278, 298, and 318~K."),
 (r"The predicted MPDs have the same $\Nmax$ as the reference MPDs, so that the comparison between them contains the same truncation on both sides.",
  r"The MPDs predicted by the $K(x)$ model and by the extended $K(x)$ model have the same $\Nmax$ as the reference MPDs, so that the comparison between them contains the same truncation on both sides; Section~\ref{sec:temp} gives the errors without the truncated pressures."),
])
patch(P + "s08.tex", [(r"the two values of the $K(x)$ model differ by at most \V{tw.dmax} percentage points, and over the four models and the nine temperatures by at most \V{tw.dall}.",
                       r"the two values of the $K(x)$ model differ by less than 0.1 percentage points, and over the four models and the nine temperatures by at most \V{tw.dall}.")])
print("round 2 applied")
