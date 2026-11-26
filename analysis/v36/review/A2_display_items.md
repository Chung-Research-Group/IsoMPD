# A2. Display items of version 35: audit and plan for the JACS Au version

Sources read: `main.tex` (v35), `build14/main.pdf`, all nine files in `figures_v14/` (rendered and inspected), `tables_v14/*.tex`, `si.tex` and `si_v35.txt`, the pilot section of `SUMMARY_v14.md`, the pilot files in `x/v36/`, and the IsoMPD `README.md` and `docs/process_simulators.md`.

## Verdict

- Now: 8 figures, 5 tables, TOC graphic. About 2,600 pt of figure height, about 800 words of captions and titles, and about 520 words of table notes.
- Proposed: **5 figures, no table, TOC graphic**. About 1,300 pt of figure height and about 450 words of captions.
- The largest redundancy is the result itself. The K(x) errors 6.9 / 4.7 / 2.2% appear in nine places: Table 1, Figure 4, Table 4, Figure 7b, Table 5, and four times in the text. The cost 8.4 core-hours appears in Figure 1, Table 4 (three rows), Figure 7a (three bars), and four times in the text.
- Several display decisions depend on results that do not exist yet (Section "Open points"). The most important one: the Widom-only route is cheaper than the K(x) model only if short Widom insertions work for it, and that test was not run.

