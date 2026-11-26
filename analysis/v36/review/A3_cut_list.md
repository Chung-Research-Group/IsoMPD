# A3. Cut list for main.tex (version 35): from about 15,500 to 6,500 to 7,500 words

Read-only review. No manuscript file was changed. Line numbers are those of /home/claude/paper/main.tex. SI line numbers are those of /home/claude/paper/si.tex; SI section, table, and figure numbers are those of the built SI (si_refs.tex).

## 0. How the words were counted

- Text counted: main.tex L72 to L442 (Abstract to Conclusions) with the LaTeX markup removed. One source line is one paragraph, or one block of text between two display equations.
- Not counted: the red notes (\fillin; 360 words between L77 and L443), citations, and labels. An inline formula counts as one word. Display equations (11), table bodies (5 tables, approximately 600 words), and headings are listed separately.
- Current counts by this method: Abstract 299; Introduction 1,091; Methods 4,057; Results and Discussion 6,340; Conclusions 967. Body text 12,754. Captions and table notes 1,283. Sum 14,037. Table bodies, display equations, and headings add approximately 900 to 1,000, which gives the "about 15,500" of the brief. (The PDF text has 16,605 words from the Introduction to the Conclusions because it includes the red notes and splits each formula into several tokens.)
- sN is the N-th sentence of a paragraph. In Methods paragraphs with a run-in head, sentences are named by their first words.
- Display items now: Figure 1 routes (L91), 2 data set (L179), 3 benchmark (L228), 4 accuracy (L263), 5 temperature (L274), 6 process (L293), 7 cost (L378), 8 scaling (L415). Table 1 accuracy (L247), 2 process (L300), 3 fitted models (L322), 4 cost (L362), 5 training subsets (L397). Equations: 1 MPD (L105), 2 K(N) (L112), 3 MPD from K (L117), 4 K(0) (L122), 5 P_N (L127), 6 reweighting (L134), 7 loading (L139), 8 g (L146), 9 detailed balance (L163), 10 RMSRE (L203), 11 Langmuir fit (L214).

## 1. Repetition table

Rule used for "keep": a headline number stays in the Abstract, in one place of the Results together with its table, and in the Conclusions. A secondary number stays in one place of the Results or in its table only.

