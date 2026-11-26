"""Review copy of version 98 for the students: only what the students can check is set in red.
The values and rewordings that rest on the analysis of this workspace (former [A] and [B]) were checked here and are not marked.
[A] explanatory sentence added to Theory and Methods (former [C]); [B] statement not checked against its source or the students' records (former [D]).
Usage: python3 -I mark_review.py main   (writes /home/claude/x/v98r/tex from /home/claude/x/v98/tex)
       python3 -I mark_review.py si     (marks /home/claude/paper/si.tex in place; regenerate it afterward with si_tables.py)
The clean sources of version 97 are not changed."""
import json, pathlib, shutil, sys
KEEP = {"C": "A", "D": "B"}
def wrap(s, tag, a, where):
    if tag not in KEEP:
        assert s.count(a) == 1, (where, tag, s.count(a), a[:80]); return s
    tag = KEEP[tag]
    assert s.count(a) == 1, (where, tag, s.count(a), a[:80])
    return s.replace(a, "{\\color{red}" + a + "\\textsuperscript{\\textbf{[" + tag + "]}}}")
MAIN = {
"b1_intro.tex": [
 ("D", "Most of them predict a scalar, such as the uptake or the selectivity at one state point, and models that take the pressure as an input trace an isotherm point by point.\\cite{Anderson2020,GercinadeVilas2026}"),
 ("D", "Models trained on GCMC isotherms have gone further and predicted the single-component isotherms of many molecules in libraries of MOFs\\cite{Yu2023} and the \\ce{CO2} uptake of MOFs at 19 pressures together with the heat of adsorption.\\cite{Lin2025}"),
 ("D", "For hydrogen, a meta-learning model predicted the loading of many materials jointly over wide ranges of temperature and pressure, more accurately than models fitted to each material separately.\\cite{Sun2021}"),
 ("D", "and a graph neural network predicts the spatial probability distribution of an adsorbate site in a MOF at a fixed state point.\\cite{Burner2026}"),
 ("D", "Models have also been trained on partition functions from flat-histogram simulations, for bulk fluids\\cite{Desgranges2018} and for adsorption in MOFs and covalent organic frameworks.\\cite{Desgranges2020} To our knowledge, however, no model trained on a set of MOFs has predicted the MPD of a MOF outside its training set."),
 ("D", "with the Langmuir model for MOFs\\cite{Tang2018} and with the statistical model of Ruthven for zeolites.\\cite{Ruthven1971,Garcia2013}"),
],
"b4_methods.tex": [
 ("C", "It is the histogram of $N$ that a long GCMC simulation at $(T,P)$ would record, and the loading that GCMC reports is the mean of this histogram."),
 ("C", "The two factors of eq~\\ref{eq:mpd} have different roles. The factor $(\\beta P)^N/N!$ is the weight of $N$ molecules of an ideal gas at the pressure of the reservoir, and the pressure enters nowhere else. The factor $Z_N$ contains the framework and the interactions, and it does not depend on the pressure."),
 ("C", "$K(N)$ measures how favorable it is to add one more molecule to a cell that holds $N$ molecules."),
 ("C", "An insertion at a favorable site has a large Boltzmann factor, and an insertion that overlaps with the framework or with an adsorbed molecule contributes almost nothing, so that $K(N)$ falls toward zero as the pores fill."),
 ("C", "the MPD is built up from the empty cell by adding one molecule at a time."),
 ("C", "$K(0)$ is the loading, in molecules per simulation cell, that Henry's law gives at the reference state."),
 ("C", "A higher pressure thus raises the weight of the macrostates with many molecules, and the distribution moves to higher loading."),
 ("C", "The last term describes how the Boltzmann factors of the configurations change with the temperature."),
 ("C", "A macrostate with a more negative mean energy gains weight when the temperature falls."),
 ("C", "in which the factor in parentheses is the fraction of the sites that are free."),
 ("C", "It is the logarithm of $K$ relative to its value in the empty framework: $g$ is zero at zero loading and becomes more negative as the insertion of a further molecule becomes less favorable."),
 ("C", "$K(0)$ and $\\Nsat$ fix where the curve of $K$ starts and where it ends, and $\\UW$ and $\\Usat$ are the energies per molecule at these two ends."),
 ("C", "which are ensembles of small decision trees fitted one after another, each to the residual of those before it."),
 ("C", "which puts frameworks with different capacities on one axis from 0 to 1."),
 ("C", "A prediction for a new MOF thus has four steps. The regression gives $g$ at fixed fractional loadings from the four input quantities. Equation~\\ref{eq:g} with $K(0)$ from the Widom insertion gives $K(N)$, and eq~\\ref{eq:fromK} gives the MPD at the reference state. Equation~\\ref{eq:reweight}, with the predicted energies, moves the MPD to the pressure and the temperature of interest. Equation~\\ref{eq:loading} gives the loading."),
 ("C", "A database of experimental structures contains repeated and closely related entries of one framework, and an error measured for a near copy of a training structure understates the error for a new framework."),
 ("C", "The simulation thus stays at $N$ molecules and records only how often such a move would be accepted."),
 ("C", "The number of macrostates differs from framework to framework, whereas a regression needs targets of a fixed length."),
 ("C", "An RMSRE of 5\\% thus means that the predicted uptake deviates from the reference uptake by 5\\% in the root-mean-square sense over this pressure range. Because the deviation is relative and the pressures are spaced logarithmically, each decade of pressure has the same weight."),
 ("C", "Two models are compared through the difference of their errors for the same cluster (paired difference), whose median over the clusters is reported with a CI from the same resamples."),
 ("C", "A process simulator takes the parameters of an isotherm model instead of isotherm points."),
 ("B", "The 388 structures that are not used are the 206 structures that share a cluster with a test structure and the remaining 182 validation structures"),
 ("B", "The remaining 201 test structures, in 165 clusters, are the test MOFs of this work"),
 ("B", "The statistical uncertainty of $\\KH$ has a median of 0.3\\% to 0.8\\% for the long insertions and of 1.1\\% to 2.5\\% for the short insertions, and it is above 10\\% for 67 and for 225 of the 2,064 structures for \\ce{CO2}"),
 ("D", "These are the charges that Makrodimitris et al.\\cite{Makrodimitris2001} used with the nitrogen model of Murthy et al.,\\cite{Murthy1980} and they are 16\\% smaller in magnitude than the charges of TraPPE ($-0.482\\,e$ and $+0.964\\,e$)."),
 ("D", "which is close to the number in the NVT+W simulations of Witman et al.\\cite{Witman2018} (at least $3.2 \\times 10^{4}N$)"),
],
"b2_results_a.tex": [
 ("B", "with the $K(x)$ model (7.4\\%; Langmuir model, 17.6\\%)"),
 ("A", "The median paired differences between the two models are $-1.6$, $-0.9$, and $-0.3$ percentage points, and their CIs exclude zero (Table~\\SIref{tab:ext})."),
 ("A", "and mean absolute errors of 0.16, 0.09, and 0.03~mol/kg"),
 ("A", "13.1\\% (\\ce{CO2}), 10.5\\% (\\ce{CH4}), and 6.1\\% (\\ce{N2}) with the extended $K(x)$ model"),
 ("A", "the central 95\\% of the medians of the extended $K(x)$ model span 5.8\\% to 7.3\\% for \\ce{CO2}, 4.2\\% to 5.6\\% for \\ce{CH4}, and 2.0\\% to 2.7\\% for \\ce{N2}."),
 ("A", "the medians of the test set (5.7\\% and 6.9\\%) lie just below the ranges, at the second and the first percentile of the random sets"),
 ("A", "fall from 5.1\\%, 4.7\\%, and 1.5\\% to 2.9\\%, 2.5\\%, and 0.9\\% with the extended $K(x)$ model."),
 ("A", "the errors of the extended $K(x)$ model are 6.1\\%, 5.0\\%, and 2.3\\% without these structures in the training set and 6.0\\%, 4.9\\%, and 2.3\\% with them."),
 ("A", "the two models then give 5.4\\%, 4.3\\%, and 2.0\\% and 7.0\\%, 5.1\\%, and 2.4\\% (Table~\\SIref{tab:clsets})."),
 ("B", "For the $K(x)$ model, the median root-mean-square difference between the predicted and the reference $\\ln K$ is 0.66, 0.43, and 0.09,"),
 ("A", "the errors of the two models are within 0.5 percentage points of those at 298~K."),
 ("A", "the errors of the extended $K(x)$ model are 5.3\\% to 6.1\\% for \\ce{CO2}, 4.5\\% to 5.1\\% for \\ce{CH4}, and 2.0\\% to 2.5\\% for \\ce{N2}."),
 ("A", "the errors of the extended $K(x)$ model are 5.2\\%, 5.1\\%, and 2.6\\% at 250~K and 6.2\\%, 4.3\\%, and 2.0\\% at 350~K,"),
 ("B", "reweighted with the energies predicted by the $K(x)$ model"),
 ("A", "the errors of the extended $K(x)$ model are then 5.1\\%, 5.0\\%, and 2.5\\%, compared with 5.3\\%, 5.1\\%, and 2.5\\% with these pressures,"),
 ("A", "the extended $K(x)$ model with 3.1\\% to 6.9\\%,"),
 ("B", "the second-order form gives 5.2\\%, 4.1\\%, and 2.0\\% at 400~K with the extended $K(x)$ model"),
],
"b3_results_b.tex": [
 ("B", "and the errors are lowest with all four."),
 ("B", "($K(x)$ without energies in Figure~\\ref{fig:accuracy})"),
 ("B", "($K(x)$ without $\\Usat$)"),
 ("A", "from the extended $K(x)$ model have Spearman coefficients of 0.97 and 0.96 with those from the reference MPDs."),
 ("A", "the coefficients of the two models are 0.96 to 0.98 and 0.91 to 0.97"),
 ("A", "For each of the six quantities and both models,"),
 ("A", "The median errors of the two working capacities are 9\\% and 13\\% with the extended $K(x)$ model,"),
 ("A", "With the extended $K(x)$ model, the \\ce{CO2} working capacities of the two fitted models agree with median errors of 8\\% and 12\\%."),
 ("A", "agree with median errors of 3\\% to 6\\% (Spearman coefficients of 0.98 to 1.00)."),
 ("B", "Simulations of the same kind for the four benchmark MOFs took 1.2 to 1.3 times longer on the slower nodes."),
 ("B", "which thus need 12\\% of the core-hours of this GCMC route."),
 ("B", "the median RMSREs of this route against GCMC"),
 ("B", "when the errors of each MOF are pooled over the three temperatures."),
 ("B", "With 200 training MOFs, the ratio reaches 5, 10, and 20 at 1,100, 2,400, and 5,700 MOFs"),
 ("B", "For larger numbers of structures, the difference in computational cost is decisive."),
 ("A", "(6.2\\% and 5.7\\% with the extended $K(x)$ model)"),
 ("D", "Inputs from machine-learned interatomic potentials\\cite{Yang2022,Goeminne2023,Sriram2026,Li2024graspa} were not tested either."),
],
"b5_back.tex": [
 ("D", "The MPDs, macrostate energies and their variances, Widom results, saturation loadings and energies, transition probabilities of the sampled macrostates, descriptors, data split, trained models, predictions, timings, and GCMC benchmark data will be deposited on Zenodo upon publication."),
 ("D", "The analysis and figure scripts (\\url{https://github.com/siahthong/MPD_MLprediction})"),
],
}
SI = [
 ("D", "and interpolation is required.\\cite{Mazur2024}"),
 ("D", "Of its 8,856 all-solvent-removed entries,"),
 ("D", "These filters left 2,910 structures."),
 ("D", "among them Intel Xeon E5-2650 v4, Xeon Silver 4116, and Xeon Silver 4214 (nodes SG01 to SG10) and AMD EPYC 7662 (nodes SG12 to SG14)"),
 ("B", "so that the variance model raises the errors by at most \\V{vm.refvar.cost} percentage points."),
 ("B", "Up to 800 training MOFs, the TMMC simulations of the selected MOFs need fewer core-hours than those of a random subset of the same size."),
]
count = {}
if sys.argv[1] == "main":
    src, dst = pathlib.Path("/home/claude/x/v98/tex"), pathlib.Path("/home/claude/x/v98r/tex")
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(src, dst)
    for f, marks in MAIN.items():
        s = (dst / f).read_text()
        for tag, a in marks:
            s = wrap(s, tag, a, f)
            if tag in KEEP: count[KEEP[tag]] = count.get(KEEP[tag], 0) + 1
        (dst / f).write_text(s)
    json.dump(count, open("/home/claude/x/v98r/count_main.json", "w"))
else:
    p = pathlib.Path("/home/claude/paper/si.tex"); s = p.read_text()
    for tag, a in SI:
        s = wrap(s, tag, a, "si.tex")
        if tag in KEEP: count[KEEP[tag]] = count.get(KEEP[tag], 0) + 1
    p.write_text(s)
    json.dump(count, open("/home/claude/x/v98r/count_si.json", "w"))
print(sys.argv[1], count)
