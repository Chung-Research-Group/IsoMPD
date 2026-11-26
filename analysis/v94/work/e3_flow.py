"""Version 94, step 3: flow from paragraph to paragraph and from sentence to sentence (main text).
Source of the changes: the reports of five reviewers (x/v94/review/R1.md to R5.md), checked against the text and the SI tables.
Each change names the report item. Numbers, citations, and labels of existing sentences are unchanged; the few sentences that
add a value take it from a table or figure of the manuscript (marked ADD)."""
import pathlib
T = pathlib.Path("/home/claude/x/v94/tex")
S = {f: (T / f).read_text() for f in ("b1_intro.tex", "b4_methods.tex", "b2_results_a.tex", "b3_results_b.tex")}
N = [0]
def sub(f, a, b):
    assert S[f].count(a) == 1, (f, S[f].count(a), a[:90])
    S[f] = S[f].replace(a, b); N[0] += 1
def par(f, start):
    L = [l for l in S[f].split("\n") if l.startswith(start)]
    assert len(L) == 1, (f, start, len(L))
    return L[0]

I, M, A, B = "b1_intro.tex", "b4_methods.tex", "b2_results_a.tex", "b3_results_b.tex"

# ------------------------------------------------------------------ abstract and Introduction
# R1-N4, R5-N3: three values next to three temperatures read as one value per temperature
sub(I, "and 2.3\\% (\\ce{N2}), and the errors against GCMC simulations of 20 MOFs outside the training set at 250, 298, and 350~K are 6.2\\%, 5.7\\%, and 3.1\\%.",
       "and 2.3\\% (\\ce{N2}); against GCMC simulations of 20 MOFs outside the training set at 250, 298, and 350~K, the errors for the three gases are 6.2\\%, 5.7\\%, and 3.1\\%.")
# R1-03
sub(I, "at one reference pressure and temperature, and its pressure dependence is known exactly:", "at one reference pressure and temperature. Its pressure dependence is known exactly:")
# R1-02
sub(I, "In this work, the TMMC simulations, which had 200,000 cycles", "The TMMC simulations of this work, which had 200,000 cycles")
# R1-04
sub(I, "together with the heat of adsorption,\\cite{Lin2025} and energy histograms and related energy-based descriptors have improved such predictions.",
       "together with the heat of adsorption.\\cite{Lin2025} Energy histograms and related energy-based descriptors have improved such predictions.")
# R1-05
sub(I, "interact with each other, and what the two limits leave open is the shape", "interact with each other. What the two limits leave open is the shape")
# R1-N2: the term of the heading of the Methods
sub(I, "the exact relations between the MPD, the Widom insertion, and the isotherm", "the exact relations between the MPD, the Widom insertion factor, and the isotherm")
# R1-01, R1-N1, R5-N11: roadmap, scope, package; the thesis closes the Introduction as a paragraph of its own
sub(I, "The trained models are provided as the package IsoMPD. Four quantities from two short simulations, which describe the two limits of the isotherm, predict the rest of it with median errors of 8.1\\% (\\ce{CO2}), 5.7\\% (\\ce{CH4}), and 2.6\\% (\\ce{N2}) at 298~K relative to the reference MPDs, and one prediction covers the temperatures from 250 to 350~K.",
       "The trained models are provided as the package IsoMPD.\n\nIn the cross-validation, four quantities from two short simulations, which describe the two limits of the isotherm, predict the rest of it with median errors of 8.1\\% (\\ce{CO2}), 5.7\\% (\\ce{CH4}), and 2.6\\% (\\ce{N2}) at 298~K relative to the reference MPDs. One prediction covers the temperatures from 250 to 350~K.")

# ------------------------------------------------------------------ Theory and Methods
sub(M, "enter only through the closure at the end of this section.", "enter only through the closure at the end of this subsection.")
# R2-02, R5-03
sub(M, "The quantity that the regression predicts is the function", "The quantity that is modeled in this work is the function")
# R2-03
sub(M, "A regression by gradient-boosted regression trees (GBT)\\cite{Friedman2001} predicts $g$ at fixed values",
       "The regression uses gradient-boosted regression trees (GBT)\\cite{Friedman2001} and predicts $g$ at fixed values")