| # | Number or statement | Where it appears | Keep in | Remove or replace in |
| --- | --- | --- | --- | --- |
| 1 | K(x) model at 298 K: 6.9%, 4.7%, 2.2% | L243 s2, L245 s2, L395 s3, L430 s5, L436 s5; Table 1 row 4, Table 4, Table 5 last row; Figures 4 and 7b | L243 s2 with Table 1; L436 s5 | L245 s2 and L395 s3 (refer to Table 1), L430 s5 |
| 2 | Extended K(x) model: 5.0%, 4.0%, 1.7% | L344 s2, L430 s3, L442 s2; Tables 1, 4, 5; Figures 4 and 7b | L344 s2 with Table 1 | L430 s3, L442 s2 (the relative gain of row 30 is enough there) |
| 3 | 250 to 350 K: 5.9% to 7.1%, 4.2% to 5.0%, 1.9% to 2.6% | L72 s5, L272 s5, L436 s3 | all three (headline) | nothing |
| 4 | Langmuir model: 17.6%, 12.2%, 6.4% (also 18/12/6; 17 to 18/12 to 13/6 to 7; 14 to 20/12 to 13/6 to 7) | L72 s5, L243 s3, L272 s12, L436 s5; Table 1, Table 4 | L243 s3 with Table 1; one range in L72; L436 s5 | L272 s12; the Langmuir row of Table 4 (same cost as the K(x) row, errors of Table 1) |
| 5 | Langmuir model with fitted capacity: 12.7%, 8.3%, 4.9% (13/8/5) | L243 s7, L436 s5; SI S5.1 | L243 s7 as one sentence | L436 s5 second half is optional (20 words); a referee will ask for the stronger baseline, so keep it if there is room |
| 6 | Saturation loading from geometry: 12.3%, 8.3%, 4.5% | L356 s3, L430 s11, L442 s5; Tables 1, 4 | L356 s3 with Table 1 | L430 s11, L442 s5 (keep the statement, drop the numbers) |
| 7 | Inputs cost 8.4 core-hours | L72 s3, L360 s3, L413 s2, L430 s3, L440 s1; Table 4 (three rows); Figure 7a | L72, L360 with Table 4, L440 | L413 (symbol with "Table 4"), L430 |
| 8 | TMMC costs 262 core-hours | L72 s2, L83 s5, L360 s2, L413 s2, L440 s1; Table 4; Figure 7a | L72, L360 with Table 4, L440 | L83 (keep "about nine times" only), L413 |
| 9 | GCMC at eight pressures: 10.6 core-hours, 1.3 times the inputs, errors 1.9/1.9/1.3; eight is the smallest sufficient number | L198 (last two sentences), L385 s4 and s6, L422 s2, L440 s5; Table 4; SI S7 | L385 with Table 4; L440 s5; L72 s9 | L198 last two sentences (S7 has them), L422 s2 (number) |
| 10 | Training set: 438,000 core-hours for 1,653 MOFs | L375 note a, L393 s2, L440 s2; Table 5 | L393 s2, L440 s2 | L375 note a (shorten to "exclude the training set; see text") |
| 11 | 200 training MOFs: 56,000 core-hours, 8.4/6.4/3.1% | L395 s3, L426 s6, L440 s2; Table 5 | L395 s3, L440 s2 | L426 s6 |
| 12 | Cost 5, 10, 20 times lower at 9,600, 24,000, 86,000 MOFs | L72 s8, L413 s6, L440 s3; Table 5 last row; caption L398 | L413 s6, L440 s3 | L72 s8 |
| 13 | hMOF size: 1.6 against 37 million core-hours | L424 s4, L440 s4; Figure 8d | one sentence in the Results | L440 s4 first half (or keep it there and drop L424) |
| 14 | 250 to 350 K (the range itself) | L72, L89 s13, L272 s5, L277, L281 s3 and s4, L375 note a and nine rows of the last column of Table 4, L387 s3, L389 s4, L436 s3, L440 s6 | L72, L272 s5, L281 s4 (definition), L389 s4, L436 s3 | L89 s13, L387 s3, L440 s6; the last column of Table 4 can become one note |
| 15 | GCMC compared at 278 to 318 K only | L272 s4, L277, L281 s5, L375 note a, L389 s4, L436 s3, L442 s8 (method L173, result L226 s5) | L281 s5 (with note T1), L389 s4, L436 s3, Table 4 note a, Figure 5 caption | L272 s4 (clause), L442 s8 (clause) |
| 16 | Reference MPDs agree with GCMC within 1.5% | L226 s4, L281 s3, L375 note b, L385 s5, L389 s3, L434 s3 | L226 s4, L389 s3, L434 s3 | L281 s3 (clause), L385 s5, note b |
| 17 | The four inputs and the two simulations that give them | L72 s3, L85 s2 and s3, L89 s8 and s11, L150 ("The K(x) model of this work keeps"), L158, L160, L188 ("The inputs are", "The model needs one Widom insertion"), L243 s2, Table 1 head and note (L255, L260), L430 s5, L436 s1, L442 s2 | L72, L85, L188 (definition), Table 1, L436 s1 | L89 s8 and s11, L150, L188 ("The model needs"), L243 s2 (say "the K(x) model"), L430 s5 |
| 18 | What "physics-informed" means: exact relations kept, only the shape between the limits learned | Title, L72 s4, L89 s7, L150 ("The K(x) model of this work keeps", "This is an empirical closure"), L188 ("It is physics-informed in the sense of an inductive bias") | L72 s4, L89 s7 (thesis), and one definition in the Methods together with its limits | merge L150 and L188 into one statement |
| 19 | K(0) is the Henry's-law loading from the Widom insertion | L89 s4, L121 to L126 (eq 4), L131 last sentence, L169 ("The first value"), L188 ("The first node"), L241 s2; SI eq S4 | eq 4 with one sentence; L169 (why the Widom value is used) | L89 s4, L131, L188, L241 s2 |
| 20 | One MPD gives all pressures: factor (P/P0)^N | L81 s7 and s8, L126 ("Third"), L138 ("The second and third terms", "A change of pressure"), eq 6; SI Figure S1 | L81 s7; eq 6 with one sentence | L126, L138 |
| 21 | Langmuir model = lattice of equal sites = binomial MPD | L145 ("For a lattice"), L150 first sentence, L194 (first two sentences), L241 s2 | one place (L194 or the theory paragraph) | the others |
| 22 | Isotherms were predicted before from the two limits (Langmuir, Ruthven) | L85 s5, L145 ("The statistical model of Ruthven", "Both forms need only") | L85 s5 | L145 (note M26 moves to L85) |
| 23 | Deviations come from site heterogeneity and adsorbate interactions | L85 s6, L89 s5, L145 ("The relations above"), L150 last sentence | L85 s6 | the other three |
| 24 | Evaluation window 0.05 to 100 bar, 47 pressures | L72, L173, L198, L202, L207 ("The 47 pressures"), L231, L260, L335, L338 s3, L436 s3, L440 s6 | L72, L202 (definition), Table 1 note, L436 s3 | elsewhere "the evaluation window"; the 47 pressures are stated twice within L202 to L207 |
| 25 | 201 test MOFs in 172 parent groups | L72, L177, L182, L209, L243 s1 and s18, L260, L266, L277, L291 s3, L296, L301, L320 s3, L323, L375, L381, L395 s2, L410, L436 s3 (19 places) | L72, L177, Table 1 note, L436 s3 | captions and text: "the test set" |
| 26 | 2,064 MOFs | L89 s10, L158, L220, L245 s4, L375, L413 s4, L434 s2 | L89 s10, L158, L434 s2 | the others |
| 27 | 14 fractional loadings (nodes) | L89 s11, L188 (four times), L196, L241 s6, L436 s2 | L188 | L89 s11, L241 s6 (to S5.1), L436 s2 |
| 28 | Ranking: Spearman 0.92 to 0.98; the top 20% contains the top 10% | L72 s6, L291 s3, L316 s2, L387 s5, L438 s2; Table 2 | L72, L291 (ranges) with Table 2, L316 with its caveat s5, L438 | L387 s5 (clause) |
| 29 | Fitted isotherm models: working capacities 10% to 12% (9% to 12%); selectivities 15% to 20% unweighted, 3% to 8% weighted | L72 s6, L338 s1 and s2, L340 s3 and s5, L438 s3 and s4; Table 3; Table S24 | L72, L340, L438 | L338 s1 and s2 (Table 3 has them) |
| 30 | Extended model lowers the errors by 16% to 27% | L72 s7, L344 s1 | L344 s1; Conclusions in place of row 2 | L72 s7 |
| 31 | Extended inputs need no further simulation; the extended model cannot be used for one gas alone | L192 (first and last sentence), L344 s1, L346 s1 and s2, L430 s2 to s4, L442 s2 and s3; SI S5.6 | one merged paragraph on the recommended models (L346 with L430); L442 s3 | L192, L344 s1 (clause), L442 s2 |
| 32 | U_sat costs nothing; the CIs of the cross-validation exclude zero | L245 s5 and s6, L272 s8, L344 s8, L430 s8, L436 s6; SI S5.7 | L245 (one sentence), L436 s6 | L272 s8 second half, L344 s8, L430 s8 |
| 33 | 90th percentiles 15%, 13%, 7.7% | L243 s17, L245 s3, L344 s4 | L243 s17 | L245 s3, L344 s4 (Table S7 has them) |
| 34 | Cross-validation errors 7.6%, 5.1%, 2.4% | L245 s4, L344 s5 | one of the two | the other |
| 35 | Paired differences quoted with CIs | L243 s4, L245 s3, L344 s3, L350 s2 and s3, L356 s3 | none in full; Table S8 holds them. Keep the sign and "the CI excludes zero" where a claim rests on it | all five |
| 36 | The model is specific to the gas; a new adsorbate needs its own reference MPDs | L243 s9 to s13, L346 s2, L430 s5, L442 s3 and s7 | L243 (approximately 45 words), L442 s7 | L430 s5 (clause) |
| 37 | With the saturation loading from geometry, the Widom insertion is the only simulation | L190 last sentence, L316 s3, L356 s5, L387 s5, L430 s11, L442 s5 | L356, L387 | L190, L430 s11; L442 s5 without numbers |
| 38 | MPDs end at Nmax = 1.1 Nsat; at 250 K reliable to approximately 10 bar | L143 last sentence, L158, L169, L285 s2 and s4, L389 s4 and s5; SI S2.4, S8 | L158 (definition), L285 (short), L389 s4 | L389 s5 numbers (S2.4 has them) |
| 39 | Exclusions: open metal sites, Nsat of 200 or more, rigid frameworks, generic force field | L154, L158, L182, L389 s2, L426 s5 | L154 and L158 (Methods), L389 s2 (limitations) | L426 s5 second half |
| 40 | Single components; competitive adsorption and a cyclic process simulation not tested | L89 s16, L316 s6, L340 s6, L389 s6, L442 s8 | all five, each as one clause (short caveats in different contexts) | nothing |
| 41 | MFU-5; denser sampling at N = 1 to 3 | L169 last sentence, L237 s2 to s9, L434 s4 | L237 (short), L434 s4 | L169 last sentence (to S2.1) |
| 42 | Outlook for machine-learned interatomic potentials | L389 s7 to s10, L442 s6 | L389 (approximately 45 words, with "neither was tested") | L442 s6 |
| 43 | Errors grow with the distance to the training MOFs; transfer to another database was not tested | L426 s1, s3, s4; L430 s7; L440 s4 | L426; L440 s4 second half | L430 s7 (one clause) |
| 44 | GCMC costs are estimates from four benchmark MOFs | L220 (last two sentences), L375 note c, L381, L385 s6, L418 | Table 4 note c; L385 s6 ("an estimated") | L220 (pointer to S10); the captions |
| 45 | Simulation lengths (100,000 cycles; 10,000 and 20,000 cycles) | L158, L160, L162, L171, L173, L220, L360 s3, L375 note e, L381 | one statement in the Methods or the SI; Table 4 note e | the others |
| 46 | The two routes of Figure 1 described in the text | L89 s8 and s9; caption L94 | caption L94 | L89 s8 and s9 |

