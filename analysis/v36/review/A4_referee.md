# A4. Mock referee report for JACS Au

Manuscript: "Physics-Informed Machine Learning of Macrostate Probability Distributions for CO2, CH4, and N2 Adsorption in Metal-Organic Frameworks", version 35 (main text, 42 pages) with Supporting Information.

Referee expertise: molecular simulation of adsorption (GCMC, flat-histogram and transition-matrix Monte Carlo, Widom insertion), MOFs, adsorption process modeling, machine learning.

What I read: the v35 main text and SI in full, the numbers of record, the pilot of 22 Nov in the project log, and the IsoMPD README, model card, and process-simulator note. Triples of numbers are for CO2 / CH4 / N2 throughout. Section 10 lists a few checks that I ran on the project data without changing any file; their results are marked "my check" and should be confirmed by the authors before they are used.

## Summary (under 200 words)

The work is careful and unusually candid, and its arithmetic checks out. It is not a JACS Au paper in its present form. By the authors' own tables, GCMC at eight pressures is more accurate at about the same cost, the Langmuir model yields nearly the same shortlist, and the saving of the four-input model exists only against TMMC, which the text itself calls the wrong comparator. The remaining selling point, isotherms at several temperatures from one calculation, is not tested against the obvious alternative (GCMC at one temperature with isosteric heats); in my emulation that alternative is at least as accurate for CO2 and CH4. The temperature range, the process relevance, and the transfer to other databases are asserted beyond the evidence in the abstract, while the body is honest. Two points a specialist would add: 30% to 49% of the test MOFs have pore-limiting diameters below the kinetic diameters of the gases, and the model inputs are per simulation cell, so predictions change by about the model error when the supercell is doubled. Recommendation: reject for JACS Au as it stands (major revision at a specialist journal). Five changes are listed in Section 9.

## 1. Summary of the claims

1. The MPD of a gas in a rigid MOF can be written through the ratio K(N) of successive macrostate probabilities, whose first value is fixed exactly by the Henry coefficient from a Widom insertion. A regression (gradient-boosted trees, one per node) trained on TMMC reference MPDs of 1,653 CoRE MOF 2024 structures predicts K at 13 fractional loadings, and the macrostate energies, from four numbers: K_H and U_W from one Widom insertion, N_sat and U_sat from one GCMC run at 273 K and 100 bar.
2. For 201 test MOFs the isotherms from the predicted MPD have median errors of 6.9 / 4.7 / 2.2% at 298 K between 0.05 and 100 bar, against 17.6 / 12.2 / 6.4% for a Langmuir model with the same K_H and N_sat, and 5.9 to 7.1 / 4.2 to 5.0 / 1.9 to 2.6% from 250 to 350 K.
3. The saturation energy improves the prediction at no cost; inputs from the other two gases and five geometric descriptors lower the errors by a further 16% to 27%.
4. Predicted isotherms rank MOFs by CO2 working capacity and ideal selectivity (Spearman 0.92 to 0.98), and Langmuir models fitted to them for process simulation agree with fits to the reference MPDs (working capacities within 10% to 12%, competitive selectivities within 3% to 8% with a fit that weights low pressure).
5. The inputs cost 8.4 core-hours per MOF against 262 for TMMC. GCMC at eight pressures with a dual-site fit is more accurate (about 2%) at 1.3 times the cost but is said to need repetition at each temperature. With the training set included, the cost falls 5, 10, and 20 times below that of TMMC at 9,600, 24,000, and 86,000 MOFs.
6. With N_sat predicted from pore geometry, a Widom insertion alone gives 12.3 / 8.3 / 4.5%, proposed for a first ranking.

## 2. Novelty and significance for JACS Au

What is new. (a) The representation: learning the loading dependence of the insertion factor relative to an exact Widom anchor, at fixed fractional loading, in place of learning ln Pi or the uptake. The control in SI Table S17 shows convincingly that this target, and not the learner, carries the gain. (b) A data set of 6,192 single-component MPDs with energies and variances. (c) An honest cost account that includes the training set and a comparison with the cheap alternative.

