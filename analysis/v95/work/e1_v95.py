"""Version 95 (asked by the corresponding author on 26 Nov):
(1) the extended K(x) model is presented first wherever both models are reported (Introduction, Results, Scope), as in the abstract and the Conclusions;
(2) new abstract for readers from adsorption modeling, experiment, and process engineering;
(3) Theory and Methods written step by step: what each quantity means before its equation is used, and the procedure of a prediction.
Equations are untouched. Values of the extended K(x) model that are new in the main text come from the SI tables named in the comments."""
import pathlib
T = pathlib.Path("/home/claude/x/v95/tex")
S = {f: (T / f).read_text() for f in ("b1_intro.tex", "b4_methods.tex", "b2_results_a.tex", "b3_results_b.tex")}
N = [0]
def sub(f, a, b):
    assert S[f].count(a) == 1, (f, S[f].count(a), a[:90])
    S[f] = S[f].replace(a, b); N[0] += 1
def par(f, start):
    L = [l for l in S[f].split("\n") if l.startswith(start)]
    assert len(L) == 1, (f, start, len(L))
    return L[0]
def rep(f, start, new, must=()):
    old = par(f, start)
    for m in must:
        assert m in old, (start, m)
    assert S[f].count(old) == 1
    S[f] = S[f].replace(old, new); N[0] += 1
I, M, A, B = "b1_intro.tex", "b4_methods.tex", "b2_results_a.tex", "b3_results_b.tex"
EXT, KX = "the extended $K(x)$ model", "the $K(x)$ model"

# ================================================================== (2) abstract
rep(I, "One macrostate probability distribution (MPD), with its macrostate energies,",
    "Process models of adsorption-based separations need the isotherm of each gas over a range of pressures and temperatures, whereas a grand canonical Monte Carlo (GCMC) simulation gives one state point. "
    "One macrostate probability distribution (MPD), the probability of each number of adsorbed molecules at one reference state, gives the isotherms at other pressures and, with the macrostate energies, at other temperatures. "
    "Its simulation by transition-matrix Monte Carlo (TMMC), however, needed on average 262 core-hours per metal--organic framework (MOF) for three gases. "
    "We present IsoMPD, a model that predicts the MPD of \\ce{CO2}, \\ce{CH4}, and \\ce{N2} in a MOF from two short simulations per gas and five geometric descriptors. "
    "A Widom insertion gives the Henry coefficient and one GCMC simulation gives the saturation loading, the two limits of the isotherm, and gradient-boosted trees trained on TMMC results for 2,064 MOFs without open metal sites supply its shape between them. "
    "In a cross-validation that keeps related structures out of the training set, the predicted isotherms at 298~K reproduce the TMMC isotherms with median root-mean-square relative errors of 6.4\\% (\\ce{CO2}), 4.8\\% (\\ce{CH4}), and 2.3\\% (\\ce{N2}). "
    "Against independent GCMC simulations of 20 MOFs at 250, 298, and 350~K, the errors for the three gases are 6.2\\%, 5.7\\%, and 3.1\\%. "
    "The input simulations need 3.8 core-hours per MOF, which is 1.5\\% of the computational cost of TMMC, so that the temperature-dependent isotherms that a non-isothermal process model needs can be computed for one million structures with approximately 4 million core-hours.",
    must=["262 core-hours", "2,064 MOFs", "6.4\\%", "6.2\\%, 5.7\\%, and 3.1\\%", "3.8 core-hours", "1.5\\%", "approximately 4 million"])

# ================================================================== (1) extended model first: Introduction
rep(I, "In the cross-validation, four quantities from two short simulations,",
    "In the cross-validation, the four quantities from the two short simulations of each of the three gases, together with five geometric descriptors, predict the isotherms with median errors of 6.4\\% (\\ce{CO2}), 4.8\\% (\\ce{CH4}), and 2.3\\% (\\ce{N2}) at 298~K relative to the reference MPDs. "
    "One prediction covers the temperatures from 250 to 350~K. With the four quantities of one gas alone, which describe the two limits of its isotherm, the errors are 8.1\\%, 5.7\\%, and 2.6\\%.",
    must=["8.1\\% (\\ce{CO2}), 5.7\\% (\\ce{CH4}), and 2.6\\% (\\ce{N2})", "6.4\\%, 4.8\\%, and 2.3\\%", "250 to 350~K"])