Display items that repeat each other:

- Table 1 and Figure 4 show the same twelve predictors with the same input matrix and medians (the figure adds the GCMC route and shows the CIs as bars; the table gives them as numbers). Keep one.
- Table 4 and Figure 7 show the same nine routes with the same costs and errors (the figure adds the split of the cost of the inputs and the cost at three temperatures). Keep one.
- Table 5, Figure 8b, and Table S27 show the same subsets and costs. Table S27 can take the three break-even columns.
- L424 repeats ten of the twelve costs printed in Figure 8c,d, and L413 s8 repeats the six ratios printed in Figure 8b.
- Table 2 and L291 with L316; Table 3 and L338.

Two further observations:

- "3% of the cost of the TMMC simulations" appears only at L360 s3. It is part of the intended main message, but the Abstract and the Conclusions give the two absolute costs without the ratio.
- Two different quantities are both 32: the limit of the cost ratio (L410, L413) and the cost of GCMC at eight pressures and three temperatures in core-hours (L422).

## 2. Paragraph-level cut list

Actions: KEEP; CONDENSE (shorten in place); POINTER (the SI already has the content, reduce to one or two sentences with the SI reference); MOVE (the SI lacks the content, transfer the text); DELETE. "Restates" marks sentences that only repeat a table or a figure.

### Abstract and Introduction

| Line | First words | Now | Action | After | Reason; sentences that restate a table or figure |
| --- | --- | --- | --- | --- | --- |
| 72 | Process models of adsorption-based separations need isotherms | 299 | CONDENSE | 200 | Drop s7 (16% to 27%) and s8 (break-even counts); both are secondary and stay in the Results and Conclusions. Keep one Langmuir range in s5. Keep s4 (thesis), s9 (GCMC limit), s10. |
| 79 | Adsorption-based separations such as postcombustion carbon capture | 83 | KEEP | 83 | Motivation; no overlap. |
| 81 | In computational screening, isotherms are usually obtained | 164 | CONDENSE | 120 | s2 and s5 are textbook level. Keep s3 (60 simulations) and s6 to s8, which become the only prose statement of the pressure reweighting. |
| 83 | MPD-based isotherms have been validated for pure | 112 | CONDENSE | 75 | s5: keep the ratio to GCMC; 262 core-hours stays in the Abstract, L360, and the Conclusions. |
| 85 | Two properties of an adsorbate in a framework | 149 | CONDENSE | 100 | The one place for the idea of the four inputs and for the earlier Langmuir and Ruthven predictions. Note X1 stays. |
| 87 | Machine learning (ML) is widely used to reduce | 100 | CONDENSE | 85 | Novelty claim. s4 can go (energy histograms return in the Methods). Note M2 stays. |
| 89 | The aim of this work is a model | 483 | CONDENSE | 190 | Keep s1, s2, s7 (thesis), s10 to s12 merged to approximately 60 words, s16 (scope). Delete s3 to s6 (repeat eqs 2 to 4), s8 and s9 (repeat Figure 1 and its caption), s13 to s15 (sentences that only preview the Results). |
| 94 | Figure 1 caption: Two routes to an MPD and the K(x) model | 94 | CONDENSE | 70 | The last sentence can be shortened. |

### Methods