# R2-04
sub(M, "The model is physics-informed in the sense of an inductive bias.\\cite{Karniadakis2021} The Henry limit and the range of loadings are imposed through $K(0)$ and $\\Nmax$, and only the shape of $K$ between them is fitted. No physical law enters the loss function. Nothing in eqs~\\ref{eq:mpd} to \\ref{eq:loading} implies that the four quantities determine $g$; the errors for the test set measure to what extent they do.",
       "Nothing in eqs~\\ref{eq:mpd} to \\ref{eq:loading} implies that the four quantities determine $g$; the errors for the test set measure to what extent they do. The model is physics-informed in the sense of an inductive bias.\\cite{Karniadakis2021} The Henry limit and the range of loadings are imposed through $K(0)$ and $\\Nmax$, and only the shape of $K$ between them is fitted. No physical law enters the loss function.")
# R2-10, R2-11
sub(M, "has no LJ parameters, and were removed.", "has no Lennard-Jones (LJ) parameters, and were removed.")
sub(M, "Interactions were modeled with Lennard-Jones (LJ) and Coulomb potentials.", "Interactions were modeled with LJ and Coulomb potentials.")
# R2-06
sub(M, "are the 206 removed structures and the 182 validation structures (Figure~\\ref{fig:dataset}b).",
       "are the 206 structures that share a cluster with a test structure and the remaining 182 validation structures (Figure~\\ref{fig:dataset}b).")
# R5-N8 (9): structures and MOFs
sub(M, "Five test MOFs were excluded because a structure outside the test set has the same density, unit-cell mass, and empty-framework energy. This left 201 test MOFs in 165 clusters (Section~\\SIref{sec:data}).",
       "Five test structures were excluded because a structure outside the test set has the same density, unit-cell mass, and empty-framework energy. The remaining 201 test structures, in 165 clusters, are the test MOFs of this work (Section~\\SIref{sec:data}).")
# R2-08: order of the gases
sub(M, "\\ce{N2} was a rigid three-site model with the LJ parameters and the bond length of TraPPE\\cite{Potoff2001} and point charges of $-0.4048\\,e$ on the atoms and $+0.8096\\,e$ at the center of mass. These are the charges that Makrodimitris et al.\\cite{Makrodimitris2001} used with the nitrogen model of Murthy et al.,\\cite{Murthy1980} and they are 16\\% smaller in magnitude than the charges of TraPPE ($-0.482\\,e$ and $+0.964\\,e$). \\ce{CH4} was a single LJ site\\cite{Dubbeldam2004} (Tables~\\SIref{tab:ff} and \\SIref{tab:ffframework}).",
       "\\ce{CH4} was a single LJ site.\\cite{Dubbeldam2004} \\ce{N2} was a rigid three-site model with the LJ parameters and the bond length of TraPPE\\cite{Potoff2001} and point charges of $-0.4048\\,e$ on the atoms and $+0.8096\\,e$ at the center of mass. These are the charges that Makrodimitris et al.\\cite{Makrodimitris2001} used with the nitrogen model of Murthy et al.,\\cite{Murthy1980} and they are 16\\% smaller in magnitude than the charges of TraPPE ($-0.482\\,e$ and $+0.964\\,e$). Tables~\\SIref{tab:ff} and \\SIref{tab:ffframework} list the parameters.")
# R2-05, R2-N4, R2-09, R5-N8 (6): saturation simulation by its name; the Widom insertions in a paragraph of their own, with the terms long and short insertions
sub(M, "For each gas and structure, a GCMC simulation at 273~K and 100~bar (10,000 initialization and 20,000 production cycles) gave",
       "For each gas and structure, the saturation simulation (GCMC at 273~K and 100~bar; 10,000 initialization and 20,000 production cycles) gave")