# ================================================================== (1) Results: Accuracy at 298 K
sub(A, "The errors reported below are RMSREs of the uptake between 0.05 and 100~bar relative to the reference MPDs,",
       "Results are given first for the extended $K(x)$ model, which takes the inputs of the three gases and five geometric descriptors (17 input quantities), and then for the $K(x)$ model, which takes the four inputs of one gas alone. The errors reported below are RMSREs of the uptake between 0.05 and 100~bar relative to the reference MPDs,")
# Table S (GCMC, 20 test MOFs), rows "All"
sub(A, "Against the same GCMC data, the $K(x)$ model has errors of 7.4\\%, 6.6\\%, and 4.1\\% (Table~\\SIref{tab:gcmc20}).",
       "Against the same GCMC data, the extended $K(x)$ model has errors of 6.2\\%, 5.7\\%, and 3.1\\%, and the $K(x)$ model of 7.4\\%, 6.6\\%, and 4.1\\% (Table~\\SIref{tab:gcmc20}).")
sub(A, "for a test MOF whose RMSRE for \\ce{CO2} (7.4\\%; Langmuir model, 17.6\\%) is close to the median of the test set.",
       "for a test MOF whose RMSRE for \\ce{CO2} with the $K(x)$ model (7.4\\%; Langmuir model, 17.6\\%) is close to the median of the test set.")
# cross-validation; paired differences of the two models: Table S (added inputs), block of the cross-validation
rep(A, "The cross-validation over the clusters measures how well the $K(x)$ model accounts for this deviation.",
    "The cross-validation over the clusters measures how well the models account for this deviation. Each of the 2,064 structures is predicted by models that were not trained on its cluster, and these results are the primary measure of the accuracy in this work. "
    "The extended $K(x)$ model reproduces the reference isotherms with median RMSREs of 6.4\\% for \\ce{CO2}, 4.8\\% for \\ce{CH4}, and 2.3\\% for \\ce{N2} (Table~\\ref{tab:models}). "
    "The $K(x)$ model gives 8.1\\% (95\\% CI, 7.9 to 8.5), 5.7\\% (5.4 to 6.0), and 2.6\\% (2.4 to 2.8). The median paired differences between the two models are $-1.6$, $-0.9$, and $-0.3$ percentage points, and their CIs exclude zero (Table~\\SIref{tab:ext}). "
    "The Langmuir model with the same Henry coefficient and saturation loading, which has no fitted parameter, gives 20.0\\%, 12.0\\%, and 6.6\\% for the same structures. "
    "The $K(x)$ model is more accurate than the Langmuir model for 84\\% to 88\\% of the 1,315 clusters, and the median paired differences are $-12.0$ percentage points for \\ce{CO2} (95\\% CI, $-12.9$ to $-11.2$), $-6.7$ for \\ce{CH4} ($-7.2$ to $-6.1$), and $-3.9$ for \\ce{N2} ($-4.2$ to $-3.5$).",
    must=["8.1\\% for \\ce{CO2} (95\\% CI, 7.9 to 8.5), 5.7\\% for \\ce{CH4} (5.4 to 6.0), and 2.6\\% for \\ce{N2} (2.4 to 2.8)", "20.0\\%, 12.0\\%, and 6.6\\%", "84\\% to 88\\%", "$-12.9$ to $-11.2$", "$-7.2$ to $-6.1$", "$-4.2$ to $-3.5$"])