| Line | First words | Now | Action | After | Reason; sentences that restate a table or figure |
| --- | --- | --- | --- | --- | --- |
| 102 | This section collects the relations between the MPD | 71 | DELETE | 0 | Signposting. Which terms are exact fits in one clause after eq 6. |
| 104 to 109 | MPD. Consider a rigid framework in a simulation cell | 150 | CONDENSE, MOVE | 60 | Keep the definition of macrostate and MPD in words and the reference state. Eq 1 and the configuration integral go to a new SI theory section (the SI lacks them). |
| 111 to 131 | The function K(N). The ratio of successive probabilities | 281 | CONDENSE, MOVE | 130 | Keep eq 2 (definition), eq 3, eq 4. The test-particle relation, the excess chemical potential, and eq 5 go to the new SI theory section. The last sentence of L131 repeats L89 s4. |
| 133 to 143 | Reweighting to other states. The MPD at another state | 245 | CONDENSE, POINTER | 95 | Keep eq 6 with one sentence (pressure and ideal-gas terms exact, energy term first order) and "The isotherm is valid only at pressures" (caveat). Drop eq 7. SI eq S6 has the second-order term. "Figure S1 shows the two operations" restates Figure S1 and its caption. |
| 145 to 150 | Closed forms and the empirical closure. The relations above | 324 | CONDENSE, MOVE | 90 | Keep eq 8 inline, the Langmuir form as one fixed function, and "This is an empirical closure. Nothing in eqs" (caveat). The ideal (Poisson) case and the Ruthven form go to S5.1, which has the free-volume formula. "Both forms need only" repeats L85 s5; note M26 travels with the references. |
| 154 | Structures. Structures were taken from the 8,856 | 55 | KEEP | 50 | S4 lacks the selection criteria; the exclusion of open metal sites limits the claims. |
| 156 | Force field. Interactions were modeled with Lennard-Jones | 244 | POINTER (S1.1) | 55 | Tables S1 and S2 have the parameters. Keep: generic force field, charges of the database, rigid adsorbates and frameworks, RASPA 2, pressures are fugacities. |
| 158 | Saturation loadings and energies. The range of macrostates | 169 | CONDENSE | 70 | Keep the simulation, Nsat, U_sat, Nmax = 1.1 Nsat, the limit of 200, and 2,064 structures. S5.1 has the counts of undefined U_sat; S1.1 has the Br detail. Note M4 stays with the count. |
| 160 | Widom insertions. For each gas and structure | 90 | POINTER (S1.2) | 40 | "The median relative error of K_H" restates Table S3. |
| 162 to 167 | TMMC simulations. In grand canonical TMMC, every attempted | 186 | CONDENSE, MOVE | 70 | Keep: one canonical simulation per macrostate with ghost insertions and deletions; K from the ratio of acceptance probabilities. S1.3 and S1.4 have the moves and the normalization; the collection-matrix explanation and the method names go to S1.3. |
| 169 | Sparse sampling and assembly. One simulation per macrostate | 221 | POINTER (S2.1) | 80 | Keep: every fourth macrostate, K interpolated, K(0) from the Widom insertion and why. S2.1 gives the steps. "Reference 24 used the same sampling interval" and note M23 go to S2.1. |
| 171 | Macrostate energies. The energy of each sampled macrostate | 41 | POINTER (S2.1), merge into L169 | 15 | S2.1 step 6 has it. |
| 173 | Comparison with GCMC. To test the MPD-based isotherms | 85 | POINTER (S3) | 40 | S3 has the pressures and the cycles. |
| 177 | A model that is tested on a MOF nearly | 186 | CONDENSE | 95 | Keep the reason for the groups, the key, and the counts. S4 has the topology counts, the duplicates, and the Br remark. |
| 182 | Figure 2 and caption: Data set and split | 103 | MOVE (S4) | 0 | Selection and split diagram; not part of the main message. |
| 188 | K(x) model. Each reference MPD is represented by | 338 | CONDENSE, MOVE | 150 | Keep the nodes (number only), the regressor, the inputs, and "It is physics-informed in the sense" with "No physical law enters the loss function" (caveat). The node list and the targets of the energy and variance models go to S5.1 and S8. |
| 190 | Saturation loading from geometry. To remove the saturation | 75 | CONDENSE | 35 | The descriptor list is in the note of Table S11. The last sentence is repeated at L356 s5. |
| 192 | Extended K(x) model. In this data set the three | 102 | POINTER (S5.6) | 45 | S5.6 lists the 18 input quantities. |
| 194 | Langmuir model. The lattice form with N_s = N_sat | 173 | POINTER (S5.1) | 45 | Keep the definition and that it uses no training data. The binomial and noninteger remarks go to S5.1; S5.1 has the other capacities. |
| 196 | Models with structure descriptors. To measure what descriptors | 129 | POINTER (S6) | 45 | S6 has the descriptors and the networks. |
| 198 | GCMC at a few pressures with an isotherm fit | 165 | POINTER (S7) | 55 | Keep that the route is emulated from the reference isotherms with 2% noise (a caveat of Table 4). |
| 202 to 207 | The isotherm error was measured by the RMSRE | 174 | CONDENSE, MOVE | 75 | Keep the definition and the window with its reason in one sentence. The floor, the grid, and "Table S9 gives the errors" go to S5.2. Note M25 stays. |
| 209 | Errors were averaged over the structures of each | 49 | KEEP | 40 | Needed to read the CIs. |
| 211 | Quantities that are used to rank adsorbents were | 105 | CONDENSE | 65 | S9.1 lacks these definitions. |
| 213 to 218 | Process models take the isotherms as a fitted | 287 | CONDENSE, MOVE | 70 | Keep: Langmuir model with one or two sites and one heat of adsorption per gas, fitted at three temperatures, N2 and CH4 with the capacities of CO2, unweighted. Eq 11 and the steps of the fit go to S9.2 (the SI lacks them). Note P1 travels. |
| 220 | Computational costs are central processing unit times | 112 | POINTER (S10) | 30 | S10 has all of it. Keep that the GCMC costs are estimates from four MOFs. |

### Results and Discussion