sub(M, "(56 structures for \\ce{CH4} and 32 for \\ce{N2}). Widom insertions at 298~K gave", "(56 structures for \\ce{CH4} and 32 for \\ce{N2}).\n\nWidom insertions at 298~K gave")
sub(M, "The first set had 100,000 cycles and gave $K(0)$ of the reference MPDs. The second set had 10,000 cycles, with the three gases in one simulation, and gave $K(0)$ and $\\UW$ of the inputs of all models; the computational cost of these insertions is one tenth of that of the first set. The statistical uncertainty of $\\KH$ has a median of 1.1\\% to 2.5\\% in the second set and of 0.3\\% to 0.8\\% in the first set, and it is above 10\\% for 225 and for 67 of the 2,064 structures for \\ce{CO2} (Table~\\SIref{tab:widom}).",
       "The long insertions had 100,000 cycles and gave $K(0)$ of the reference MPDs. The short insertions had 10,000 cycles, with the three gases in one simulation, and gave $K(0)$ and $\\UW$ of the inputs of all models; their computational cost is one tenth of that of the long insertions. The statistical uncertainty of $\\KH$ has a median of 0.3\\% to 0.8\\% for the long insertions and of 1.1\\% to 2.5\\% for the short insertions, and it is above 10\\% for 67 and for 225 of the 2,064 structures for \\ce{CO2} (Table~\\SIref{tab:widom}).")
# R2-07, R5-N8 (5): the term benchmark MOFs where the four MOFs are listed
sub(M, "Isotherms of the three gases in UiO-66, ZIF-9, ZIF-20, and MFU-5, which belong to the training set, were computed",
       "Isotherms of the three gases in four benchmark MOFs of the training set, UiO-66, ZIF-9, ZIF-20, and MFU-5, were computed")
# R2-N1, R5-N8 (7): the description of the K(x) model in one paragraph; the test of the short insertions after it
p1 = par(M, "In the $K(x)$ model, one GBT ensemble per node predicts"); p2 = par(M, "A $\\Usat$ that is not defined is passed as a missing value.")
cut = "$K(0)$ and $\\UW$ of the inputs come from the Widom insertions with 10,000 cycles,"
assert p1.count(cut) == 1
head, tail = p1.split(cut)
head = head.rstrip(); assert head.endswith("Reference MPDs in larger cells were not computed.")
head = head.replace("predicts $\\ln K(x) - \\ln K(0)$ from", "predicts $g$ of eq~\\ref{eq:g} at that node, $\\ln K(x) - \\ln K(0)$, from"); assert "of eq~\\ref{eq:g} at that node" in head
widom = "$K(0)$ and $\\UW$ of the inputs come from the short Widom insertions," + tail
assert widom.count("The models were first trained with the inputs from the insertions with 100,000 cycles.") == 1
widom = widom.replace("The models were first trained with the inputs from the insertions with 100,000 cycles.", "The models were first trained with the inputs from the long insertions.")
assert S[M].count(p1 + "\n\n" + p2) == 1
S[M] = S[M].replace(p1 + "\n\n" + p2, head + " " + p2 + "\n\n" + widom); N[0] += 1
# R2-N3: the weighting belongs to the procedure; order of the gases
sub(M, "(Section~\\SIref{sec:extfit}). \\ce{CO2} is fitted first, which selects the number of sites, and \\ce{N2} and \\ce{CH4} are then fitted",
       "(Section~\\SIref{sec:extfit}). The residuals have uniform weighting or relative weighting, in which each residual is multiplied by the mean loading divided by the loading. \\ce{CO2} is fitted first, which selects the number of sites, and \\ce{CH4} and \\ce{N2} are then fitted")
sub(M, "The result is called the fitted isotherm model of a MOF. The residuals have uniform weighting or relative weighting, in which each residual is multiplied by the mean loading divided by the loading. For each MOF,",
       "The result is called the fitted isotherm model of a MOF. For each MOF,")
# R5-N9: two topics
sub(M, "Each selectivity is the ratio of the single-component uptakes at the same pressure. Computational costs are", "Each selectivity is the ratio of the single-component uptakes at the same pressure.\n\nComputational costs are")