# test set; mean absolute errors and 90th percentiles of the extended model: Tables S (routes; medians and 90th percentiles)
rep(A, "Unless the cross-validation is named, the remaining analyses use the test set,",
    "Unless the cross-validation is named, the remaining analyses use the test set, for which the models were trained on the 1,470 training MOFs. "
    "For the 201 test MOFs, the extended $K(x)$ model gives median RMSREs of 5.7\\%, 4.9\\%, and 2.2\\% (Figure~\\ref{fig:accuracy}) and mean absolute errors of 0.16, 0.09, and 0.03~mol/kg. The $K(x)$ model gives 6.9\\%, 5.6\\%, and 2.6\\% and 0.22, 0.12, and 0.04~mol/kg. "
    "The Langmuir model gives 17.3\\%, 12.5\\%, and 6.8\\% and overestimates the uptake by a median of 14\\%, 9\\%, and 4\\%. "
    "As in the cross-validation, the $K(x)$ model is more accurate than the Langmuir model for most clusters, here 81\\% to 84\\% of the 165 test clusters. The median paired differences are $-11.2$, $-7.2$, and $-4.2$ percentage points, and their CIs exclude zero (Table~\\SIref{tab:paired}). "
    "The distribution of the errors has an upper tail: for one test cluster in ten, the RMSRE exceeds 13.1\\% (\\ce{CO2}), 10.5\\% (\\ce{CH4}), and 6.1\\% (\\ce{N2}) with the extended $K(x)$ model and 17.3\\%, 14.4\\%, and 7.7\\% with the $K(x)$ model.",
    must=["6.9\\%, 5.6\\%, and 2.6\\%", "0.22, 0.12, and 0.04~mol/kg", "17.3\\%, 12.5\\%, and 6.8\\%", "14\\%, 9\\%, and 4\\%", "81\\% to 84\\%", "$-11.2$, $-7.2$, and $-4.2$", "17.3\\% (\\ce{CO2}), 14.4\\% (\\ce{CH4}), and 7.7\\% (\\ce{N2})"])
# test set as one draw; extended model: Table S (random sets)
rep(A, "The test set is a single draw of 165 clusters.",
    "The test set is a single draw of 165 clusters. For random sets of clusters of this size drawn from the cross-validation, the central 95\\% of the medians of the extended $K(x)$ model span 5.8\\% to 7.3\\% for \\ce{CO2}, 4.2\\% to 5.6\\% for \\ce{CH4}, and 2.0\\% to 2.7\\% for \\ce{N2}, "
    "and those of the $K(x)$ model 7.1\\% to 9.2\\%, 4.9\\% to 6.7\\%, and 2.2\\% to 3.2\\%. For \\ce{CH4} and \\ce{N2}, the medians of the test set lie within these ranges. "
    "For \\ce{CO2}, the medians of the test set (5.7\\% and 6.9\\%) lie just below the ranges, at the second and the first percentile of the random sets, so that the test set is a favorable draw for this gas (Section~\\SIref{sec:twins}). "
    "The errors of the test set are therefore not a substitute for those of the cross-validation, and differences of several tenths of a percentage point between two test sets are within the variation between draws.",
    must=["7.1\\% to 9.2\\% for \\ce{CO2}, 4.9\\% to 6.7\\% for \\ce{CH4}, and 2.2\\% to 3.2\\% for \\ce{N2}", "(6.9\\%) lies just below the range, at the first percentile", "not a substitute for those of the cross-validation"])
# related structures; extended model: SI, clusters of related structures (values with and without the 183 structures)
rep(A, "Related structures in the training set, which the split by clusters excludes,",
    "Related structures in the training set, which the split by clusters excludes, lower the errors of the MOFs that they resemble. When the 183 structures that share a cluster with a test MOF are added to the training set, the errors of the 53 test MOFs that have such a structure in their cluster fall "
    "from 5.1\\%, 4.7\\%, and 1.5\\% to 2.9\\%, 2.5\\%, and 0.9\\% with the extended $K(x)$ model and from 8.0\\%, 5.2\\%, and 2.6\\% to 5.5\\%, 3.6\\%, and 1.5\\% with the $K(x)$ model. "
    "For the other 148 test MOFs, the errors of the extended $K(x)$ model are 6.1\\%, 5.0\\%, and 2.3\\% without these structures in the training set and 6.0\\%, 4.9\\%, and 2.3\\% with them, and those of the $K(x)$ model are 6.7\\%, 5.8\\%, and 2.7\\% and 7.3\\%, 5.5\\%, and 2.5\\%. "
    "For all 201 test MOFs, the two models then give 5.4\\%, 4.3\\%, and 2.0\\% and 7.0\\%, 5.1\\%, and 2.4\\% (Table~\\SIref{tab:clsets}).",
    must=["8.0\\%, 5.2\\%, and 2.6\\% to 5.5\\%, 3.6\\%, and 1.5\\%", "6.7\\%, 5.8\\%, and 2.7\\%", "7.3\\%, 5.5\\%, and 2.5\\%", "7.0\\%, 5.1\\%, and 2.4\\%"])