| Line | First words | Now | Action | After | Reason; sentences that restate a table or figure |
| --- | --- | --- | --- | --- | --- |
| 226 | The reference MPDs are the training data and | 163 | CONDENSE | 85 | s2 only points to figures; s3 repeats L173. Keep s4 and s5. |
| 231 | Figure 3 caption | 48 | KEEP | 48 | |
| 235 | Two observations support the use of the Widom | 123 | MOVE (S2.2), keep one sentence | 30 | Supporting check. S2.2 has the method and Figure S2 but not these numbers. |
| 237 | Two cases stand out. For CO2 in MFU-5 | 261 | CONDENSE | 110 | Keep s2, s5, s6 (short), s9, s10 (short), s11. s3 and s8 go to S2.3. s6 restates Tables S4 and S5. |
| 241 | Figure 1c shows what the model has to learn | 180 | CONDENSE | 110 | s2 restates Figure 1c and L194. s6 can go to S5.1. |
| 243 | Table 1 and Figure 4 list the inputs of | 509 | CONDENSE | 250 | s1 only points. s3 restates Table 1. s4 restates Table S8 (keep "84% to 90% of the test groups"). s6 to s8: one sentence; S5.1 has the numbers. s9 to s13: approximately 45 words (caveat). s14 to s16: approximately 30 words; s15 restates Table S10. Keep s17 and s18. |
| 245 | The two energies lower the errors. Without both | 208 | CONDENSE | 85 | s2 restates Table 1 (rows 1, 3, 4). s3 restates Table S8. s4 and s5 restate Table S12. s7 is in S5.7. s8 only connects. |
| 248 to 260 | Table 1 caption and note | 84 | KEEP | 84 | |
| 266 | Figure 4 caption: Inputs of the predictors of Table 1 | 92 | MOVE figure (S5.3) | 0 | Same content as Table 1. If the figure is preferred, move the table instead. |
| 272 | Process models need isotherms at more than one | 323 | CONDENSE | 140 | s1 repeats the Abstract. s4 and s9 to s12 restate Tables S19 and S20. Keep s5, s6, and s7 with s8 as one sentence. |
| 277 | Figure 5 caption | 67 | KEEP | 67 | |
| 281 | How far the MPD at 298 K can be | 202 | CONDENSE | 140 | Defines the range of 250 to 350 K and carries the caveat s5 with note T1. s6 restates Table S22. |
| 283 | The second-order form can also be applied to | 169 | POINTER (S8) | 45 | S8 has the variance model and Table S21. An extension beyond the main message. s3 and s5 restate Table S21. |
| 285 | Below 298 K the range of macrostates is | 127 | CONDENSE | 60 | S8 has the percentages. Keep s4. |
| 287 | Three kinds of data would extend the range | 77 | DELETE | 0 | Overlaps L281 s5, L283 s6, L285, and L442 s8. |
| 291 | For screening, the ranking of the MOFs matters | 189 | CONDENSE | 95 | s3 to s5 restate Table 2; keep the ranges. |
| 296 | Figure 6 caption | 46 | KEEP | 46 | |
| 301 to 313 | Table 2 caption and note | 98 | CONDENSE | 80 | |
| 316 | The practical question for a first screening stage | 162 | CONDENSE | 100 | s2 to s4 restate the Recall columns of Table 2. Keep s5 and s6 (caveats). |
| 320 | A process model does not take the isotherms | 160 | CONDENSE | 80 | s5 goes to S9.2 (Table S24). |
| 323 to 335 | Table 3 caption and note | 122 | CONDENSE | 85 | |
| 338 | With the K(x) model, the working capacities from | 294 | CONDENSE | 110 | s1, s2, s6 to s9 restate Table 3. Keep one sentence each for the K(x) model and the Langmuir model, and s3 to s5 as one sentence. |
| 340 | The agreement of the selectivities depends on the | 195 | CONDENSE | 125 | Keep s3, s5, s6 (caveat, with note P2). |
| 344 | The simulations of the other two gases and | 298 | CONDENSE | 100 | s2 and s6 restate Table 1. s3 restates Table S8, s4 Table S7. s7 and s8 are in S5.6 and S5.7 (Table S11). |
| 346 | The extended model has the cost of the | 85 | CONDENSE, merge into L430 | 35 | |
| 350 | A model with many more descriptors of the | 189 | CONDENSE | 65 | The CIs in s2 and s3 restate Table S8. |
| 352 | Without the Henry coefficient, the errors are two | 206 | CONDENSE | 70 | s2 restates Table 1. s3 and s4 are in S6 (Tables S16, S17). |
| 356 | The saturation GCMC simulation can be avoided at | 187 | CONDENSE | 75 | s2 restates Figure S5. The CIs in s3 restate Table S8. |
| 360 | Table 4 and Figure 7 set the cost of | 136 | CONDENSE | 85 | s2 and s3 restate Table 4 but are the place of record for 262, 8.4, and 3%. |
| 363 to 375 | Table 4 caption and notes | 199 | CONDENSE | 120 | Notes b and e repeat L226 and L360. |
| 381 | Figure 7 caption | 86 | MOVE figure (S10) | 0 | Same content as Table 4. If the figure is preferred, move the table instead. |
| 385 | The fair comparison is not with the reference | 209 | KEEP | 175 | Central limitation. Only s5 (repeats 1.5%) can go. |
| 387 | Its advantages lie elsewhere. First, the inputs do | 185 | CONDENSE | 120 | |
| 389 | Several limitations restrict the use of the predicted | 287 | KEEP, CONDENSE | 200 | Keep s1 to s6. The percentages of s5 are in S2.4. s7 to s10 to approximately 45 words. |
| 393 | The costs per MOF given above exclude the | 66 | CONDENSE | 40 | |
| 395 | The number of training MOFs can be far | 166 | CONDENSE | 75 | s3 restates Table 5. |
| 398 to 410 | Table 5 caption and note | 95 | MOVE table (S10.1, merge into Table S27) | 0 | Table S27 has the same errors and costs. |
| 413 | The total cost follows from these numbers (Figure 8a) | 180 | CONDENSE | 85 | s4, s7, s8 go to S10.1 (Table S27 has the ratios). s6 restates Table 5; s8 restates Figure 8b. |
| 418 | Figure 8 caption | 149 | CONDENSE (panels c, d to S10.1) | 80 | |
| 422 | Relative to GCMC at eight pressures and three | 108 | CONDENSE | 65 | Break-even against GCMC; a referee will look for it. |
| 424 | Figure 8c,d applies these costs to two databases | 197 | MOVE (S10.1), keep one sentence | 35 | A second example for one point. s2 to s5 restate Figure 8c,d. Note M28 travels. |
| 426 | The figures also assume that the model transfers | 176 | CONDENSE | 85 | Keep s1, s3, s5, s6. s4 restates Table S14. |
| 430 | Two models of Table 1 are recommended, and | 323 | CONDENSE | 120 | s3, s5, s10, s11 repeat numbers of L243, L344, L352, L356. s8 repeats L245. Keep the decision rule, s6, and one clause of s7. |