JACS Au limits, from the [ACS author guideline page for JACS Au](https://researcher-resources.acs.org/publish/author_guidelines?coden=jaaucr) (read 22 Nov 2026; first 100,000 of 138,513 characters only): I found no numerical cap on words or on display items for an Article, only a request for concision and a warning about Articles beyond roughly ten journal pages; the abstract norm is 300 words, the TOC graphic is 3.25 in by 1.75 in, and 8 pt is the smallest recommended lettering.

## 1. Audit of each item

| Item (file) | Shows, and claim supported | Carries the main message? | Defects seen in the rendering |
|---|---|---|---|
| Figure 1 (`fig_workflow`) | Simulation route (TMMC, 262 core-h) and prediction route (four numbers, 8.4 core-h), the K(x) model, one example MOF. Supports the concept. | Yes | Tallest figure (431 pt). Panel b repeats the K(x) box of panel a and the first two plots of panel c. Notes "x = 1: last step", "u(x) from U_W" (panel b) and "N_sat: range of N; K_H: first step K(0)" (panel a) are not explained. The isotherm plot of panel c has seven overlapping curves and no axis values. The route ends in "Screening", not in an isotherm model for a process simulator. The example MOF is not named. |
| Figure 2 (`fig_dataset`) | Selection of 2,064 structures and split by parent group. Supports the validity of the test. | No | Clean. Shows 206 test structures in 177 groups; all errors are for 201 in 172 (caption only). |
| Figure 3 (`fig_benchmark`) | Reference MPDs against GCMC for four MOFs (median 1.5%). Validates the reference data. | No | Panels a and b (UiO-66) are not discussed. The paragraph discusses CO2 in MFU-5 and N2 in ZIF-9, whose isotherms are in Figure S4. Panel c holds the values of Table S5. |
| Table 1 (`tab_accuracy`) | Input matrix and median RMSRE at 298 K for 12 predictors. Central result. | Yes, but it is a copy | Same rows and numbers as Figure 4. The medians are also in Table S7. |
| Figure 4 (`fig_accuracy`) | Same as Table 1, plus GCMC at eight pressures. Central result. | Yes | 13 rows; nine are named "K(x), n inputs", so the matrix must be decoded. For most rows the CIs are narrower than the markers on the log axis, and the value labels hide part of the others, so "bars are 95% CIs" cannot be read. The N2 marker "GCMC without noise" (0.4%) lies on the axis frame. Marker shapes are not in the legend. The GCMC row is first discussed four sections later. |
| Figure 5 (`fig_temperature`) | a to c: error against temperature, 200 to 400 K. d: size of the second-order term. Supports "isotherms at 250 to 350 K". | a to c yes; d no | a to c plot the error against the second-order reference, but the text and the abstract quote the error against the first-order reference (Table S20). Between 250 and 350 K the figure therefore shows 2.0 to 3.0% for N2 and 4.5 to 5.0% for CH4 (Table S21), and the abstract gives 1.9 to 2.6% and 4.2 to 5.0%. Below 250 K the reference is limited by N_max (stated in the text), and the curves are shown anyway. In panel d, CH4 and N2 are two greys. The 90th percentile of 2.7% quoted for 250 to 350 K exists only in panel d; Tables S20 and S22 do not have it. |
| Figure 6 (`fig_process`) | Six parity plots (working capacities, ideal selectivities) for K(x) and Langmuir. Supports the ranking. | Partly | No panel is cited individually. The rho values in the legends repeat Table 2. Up to eight MOFs per panel are outside the axes and not marked. The quantities come from the MPD isotherms, not from the fitted isotherm model that a simulator takes. |
| Table 2 (`tab_process`) | Rho, error, and recall of the six quantities for seven predictors. | Partly | The recall column is 100 in 21 of the 24 entries of the four routes of the story (29 of all 42); the text says that it does not separate K(x) from Langmuir. |
| Table 3 (`tab_extfit`) | Agreement of extended Langmuir models fitted to predicted and to reference MPDs. Supports "input for process simulators". | Yes | Footnote size, 12 columns. It reports unweighted fits (selectivities within 15 to 20%). The package default is the relative weighting, whose results (3 to 8%) are only in Table S24. |
| Table 4 (`tab_cost`) | Cost per MOF and error of each route. | Cost column yes | The three error columns repeat Table 1. The notes (184 words) are longer than the body. The "Temperatures" column has one value for all predicted rows. |
| Figure 7 (`fig_cost`) | Same as Table 4 as bars. | Panel a yes | Panel b repeats Figure 4 for six of nine rows and is not cited on its own. Three rows (Langmuir, 4 inputs, 18 inputs) have identical bars. 392 pt tall. |
| Table 5 (`tab_training`) | Errors against the number of training MOFs, training cost, break-even numbers. | No (qualifier of the cost claim) | Equal to the "Random" rows of Table S27 except for the three break-even columns. |
| Figure 8 (`fig_scaling`) | Cost with the training set included. | Panel b only | Panel b is the ratio of two curves of panel a; panels c and d are two values of N from panel a. One result in three forms. Caption of 150 words. |
| TOC (`fig_toc`) | MOF and four numbers, K(x), isotherms at 250 to 350 K; cost tile; parity tile. | Top row yes | Lettering of 6 to 6.5 pt with 4-pt subscripts at the final size. The parity tiles are 0.45 in wide and cannot be read. ">30x" stands under "training set included", but 30 is reached only above about 720,000 MOFs with this training set (23 at the size of hMOF). The tile shows nothing of the process-simulator output, and it shows the training-included ratio instead of the 3% per MOF. |

All legends are boxed and the lettering of Figures 1 to 8 is 8 pt (subscripts 5.6 pt); no change needed there.

## 2. Redundancy

| Pair | Same content | Keep in the main text |
|---|---|---|
| Table 1 and Figure 4 | All 12 rows and 36 medians | Figure 4 (reduced). CIs go to Table S7. |
| Table 4 and Figure 7 | All costs and errors | Figure 7a only. |
| Figure 7b and Figure 4 | Errors of six routes | Figure 4. |
| Table 5 and Figure 8 | Break-even numbers; Table 5 also equals Table S27 | Figure 8b only. |
| Figure 8a, 8b, 8c/d | One cost model in three forms | Panel b. |
| Table 2 and Figure 6 | Rho of K(x) and Langmuir for six quantities | Neither (see Section 3). |
| Table 2 and Table 3 | Same six quantities, once from the MPD isotherms and once from the fitted model | The fitted-model version, as a figure. |
| Figure 3 and Figure S4 with Table S5 | Panels a, b are two of the systems of Figure S4; panel c is Table S5 | The SI versions. |
| Figure 1b and Figure 1a, 1c | K(x) box; ln K and ln Pi plots | Panels a and c. |
| Text and tables | Text of the accuracy, process, and cost sections restates most table entries | Text keeps the numbers of the recommended routes; the rest is cited from the SI. |

## 3. Final set for the main text: five figures, no table

**Figure 1 (from `fig_workflow`): keep with changes.** Reason: the only item that explains the idea to a reader who does not know MPDs.
- Panel a: replace the "Screening" card by an "Isotherm model" card (IsoMPD: extended Langmuir parameters, files for Aspen Adsorption, gPROMS, MATLAB). Write "any pressure, 250 to 350 K" in the "Isotherms" card. Add the Widom-only route as a dashed branch from "Widom insertion" through a chip "N_sat, U_sat predicted" into the input vector. Remove the floating note above the first arrow. Reduce the simulation route to a thin band (TMMC, 262 core-hours per MOF, training on 1,653 MOFs).
- Panel b: delete. Draw the 14 nodes on the ln K plot of panel c instead.
- Panel c (becomes b): keep. Name the MOF in the caption. Show the isotherms at 250, 298, and 350 K (the claimed range) for the reference and the K(x) model, and the Langmuir curve at 298 K only.
- Height falls from 431 to about 300 pt.

**Figure 2 (from `fig_accuracy`): keep with changes.** Reason: central result (6.9 / 4.7 / 2.2% against 17.6 / 12.2 / 6.4% for Langmuir).
- Rows, in the order of the story, with names that say what the row is: Langmuir (K_H, N_sat); K(x) with K_H, N_sat; plus U_W; plus U_sat (the K(x) model, shaded); extended K(x) model (shaded); Widom-only K(x), three gases (new route, replaces "K(x), 8 inputs"); structure descriptors without K_H; structure descriptors with K_H; below a rule, GCMC at eight pressures.
- Remove four rows: 10 inputs and 12 inputs (in Tables S7 and S11) and the two nearest-MOF rows (in Tables S6 to S9).
- Matrix: keep. The Widom-only row needs the "predicted" symbol for N_sat and U_sat and a half-filled symbol under "other gases" (Widom results only).
- Panels a to c: linear axis from 0 to about 22% (possible once the nearest-MOF row with 23.1% is gone), so that the CIs become visible. Add a vertical line at 1.5%, "reference MPDs against GCMC", which replaces Figure 3 in the main text.
- Height falls from 388 to about 290 pt.

**Figure 3 (from `fig_temperature`): keep panels a to c with changes; delete panel d.** Reason: supports "250 to 350 K"; panel d justifies the method.
- Plot 250 to 350 K only, with the range tested against GCMC (278 to 318 K) shaded.
- Curves: Langmuir, Widom-only K(x) (new), K(x) model, extended K(x) model, all with the first-order form.
- Remove the second-order curves (numbers in Table S21; one sentence in the text).
- Use one reference for the figure, the text, and the abstract.
- If the GCMC runs at 250 and 350 K (note T1) arrive, they belong in this figure as a fourth panel.

**Figure 4 (new drawing; replaces Figure 6, Table 2, Table 3): process use.** Reason: the only evidence for "input for process simulators".
- Quantities from the extended Langmuir model that `isompd fit` writes (relative weighting, the package default; isotherms at 278, 298, 318 K). x axis: model fitted to the reference MPD. y axis: model fitted to the predicted MPD. 201 test MOFs.
- (a) CO2 working capacity, 1 to 0.1 bar, 298 K. (b) Competitive CO2/N2 selectivity, 15% CO2, 1 bar. (c) Competitive CO2/CH4 selectivity, equimolar, 1 bar. Series: K(x) model and Langmuir, with rho and the median error in each panel. Points outside the axes are drawn at the frame.
- (d) Bars of the median error of the six quantities (two working capacities, four selectivities) for Langmuir, Widom-only K(x), K(x), and extended K(x). This panel replaces Tables 2 and 3 and holds the new route.
- Keep the Langmuir series. With the relative weighting, the Langmuir MPD also gives the selectivities within 8 to 12% (K(x): 3 to 8%), because both share the Widom K_H. The gain of the K(x) model is in the working capacity (9 to 11% against 22 to 24%). The figure should show this and not hide it.
- If the process simulations of the 50 MOFs (note P2) arrive, they replace panel d or become panel e.

**Figure 5 (from `fig_cost` panel a and `fig_scaling` panel b): merge.** Reason: "3% of the cost" and its qualifier.
- (a) Bars, core-hours per MOF for three gases: TMMC (262, truncated); GCMC at 22 pressures (29.2); GCMC at eight pressures (10.6; outline to 32 for three temperatures); K(x) and extended K(x) models in one row (5.1 Widom + 3.3 saturation = 8.4; mark at 3.8 for 10,000-cycle insertions); Widom-only K(x) (5.1; mark at 0.5 only after the test of short insertions). Remove the Langmuir row and the separate 18-input row (identical bars). Remove panel b of `fig_cost`.
- (b) `fig_scaling` panel b as it is (ratio to TMMC against the number of MOFs, for 1,653 and 200 training MOFs, limit 32).
- Draw both prediction routes at the same insertion length. As run, the Widom-only route (5.1 core-hours; 9.9 / 7.2 / 3.9%) costs more and is less accurate than the K(x) model with short insertions (3.8 core-hours; 7.3 / 5.1 / 2.5%).

**TOC (`fig_toc`): keep with changes.** Keep the top row. Replace the two lower tiles by one line: two bars (262 and 8.4 core-hours per MOF) and three chips (Aspen Adsorption, gPROMS, MATLAB). Remove ">30x" and the parity tiles. Fewer elements at 8 pt.

**What happens to every current item**

| Current item | Decision | One-line reason |
|---|---|---|
| Figure 1 | Keep with changes (Figure 1) | Concept and the two costs |
| Figure 2 | Move to SI, Section S4 | Provenance of the data, not the message |
| Figure 3 | Delete; 1.5% line in Figure 2 | Already in the SI as Figure S4 and Table S5 |
| Table 1 | Delete; add the CIs to Table S7 | Copy of Figure 4 |
| Figure 4 | Keep with changes (Figure 2) | Central result |
| Figure 5 | Keep a to c with changes (Figure 3); delete d | d justifies the method |
| Figure 6 | Move to SI, Section S9.1 | Replaced by the fitted-model figure |
| Table 2 | Merge into Table S23 | Same columns, complementary rows |
| Table 3 | Merge into Table S24; content becomes Figure 4 | Same six columns |
| Table 4 | Delete; values are printed on Figure 5a | Copy of Figure 7 |
| Figure 7 | Panel a into Figure 5; panel b deleted | Panel b repeats Figure 4 |
| Table 5 | Delete; three break-even columns into Table S27 | Copy of Table S27 |
| Figure 8 | Panel b into Figure 5; panels c, d to SI, Section S10.1; panel a deleted | One result in three forms |
| TOC | Keep with changes | Must match the new message |

A table is not needed. If one is wanted, the only useful one is a four-row summary of the routes (simulations for a new MOF, cost, error at 298 K, error range from 250 to 350 K, working-capacity error), and then the value labels should leave Figures 2 and 5.

## 4. The two new items

**IsoMPD.** No new display item. (1) One card at the end of Figure 1a. (2) Figure 4 is computed from the parameters that the package writes, and the caption says so. (3) One exported parameter file for the example MOF of Figure 1 as a listing in the SI. The package documentation states that the exported files were not tested inside Aspen Adsorption or gPROMS, and no cyclic process simulation exists yet. Figure 4 therefore shows agreement of fitted-model quantities, and its title should say that and not "process performance".

**Widom-only route (pilot name b1).** One row in Figure 2, one curve in Figure 3, one bar group in Figure 4d, one bar in Figure 5a, one dashed branch in Figure 1a.
- Numbers from the pilot (test set): 9.9 / 7.2 / 3.9% at 298 K; 9.9 / 9.6 / 5.6% at 250 K; 7.4 / 5.9 / 2.7% at 350 K; working capacity rho 0.96 and 11% (1 to 0.1 bar), 0.90 and 17% (5 to 1 bar); ideal selectivities rho 0.93 to 0.98 and 5 to 8%.
- Name it by what it is, not by its number of inputs: it has 12 input quantities, and Table S7 already has another "12 inputs" row.
- It uses the Widom results of the three gases and the geometry. The single-gas variant (b0) gave no gain. The row label must say "three gases".
- It removes the cheaper of the two simulations (saturation GCMC, 3.3 core-hours; Widom, 5.1). Its place in the story rests on 10,000-cycle insertions (0.5 core-hours), which were tested for the K(x) model and for the old geometry route only (Section S5.9).

## 5. SI check for the moved items

| Item | Similar item in the SI now | Action |
|---|---|---|
| Figure 2 | None (Section S4 is text) | New SI figure. No duplication. |
| Figure 3 | Figure S4 (all 12 systems) and Table S5 (all values) | Do not move. |
| Table 1 | Table S7 has all 12 rows (of 16) with medians and 90th percentiles | Do not move. Add the CIs to Table S7. |
| Figure 5d | Table S20 (medians, 200 to 400 K), Table S22 (90th percentile at 318 to 398 K) | Do not move. Add the 90th percentile at 250 and 350 K to Table S22; the 2.7% quoted in the text is otherwise untraceable. |
| Second-order curves of Figure 5 | Table S21 | Do not move. |
| Figure 6 | None | New SI figure in S9.1. |
| Table 2 | Table S23 ("further predictors", same columns) | Merge into one table of 12 predictors. |
| Table 3 | Table S24 (rows 1 and 4 equal rows of Table 3) | Merge. Add the extended and the Widom-only rows for both weightings. |
| Table 4 | Tables S25, S26 (per simulation), S18 (GCMC at k pressures) | Do not move. Route totals are on Figure 5a; the notes go to the text of S10. |
| Table 5 | Table S27 (same errors and training costs) | Do not move. Add the three break-even columns to Table S27. |
| Figure 8c, d | None (Table S27 has ratios, no GCMC totals) | New SI figure in S10.1. |
| Figure S5 (N_max models) | Shows the old geometry models | Redraw for the saturation models of the new route (N_max and U_sat). |

## 6. Order and caption titles

| No. | Part of the story | Caption title |
|---|---|---|
| Figure 1 | Idea | Simulation route and prediction route to the MPD, and the isotherms and isotherm model that follow from it |
| Figure 2 | Accuracy | Inputs of the predictors and median errors of the predicted isotherms at 298 K |
| Figure 3 | Temperature | Median errors of the predicted isotherms between 250 and 350 K |
| Figure 4 | Process use | Working capacities and competitive selectivities from extended Langmuir models fitted to predicted and to reference MPDs |
| Figure 5 | Cost | Cost of the routes to an isotherm per MOF, and cost of TMMC relative to the K(x) route with the training set included |

New SI figures: "Selection of the structures and split of the parent groups"; "Working capacities and ideal selectivities from the predicted MPDs"; "Total cost for databases of the size of ToBaCCo and hMOF".

## Open points before the figures are drawn

1. Widom-only route: CIs of the test medians; errors on the temperature grid of Figure 3; extended Langmuir fits; sensitivity to 10,000-cycle insertions. The predicted MPDs and energies of the test set are in `x/v36/routes_b1.pkl`, so the first three need no new training.
2. Relative-weighting fits for the extended model (Table S24 has them for K(x) and Langmuir only).
3. One weighting for the main text. Table 3 uses "uniform", the package default is "relative", and the SI calls the latter "biased weights".
4. One reference (first or second order) for the temperature errors in the figure, the text, and the abstract.
5. The package still ships the old route (`kx-geometry`, 12.3 / 8.3 / 4.5%), and its README table lists it. The figures and the package should name the same route.
6. Results of notes P2 (process simulation of 50 MOFs) and T1 (GCMC at 250 and 350 K) have reserved places in Figures 4 and 3.