# errors of the MPDs: analyzed for the K(x) model
sub(A, "The median root-mean-square difference between the predicted and the reference $\\ln K$ is 0.66, 0.43, and 0.09,",
       "For the $K(x)$ model, the median root-mean-square difference between the predicted and the reference $\\ln K$ is 0.66, 0.43, and 0.09,")

# ================================================================== (1) Results: Temperature Range (Table 1; Tables S on the temperature)
sub(A, "the errors of the $K(x)$ model are within 0.5 percentage points of those at 298~K. Over the wider range from 250 to 350~K, they are 6.3\\% to 7.1\\% for \\ce{CO2}, 5.1\\% to 6.0\\% for \\ce{CH4}, and 2.3\\% to 2.9\\% for \\ce{N2}.",
       "the errors of the two models are within 0.5 percentage points of those at 298~K. Over the wider range from 250 to 350~K, the errors of the extended $K(x)$ model are 5.3\\% to 6.1\\% for \\ce{CO2}, 4.5\\% to 5.1\\% for \\ce{CH4}, and 2.0\\% to 2.5\\% for \\ce{N2}, and those of the $K(x)$ model are 6.3\\% to 7.1\\%, 5.1\\% to 6.0\\%, and 2.3\\% to 2.9\\% (Table~\\ref{tab:models}).")
sub(A, "In the cross-validation, the errors of the $K(x)$ model are 6.6\\%, 5.9\\%, and 3.0\\% at 250~K and 7.7\\%, 5.1\\%, and 2.3\\% at 350~K. The predicted energies contribute little to these errors. At 278 and 318~K, the reference MPDs reweighted with the predicted energies give",
       "In the cross-validation, the errors of the extended $K(x)$ model are 5.2\\%, 5.1\\%, and 2.6\\% at 250~K and 6.2\\%, 4.3\\%, and 2.0\\% at 350~K, and those of the $K(x)$ model are 6.6\\%, 5.9\\%, and 3.0\\% and 7.7\\%, 5.1\\%, and 2.3\\%. The predicted energies contribute little to these errors. At 278 and 318~K, the reference MPDs reweighted with the energies predicted by the $K(x)$ model give")
sub(A, "At 250~K, the errors of the $K(x)$ model are then 6.2\\%, 5.9\\%, and 3.0\\%, compared with 6.3\\%, 5.9\\%, and 2.9\\% with these pressures.",
       "At 250~K, the errors of the extended $K(x)$ model are then 5.1\\%, 5.0\\%, and 2.5\\%, compared with 5.3\\%, 5.1\\%, and 2.5\\% with these pressures, and those of the $K(x)$ model are 6.2\\%, 5.9\\%, and 3.0\\%, compared with 6.3\\%, 5.9\\%, and 2.9\\%.")
sub(A, "the reference MPDs agree with GCMC with median RMSREs of 1.5\\% to 3.1\\%, and the $K(x)$ model with 3.9\\% to 7.6\\%",
       "the reference MPDs agree with GCMC with median RMSREs of 1.5\\% to 3.1\\%, the extended $K(x)$ model with 3.1\\% to 6.9\\%, and the $K(x)$ model with 3.9\\% to 7.6\\%")
sub(A, "With energy variances predicted by the same regression, the second-order form gives 6.8\\%,", "With energy variances predicted by the same regression, the second-order form gives, for the $K(x)$ model, 6.8\\%,")

# ================================================================== (1) Results: Contributions of the Inputs
sub(B, "to 6.9\\%, 5.6\\%, and 2.6\\% with the $K(x)$ model. Part of this gain requires no property of the MOF beyond the two limits.",
       "to 6.9\\%, 5.6\\%, and 2.6\\% with the $K(x)$ model and to 5.7\\%, 4.9\\%, and 2.2\\% with the extended $K(x)$ model. The steps between these values show what each input contributes. Part of the gain requires no property of the MOF beyond the two limits.")