Suggested order after the cuts: L344, L350 with L352, L356, and L346 with L430 form one subsection on the inputs and the recommended models (465 words in place of 1,288).

### Conclusions

| Line | First words | Now | Action | After | Reason |
| --- | --- | --- | --- | --- | --- |
| 434 | We developed a model that predicts the macrostate | 145 | CONDENSE | 60 | s1 and s2 restate the Introduction; keep the 1.5% and s4. |
| 436 | Four numbers from two short simulations fix most | 197 | CONDENSE | 120 | Thesis and headline numbers. Drop s2; drop s4 if L283 goes to the SI. |
| 438 | The predicted MPDs carry over to the quantities | 119 | CONDENSE | 75 | |
| 440 | The inputs of the K(x) model cost 8.4 | 255 | CONDENSE | 130 | Keep s5 (GCMC limit) and s6. |
| 442 | Further inputs improve the model where they are | 251 | CONDENSE | 95 | Keep s3, s7, s8. s2, s4, s5 repeat numbers of the Results. |

## 3. Methods: what the SI already covers

| Part of the Methods | The SI has it | The SI lacks it and would have to receive it |
| --- | --- | --- |
| Theory, eqs 1 to 8 (L100 to L150) | K(N) defined in words in S2.1 (si L208). Eq 3 in S2.1 step 5 (si L224) and S5.1 (si L322). Eq 4 as eq S4 with units (si L219 to L223). Eq 6 with the second-order term as eq S6 in S8 (si L634 to L639). Figure S1 for the pressure reweighting. Free-volume formula and capacity variants of the Langmuir model in S5.1. | Eq 1 and the configuration integral; the test-particle relation and the excess chemical potential in eq 2; eq 5; eq 7 with the conversion to mol/kg and the statement that loadings are absolute; eq 8 (g); the ideal (Poisson) and the lattice (binomial) case with the textbook reference. Best as a new SI section before S1. |
| Detailed balance, eq 9 (L162 to L167) | An equivalent form in S2.1 step 3; normalization in S1.4. | Eq 9 as written; the collection-matrix explanation; the names of the method (NVT+W, single-macrostate TMMC) with their references. |
| Force field (L156) | S1.1 with Tables S1 and S2: adsorbate models, framework parameters, mixing rules, truncation and tail corrections, charges, the Br case. | The Ewald precision; the cutoff of 10 Å stated in S1.1 (now only in S1.2, si L144); the supercell rule; rigid frameworks; RASPA 2 with its reference and version (note SI5, si L171, asks for it); the statement that the fugacity coefficient is one. |
| TMMC details (L162) | S1.3 (moves, ghost trials, trial positions, code and commit), S1.4, S1.5; cycles in S10 (si L774) and the note of Table S25. | See eq 9 above. |
| Saturation simulation and Widom insertion (L158, L160) | Conditions (si L266), U_sat and the systems where it is undefined (S5.1), Widom settings and statistics (S1.2, Table S3). | The limit Nsat < 200 as a selection step (only mentioned at si L813). |
| Sparse sampling, assembly, macrostate energies (L169, L171) | S2.1 in six steps, with the counts of simulated macrostates; S1.5 for N = 0; S2.2 and S2.3 for the checks. | The comparison with ref Tu2025 (same interval, N = 1 to 3, cubic splines) and note M23. |
| Comparison with GCMC (L173) | S3 completely. | Nothing. (Main L173: the four MOFs belong to the data set; si L272: to the training set. Use one statement.) |
| Data set and split (L154, L177) | S4: counts, seed, split before the Br removal, duplicates, the five excluded test MOFs. | The source and the selection (8,856 entries, four validity checks with references, open metal sites, 2,910); the definition of the group key. S4 refers to the Methods of the main text for both (si L310, L312). Figure 2 would go here. |
| Models (L188 to L198) | S5.1: representation, U_sat, inputs, settings of the trees (more complete than the main text), Langmuir capacities, models of ln Nmax, nearest MOF. S5.6: extended model. S6: descriptors and networks. S7: GCMC at a few pressures. S8: variance model (si L679). | The list of the 14 node positions; the target of the energy model as the difference to U_W; the inputs of the first model of ln Nmax; the tree model with structure descriptors with and without ln K(0). S5.1 opens with "The predictors are those of the main text" (si L322). |
| Evaluation (L202 to L211) | S5.2: pressure grid, window, MAE, bias, group averages, bootstrap, definition of a step. | Eq 10 with the floor (si L328 says "the RMSRE is that of the main text"); the definitions of the six process-relevant quantities and of the recall (S9.1 refers to the main text; the recall is in the note of Table S23). |
| Isotherm-model fitting (L213 to L218) | S9.2: bounds, starting values, solver, validation of the port, order of the sites, competitive selectivity, second weighting. | Eq 11, the reference temperature of 278 K, the 50 pressures, and the sequence of the fit. S9.2 opens with "The fits follow the procedure of the Methods of the main text" (si L740). |
| Cost definition (L220) | S10 completely (Tables S25, S26). | Nothing. (Main L220 describes the GCMC estimate with the ratio "of the same benchmark structure"; si L774 uses the geometric mean over the four structures. Use one description.) |