# ------------------------------------------------------------------ Results: Accuracy at 298 K
# R3-N1, R3-01: what the errors contain (with the convention for three values) first; the test of the reference MPDs second
p1 = par(A, "The errors reported below are RMSREs of the uptake"); p2 = par(A, "A reference MPD takes $K(0)$ from the Widom insertion")
first = "The errors reported below are RMSREs of the uptake between 0.05 and 100~bar relative to the reference MPDs, which are also the training data."
assert p1.startswith(first + " The reference MPDs themselves were tested")
rest = p1[len(first) + 1:]
assert rest.count("the medians are 2.2\\%, 2.7\\%, and 2.1\\%.") == 1
rest = rest.replace("the medians are 2.2\\%, 2.7\\%, and 2.1\\%.", "the medians for the three gases are 2.2\\%, 2.7\\%, and 2.1\\%.")
assert S[A].count(p1 + "\n\n" + p2) == 1
S[A] = S[A].replace(p1 + "\n\n" + p2, first + " " + p2 + "\n\n" + rest); N[0] += 1
# R5-N5 (4): later paragraphs also give results of the cross-validation
sub(A, "The remaining analyses use the test set, for which", "Unless the cross-validation is named, the remaining analyses use the test set, for which")
# R3-N5, R5-N5 (3): the tail of the errors with the medians of the same model; the spurious steps with the shape of K
tailp = par(A, "The distribution of the errors has an upper tail.")
assert tailp == "The distribution of the errors has an upper tail. For one test cluster in ten, the RMSRE exceeds 17.3\\% (\\ce{CO2}), 14.4\\% (\\ce{CH4}), and 7.7\\% (\\ce{N2}). Four of the 201 predicted MPDs for \\ce{CO2}, four for \\ce{CH4}, and one for \\ce{N2} give an isotherm with a spurious step."
assert S[A].count(tailp + "\n\n") == 1; S[A] = S[A].replace(tailp + "\n\n", ""); N[0] += 1
sub(A, "and their CIs exclude zero (Table~\\SIref{tab:paired}).",
       "and their CIs exclude zero (Table~\\SIref{tab:paired}). The distribution of the errors of the $K(x)$ model has an upper tail: for one test cluster in ten, the RMSRE exceeds 17.3\\% (\\ce{CO2}), 14.4\\% (\\ce{CH4}), and 7.7\\% (\\ce{N2}).")
# R3-05
sub(A, "In addition, $P^{\\ast}_N$ of eq~\\ref{eq:pn} does not increase over the whole range for 10, 21, and 6 of the 201 predicted MPDs, compared with 8, 1, and 0 of the reference MPDs of the same MOFs. The nodes are predicted by separate regressors, without a constraint on the shape of $K$. The errors of $\\ln K$ are largest near saturation, where the loading depends weakly on the pressure (Figure~\\SIref{fig:mpd} and Table~\\SIref{tab:mpderr}).",
       "The errors of $\\ln K$ are largest near saturation, where the loading depends weakly on the pressure (Figure~\\SIref{fig:mpd} and Table~\\SIref{tab:mpderr}). In addition, $P^{\\ast}_N$ of eq~\\ref{eq:pn} does not increase over the whole range for 10, 21, and 6 of the 201 predicted MPDs, compared with 8, 1, and 0 of the reference MPDs of the same MOFs. Four of the 201 predicted MPDs for \\ce{CO2}, four for \\ce{CH4}, and one for \\ce{N2} give an isotherm with a spurious step. The nodes are predicted by separate regressors, without a constraint on the shape of $K$.")