rep(B, "Further inputs lower the errors where they are available.",
    "The extended $K(x)$ model owes its lower errors to further inputs. It takes, in addition, the same four quantities of the other two gases and five geometric descriptors (17 input quantities). These inputs need no further simulation when the three gases are computed for each MOF. "
    "On the test set, the median paired differences relative to the $K(x)$ model are $-1.6$, $-1.1$, and $-0.4$ percentage points; the CIs exclude zero, with an upper limit of $-0.09$ points for \\ce{N2} (Table~\\SIref{tab:paired}). "
    "The gain over the $K(x)$ model has two conditions. The extended $K(x)$ model is tied to this set of gases, and it needs more training data than the $K(x)$ model. For \\ce{CO2}, its advantage appears only from 400 training MOFs upward (Table~\\SIref{tab:learning}).",
    must=["6.4\\%, 4.8\\%, and 2.3\\% in the cross-validation and 5.7\\%, 4.9\\%, and 2.2\\% for the test MOFs", "$-1.6$, $-1.1$, and $-0.4$", "$-0.09$", "5.3\\% to 6.1\\%", "6.2\\%, 5.7\\%, and 3.1\\%", "400 training MOFs"])
rep(B, "The three models thus differ in the simulations that they need",
    "The three models thus differ in the simulations that they need (Table~\\ref{tab:models}). The extended $K(x)$ model is the most accurate and needs the two simulations of each of the three gases. The $K(x)$ model needs the two simulations of one gas alone. The Widom-only model needs the Widom insertions of the three gases and no saturation simulation.",
    must=["Widom-only model needs the Widom insertions of the three gases and no saturation simulation"])

# ================================================================== (1) Results: process-relevant quantities and fitted isotherm models (Tables S: process; fits with relative weighting)
rep(B, "The first stage of a screening ranks the MOFs.",
    "The first stage of a screening ranks the MOFs. At 298~K, the \\ce{CO2} working capacities of the 201 test MOFs between 1 and 0.1~bar and between 5 and 1~bar from the extended $K(x)$ model have Spearman coefficients of 0.97 and 0.96 with those from the reference MPDs, and those from the $K(x)$ model of 0.94 and 0.95. "
    "For the ideal \\ce{CO2}/\\ce{N2} and \\ce{CO2}/\\ce{CH4} selectivities at 1 and 0.1~bar, the coefficients are 0.96 to 0.98 and 0.91 to 0.97 (Figure~\\SIref{fig:processsi} and Table~\\SIref{tab:process}). "
    "For each of the six quantities and both models, the 20\\% of the MOFs with the highest predicted values contain all of the 10\\% with the highest reference values. A shortlist of this size, however, does not distinguish the two models from the Langmuir model. "
    "The Langmuir model retains 17 of the 20 MOFs with the highest working capacity between 1 and 0.1~bar and 19 or 20 for the other five quantities. The models differ in the predicted values. "
    "The median errors of the two working capacities are 9\\% and 13\\% with the extended $K(x)$ model, 12\\% and 14\\% with the $K(x)$ model, and 30\\% and 33\\% with the Langmuir model.",
    must=["0.94 and 0.95", "0.91 to 0.97", "17 of the 20", "19 or 20", "12\\% and 14\\%", "30\\% and 33\\%"])
rep(B, "A process simulator takes a fitted isotherm model with a description of competitive adsorption",
    "A process simulator takes a fitted isotherm model with a description of competitive adsorption instead of the isotherms point by point. The isotherm model of eq~\\ref{eq:dsl} was therefore fitted to the isotherms at 278, 298, and 318~K from each predicted MPD and from the reference MPD of the same MOF, and the two fitted models were compared (Figure~\\ref{fig:fits}). "
    "With the extended $K(x)$ model, the \\ce{CO2} working capacities of the two fitted models agree with median errors of 8\\% and 12\\%, and the competitive selectivities for 15\\% \\ce{CO2} in \\ce{N2} and for an equimolar \\ce{CO2}/\\ce{CH4} mixture at 1 and 0.1~bar agree with median errors of 3\\% to 6\\% (Spearman coefficients of 0.98 to 1.00). "
    "With the $K(x)$ model, the errors are 10\\% and 13\\% for the working capacities and 4\\% to 10\\% for the selectivities (0.95 to 0.99).",
    must=["10\\% and 13\\%", "4\\% to 10\\%", "0.95 to 0.99", "15\\% \\ce{CO2} in \\ce{N2}"])