Symbols to reconcile when text moves to the SI: g is ln K(N) minus ln K(0) in the main text (eq 8) and (N+1) a_ins(N) in S2.1 (si L212). The main text writes the MPD as Pi_N(T,P) in eqs 1, 6, 7 and as Pi(N) elsewhere, and the energies as epsilon_N (eq 6) against epsilon(N) minus epsilon(0) in eq S6 and at L188. Eq 6 uses the pressure and eq S6 the fugacity.

## 4. Word budget after the cuts

| Section | Now | After |
| --- | --- | --- |
| Abstract | 299 | 200 |
| Introduction | 1,091 | 653 |
| Methods: MPD, insertion factor, isotherm | 1,071 | 375 |
| Methods: reference MPDs from TMMC | 1,091 | 420 |
| Methods: data set and split | 186 | 95 |
| Methods: models | 982 | 375 |
| Methods: evaluation | 727 | 280 |
| Methods, total | 4,057 | 1,545 |
| Results: reference MPDs and GCMC | 547 | 225 |
| Results: four inputs fix most of the MPD | 897 | 445 |
| Results: other temperatures | 898 | 385 |
| Results: process-relevant quantities | 351 | 195 |
| Results: isotherm models for process simulation | 649 | 315 |
| Results: further inputs, descriptors, geometry, recommended models (four subsections merged) | 1,288 | 465 |
| Results: cost and GCMC at a few pressures | 817 | 580 |
| Results: cost including the training set | 893 | 385 |
| Results, total | 6,340 | 2,995 |
| Conclusions | 967 | 480 |
| Body text, total | 12,754 | 5,873 |
| Captions and table notes | 1,283 | 680 |
| Body, captions, and notes | 14,037 | 6,553 |

- Display items after the cuts: Figures 1, 3, 5, 6, and 8 (panels a and b); Tables 1 to 4. Nine items in place of 13. Display equations: 2, 3, 4, 6, and 10 (five in place of 11).
- With the table bodies, the five equations, and the headings (approximately 650 words), the total is approximately 7,200 on the basis on which the manuscript now has approximately 15,000 to 15,500. The total is inside the target window on both ways of counting.
- Reserve: the results for notes T1 (L281) and P2 (L340) will add approximately 60 to 100 words each.

The total is not above 7,500 words. If the journal count turns out stricter, or if the author restores material, the next cuts would be, in this order:

1. L338 and Table 3 to S9.2, with L340 kept (approximately 110 words and the table). Cost: the statement on process simulators then rests on the numbers of one paragraph, without a table in the main text.
2. L350 and L352 to two sentences (approximately 90 words). Cost: the claim that the Widom insertion carries more information than the structure descriptors keeps only the rows of Table 1 as evidence.
3. L226 to L237 to three sentences in the Methods, with Figure 3 to S3 (approximately 120 words and one figure). Cost: the validation of the reference data becomes less visible; the MFU-5 caveat must survive as one sentence.
4. L285 to S8 (60 words). Cost: the limit of approximately 10 bar at 250 K appears only in the limitations paragraph (L389 s4).
5. L422 to S10.1 (65 words). Not recommended: it is the honest break-even against GCMC.

If there is room (up to approximately 300 words), the first things to restore are: the two checks of the Widom K(0) at L235 (90 words), the second-order results at L283 (120 words), and the fitted-capacity Langmuir baseline in the Conclusions (20 words).

## 5. Passages that must not be cut

1. L385 s6 and s8: GCMC at eight pressures is more accurate than both models for the three gases, and for one isotherm at one temperature the predicted MPD offers no advantage in accuracy. Also L72 s9 and L440 s5.
2. L389 s2: the predictions inherit the generic force field, the rigid frameworks, the exclusion of open metal sites, and the restriction to Nsat < 200.
3. L281 s5 and L389 s4: GCMC isotherms were compared at 278 to 318 K only; the range of 250 to 350 K rests on the size of the second-order term; at 250 K the largest macrostate limits the isotherms to approximately 10 bar. Also "of which 278 to 318 K were tested against GCMC" at L436 s3 and in note a of Table 4. The Abstract states 250 to 350 K without this qualifier.
4. L237 s11 and L389 s3: all prediction errors are measured against the reference MPDs and not against GCMC, and they remain larger than the difference between the reference MPDs and GCMC (1.5%), so the predictions do not replace the simulation of a selected MOF.
5. L150 ("This is an empirical closure. Nothing in eqs 1 to 7 implies") and L188 ("No physical law enters the loss function, and the predicted K and the predicted macrostate energies are not constrained to be consistent with each other"): the limits of the term physics-informed.
6. L237 s2, s5, s9: for CO2 in MFU-5 the reference MPD itself has an RMSRE of 7% to 16%; sampling every fourth macrostate fails for frameworks with a few strong sites.
7. L243 s12 and s13: a new adsorbate needs reference MPDs of its own, and the transfer test with two training gases does not show whether a model trained on more adsorbates would transfer. Also L346 s2 (the extended model is tied to this set of gases).
8. L243 s17 and s18: the errors have a tail (one test group in ten above 15%, 13%, 7.7%), and five predicted MPDs for CO2 give a spurious step.
9. L316 s5 and s6, L340 s6, L389 s6: a shortlist of the top 20% does not separate the K(x) model from the Langmuir model; competitive adsorption is not tested; a test in a cyclic process simulation remains to be done; the MPDs are for single components. L438 s2 gives the shortlist result without the first of these caveats.
10. L393 s1, L422 s2, L426 s1 and s5, and notes a, c, d of Table 4: the costs per MOF exclude the training set; against GCMC at one temperature the training cost is recovered only after approximately 65,000 to 200,000 MOFs; the transfer to another database was not tested; the GCMC costs are estimates and the GCMC errors are emulated (L385 s7 states that the emulation favors GCMC).