What is not new. Building an isotherm from the Henry coefficient and a saturation loading (ref 28; Ruthven's model), energy-based inputs, TMMC with sparse macrostates and interpolation (refs 22, 24), and machine learning of full isotherms for unseen MOFs with pressure as an input (ref 34) and, in later work listed in Section 6, temperature.

The novelty sentence is true for the object and weaker for the function. "No model trained on a database of MOFs has predicted the MPD of an unseen MOF" may well be correct (Section 6). But nothing in the applications of this paper uses the distribution beyond its mean and its first temperature derivative. Equation 5 already says that a model of K(N) is a model of the isotherm written as pressure at given loading, and the macrostate energies are the isosteric heat curve in another form. My check: the finite-size difference between isotherms from MPDs of one and two simulation cells with the same K(x) is 0.3% to 0.7%. A referee will therefore read the contribution as "isotherm and heat curve of an unseen MOF from two cheap simulations", and for that capability there is prior art to be discussed. The MPD would earn its place if the paper used what only a distribution gives: steps, coexistence, hysteresis (water, mesopores), or mixtures. It does not.

Significance, taken from the authors' own results.
- For one temperature, "the predicted MPD offers no advantage in accuracy over GCMC at eight pressures", at 8.4 against 10.6 core-hours.
- For the stated use, first-stage ranking, "a shortlist of this size therefore does not separate the K(x) model from the Langmuir model".
- The savings exist only relative to TMMC for every MOF, while "the fair comparison is not with the reference MPD but with GCMC at a few pressures". Against GCMC the training cost is recovered after 16,000 to 200,000 MOFs.
- The domain is narrow: three small gases, one model per gas, rigid frameworks, generic force field, no open metal sites, fewer than 200 molecules per cell, single components.
- The CoRE MOF structures that pass the paper's own filters number about 2,100, and all of them were simulated. Every saving quoted is therefore a projection onto other databases, for which the model was not tested.

Is this a JACS Au paper? Not as it stands. It is a sound methods paper for a specialist readership (JCTC, J. Chem. Inf. Model., Langmuir, ACS Engineering Au, Digital Discovery). JACS Au asks for an advance of consequence beyond the specialty, and here the conclusion of the paper is that an established route does as well or better at similar cost.

What would make it one (any one of these, demonstrated and not projected):
1. A use that the standard route cannot serve. The clearest is an expensive energy model (machine-learned or DFT-quality), where a Widom insertion is affordable and an isotherm is not. That needs the test the authors name and did not make: a closure trained on classical MPDs applied to inputs from the expensive model, checked against a handful of isotherms.
2. One closure for many adsorbates. The pooled three-gas model is about as good as the single-gas models (6.6 / 5.5 / 2.4% against 6.9 / 4.7 / 2.2%), which hints at a common law. With adsorbate descriptors, six to eight gases, and a leave-one-gas-out test that works, the paper would state something general about adsorption in MOFs: the loading dependence of the excess chemical potential follows from two end points and two energies. My check supports this direction: a linear model in three intensive inputs already gives 7.8 / 6.4 / 3.0%.
3. A completed chain to process performance for a large set, with the winners confirmed by full simulation, showing a decision that changes because isotherms at several temperatures were available.
4. A case where the distribution matters (stepped isotherms).

## 3. Major concerns

Each item states the concern, the evidence in the manuscript or SI, and what is missing.

### 3.1 The comparator for the multi-temperature claim is missing

The abstract says GCMC "must be repeated at each temperature". It need not be. Every GCMC state point also gives the isosteric heat (from the energy and particle-number fluctuations, or from the mean energies), and the Clausius-Clapeyron shift at constant loading is a first-order temperature extrapolation of the same order as eq 6. The cost comparison that favors the model (32 core-hours for three temperatures, break-even at 16,000 to 19,000 MOFs) rests on this point.

Evidence in the manuscript: one clause, "or supplemented with adsorption enthalpies". No test.

My check (Section 10): eight GCMC pressures at 298 K only, loadings and isosteric heats taken from the reference MPD, pressures shifted at constant loading, dual-site fit at each temperature, scored against the same reference as the model. Without noise the median errors at 250 / 278 / 298 / 318 / 350 K are 4.0 / 2.0 / 1.4 / 1.8 / 3.2% for CO2, 2.6 / 1.5 / 1.4 / 1.5 / 2.1% for CH4, and 1.6 / 0.5 / 0.4 / 0.4 / 1.1% for N2. With 2% noise in the loadings and 1 kJ/mol in each heat they are 4.5 / 2.4 / 2.1 / 2.5 / 4.2%, 4.0 / 2.3 / 1.9 / 2.3 / 3.8%, and 4.1 / 2.0 / 1.3 / 1.7 / 3.0%. The K(x) model has 5.9 / 6.9 / 6.9 / 7.1 / 6.6%, 5.0 / 5.0 / 4.7 / 4.6 / 4.2%, and 2.6 / 2.3 / 2.2 / 2.0 / 1.9%. So this route, at 10.6 core-hours, is more accurate than the K(x) model for CO2 and CH4 at all five temperatures and for N2 from 278 to 318 K; with noisy heats it is worse for N2 at 250 and 350 K. Against the extended model (4.3 / 5.1 / 5.0 / 5.1 / 4.7%, 4.2 / 4.0 / 4.0 / 3.9 / 3.7%, 1.9 / 1.8 / 1.7 / 1.7 / 1.6%) the picture is closer: with noisy heats the GCMC route is better for CO2 and CH4 from 278 to 318 K, about equal at 250 and 350 K, and worse for N2 except at 298 K. The emulation favors GCMC in the ways the authors already list, and the noise of the heats is my assumption. The point stands regardless of the exact numbers: the central advantage claimed in the abstract has not been tested against the alternative any practitioner would use.

Needed: this comparison with real GCMC heats for a sample, and a restatement of what the model offers that GCMC at one temperature does not.

### 3.2 The cost of TMMC, and with it every cost ratio, reflects a choice of run length

TMMC used 100,000 + 100,000 cycles per macrostate; GCMC used 10,000 + 20,000 per state point. From SI Tables S25 and S26 the cost per cycle is nearly the same (UiO-66, CO2: 9.2 against 8.6 microcore-hours per cycle; data-set means: about 23 against 15). At equal cycles per simulation TMMC at every fourth macrostate would cost about 39 core-hours per MOF, which is 1.3 times GCMC at 22 pressures, not 9 times. The headline "262 against 8.4", the factor of 31, the limit of 32, and the series 5, 10, 20 times all scale with this choice.

Evidence in the manuscript: the cycle numbers are stated (Methods, SI S10); no convergence test of the MPD against cycles per macrostate is given. The only accuracy figure, 1.5% against GCMC, is at the statistical error of the GCMC points themselves (mean 1.9%), so it does not show that 200,000 cycles were needed.

Needed: isotherm error against cycles per macrostate for a few MOFs, and costs quoted at equal accuracy. This cuts both ways. A shorter protocol shrinks the claimed saving over TMMC, but it also shrinks the training cost; at 30,000 cycles the training set would cost about 66,000 core-hours and the break-even against GCMC at three temperatures would fall to about 2,800 MOFs.

### 3.3 The reference data are validated on four MOFs, and one of the four fails for CO2

All errors are measured against TMMC reference MPDs. Their agreement with GCMC is shown for four MOFs (twelve systems), all of them in the training set. Four of the 36 cases are at 7% to 16% (CO2 in MFU-5 at three temperatures, N2 in ZIF-9 at 298 K), and the note SI1 says one GCMC isotherm is itself in doubt. The SI also reports two bookkeeping defects of the simulation code: ghost insertions at N = 0 without adsorbate electrostatics (bypassed with the Widom value) and uncounted insertion trials, visible in 48% (CH4) and 67% (N2) of the sampled macrostates, for which the estimated effect is "a lower bound" and "no correction was applied". The MPDs are assembled from every fourth macrostate and are truncated at 1.1 N_sat.

Evidence: SI Sections S1.4, S1.5, S2.2 to S2.4, Tables S4 and S5. This is honest reporting, and each effect is argued to be small, but the argument rests on four structures. Two consequences follow. First, a median reference error of 1.5% with a tail to 16% is not small against model errors of 2% to 7%; for N2, differences between models of 0.1 to 0.5 points are below the accuracy of the reference, whatever the bootstrap interval says, because the bootstrap resamples MOFs and does not include label error. Second, the test metric cannot detect a systematic error shared by reference and prediction.

Needed: GCMC at eight pressures for a random sample of 50 to 100 test MOFs (about 500 to 1,000 core-hours per temperature by Table 4), with the reference MPD and the predicted MPD both scored against it. This is cheap relative to the 559,000 core-hours already spent and would settle 3.3 and part of 3.4 together.

### 3.4 The range "0.05 to 100 bar at 250 to 350 K" is claimed beyond what was tested

- Outside 298 K the reference is itself a first-order extrapolation. GCMC was compared at 278 to 318 K only, for the four training-set MOFs. The authors' second-order estimate changes the reference loadings at 350 K by a median of 1.5% and a 90th percentile of 2.7% for CO2, and "the size of the third-order term is not known".
- At 250 K the largest macrostate holds more than 1% of the probability at 100 bar for 36% / 58% / 92% of the reference MPDs, and the text concludes that "at 250 K the isotherms are therefore reliable up to approximately 10 bar". The abstract and the Conclusions nevertheless give 0.05 to 100 bar from 250 to 350 K.
- Pressures are fugacities with the fugacity coefficient set to one. Bulk CO2 condenses at about 18 bar at 250 K, 35 bar at 273 K, and 64 bar at 298 K, and the saturation fugacities are lower still (my estimate, to be checked with an equation of state: about 15, 27, and 45 bar). The upper part of the CO2 window (roughly a tenth of the 47 points at 298 K and a quarter at 250 K) therefore corresponds to a liquid reservoir. No process operates there, and the isotherm is flat there, so these points lower the error without testing anything.
- Predicted and reference MPD share the same N_max, which is a model input. At high pressure and low temperature both are pinned at the same cap, so agreement is partly by construction. The fall of the errors below 250 K in Figure 5 is this effect, as the text says.

Evidence: Figure 5d, SI Tables S20 to S22, and the limitations paragraph address the first two points candidly. Note T1 (GCMC at 250 and 350 K) is open. Nothing addresses the fugacity point.

Needed: T1, a window per gas and temperature that ends below the bulk saturation fugacity and below the truncation limit, and an abstract that states the tested range.

### 3.5 Process relevance is asserted and not shown

The motivation, the title of two sections, and the Conclusions ("the predicted MPDs carry over to the quantities that a process model uses") rest on working capacities and selectivities at 298 K. These are adsorbent metrics. The process literature has shown repeatedly that they rank materials poorly for purity, recovery, and energy, and that the N2 isotherm matters as much as the CO2 isotherm for vacuum swing capture (references in 6.3, from memory). No cyclic simulation is in the paper. The fitted extended Langmuir model shares the CO2 capacities among the gases and deviates from the very isotherms it was fitted to by 10.6% (N2) and 7.1% (CH4) between 0.1 and 10 bar; its competitive selectivities are never compared with a mixture simulation. Note P2 records that an earlier predictor gave 64% agreement in qualification, a rank correlation of the cost of 0.52, and a cost error of 21%. If the K(x) model gives numbers of that kind, the process framing cannot stay.

Evidence: none for process outputs. Table 3 compares a fit with a fit.

Needed: the process re-evaluation (P2), reported whatever it shows, or removal of "process" from the claims. A mixture check for a few MOFs (binary GCMC or the mixture MPDs of refs 21 and 24) for the extended Langmuir step.

### 3.6 The baselines flatter the model, and the abstract quotes only the weakest one

The abstract compares with a Langmuir model whose capacity is the GCMC loading at 273 K and 100 bar. The SI shows that one fitted constant per gas brings Langmuir to 12.7 / 8.3 / 4.9%. A fair ladder needs two more rungs, which I computed:
- The mean curve g(x) of the training set, with no MOF-specific learning: 13.2 / 7.5 / 5.4%.
- A linear model of g at each node in three intensive inputs (ln of K(0)/N_max, U_W, U_sat): 7.8 / 6.4 / 3.0%.
- The K(x) model: 6.9 / 4.7 / 2.2% (I reproduce the paper's values exactly).

Read this way the result is clearer and still positive: a universal curve removes 16% to 39% of the Langmuir error, the MOF-specific inputs remove a further 37% to 59% of what is left, and trees add little over a linear form for CO2 and more for CH4 and N2. But "removes 60% to 65% of the error of the Langmuir model" is measured against a straw man, and "machine learning" contributes less than the framing suggests. For the Widom-only route the fair baseline at equal cost, Langmuir with the predicted N_sat, is not reported; the route as published (12.3 / 8.3 / 4.5%) lands at the level of Langmuir with a simulated N_sat and a fitted capacity factor (12.7 / 8.3 / 4.9%), which shows how much of the gain of the closure the error of the predicted capacity consumes.

Evidence: SI Section S5.1 and Table S13 (fitted capacity); nearest-MOF baselines in Table 1. The mean-curve and linear baselines are absent.

### 3.7 The inputs are extensive, so the prediction depends on the choice of supercell

K(0) and N_max are per simulation cell. Only their ratio is intensive, yet both enter the trees separately, and the extended model adds the cell mass. The same crystal in a larger supercell has the same isotherm per kilogram. My check: doubling the cell (ln K(0) plus ln 2, N_max times 2, energies unchanged) changes the predicted isotherm of the test MOFs by a median of 5.7 / 4.4 / 2.0% (90th percentile 11.3 / 9.0 / 5.1%); halving gives 6.7 / 4.3 / 2.4%. That is the size of the model error itself. The trees use cell size as a proxy for the kind of MOF. This is harmless inside one protocol and wrong for any other cutoff or supercell rule, which is exactly the situation of a new database. It also sits badly with the label "physics-informed".

Evidence in the manuscript: none; the README says inputs must be computed with the same settings.

The remedy is simple. My check: the same regression with per-mass inputs (Henry coefficient, saturation loading, their ratio, U_W, U_sat) gives 6.7 / 4.7 / 2.3%, the same accuracy, and is invariant by construction.

### 3.8 The data set is dominated by structures that a screening would discard, and excludes those it would keep

- From the benchmark inputs of the package: 61 of the 201 test MOFs (30%) have a pore-limiting diameter below 3.30 Å, 87 (43%) below 3.64 Å, and 99 (49%) below 3.80 Å (the kinetic diameters of CO2, N2, and CH4), and 61 have zero accessible surface area. Two of the four benchmark MOFs (ZIF-9, 2.46 Å; ZIF-20, 2.91 Å) are in this class. Monte Carlo insertion fills such pores regardless of access, and the manuscript mentions neither a diffusion-based filter nor pocket blocking. A reader from the adsorption community will ask for all errors restricted to accessible structures.
- Open-metal-site MOFs are removed. They are the frameworks with a few strong sites, where K(N) changes fast at low loading, which the MFU-5 case shows to be hard for both the sparse sampling and the model.
- The cap of 200 molecules per cell removes 775 of 2,910 validated structures (27%), the high-capacity ones, by a criterion that depends on the supercell. Forty more are removed without a stated criterion (note M4).

Evidence: the exclusions are stated; their effect on the errors is not shown. The pore-size point is not mentioned.

Needed: errors for the subset with pore-limiting diameter above the kinetic diameters; a statement on blocking; and either a small set of open-metal-site and large-cell MOFs as an out-of-domain test or a plain statement that the model does not cover them.

### 3.9 Transfer and the split

The projections to 13,512 and 137,953 hypothetical MOFs assume transfer, "which was not tested". Hypothetical databases contain open metal sites and large cells, both excluded here. Only 6 to 11 test MOFs lie beyond the 95th percentile of the training distance, and that distance predicts the error weakly (Spearman 0.20 to 0.29 for the K(x) model), so the proposed check has limited power. On the split: 47% of the structures have no topology label and form their own groups, so for half the data the grouped split is a random split, and the duplicate search looks for structures with the same density, mass, and energy, which finds copies and not near-copies. Copying the curve of the nearest training MOF gives 8.2 / 4.9 / 1.9%, close to the model. The cross-validation gives 7.6 / 5.1 / 2.4% against 6.9 / 4.7 / 2.2% on the single test split, so the headline numbers are on the favorable side.

Evidence: SI Section S4 and Tables S11 and S14.

Needed: cross-validated numbers as the headline; errors by structural similarity to the training set; a transfer test on 50 to 100 structures of one hypothetical database (about 14,000 to 27,000 core-hours with the present protocol), or removal of the projections from the abstract, Figure 8, and the TOC graphic.

### 3.10 "Physics-informed" promises more than the model contains

The body is exact about this: "This is an empirical closure. Nothing in eqs 1 to 7 implies that these four quantities determine g", and "no physical law enters the loss function, and the predicted K and the predicted macrostate energies are not constrained to be consistent with each other". The title and abstract are not. What is kept exactly (eqs 3 to 6) are identities that any use of an MPD keeps. What is learned is unconstrained: K and the energies are not tied by the temperature derivative that relates them, the predicted ln Pi is not required to be free of spurious steps (2.5% of the CO2 predictions have one), the inputs are not size-consistent (3.7), and U_sat at 273 K is used with an MPD at 298 K. "The finite capacity [is] imposed exactly through ... N_max" overstates: N_max = 1.1 N_sat is a truncation of the sampled range, with N_sat an operational GCMC loading, not a physical limit.

Suggestion: drop the label from the title, or earn it by adding the constraints (per-mass inputs, a monotone or concave projection of ln Pi, energies consistent with the temperature derivative of K).

## 4. Minor concerns

1. Adsorbate models. N2 carries charges of 0.4048 e against 0.482 e in TraPPE, and CH4 is the united-atom model of ref 57. Do not call these TraPPE. The Lennard-Jones cutoff of 10 Å with tail corrections is unusual; say why.
2. State in the abstract or early in Methods that pressures are fugacities and loadings absolute, and how a user converts.
3. The section title "The Widom Insertion and the Saturation Simulation Fix Most of the MPD" does not match SI Table S10: the root-mean-square error of ln K is 0.43 to 0.58 for CO2, a factor of 1.5 to 1.8 in the pressure at which a loading is reached (eq 5). Isotherm errors are smaller only because isotherms are flat in log pressure near saturation. This is why working-capacity errors (11% to 13%) exceed isotherm errors.
4. The short-Widom costs (3.8 and 0.5 core-hours) are emulated by adding Gaussian noise to K_H; U_W is left unchanged, and Widom errors in strongly adsorbing frameworks are not Gaussian (67 CO2 systems exceed 10% even at 100,000 cycles). Run 10,000-cycle insertions for the test set (about 100 core-hours) and report real numbers.
5. The GCMC cost per data-set MOF is extrapolated from four structures; the three-temperature cost is taken as three times the 298 K cost, although in Table S26 the three temperatures together cost 3.0 to 4.8 times the 298 K isotherm. Say so; it favors GCMC.
6. "Third, the output is an MPD, which can be passed to process models that take MPDs": ref 25 concerns binary and ternary separations. Explain how single-component predicted MPDs serve such a model, or remove the sentence.
7. The Introduction motivates the work with "an isotherm of 20 points at three temperatures takes 60 simulations", which the paper's own result (eight pressures suffice) retires.
8. Inconsistent ranges for models without K_H: "12% to 26%" in the Conclusions and "12% to 23%" under Recommended Models. Figure 2 attributes all 846 removals to N_sat and Br, while 40 have no stated criterion. Figure 5a to c names a second-order reference; Table S20 compares first order on both sides. The TOC graphic shows "more than 30 times", which is the asymptote; the value at the size of the hMOF database is 23.
9. The extended model is "at no additional cost" only when the three gases are wanted and the geometric descriptors already exist; for a new database they have to be computed.
10. Systems with at most four molecules per cell and positive U_W are non-adsorbing; their errors are near zero by construction. Report how many enter the medians, or exclude them.
11. Say how the package treats a predicted isotherm with a spurious step before it is fitted for a process model.
12. The Python port of the fitting procedure agrees with the original for 119 of 198 N2 parameter sets, and the original has no rule for the order of the two sites, on which mixture loadings depend. Describe the released procedure as the procedure of the paper and impose the order of the sites.
13. The manuscript promises an "open-source package"; the README says the license is undecided and all rights are reserved, and the names differ (KxMPD in note M29, IsoMPD in the repository). The Aspen and gPROMS exports are untested; do not present them as a result.

## 5. Claims against evidence

1. Accuracy of the four-input model. Supported relative to the TMMC reference at 298 K: 6.9 / 4.7 / 2.2% (cross-validation 7.6 / 5.1 / 2.4%), 90th percentile 15 / 13 / 8%. Claims more than the data support in: "Four numbers from two short simulations fix most of the MPD" (see minor point 3), and in the abstract sentence quoted under item 3 below, which omits that the reference is TMMC and not GCMC. The comparison "against 14% to 20%, 12% to 13%, and 6% to 7% for the Langmuir model with the same limits" is correct and selective (3.6).

2. Benefit of the saturation energy. Supported in size and sign by the cross-validation: about 0.8 to 1.5 points for CO2, 0.3 to 1.0 for CH4, and 0.05 to 0.24 for N2, with a clearer gain in the tail (90th percentile 23% to 15% for CO2). Overstated in: "The saturation energy ... lowers the errors at each temperature tested, most for CO2 and at 250 K." On the test split it does not do so everywhere (N2 at 278 K: 2.2% without, 2.3% with; extended model, CH4 at 298 and 350 K: 3.9% and 3.5% without, 4.0% and 3.7% with). Add "in cross-validation", and say that for N2 the gain is below the accuracy of the reference. Two further qualifications: the large gain in the predicted energies near saturation is expected, since U_sat is nearly that target; and no simulated U_sat exists in the Widom-only route, the one with a cost advantage.

3. Isotherms at 250 to 350 K from one MPD. Claims more than the data support in: "For 201 test MOFs, one predicted MPD gives isotherms from 0.05 to 100 bar at 250 to 350 K with median root-mean-square relative errors of 5.9% to 7.1% (CO2) ..." and "one inexpensive, state-independent calculation gives the isotherms over the pressure range tested here, 0.05 to 100 bar, and from 250 to 350 K". The body restricts 250 K to about 10 bar, and GCMC was compared from 278 to 318 K only (3.4). "We take 250 to 350 K as the range of the first-order form" is a decision based on the second-order term, not a test.

4. Ranking and process-relevant quantities. The rank correlations are as stated. Overstated in: "The predicted MPDs carry over to the quantities that a process model uses." The quantities are equilibrium metrics, no process model was run, and the abstract does not say that the Langmuir model reaches 0.87 to 0.95 and nearly the same shortlist (17 to 20 of 20). My check shows the ranking does not come from K_H alone (Spearman of the Henry ratio with the ideal selectivities: -0.06 to 0.78), so the isotherm shape matters; the open question is how much the learned shape adds over Langmuir for a decision.

5. Isotherm-model fits. Overstated in: "An isotherm model for process simulation can thus be parameterized from the MPDs predicted by the K(x) model." The evidence is agreement between two fits, where the fit itself misses the reference isotherm of N2 and CH4 by 7% to 11%. The 3% to 8% agreement of the competitive selectivities with the relative weighting mostly restates that both fits share the Widom Henry coefficient, as the text says. The mixture model is untested, and Table 3 awaits confirmation (note P1).

6. Cost and the comparison with GCMC at a few pressures. The single-temperature comparison is stated fairly and against the authors' interest, which a referee will respect. Overstated in: "GCMC at eight pressures is more accurate for one isotherm at similar cost but must be repeated at each temperature" (3.1), and in the opening contrast of 262 with 8.4 core-hours (3.2). "With nearly unchanged isotherm errors" for the short insertions rests on an emulation (minor point 4).

7. Cost including the training set. The arithmetic is right; I reproduced the thresholds, the limit of 32, and the database totals. Overstated by choice of comparator in: "With the training set included, the cost falls 5, 10, and 20 times below that of TMMC at 9,600, 24,000, and 86,000 MOFs." For the 2,064 MOFs of this work the route cost 456,000 core-hours, against about 66,000 for GCMC at eight pressures and three temperatures and about 22,000 at one. The body gives the break-even against GCMC; the abstract does not.

8. Transfer to other databases. The body is explicit ("which was not tested"). The abstract sentence above, Figure 8, and the TOC graphic present the projections without the condition.

9. The label "physics-informed". The body defines it narrowly and honestly; the title and abstract use it without the restriction. Overstated in: "the Henry limit and the finite capacity are imposed exactly through K(0) and N_max" (3.10).

## 6. Prior work and citations

Twelve web calls were used. "Opened" means the page was retrieved and read through a fetch tool that returns a digest of the page; I did not see publisher full texts.

### 6.1 Novelty claim (no model has predicted the MPD or partition function of an unseen MOF)

Verified to the following extent.
- A search for machine learning of macrostate probability distributions in MOFs (2025 to 2026) returned no such model. The two nearest hits were opened and are different in kind:
  - Burner, Marchand, Cicciarella, Gibaldi, Woo, "Rapid prediction of single-site adsorbate probability distributions in metal-organic frameworks using graph neural networks", DOI 10.1039/d6dd00027d, https://pubs.rsc.org/en/content/articlehtml/2026/dd/d6dd00027d . The quantity is a spatial probability map of adsorbate positions (CH4 and Xe at 298 K; about 23,000 training MOFs, 338 test MOFs), not a distribution over N. The similar name invites confusion and deserves one sentence.
  - Gercina de Vilas, Fajardo-Rojas, Mansurov, Devaisher, Toberer, Gómez-Gualdrón, "Two-dimensional interaction parameter histograms as a simple and versatile nanoporous material representation for machine learning prediction of adsorption properties", DOI 10.1039/d6me00034g, https://pubs.rsc.org/en/content/articlehtml/2026/me/d6me00034g . Neural networks that take fugacity and adsorbate descriptors and return full isotherms for held-out MOFs and for molecules absent from training, plus Henry coefficients. Not an MPD, but a direct neighbor for the capability, from the group of ref 34. Not cited.
- Desgranges and Delhommelle (refs 39, 40). I could not reach the full text of ref 40, so note M2 stays open. Two other texts by the same authors were opened: a review manuscript, https://par.nsf.gov/servlets/purl/10215819 , and a 2021 meeting abstract, https://proceedings.aiche.org/conferences/aiche-annual-meeting/2021/proceeding/paper/675d-combined-ml-simulation-approach-assessments-thermodynamic-properties-adsorption-mofs-and-cofs . Both describe networks trained on partition functions from a few flat-histogram (expanded Wang-Landau) simulations and used to obtain properties over temperature and pressure; the review shows the canonical partition function for CO2 in IRMOF-1 and H2 in COF-108 and defines ensemble learning as averaging over several networks. Neither text says that a network was applied to a framework absent from its training data. This is consistent with the manuscript's claim; it is not evidence for it until ref 40 is read.

Not verified: a second search on flat-histogram or density-of-states learning (NIST and Lin groups) was not possible within the budget. I know of no such model from my own reading, which is not a substitute for the search.

Advice: phrase the claim by capability and scope ("trained across MOFs and applied to MOFs outside the training set"), cite the isotherm models of 6.3 next to it, and keep "to our knowledge".

### 6.2 Do the cited works say what the manuscript says?

- Ref 28 (Tang, Wu, Verploegh, Sholl, ChemSusChem 2018, 11 (9), DOI 10.1002/cssc.201702289). Opened: the OSTI record, https://www.osti.gov/pages/servlets/purl/1460998 , which shows the abstract and reference list only. Confirmed: 24 adsorbates in 471 MOFs, 11,304 isotherms obtained by molecular simulation, 276 binary mixtures, and a statement that isotherms can be predicted with far less computation than conventional simulation. Not confirmed: that the fast method is the Langmuir form with a simulated Henry coefficient and an estimated saturation loading, and how that loading was estimated. The abstract suggests that the full isotherms were simulated and the approximation tested against them; if so, the manuscript should report the accuracy found there, since it is the direct precedent of its own baseline. The page range (note M26) was not shown.
- Ref 30 (García, Pérez-Pellitero, Jallut, Pirngruber, Langmuir 2013). Not verified: the repository page, https://hal.archives-ouvertes.fr/hal-01905363 , refused automated access. The title speaks of "nonpolar adsorbents", which may be broader than "all-silica zeolites"; check the adsorbents and adsorbates before keeping "for CO2 and CH4 in all-silica zeolites".
- Ref 29 (Ruthven 1971). Not checked online. By the authors' own note SI4 the free-volume expression in the SI comes from a textbook, for one cage and without the attraction term, and is applied here to a whole simulation cell, which is not Ruthven's use of it. Either confirm it against the original or drop the free-volume comparison; the argument does not need it.

### 6.3 Closely related work that is not cited

Seen in the search results by title only (not opened, or blocked); the authors should read them before submission:
- "Efficient Exploration of Adsorption Space for Separations in Metal-Organic Frameworks Combining the Use of Molecular Simulations, Machine Learning, and Ideal Adsorbed Solution Theory", https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10544990/ . By its title the successor of ref 28.
- "Toward Faster Adsorbent Screening via the Multisite-Whittaker Approximation", https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12369008/ .
- "A comprehensive transformer-based approach for high-accuracy gas adsorption predictions in metal-organic frameworks", https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10907743/ . Uptake across gases, temperatures, and pressures.
- "Active learning of alchemical adsorption simulations; towards a universal adsorption model", https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11459438/ . Relevant to the single-closure-for-many-adsorbates direction.
- "Adsorption Modeling Based on Classical Density Functional Theory and PC-SAFT: Temperature Extrapolation and Fluid Transfer", https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11328139/ . A physics-based route to the same two goals, other temperatures and other fluids.

From my own knowledge, not checked in this session, to be verified before citing: Sun, DeJaco, Siepmann, Chem. Sci. 2019 (neural network for sorption equilibria over temperature and loading); Sun et al., Sci. Adv. 2021 (meta-learning of full hydrogen isotherms over temperature and pressure across materials); Mahynski et al., Mol. Simul. 2021 (flat-histogram extrapolation and data-driven use); and, for 3.5, Rajagopalan, Avila, Rajendran, Int. J. Greenhouse Gas Control 2016; Khurana and Farooq, Ind. Eng. Chem. Res. 2016; Burns et al., Environ. Sci. Technol. 2020 (adsorbent metrics against optimized process performance).

## 7. Open author notes that a referee would treat as blocking

These are to-dos, not errors of the text. Blocking means the paper cannot be judged, or a stated claim cannot stand, until the note is resolved.

Blocking for the science:
- T1: GCMC at 250 and 350 K. The temperature range of the abstract depends on it.
- P2: process re-evaluation. The process framing depends on it.
- P1: confirmation of Table 3. It blocks only if the paper keeps the claim of equivalence with the in-house procedure; defining the released fit as the procedure removes the block.
- M2: the novelty sentence cannot be submitted unverified.
- M4: 40 structures removed without a criterion; a referee who compares the metadata with the text will find it.
- SI1: a suspected faulty GCMC isotherm in the only external validation.

Blocking for submission:
- M17, M18, M29: data record with the reassembled MPDs, units, license; package name, URL, and license.
- A1: disclosure of AI tools.
- SI5: Monte Carlo moves and code version for GCMC and Widom.
- M23: what ref 22 interpolates and how this scheme differs (attribution of the method).
- SI4: the form of Ruthven's model (or remove it).

Not blocking: X1, M25 (though a window that starts at 0.05 bar needs its reference, and 0.01 to 0.03 bar is common for vacuum swing capture; Table S9 shows the errors hold there), M26, M28, SI3.

## 8. For the shortened version

### 8.1 Results that carry the argument (keep)

1. The idea in one figure: K(N), the exact Widom anchor, the learned shape (Figure 1).
2. One compact accuracy table: Langmuir, Langmuir with fitted capacity, mean curve, K(x) with two, three, and four inputs, the extended model as one row, the Widom-only route, and GCMC at eight pressures. Give cross-validated medians and 90th percentiles.
3. The reference check against GCMC, enlarged to a random sample (3.3), in two sentences and one panel.
4. Temperature: predicted against GCMC at the ends of the range (T1) and against GCMC at one temperature with isosteric heats (3.1). This is the result on which the paper now stands or falls.
5. One decision-level result: either the process re-evaluation (P2) or the ranking table with the Langmuir row kept in.
6. Cost in one small table and one paragraph: inputs, GCMC, TMMC at stated run lengths, training cost, break-even against GCMC.
7. One limitations paragraph.

### 8.2 Caveats that must stay in the main text

- Errors are relative to TMMC reference MPDs, which agree with GCMC to 1.5% in the median for four MOFs, with two outliers.
- GCMC at eight pressures with a fit is more accurate at similar cost for one temperature.
- The range tested against GCMC; the limit at low temperature and high pressure from the largest macrostate; pressures are fugacities.
- The Langmuir model gives nearly the same shortlist (17 to 20 of the 20 best MOFs, against 20 of 20); the gain is in the error of the quantities, not in the selection.
- Domain: rigid frameworks, generic force field, no open metal sites, fewer than 200 molecules per cell, three gases with one model each, single components, and the share of narrow-pore structures.
- Training cost and break-even; transfer to other databases untested.
- The tail: 90th percentiles and spurious steps.
- Fitted-model selectivities depend on the weighting and largely reflect the shared Henry coefficient.

### 8.3 Sections of interest to few readers (move to the SI or cut)

- Neural-network baselines and the target-against-learner control: one sentence in the main text.
- Models with 20 to 35 structure descriptors and the nearest-MOF baselines: one sentence ("descriptors add nothing beyond the four inputs; without K_H the errors double or worse").
- Second-order temperature extrapolation with predicted variances to 400 K: untested against GCMC; SI.
- The scaling section with Figure 8, Table 5, and the projections for two hypothetical databases: reduce to the break-even numbers.
- Free-volume form, alternative Langmuir capacities, ablation of the extended model by input group, leave-one-gas-out detail (one sentence), the MFU-5 narrative (two sentences), assembly and normalization details.
- "Recommended Models" repeats the Conclusions; merge.
- Derivation: eqs 2 to 4 and 6 suffice in the main text.
- Figure 2 to the SI; Figure 4 or Table 1, not both; Figure 7 or Table 4, not both; Figure 6 to three panels.

### 8.4 The new Widom-only route (pilot of 22 Nov)

The pilot improves the Widom-only route from 12.4 / 9.0 / 4.7% to 9.8 / 7.3 / 3.9% in nested cross-validation. A referee would ask four things.
1. Equal-cost comparison. With the insertions as run (5.1 core-hours) the alternative is GCMC at three to five pressures: 8.1 / 7.0 / 4.9% at 4.0 core-hours with a single-site fit and 2.5 / 2.4 / 1.7% at 6.6 core-hours with a dual-site fit (SI Table S18, 2% noise). The route has a case only at 0.5 core-hours, so the 10,000-cycle insertions must be run for real with this model; the log lists this as not done.
2. The high-pressure error. At 10 bar and above the median error is 7.5 / 7.6 / 5.4%, and the predicted capacity lies within a factor of about 0.82 to 1.22 of the simulated one for 80% of the MOFs, so one MOF in five is outside. Report errors by pressure range, and the working capacity from 5 to 1 bar (Spearman 0.90, 17%) next to the favorable 1 to 0.1 bar result.
3. Temperature. Errors at 250 K are 9.9 / 9.6 / 5.6%; there is no variance model. Claim 278 to 350 K at most.
4. Scope. With the Widom results of the three gases and geometry among its 12 inputs, the route is tied to this set of gases, like the extended model. It also inherits 3.7 and 3.8.

Stacking a predicted N_max and U_sat into the closure is acceptable if the nesting is described exactly as in the log (out-of-fold predictions for training).

### 8.5 The software

A released, tested package with a script that reproduces the test-set table, a model card, and warnings for the range of validity is a real strength for reproducibility and will be noticed. It is not a reason for acceptance at JACS Au and should take one paragraph. Before submission: decide the license; align the name; make the default fit weighting of the package and the main result of the paper the same; replace the Widom-only model; remove or test the simulator exports; and adopt per-mass inputs, which also removes the instruction that users must reproduce the supercell.

## 9. Recommendation

For the present version: reject for JACS Au, with encouragement to resubmit after substantial revision or to transfer to a specialist journal. On technical grounds alone the verdict would be major revision; the work is careful, the statistics are better than usual, and the open issues are fixable. The obstacle is significance: the manuscript itself shows that the standard route matches or beats the method where both apply, and the claims that would lift it (several temperatures, process use, large databases) are the ones without a test. A referee who gives more weight to the data set and the released package could arrive at major revision; the list below is the same in either case.

The five changes that would most raise the chance of acceptance at JACS Au:

1. Rebuild the paper around a use that GCMC at a few pressures cannot serve, and demonstrate it: an expensive energy model with a closure trained on classical MPDs, or one closure across many adsorbates with a successful leave-one-adsorbate-out test. Without one of these, aim at a specialist journal.
2. Test the temperature claim properly: GCMC for a random sample of test MOFs at 250, 298, and 350 K, with the reference MPD, the predicted MPD, and GCMC at one temperature with isosteric heats all scored against it. State the tested range, the fugacity basis, and the truncation limit in the abstract.
3. Run the process re-evaluation and report it, with a mixture check of the fitted model, or remove the process claims and call the quantities adsorbent metrics.
4. Put the costs on an equal footing: TMMC and GCMC at equal accuracy, short Widom insertions actually run, and the break-even against GCMC, not the ratio to TMMC, in the abstract and the TOC graphic.
5. Make the model and the test set physically defensible: per-mass inputs, errors for structures whose pores admit the gas, the baseline ladder of 3.6 in the main table, cross-validated headline numbers with 90th percentiles, and a title without "physics-informed" unless the constraints are added.

## 10. Checks run for this report

All checks read the project data (ml_package of the v35 data tree, the Widom and saturation files, the split) and the benchmark inputs of IsoMPD, wrote nothing into the project, and used the project's own node, reconstruction, loading, and error functions. The evaluation is that of the paper (47 pressures from 0.05 to 100 bar, parent-group means, median over 172 groups, five test MOFs excluded). Refitting the K(x) model and the Langmuir model reproduced 6.9 / 4.7 / 2.2% and 17.6 / 12.2 / 6.4% exactly. The scratch scripts are at /tmp/a4_checks/checks.py and checks2.py and will not persist.

1. Mean and median g(x) of the training set as predictor: 13.2 / 7.5 / 5.4% and 12.8 / 8.2 / 5.0%.
2. Ordinary least squares of g at each node on ln[K(0)/N_max], U_W, U_sat (U_sat replaced by U_W where undefined): 7.8 / 6.4 / 3.0%. Trees on the same three inputs: 7.1 / 5.4 / 2.6%. Trees on five per-mass inputs (ln K_H, ln q_sat, their difference, U_W, U_sat): 6.7 / 4.7 / 2.3%, 90th percentile 16.5 / 12.7 / 7.2%.
3. Supercell test: inputs of each test MOF changed to those of a cell twice (or half) as large; test MOFs with N_max between 20 and 200 before and after. Change of the predicted isotherm per kilogram: median 5.7 / 4.4 / 2.0% (doubling) and 6.7 / 4.3 / 2.4% (halving); with g(x) held fixed, 0.3% to 0.7%.
4. GCMC at eight pressures and one temperature with isosteric heats: numbers in 3.1. Heats from the grand-canonical covariance of the macrostate energy and N of the reference MPD at 298 K; pressures shifted at constant loading; dual-site fit on relative residuals at each temperature; reference at each temperature from the reference MPD with eq 6, as in the paper. Two first-order extrapolations differ at second order, so differences of 1 to 3 points at 250 and 350 K do not show which is closer to the truth.
5. Henry coefficients alone as a ranking: Spearman with the ideal CO2/N2 selectivity -0.06 (1 bar) and 0.66 (0.1 bar), with CO2/CH4 0.46 and 0.78; with the CO2 working capacities 0.07 and -0.19.
6. Pore-limiting diameters and surface areas of the 201 test MOFs from examples/benchmark/test_set_inputs.csv: counts in 3.8.
7. Arithmetic of the cost section recomputed from the numbers of record: thresholds 9,593 / 23,514 / 85,684 MOFs, limit 32.2, database totals, break-even ranges, and the per-cycle costs of 3.2 from SI Tables S25 and S26.