sub(B, " With the extended $K(x)$ model, the median errors of the working capacities are 8\\% and 12\\%, and those of the selectivities are 3\\% to 6\\%. With the Widom-only model,", " With the Widom-only model,")

# ================================================================== (1) Results: Computational Cost, Scope
sub(B, "The inputs of the $K(x)$ model and of the extended $K(x)$ model need on average 3.8 core-hours,", "The inputs of the extended $K(x)$ model and of the $K(x)$ model need on average 3.8 core-hours,")
sub(B, "the computational cost of the inputs of the $K(x)$ model and the extended $K(x)$ model, which thus need 12\\%", "the computational cost of the inputs of the extended $K(x)$ model and the $K(x)$ model, which thus need 12\\%")
sub(B, "is therefore more accurate than the $K(x)$ model and the extended $K(x)$ model, at 8.4 times", "is therefore more accurate than the extended $K(x)$ model and the $K(x)$ model, at 8.4 times")
sub(B, "the errors are 8.8\\%, 7.1\\%, and 3.2\\% for the $K(x)$ model and 8.4\\%, 6.6\\%, and 2.9\\% for the extended $K(x)$ model.", "the errors are 8.4\\%, 6.6\\%, and 2.9\\% for the extended $K(x)$ model and 8.8\\%, 7.1\\%, and 3.2\\% for the $K(x)$ model.")
sub(B, "The prediction with the $K(x)$ model or the extended $K(x)$ model would need 3.8 million", "The prediction with the extended $K(x)$ model or the $K(x)$ model would need 3.8 million")
sub(B, "The $K(x)$ and extended $K(x)$ models were first trained with the inputs from the long insertions.", "The extended $K(x)$ model and the $K(x)$ model were first trained with the inputs from the long insertions.")
sub(B, "the errors of the predictions against GCMC (7.4\\% and 6.6\\%) are approximately two to three times those of the reference MPDs (2.2\\% and 2.7\\%)",
       "the errors of the predictions against GCMC (6.2\\% and 5.7\\% with the extended $K(x)$ model) are approximately two to three times those of the reference MPDs (2.2\\% and 2.7\\%)")

# ================================================================== (3) Theory and Methods, step by step
sub(M, "The relations between the MPD, the insertion factor, and the isotherm (eqs~\\ref{eq:mpd} to \\ref{eq:pn}) are exact",
       "This subsection shows how one MPD gives the isotherms and what a model of the MPD has to supply. It has four steps: the definition of the MPD, the function $K(N)$ that links the MPD to the Widom insertion and to the isotherm, the reweighting of the MPD to other pressures and temperatures, and the part that these relations leave open. "
       "The relations between the MPD, the insertion factor, and the isotherm (eqs~\\ref{eq:mpd} to \\ref{eq:pn}) are exact")
sub(M, "A macrostate is the set of all configurations with the same number of adsorbed molecules $N$ in the cell. The MPD, $\\Pi_N(T,P)$, is the probability of macrostate $N$ in the grand canonical ensemble. For rigid adsorbate molecules,",
       "In this grand canonical ensemble, which a GCMC simulation samples, the number of adsorbed molecules in the cell, $N$, fluctuates. A macrostate is the set of all configurations with the same $N$, and the MPD, $\\Pi_N(T,P)$, is the probability of macrostate $N$. "
       "It is the histogram of $N$ that a long GCMC simulation at $(T,P)$ would record, and the loading that GCMC reports is the mean of this histogram. For rigid adsorbate molecules,")