# R3-02
sub(A, "Related structures in the training set lower the errors of the MOFs that they resemble.", "Related structures in the training set, which the split by clusters excludes, lower the errors of the MOFs that they resemble.")
# R3-N2, R5-N5 (2): the paragraph on what the gain needs opens the subsection on the inputs (below)
gain = par(A, "Part of the gain of the $K(x)$ model over the Langmuir model requires no property")
assert gain == "Part of the gain of the $K(x)$ model over the Langmuir model requires no property of the MOF beyond the two limits. A Langmuir model whose capacity is scaled by one constant per gas, fitted on the training set, gives 12.6\\%, 8.3\\%, and 4.9\\% for the test MOFs. The mean curve of $\\ln K(x) - \\ln K(0)$ over the training MOFs of each gas, applied to every test MOF, gives 12.9\\%, 7.3\\%, and 5.3\\% (Section~\\SIref{sec:models})."
assert S[A].count(gain + "\n\n") == 1; S[A] = S[A].replace(gain + "\n\n", ""); N[0] += 1

# ------------------------------------------------------------------ Results: Temperature Range
sub(A, "or from one temperature and the isosteric heat.", "or from one temperature and the heat of adsorption.")          # R5-N14
sub(A, "the temperatures of the comparison with GCMC, the errors", "the temperatures of the comparison with GCMC for the benchmark MOFs, the errors")   # R3-04
sub(A, "The low end of this range was checked", "The low end of the temperature range was checked")                     # R3-03

# ------------------------------------------------------------------ Results: inputs
sub(B, "\\subsection{Inputs and Regression Target}", "\\subsection{Contributions of the Inputs}")                         # R3-N4, R5-N6
# R3-N2, R3-N3, R5-N5, R5-N6: opening paragraph (moved), with the temperature and the two values that the gain refers to; names of Figure 3
old = par(B, "The four inputs comprise the two limits of the isotherm and two energies")
assert old == "The four inputs comprise the two limits of the isotherm and two energies, and each of them lowers the median errors. The regression on the two limits alone gives 10.1\\%, 7.2\\%, and 2.8\\% for the test MOFs. With $\\UW$ as a third input, the errors are 8.8\\%, 6.4\\%, and 3.0\\%; the CIs of the paired differences to the regression on the two limits include zero for \\ce{CO2} and \\ce{N2} (Table~\\SIref{tab:paired}). With $\\Usat$ as a fourth input, the errors are those of the $K(x)$ model. $\\Usat$ adds no computational cost, because the saturation simulation reports it."
new1 = ("For the test MOFs at 298~K, the median errors fall from 17.3\\%, 12.5\\%, and 6.8\\% with the Langmuir model to 6.9\\%, 5.6\\%, and 2.6\\% with the $K(x)$ model. Part of this gain requires no property of the MOF beyond the two limits. "
        "A Langmuir model whose capacity is scaled by one constant per gas, fitted on the training set, gives 12.6\\%, 8.3\\%, and 4.9\\%. The mean curve of $\\ln K(x) - \\ln K(0)$ over the training MOFs of each gas, applied to every test MOF, gives 12.9\\%, 7.3\\%, and 5.3\\% (Section~\\SIref{sec:models}).")
# CONTENT: "each of them lowers the median errors" does not hold for N2 with U_W alone (2.8% to 3.0%); the statement now is that the errors are lowest with all four
new2 = ("The four inputs of the $K(x)$ model comprise the two limits of the isotherm and two energies, and the errors are lowest with all four. The regression on the two limits alone ($K(x)$ without energies in Figure~\\ref{fig:accuracy}) gives 10.1\\%, 7.2\\%, and 2.8\\%. "
        "With $\\UW$ as a third input ($K(x)$ without $\\Usat$), the errors are 8.8\\%, 6.4\\%, and 3.0\\%; the CIs of the paired differences to the regression on the two limits include zero for \\ce{CO2} and \\ce{N2} (Table~\\SIref{tab:paired}). "
        "With $\\Usat$ as a fourth input, the errors are those of the $K(x)$ model. $\\Usat$ adds no computational cost, because the saturation simulation reports it.")