## 6. Wording problems noticed

1. "The extended model" means the extended Langmuir model at L218 ("from the extended model") and in the note of Table 3 (L335), and the extended K(x) model at L338 s7 and elsewhere. "The Langmuir model" means the predictor from K_H and Nsat (L194), the fitted one-site or two-site isotherm model (L198, L213, caption L323), and the mixture model (L218, L320); Table 3 has a row "Langmuir" under a caption on fitted Langmuir models.
2. One input has five names: saturation loading (L72, L436), Nsat (head of Table 1, L255), ln Nmax (L188), capacity (L150, L243), number of sites N_s (L145, L194). The note of Table 1 (L260) says Nmax where the head says Nsat. "Nmax from geometry" (L272, L316, L338, L381) and "Nsat predicted from the pore geometry" (L430) are the same thing.
3. One predictor has five names: "K(x), Nmax from geometry" (Tables 1, 2, 4), "the model for Nmax" (L356), "the Widom-only route" (L360, L387), "with 8 inputs" (L381), "this route" (L190, L430).
4. The two energies have several names: adsorption energy at infinite dilution (L72, L85, L160, L436), Widom energy (L89), energy per molecule at infinite dilution (L150); energy per molecule at saturation (L72, L89, L158, L436) and saturation energy (L272, L344, L430, L436).
5. "K(x) model" is used before it is defined: caption L94 and L150; the definition is at L188 ("We call this the K(x) model"), where x is also defined. Table 1 and the caption of Figure 4 (L266) use "K(x)" for every regression of the family, including those with structure descriptors (L196 calls these "models with structure descriptors"; L352 "GBT with all descriptors"; Table 2 "K(x), structure descriptors"; L430 "those with 21 to 35 inputs").
6. "Reference" has four meanings: reference MPD (TMMC), reference state (L109), reference temperature of the fit (L218), and "the reference model of this work" for the K(x) model (L346 s3), which is elsewhere a "recommended model" (L266, L430).
7. Symbols: N is the number of adsorbed molecules throughout and the number of MOFs at L410 and L413. See also the symbols listed at the end of section 3.
8. Inconsistent ranges for one statement: models without the Henry coefficient have errors of "12% to 23%" at L430 s10 and "12% to 26%" at L442 s4 (Table 1 gives 11.5% to 23.1%; 26% is the DeepONet value of Table S16). The same model has "20 to 34 descriptors" at L350 s3 and "21 to 35 inputs" at L430 and L442.
9. "Inputs", "input quantities", and "numbers": the K(x) model has four inputs, but L188 lists five inputs of the regressors (with the difference of the first two); Table 1 counts "input quantities" (L260).
10. "Points" (L243, L245, L272, L344, L350, L356, L385, L395, L430) and "percentage points" (L194, L226) for the same unit.
11. "Error" without a qualifier stands for the median RMSRE (most places), the median absolute relative error (L291, L316, L338), and the mean absolute error (L243 s2). "Within 10% to 12%" (L72 s6), "accurate to 9% to 12%" (L340 s5), and "within 3% to 8%" (L340 s3, L438 s4) describe medians, not bounds.
12. Abbreviations and names: PACMAN (L156), MOSAEC (L154), and NVT+W (L162) are not explained. ToBaCCo and hMOF are named at L413 and in the caption L418 before they are introduced and cited at L424. "Evaluation window" is used at L198 before its definition at L202. ML is defined at L87 and used only in that paragraph. RMSRE is defined at L173 and again at L434.
13. "First-order form", "first-order term", "first-order temperature term", and "first-order temperature extrapolation" (L102, L138, L226, L272, L277, L281, L283, L375) for one thing; likewise "second-order form" and "second-order term".
14. "Process model" (L72, L89, L213, L320, L387, L438), "process simulation" (L320 head, L340, L438), "cyclic process simulation" (L340), "cyclic process model" (L442).
15. "About" before numbers (L83 twice, L169, L207, L241, L281, L360 twice, L387 twice, L426) and "approximately" (L285, L389, L413, L422, L440). The style guide asks for "approximately".
16. "Should" in a recommendation at L237 s9 ("should be sampled as well"). The style guide asks for "needs to".
17. "The cost falls 5, 10, and 20 times below that of TMMC" (L72 s8, caption L398, L440 s3) and "6.6 times less", "23 times less" (L424): the reader has to work out the meaning. "Physics-informed" is explained twice in different words ("in a restricted sense", L89 s7; "in the sense of an inductive bias", L188).
18. Counted units change name: "structures" (L154 to L177, L182) and "MOFs" (L72, L89, L177 last sentences, Results), "systems" (L169, L235, L237), "cases" (L226).
19. Long sentences with more than one claim. The body text has 87 sentences of 40 words or more among approximately 490 (mean 26 words), and 25% are longer than 35 words; the style guide gives 22 words and 7% as reference values. The longest: L426 s4 (72 words), L356 s3 (69), L340 s3 (67), L350 s4 (64), L272 s8 (63), L387 s5 (58), L440 s4 (58), L72 s5 (57), L150 "The K(x) model of this work keeps" (57), L226 s5 (57), L434 s3 (57), L198 "We emulated this route" (56), L340 s2 (56). Most of them carry three values per gas with CIs; they shorten when the CIs stay in Table S8.
20. The comment at L2 still names ACS Engineering Au as the target journal.

## 7. Red notes that travel with moved text

- M26 (L145): the sentence is deleted; attach the note to L85, where the same reference is cited.
- M23 (L169): to S2.1 with the comparison of the interpolation schemes.
- P1 (L218): to S9.2 with the steps of the fit.
- M28 (L424): to S10.1 with the database sizes.
- X1 (L85), M2 (L87), M4 (L158), M25 (L207), T1 (L281), P2 (L340) stay in the main text.