sub(M, "The potential energy $\\mathcal{U}$ contains the interactions of the molecules with the framework and with each other.",
       "The potential energy $\\mathcal{U}$ contains the interactions of the molecules with the framework and with each other. The two factors of eq~\\ref{eq:mpd} have different roles. "
       "The factor $(\\beta P)^N/N!$ is the weight of $N$ molecules of an ideal gas at the pressure of the reservoir, and the pressure enters nowhere else. The factor $Z_N$ contains the framework and the interactions, and it does not depend on the pressure.")
sub(M, "\\paragraph{The function $K(N)$.} The ratio of successive probabilities at a state $(T,P)$ defines",
       "\\paragraph{The function $K(N)$.} The MPD is described most directly by the ratio of the probabilities of neighboring macrostates. At a state $(T,P)$, this ratio defines")
sub(M, "The last equality is the test-particle relation of Widom.",
       "$K(N)$ measures how favorable it is to add one more molecule to a cell that holds $N$ molecules. The last equality is the test-particle relation of Widom.")
sub(M, "that the volume $V$ holds at the reservoir pressure, $\\beta P V$.",
       "that the volume $V$ holds at the reservoir pressure, $\\beta P V$. An insertion at a favorable site has a large Boltzmann factor, and an insertion that overlaps with the framework or with an adsorbed molecule contributes almost nothing, so that $K(N)$ falls toward zero as the pores fill.")
sub(M, "with $\\lnPi(0)$ set by normalization. Second,", "with $\\lnPi(0)$ set by normalization: the MPD is built up from the empty cell by adding one molecule at a time. Second,")
sub(M, "$K(0)$ is the loading that Henry's law gives at the reference state.", "$K(0)$ is the loading, in molecules per simulation cell, that Henry's law gives at the reference state.")
sub(M, "\\paragraph{Reweighting to other states.} The MPD at another state $(T,P)$ is obtained from that at the reference state by reweighting,",
       "\\paragraph{Reweighting to other states.} Reweighting gives the MPD at another state $(T,P)$ from that at the reference state without a new simulation, by changing the weight of each macrostate,")
sub(M, "contributes a factor $P/P_0$ and a factor $T_0/T$. A change of pressure at $T_0$ therefore needs the MPD only.",
       "contributes a factor $P/P_0$ and a factor $T_0/T$. A higher pressure thus raises the weight of the macrostates with many molecules, and the distribution moves to higher loading. A change of pressure at $T_0$ therefore needs the MPD only.")
sub(M, "The last term is the first-order term of the expansion of $\\ln Z_N$ in $1/T - 1/T_0$, which follows from $\\partial\\ln Z_N/\\partial\\beta = -\\langle\\mathcal{U}\\rangle_N$. Only this term needs the macrostate energies.",
       "The last term describes how the Boltzmann factors of the configurations change with the temperature. It is the first-order term of the expansion of $\\ln Z_N$ in $1/T - 1/T_0$, which follows from $\\partial\\ln Z_N/\\partial\\beta = -\\langle\\mathcal{U}\\rangle_N$, and only this term needs the macrostate energies. "
       "A macrostate with a more negative mean energy gains weight when the temperature falls.")
sub(M, "Figure~\\SIref{fig:concept} shows the two operations, reweighting and averaging.", "An isotherm is thus computed by two operations at each pressure, reweighting and averaging (Figure~\\SIref{fig:concept}).")
sub(M, "Classical isotherm models correspond to closed forms of $K(N)$.", "Classical isotherm models correspond to closed forms of $K(N)$, and two of them show how the shape of $K(N)$ sets the shape of the isotherm.")
sub(M, "(the Langmuir form), $\\Pi(N)$ is a binomial distribution, and its mean is the Langmuir isotherm.",
       "(the Langmuir form), in which the factor in parentheses is the fraction of the sites that are free. $\\Pi(N)$ is then a binomial distribution, and its mean is the Langmuir isotherm.")
sub(M, "the negative of the change of the excess chemical potential with loading, in units of the thermal energy.",
       "the negative of the change of the excess chemical potential with loading, in units of the thermal energy. It is the logarithm of $K$ relative to its value in the empty framework: $g$ is zero at zero loading and becomes more negative as the insertion of a further molecule becomes less favorable.")