S[B] = S[B].replace(old, new1 + "\n\n" + new2); N[0] += 1
sub(B, "The curve of the nearest training MOF in the space of the descriptors,", "As a further baseline, the curve of the nearest training MOF in the space of the descriptors,")   # R3-06
# R5-N1 (ADD): the values of the extended K(x) model that the abstract and the Conclusions give (Table 1; Table S, GCMC for 20 test MOFs)
sub(B, "with an upper limit of $-0.09$ points for \\ce{N2} (Table~\\SIref{tab:paired}). This gain has two conditions.",
       "with an upper limit of $-0.09$ points for \\ce{N2} (Table~\\SIref{tab:paired}). Between 250 and 350~K, the errors of the extended $K(x)$ model for the test MOFs are 5.3\\% to 6.1\\%, 4.5\\% to 5.1\\%, and 2.0\\% to 2.5\\% (Table~\\ref{tab:models}), and against GCMC for the 20 test MOFs they are 6.2\\%, 5.7\\%, and 3.1\\% (Table~\\SIref{tab:gcmc20}). The gain over the $K(x)$ model has two conditions.")

# ------------------------------------------------------------------ Results: fitted isotherm models
# R4-N5, R5-N1 (ADD): values of the extended K(x) model (Figure 5d; Table S, fits with relative weighting)
sub(B, "which the two models share. With the Widom-only model,",
       "which the two models share. With the extended $K(x)$ model, the median errors of the working capacities are 8\\% and 12\\%, and those of the selectivities are 3\\% to 6\\%. With the Widom-only model,")

# ------------------------------------------------------------------ Results: Computational Cost
sub(B, "The computational cost of the reference MPDs is on average 262 core-hours per MOF for the three gases (Figure~\\ref{fig:cost}a).",
       "The TMMC simulations that give the reference MPDs need on average 262 core-hours per MOF for the three gases (Figure~\\ref{fig:cost}a).")       # R4-11
sub(B, "The computational cost of the inputs of the $K(x)$ model and of the extended $K(x)$ model is on average 3.8 core-hours, which is",
       "The inputs of the $K(x)$ model and of the extended $K(x)$ model need on average 3.8 core-hours, which is")                                      # R4-12
# R4-N4, R4-08, R4-16: lengths of the simulations together; processors in a paragraph of their own after them
pp = par(B, "The ratio of 1.5\\% is specific to the protocol used here."); pw = par(B, "The Widom insertions of the inputs have 10,000 cycles,")
cut = " The computational costs are CPU times that were not normalized for the processor."
assert pp.count(cut) == 1
lengths, proc = pp.split(cut); proc = cut.strip() + proc
assert proc.count("Like simulations of the four benchmark MOFs took") == 1
proc = proc.replace("Like simulations of the four benchmark MOFs took", "Simulations of the same kind for the four benchmark MOFs took")
last = " The computational cost of the inputs is 12\\% of the estimated computational cost of GCMC at eight pressures and three temperatures."
assert pw.endswith(last)                                                                                    # R4-N1: this ratio goes to the paragraph on the GCMC route
pw2 = pw[:-len(last)]
a = "The Widom insertions of the inputs have 10,000 cycles,"; assert pw2.startswith(a)
pw2 = "The length of the Widom insertions is also part of the protocol: the insertions of the inputs have 10,000 cycles," + pw2[len(a):]
assert S[B].count(pp + "\n\n" + pw) == 1
S[B] = S[B].replace(pp + "\n\n" + pw, lengths + "\n\n" + pw2 + "\n\n" + proc); N[0] += 1
sub(B, "This is 8.4 times the computational cost of the inputs of the two models. The two routes also differ",
       "This is 8.4 times the computational cost of the inputs of the $K(x)$ model and the extended $K(x)$ model, which thus need 12\\% of the core-hours of this GCMC route. The two routes also differ")   # R4-N1
# R5-N2 (2): the measure of this paragraph (SI, routes from GCMC alone)
sub(B, "At 298~K, the median errors of this route against GCMC are 4.8\\%,", "At 298~K, the median RMSREs of this route against GCMC are 4.8\\%,")
sub(B, "compared with 7.2\\%, 5.4\\%, and 3.0\\% (7.2\\%, 6.4\\%, and 4.3\\%).", "compared with 7.2\\%, 5.4\\%, and 3.0\\% (7.2\\%, 6.4\\%, and 4.3\\%) when the errors of each MOF are pooled over the three temperatures.")
# R4-02, R4-N3: each route with its accuracy and then its computational cost; new paragraph for GCMC at one temperature
sub(B, " The fit at 298~K, moved to other temperatures with the heat of adsorption from the Widom insertion, gives 6.9\\%, 4.7\\%, and 2.8\\% at 250~K and 4.5\\%, 3.4\\%, and 2.2\\% at 350~K, where the extended $K(x)$ model gives 6.9\\%, 5.4\\%, and 3.3\\% and 5.5\\%, 5.4\\%, and 3.1\\%. For these MOFs, GCMC at eight pressures and three temperatures followed by a fit is therefore more accurate than the $K(x)$ model and the extended $K(x)$ model, at 8.4 times the computational cost of their inputs. GCMC at one temperature",
       " For these MOFs, GCMC at eight pressures and three temperatures followed by a fit is therefore more accurate than the $K(x)$ model and the extended $K(x)$ model, at 8.4 times the computational cost of their inputs.\n\nThe fit at 298~K, moved to other temperatures with the heat of adsorption from the Widom insertion, gives 6.9\\%, 4.7\\%, and 2.8\\% at 250~K and 4.5\\%, 3.4\\%, and 2.2\\% at 350~K. At these two temperatures, the extended $K(x)$ model gives 6.9\\%, 5.4\\%, and 3.3\\% and 5.5\\%, 5.4\\%, and 3.1\\%. GCMC at one temperature")
# R4-03, R5-01: repeated in the first sentence of the next paragraph
sub(B, "The prediction has the lower computational cost and gives the MPD, and these computational costs exclude the TMMC simulations of the training MOFs, which are considered below.",
       "The prediction has the lower computational cost and gives the MPD.")
# R4-13
sub(B, "Here $c_{\\mathrm{TMMC}}$ and $c_{\\mathrm{in}}$ are the computational costs of TMMC and of the inputs per MOF, and $C_{\\mathrm{train}}$ is the computational cost of TMMC for the training MOFs.",
       "Here $c_{\\mathrm{TMMC}}$, $c_{\\mathrm{in}}$, and $C_{\\mathrm{train}}$ are the computational costs of TMMC per MOF, of the inputs per MOF, and of TMMC for the training MOFs.")
# R4-09
sub(B, "the ratio of the first computational cost to the second is 1.4", "the ratio of the computational cost of TMMC for all MOFs to that of the $K(x)$ route is 1.4")
# R4-10, R4-N6
sub(B, "A smaller training set lowers these numbers of MOFs and raises the errors.", "A smaller training set raises the errors and lowers the number of MOFs at which the ratio reaches a given value.")
sub(B, "With 200 training MOFs, the ratio reaches the same values at 1,100, 2,400, and 5,700 MOFs", "With 200 training MOFs, the ratio reaches 5, 10, and 20 at 1,100, 2,400, and 5,700 MOFs")
# R4-N2, R4-01, R5-02, R5-04: the comparison with GCMC including the training set in one paragraph; the repeated reason removed
mv = " Relative to GCMC at eight pressures and three temperatures, the computational cost of the training set is recovered after approximately 14,000 MOFs, or 1,900 MOFs with 200 training MOFs."
assert S[B].count("(Section~\\SIref{sec:learning})." + mv + "\n\n") == 1
S[B] = S[B].replace("(Section~\\SIref{sec:learning})." + mv + "\n\n", "(Section~\\SIref{sec:learning}).\n\n"); N[0] += 1
sub(B, "The difference in computational cost decides for large numbers of structures. A non-isothermal process model, such as that of a vacuum pressure swing adsorption cycle, needs the temperature dependence of the isotherms, so that the GCMC route needs more than one temperature. For one million structures, GCMC at eight pressures and three temperatures would need",
       mv.strip() + " For larger numbers of structures, the difference in computational cost is decisive. For one million structures and a non-isothermal process model, such as that of a vacuum pressure swing adsorption cycle, GCMC at eight pressures and three temperatures would need")