sub(M, "It has four input quantities. The Widom insertion gives", "It has four input quantities from two simulations. The Widom insertion gives")
sub(M, "gives the saturation loading, $\\Nsat$, and the energy per molecule at saturation, $\\Usat$.",
       "gives the saturation loading, $\\Nsat$, and the energy per molecule at saturation, $\\Usat$. $K(0)$ and $\\Nsat$ fix where the curve of $K$ starts and where it ends, and $\\UW$ and $\\Usat$ are the energies per molecule at these two ends.")
sub(M, "The regression uses gradient-boosted regression trees (GBT)\\cite{Friedman2001} and predicts $g$ at fixed values of the fractional loading $x = N/(\\Nmax - 1)$.",
       "The regression uses gradient-boosted regression trees (GBT),\\cite{Friedman2001} which are ensembles of small decision trees fitted one after another, each to the residual of those before it. "
       "It predicts $g$ at fixed values of the fractional loading $x = N/(\\Nmax - 1)$, which puts frameworks with different capacities on one axis from 0 to 1.")
sub(M, "which differ from the $K(x)$ model in their inputs, are defined under Models.",
       "which differ from the $K(x)$ model in their inputs, are defined under Models.\n\n"
       "A prediction for a new MOF thus has four steps. The regression gives $g$ at fixed fractional loadings from the four input quantities. Equation~\\ref{eq:g} with $K(0)$ from the Widom insertion gives $K(N)$, and eq~\\ref{eq:fromK} gives the MPD at the reference state. "
       "Equation~\\ref{eq:reweight}, with the predicted energies, moves the MPD to the pressure and the temperature of interest. Equation~\\ref{eq:loading} gives the loading.")
# other subsections of the Methods
sub(M, "Closely related structures were joined into clusters, so that no structure is predicted by a model that was trained on a related structure.",
       "A database of experimental structures contains repeated and closely related entries of one framework, and an error measured for a near copy of a training structure understates the error for a new framework. "
       "Closely related structures were therefore joined into clusters, so that no structure is predicted by a model that was trained on a related structure.")
sub(M, "in which insertions and deletions of one molecule are attempted but never carried out;",
       "in which insertions and deletions of one molecule are attempted but never carried out, so that the simulation stays at $N$ molecules and records only how often such a move would be accepted;")
sub(M, "Each reference MPD is represented by $\\ln K$ at 14 fractional loadings (nodes),",
       "The number of macrostates differs from framework to framework, whereas a regression needs targets of a fixed length. Each reference MPD is therefore represented by $\\ln K$ at 14 fractional loadings (nodes),")
sub(M, "with the floor $q_{i,\\mathrm{floor}} = \\max[10^{-8},\\, 10^{-6}\\max_j q_i(P_j)]$.",
       "with the floor $q_{i,\\mathrm{floor}} = \\max[10^{-8},\\, 10^{-6}\\max_j q_i(P_j)]$. An RMSRE of 5\\% thus means that the predicted uptake deviates from the reference uptake by 5\\% in the root-mean-square sense over this pressure range. "
       "Because the deviation is relative and the pressures are spaced logarithmically, each decade of pressure has the same weight.")
sub(M, "Confidence intervals (CIs) are 95\\% intervals from 10,000 bootstrap resamples of the clusters, paired for differences between models.",
       "Confidence intervals (CIs) are 95\\% intervals from 10,000 bootstrap resamples of the clusters. Two models are compared through the difference of their errors for the same cluster (paired difference), whose median over the clusters is reported with a CI from the same resamples.")
sub(M, "Isotherms at 278, 298, and 318~K at 50 pressures spaced logarithmically from $10^{-5}$ to 100~bar were fitted with a single-site or dual-site Langmuir isotherm model,",
       "A process simulator takes the parameters of an isotherm model instead of isotherm points. Isotherms at 278, 298, and 318~K at 50 pressures spaced logarithmically from $10^{-5}$ to 100~bar were therefore fitted with a single-site or dual-site Langmuir isotherm model,")

for f, s in S.items():
    (T / f).write_text(s)
print("changes:", N[0])