# ------------------------------------------------------------------ Scope and Limitations
# R4-14
sub(B, "They were assembled from every fourth macrostate,", "First, the reference MPDs were assembled from every fourth macrostate,")
sub(B, "They end at $\\Nmax = \\lfloor 1.1\\,\\Nsat \\rfloor$,", "Second, they end at $\\Nmax = \\lfloor 1.1\\,\\Nsat \\rfloor$,")
sub(B, "The TMMC code does not count the insertion trials", "Third, the TMMC code does not count the insertion trials")
# R4-07
sub(B, "The models were tested on one database. Each model is trained on the reference MPDs of one adsorbate, so that a new adsorbate needs reference MPDs of its own. TMMC simulations for a random sample of the structures need to be run as a check before the models are applied to another database. The data set was not filtered by pore access.",
       "The models themselves were tested on one database. TMMC simulations for a random sample of the structures therefore need to be run as a check before the models are applied to another database. The data set was not filtered by pore access. Each model is trained on the reference MPDs of one adsorbate, so that a new adsorbate needs reference MPDs of its own.")

# ------------------------------------------------------------------ Conclusions
# R4-04
sub(B, "In a cross-validation over clusters of related structures, the extended $K(x)$ model, which takes the inputs of the three gases and five geometric descriptors, gives median errors of the isotherms of the 2,064 MOFs at 298~K, between 0.05 and 100~bar, of 6.4\\% for \\ce{CO2}, 4.8\\% for \\ce{CH4}, and 2.3\\% for \\ce{N2}.",
       "In a cross-validation over clusters of related structures, the median errors of the isotherms of the 2,064 MOFs at 298~K, between 0.05 and 100~bar, are 6.4\\% for \\ce{CO2}, 4.8\\% for \\ce{CH4}, and 2.3\\% for \\ce{N2}. These are the errors of the extended $K(x)$ model, which takes the inputs of the three gases and five geometric descriptors.")
# R4-06
sub(B, "the errors of the extended model are at most 5.7\\%, 5.1\\%, and 2.5\\% at 250, 298, and 350~K. Both sets of errors are relative to the reference MPDs.",
       "the errors of the extended model at 250, 298, and 350~K are at most 5.7\\%, 5.1\\%, and 2.5\\% for the three gases. The errors of the cross-validation and of the test MOFs are relative to the reference MPDs.")
# R5-N12, R4-15: the fitted isotherm models with the accuracy (order of the body); "with ... with" resolved
fm = " Isotherm models fitted to the predicted isotherms reproduce the \\ce{CO2} working capacities of the fits to the reference MPDs with median errors of 8\\% and 12\\% with the extended model."
assert S[B].count(fm) == 1; S[B] = S[B].replace(fm, ""); N[0] += 1
sub(B, "the errors are 6.2\\%, 5.7\\%, and 3.1\\%. The accuracy comes from the simulated inputs.",
       "the errors are 6.2\\%, 5.7\\%, and 3.1\\%. Isotherm models fitted to the isotherms predicted by the extended model reproduce the \\ce{CO2} working capacities of the fits to the reference MPDs with median errors of 8\\% and 12\\%. The accuracy comes from the simulated inputs.")
# R4-05
sub(B, "The computational cost of the inputs of the model is on average 3.8 core-hours per MOF for the three gases, which is 1.5\\% of that of the transition-matrix Monte Carlo (TMMC) simulations that give the reference MPDs and one eighth of the estimated computational cost of GCMC at eight pressures and three temperatures.",
       "The inputs of the model need on average 3.8 core-hours per MOF for the three gases. This is 1.5\\% of the computational cost of the transition-matrix Monte Carlo (TMMC) simulations that give the reference MPDs and one eighth of that estimated for GCMC at eight pressures and three temperatures.")

for f, s in S.items():
    (T / f).write_text(s)
print("changes:", N[0])
