# V2. Fresh read of version 36 (main text and changed SI sections)

Read: `build14/main.pdf` in full (27 pages) with `main.tex`; SI Sections S2.1, S4, S5, S7, S8, S9, S10 in `build14si/si.pdf` with `si.tex`. Pages of the main text were rendered at 100 dpi, and the five figures also at higher zoom. Nothing was changed.

Snapshot: both source files were edited by someone else during this read. main.tex and main.pdf were rebuilt at 18:57; against the 18:54 build that was rendered, the only changes are five sentence splits (L157, L159, L221, L227, L235), and the report below refers to the 18:57 text. si.tex was edited at 19:13 in S2.4 and S3 only (not in the sections read here); si.pdf is still the 18:51 build.

References: "p." is the page of main.pdf (the PDF has no line numbers), "L" is the line of main.tex, "S-p." is the page of si.pdf, "SI L" is the line of si.tex. Triples are CO2, CH4, N2. Red notes ([T1], [W1], ...) were treated as intentional and are not listed.

Numbers that were cross-checked between text, Table 1, figures, and SI and agree: all entries of Table 1 against Tables S7, S18, S19, S21, S26; the cost ratios and break-even numbers of p. 13 to 14 against Table S28 and S10.1; the ranking and fit numbers of p. 8 to 10 against Tables S24 and S25; all SI cross-references in the main text resolve, and the references from the SI to "eq 1, 3, 6" and "Figure 2, 3" of the main text point to the right items.

---

## 1. Logic and claims (most serious first)

**1.1 Conclusions contradict the Scope section on the agreement with GCMC.** p. 15, L229: "reference MPDs, which agree with ... GCMC simulations within 1.5% for four MOFs". Table S5 gives a median of 1.5% and values up to 16.3% (CO2 in MFU-5) and 7.7% (N2 in ZIF-9); p. 14, L217 itself quotes 7% to 16%. Fix: "with a median RMSRE of 1.5% for four MOFs (up to 16% for CO2 in one of them)".

**1.2 Abstract and Conclusions state emulated GCMC results as results.** p. 1, L72 ("GCMC at eight pressures is more accurate (1.9%, 1.9%, and 1.3%) at 10.6 core-hours") and p. 15, L229. No GCMC at eight pressures was run; the errors are a fit to the reference isotherm with 2% noise, and the cost is an estimate from four MOFs. For N2 the order depends on the assumed noise: with 3% noise Table S18 gives 1.9%, above the extended K(x) model (1.7%), and both differences are below the agreement of the reference with GCMC for N2 at 298 K (median 2.5%, Table S5). Fix: "GCMC at eight pressures, emulated from the reference isotherms, gives ... at an estimated 10.6 core-hours"; restrict "more accurate" to CO2 and CH4 or add the N2 qualification.

**1.3 The range "0.05 to 100 bar, 250 to 350 K" is claimed where the reference isotherms are truncated.** Abstract, Table 1 (last three columns), Figure 3, Conclusions. SI S8 (S-p. 30): at 250 K and 100 bar the largest macrostate holds more than 1% of the probability for 36%, 58%, and 92% of the reference MPDs (9%, 8%, 9% at 30 bar); at 278 K and 100 bar for 11%, 21%, 47%; at 298 K and 100 bar for 4%, 9%, 13% (S2.5). The body says this (p. 8, L146; p. 14, L217: "reliable only up to approximately 10 bar"), the headline numbers do not. The errors below 298 K compare two isotherms with the same truncation. Fix: report the errors below 278 K for the pressures at which the largest macrostate holds less than 1% (or 0.05 to 10 bar), or add the restriction to the Abstract, the Figure 3 caption, Table 1 note a, and the Conclusions.

**1.4 "The emulation favors GCMC" (p. 13, L202) is contradicted by SI S7.1 for the other temperatures.** S7.1 (S-p. 28) states that the shifted GCMC isotherm and the reference at T' are two different first-order extrapolations, "so that differences of a few percentage points at 250 and 350 K do not show which of the two is closer to a simulation", and that the shifted pressures no longer cover the window. The predicted MPDs are scored against a reference that uses their own reweighting formula, so the comparison at T other than 298 K favors the MPD-based models. The sentence "It is thus more accurate than the K(x) model for CO2 and CH4 at all these temperatures and for N2 from 270 to 318 K" then claims more than the test can show in either direction. Also, of the three reasons given for "favors GCMC", the third ("the noise of the heats is an assumption") is an uncertainty and not a bias. Fix: move the two S7.1 caveats into this paragraph and limit "favors GCMC" to 298 K.

**1.5 The loss of the Widom-only model is measured against the wrong model.** p. 11, L178. The second stage of the Widom-only model takes the 12 input quantities and the predicted Nsat and Usat of the three gases (SI S5.5), that is, the inputs of the extended K(x) model with predicted saturation values. The like-for-like loss is therefore 9.9, 7.2, 3.9 against 5.0, 4.0, 1.7 (4.9, 3.2, 2.2 points), not "2.0, 2.3, and 1.4 percentage points above the K(x) model". Fix: give both comparisons and add the row "Widom-only minus Extended K(x)" to Table S8.

**1.6 Differences that do not match the medians beside them.** p. 11, L178: "9.9%, 7.2%, and 3.9% ..., which is 2.0, 2.3, and 1.4 percentage points above the K(x) model and 8.7, 5.2, and 1.9 below the Langmuir model". The medians differ by 3.0, 2.5, 1.7 and by 7.7, 5.0, 2.5. The quoted values are median paired differences (Table S8). The same holds on p. 11, L176 ("2.0, 0.6, and 0.4 ... below"; medians differ by 1.9, 0.7, 0.5). Fix: write "median paired differences of", as on p. 6, L129.

**1.7 "Below approximately 5 core-hours per MOF, GCMC has no accurate alternative" (p. 13, L211).** (a) The sentence reads as "nothing replaces GCMC", the opposite of what is meant. (b) Both sides are emulated: the short Widom insertions [W1] and the GCMC points. (c) The inputs are shortened tenfold, GCMC is kept at 30,000 cycles. By the same scaling, GCMC at eight pressures with one-third of the cycles would cost approximately 3.5 core-hours with noise of approximately 3.5%, and Table S18 gives 2.5%, 2.4%, 1.9% at 3% noise, below the 7.3%, 5.1%, 2.5% of the K(x) model at 3.8 core-hours. This is an estimate, not a result, but a referee can make it from the SI. (d) The dual-site fit was not tried below five pressures. Fix: rewrite as "at approximately 4 core-hours, GCMC at three pressures with 30,000 cycles gives ..."; state that shorter GCMC runs were not tested, or test them.

**1.8 The models are shown before they are introduced.** The extended K(x) model appears in the Figure 1 caption (p. 5), Figure 2 (p. 7), Figure 3 (p. 8), and Figure 4d (p. 9) and is defined on p. 10; the Widom-only model appears in Figures 2 to 4 and is defined on p. 11; "GCMC at eight pressures", "dual-site fit", "emulated", and "isosteric heats" appear in Figures 2 and 3 and are explained on p. 12 to 13. Fix: one sentence at the end of the first Results subsection (L114) that names the three models and the GCMC comparison, or move "Which Inputs Are Needed" before the temperature subsection.

**1.9 Other terms used before their definition (Methods now follow the Conclusions).**
- "nodes": Figure 1b, Figure 2 caption (p. 7), p. 10 L174; defined p. 17 L252. Fix: "at 13 fractional loadings (nodes)" on p. 4, L114. Say there that the 14th node, x = 0, is K(0) (13 on p. 4 against 14 on p. 17).
- "test groups": p. 6, L129 and L133; defined p. 18. Fix: "(172 groups of related structures; Methods)" at first use.
- Nmax: p. 4, L114 says only "the largest macrostate"; Nmax = floor(1.1 Nsat) first appears on p. 14 and p. 17. A reader cannot tell how Nmax is known for a new MOF. Fix: give the relation on p. 4.
- "the 2,064 MOFs of the data set": p. 6, L131 and Figure 1a; the Introduction mentions only 1,653 and 201 and says the reference MPDs were computed "in 1,653 MOFs". Fix: "2,064 MOFs, of which 1,653 for training" in L89.
- "first step", "last step", "u(x)", and the hat on Pi: Figure 1 only; "u" is defined on p. 17.
- "supercell rule of this work": p. 15, L221; not stated anywhere in the main text (see 2.3).

**1.10 Input quantities have two names.** Results and Figure 2: K(0) or KH, and Nsat. Methods (p. 17, L252), SI S5.1, S5.5, S5.6: ln K(0) and ln Nmax ("The models take Nmax as their input"). Structure-descriptor model: "Nsat" in the Figure 2 caption and L174, "Nmax" in L252 and Table S7. Fix: one sentence in L252 and S5.1 ("the models take Nsat as ln Nmax, with Nmax = floor(1.1 Nsat)") and Nsat everywhere else.

**1.11 The TOC graphic and Figure 1a keep the comparison that the text now sets aside.** p. 27: "Cost below that of TMMC ... >30x". The ratio is 23 at the size of hMOF and its limit is 32; 30 is reached only above approximately 700,000 MOFs. p. 12, L202 says the comparison that counts is with GCMC at a few pressures. Figure 1a likewise shows only 262 against 8.4 core-hours. Fix: remove ">30x" (or replace by the ratios at the three database sizes) and add the GCMC cost or the Widom-only route to Figure 1a.

**1.12 "Three exact relations" (p. 3, L95).** The paragraph contains four relations (eq 1, the summation, eq 2, P_N), and eq 3, counted with them later ("keeps eqs 1 to 3"), has a first-order term. The third relation, "P_N ... is the isotherm" (p. 4, L105), holds for the most probable loading; the isotherm of the paper is the mean of the distribution (L112, S2.1). Fix: name the relations, and write "the isotherm of the most probable loading, which equals the mean loading for a narrow single-peaked MPD". S2.1 "completes the relations" but does not treat this one.

**1.13 Scope statements that contradict the content.**
- p. 3, L89: "mixtures ... are outside the scope of this work", but competitive selectivities for two mixtures are a main result (p. 9, Figure 4, Abstract). Fix: "mixture adsorption enters only through the extended Langmuir model; multicomponent MPDs are outside the scope".
- p. 11, L180: the K(x) model "is defined for any adsorbate", against p. 14 to 15, L221: "a new adsorbate needs reference MPDs of its own". Fix: "its inputs are those of one gas".
- p. 2, L85: "Two properties of an adsorbate" introduces four quantities from two simulations.
- p. 3, L89: K(N) "is the Widom insertion factor"; p. 3, L100 adds the factor beta P V. Fix: "is proportional to".

**1.14 p. 14, L217: "The errors of 2% to 7% remain larger than the difference between the reference MPDs and GCMC (1.5%)".** Not so for N2: 2.2% (K(x)) and 1.7% (extended K(x)) against a median of 2.5% at 298 K in Table S5. Fix: restrict to CO2 and CH4.

**1.15 The first stage of a screening: evidence in the main text points the other way.** p. 8 to 9, L157 shows that the Langmuir model retains 17 to 20 of the top 20 MOFs, "so that a shortlist of this size does not separate the two models". The Widom-only model, which p. 13 proposes for the first stage, has no ranking result in the main text (Table S24: Spearman 0.90 to 0.98, recall 100%). The Abstract and Conclusions then conclude that the predicted MPD "serves the first stage of a screening". Fix: state what the first stage needs beyond a ranking (values of the working capacities: errors of 9% to 17% against 22% to 24%), and cite the Widom-only ranking.

**1.16 The example of Figure 1c is typical in direction only.** p. 6, L127: its K lies below the Langmuir line by a factor of 3.5 at x = 0.5 (median of the test set: 1.5), and its Langmuir error is 27.3% (median 17.6%). "This behavior is typical" needs "in direction; the deviation of this MOF is larger than the median".

**1.17 Smaller claims.**
- p. 12, L200: "The Widom insertions ... were run longer than the models require" rests on the emulation that [W1] asks to replace. Fix: "may have been".
- p. 15, L221: "The errors grow with the distance". Spearman coefficients are 0.20 to 0.29 for the K(x) model (S5.10 calls them weak), and CO2 is not monotonic (Q3 8.4, Q4 8.0). Give the coefficient or write "tend to grow".
- p. 16, L229: "Four tests remain". The body names more: second-order form against GCMC (p. 8), the extended Langmuir model against a mixture simulation and the exported files in the simulators (p. 10), shorter TMMC (p. 12), GCMC at eight pressures itself. Fix: "Among the open tests are".
- p. 15, L223 (machine-learned potentials): "a Widom insertion and one simulation at saturation may be affordable where an isotherm is not". By the paper's own costs the inputs are 80% of GCMC at eight pressures, and the saturation simulation is the costly part. The paragraph is untested speculation (see 2, cut list).
- p. 10, L168: the relative weighting is the default; its cost for the fitted heats of adsorption (median difference of 1.0, 1.9, 3.3 kJ/mol against 0.3 with uniform weighting, S9.2) is not mentioned beside the 12% against 7%.
- p. 8, L146: the second-order term is quoted at 398 K and the next sentence at 400 K (Table S23 uses 348 and 398 K, Tables S21 and S22 use 350 and 400 K). Use 400 K (2.3% to 5.7%).

**1.18 Leftovers of the earlier version in the main text.**
- Figure 5a: "10.6 (32)*" and the dashed bar "three temperatures". The text never mentions 32 core-hours; with isosteric heats the GCMC route needs one temperature.
- Figure 5a and Table 1 put TMMC under "Simulated isotherm"; Table 1 lists "Widom, GCMC, TMMC" for it but the cost 262 is "TMMC simulations alone" (the cost formula on p. 13 uses 270).
- Figure 1a: "MOF database, 2,064 structures" is the data set, not the database (8,856 entries).
- p. 20, L280 (SI summary) and p. 11 to 12: "the extended model" (see 3.2).
- p. 16, L235: what the validation set (205 structures) is used for is not said; SI S5.1 says "not used", Figure S5b says "early stopping only" (networks of S6).
- p. 11 is half empty because Table 1 is fixed with [H].

---

## 2. Story

The message stands out in the Abstract, the last sentence of the Introduction, the first Results subsection, and the Conclusions, which use the same key terms (four numbers, two ends, shape between). The boundary against GCMC is stated in five places and is consistent. Three things weaken it: Figure 1 and the TOC graphic still measure the method against TMMC (1.11); the comparison with GCMC rests on an emulation whose caveats sit in the SI (1.2, 1.4, 1.7); and the use that the paper recommends, a first stage with the Widom-only model, is introduced in the middle of the cost subsection (p. 13) with its evidence in the SI (1.15).

**Repetition or text that can be cut (five places).**
1. p. 3, L89 against p. 3 to 4, L95 to 114: the definition of K(N), "the Widom insertion factor at loading N", "the Henry coefficient gives K(0) exactly", and "the Langmuir model is one fixed shape" are each given twice within one page. Keep the formula in the Results only.
2. The agreement of the reference MPDs with GCMC (1.5%) is restated five times: p. 5 L125, p. 8 L146, p. 12 L202, p. 14 L217 (twice), p. 15 L229. Keep p. 5, p. 14, and the Conclusions.
3. p. 11, L180 ("Table 1 summarizes the three models", four sentences) repeats Table 1 and the three paragraphs before it. Cut, or keep one sentence.
4. p. 15, L223 (machine-learned potentials): reduce to two sentences or cut; "neither was tested here". Also cut the last sentence of p. 14, L213 ("The reference MPDs are a database in their own right, and the model is a by-product of it"), which fits no result and conflicts with the title.
5. "The MPDs are for single components ... multicomponent MPDs": p. 3 L89, p. 15 L221, p. 16 L229. "A new adsorbate needs reference MPDs of its own": p. 15 and p. 16. Keep one of each in the body. The signpost on p. 7, L144 ("Figure 3 also shows ... which are discussed with the costs") can go once 1.8 is fixed.

**Essential and now missing (three places).**
1. The ranking by the Widom-only model (Table S24) and one sentence on why values, and not only ranks, matter in the first stage (1.15).
2. How the GCMC route with isosteric heats was emulated and what limits it: the Methods (p. 18, L252) describe only the loadings; the heat formula, the shift at constant loading, and the two caveats are in S7.1 only (1.4).
3. The rule for the simulation cell (a supercell of at least twice the LJ cutoff in each direction; SI S1.1 and S5.11). The models depend on the cell (p. 15), so a user needs the rule in the Methods.

---

## 3. Style

Counts for Introduction to Methods without the notes: approximately 6,500 words, 273 sentences, mean 25 words; 59 sentences (22%) longer than 35 words (reference values of the style: mean 22, 7%). No em dash, no "about" or "over" before a number, no "should", no "however". Abstract approximately 320 words: check against the limit of the journal.

**3.1 Rule violations.**
- "must" for a requirement of the authors: p. 15, L223 "The reference MPDs must then be computed with the same model, or a model ... must be shown to transfer". Use "need to".
- Opinion or unsupported degree words: p. 12, L202 "The fair comparison is with GCMC"; p. 12, L200 "the errors rise only to 7.3%"; p. 10, L168 "agree only with median errors of 15% to 20%" and "fails for the competitive selectivities" (no number; S9.2 has Spearman 0.45 to 0.64, errors 40% to 48%); p. 9, L159 "largely sets the selectivities"; p. 2, L85 "far less expensive"; p. 14, L213 "can be far smaller"; p. 15, L223 "well above".
- Short first sentence that only announces the topic, seven times: "Not all of this gain needs a regression." (p. 6), "The errors have a tail." (p. 6), "A first screening stage ranks the MOFs." (p. 8), "The loss is confined to high pressure." (p. 11), "Table 1 summarizes the three models." (p. 11), "These costs exclude the training set." (p. 13), "The training set can be far smaller." (p. 14). Merge each with its evidence.
- "not X but Y" frame four times: p. 2 L79 ("and not the uptake at one state point"), p. 5 L125 ("and not relative to GCMC"), p. 9 L159 ("does not take the isotherms point by point. It takes"), p. 12 L202 ("and not with TMMC").
- Parallel order: gases as CO2, N2, CH4 on p. 16 L239 and p. 19 L270 ("N2 and CH4 are fitted"); models as K(x), extended, Widom-only in Figure 2 and L180, but Widom-only, K(x), extended in Table 1 and Figures 3 and 4.
- Symbols: N is also the number of MOFs (p. 13 to 14, L213); Pi(N) in eq 1 and Pi_N in eq 3; k is the number of pressures (L252) and the site index (eq 6).
- One claim per paragraph: p. 14 to 15, L221 (adsorbate, distance, cell, mixtures; approximately 270 words) and p. 17 to 18, L252 (six models and the emulation in one paragraph of approximately 340 words). Split.

**3.2 Term table.**
- "the extended model" for the extended K(x) model: p. 11 L176, p. 12 L200, p. 20 L280. On p. 12 it follows a subsection on the extended Langmuir model. Write "extended K(x) model".
- "the Langmuir model with one or two sites" for the fitted isotherm model: p. 19, L265; "dual-site Langmuir fit/model", "single-site": p. 12 L202, p. 18 L252, Figure 2, Figure 3 caption, Table 1. "Langmuir model" is reserved for the two-limit model. Use "single-site or dual-site Langmuir isotherm model (eq 6)" and one of "one or two sites" or "single-site, dual-site".
- "Henry constants of the two fitted models": p. 10, L168. Use "Henry coefficients".
- "Widom energies": p. 11, L178; "the Widom value": p. 6, L127; "saturation energy": p. 15, L227. Use UW, K(0), and "energy per molecule at saturation".
- "regressors", "K(x) regressors", "GBT ensembles", "the regression": p. 11, p. 15, p. 17 to 18. One term.
- "K(x) route" (p. 13 L213, Figure 5) and "prediction route" (Figure 1): one term.
- Figure 2 "K(x) without energies", text "the regression on the two limits alone" (p. 6), SI "K(x) model without UW and Usat": one name.
- Figure 1c legend "TMMC reference" and "Langmuir"; Figure 1a "Simulated MPD": use "reference MPD" and "Langmuir model".
- "capacity" (p. 6, L131) for the saturation loading of the Langmuir model; "loading" and "uptake" both for the adsorbed amount (for example p. 6 L133, p. 8 L146 against the axes).

**3.3 Long sentences with more than one claim (split).**
- p. 1, L72 (Abstract): "For 201 test MOFs, one predicted MPD gives ... from 250 to 350 K" (61 words: errors at 298 K, the Langmuir model, and the temperature range).
- p. 4, L114: "Gradient-boosted regression trees (GBT) predict ... (the saturation simulation)" (60 words: target, nodes, four inputs, and the definition of the saturation simulation).
- p. 11, L178: "In the Widom-only model ... for a new MOF" (54 words) and "The median RMSREs at 298 K ... simulated Nsat" (47 words).
- p. 8, L146: "For the reference MPDs, the second-order term ... with GCMC" (53 words).
- p. 3, L89: "For 201 MOFs outside the training set, we report ..." (54 words, roadmap plus claim).
- p. 15, L229: "GCMC at five to eight pressures ... other temperatures" (45 words).

**3.4 Sentences whose meaning must be guessed.**
- p. 13, L211: "GCMC has no accurate alternative" (1.7).
- p. 14, L213: "recovered only after approximately 65,000 to 200,000 MOFs, or 8,000 to 25,000". The range is explained only in S10.1 ("the lower numbers hold for Widom insertions of 10,000 cycles").
- p. 6, L131: "In a five-fold cross-validation ..., in which the K(x) model gives ..., Usat lowers the errors for the three gases". Say that the gain for N2 is not resolved on the test set and is resolved in the cross-validation (S5.7).
- p. 8, L146: "At 250 K the range of macrostates is a second limit" (second to what).
- p. 15, L221: "the regressors take them separately" (as two inputs, so that the prediction depends on the cell size).
- p. 14, L217: three sentences begin with "They" for the reference MPDs ("They were assembled", "They end at").
- p. 4, L105: "K(0) is the loading that Henry's law gives at the reference state" (in molecules per simulation cell).
- Table 1, note a: "278 to 318 K were tested against GCMC" (the reference MPDs were, not the predictions).

---

## 4. Figures and Table 1

Lettering is one sans-serif font of approximately 8 pt in all five figures (subscripts approximately 6 pt, panel letters approximately 10 pt) and is readable at 100 dpi. All legends are boxed. Nothing is cut off at a figure edge.

**Figure 1 (p. 5).**
- Overlap: the head "Isotherm model" in the right box of panel a runs across the right border of its box.
- Not explained in the caption or the text: the hat on Pi; the triangles and the open circle in the ln K plot of panel b; the three shades of blue in the isotherms of panel c (temperatures); the purple color; "first step", "last step", "u(x) from UW"; whether the pressure axis is linear or logarithmic. The plots of panel c have no ticks, but p. 6 quotes values at x = 0.2, 0.5, and 0.8 from it: add ticks at 0, 0.5, 1.
- The structure picture is a raster image (102 x 101 pixels, 150 ppi) and its source is not named; the example MOF (2019[La][nan]3[ASR]4 in the figure folder) is not named in the caption.
- Words: "SIMULATION ROUTE" and "PREDICTION ROUTE" in capitals; "physical target anchored at the Henry limit" uses words that the text does not use; "MOF database, 2,064 structures" (1.18).
- The Widom-only route is not shown.

**Figure 2 (p. 7).**
- Overlap: in panel b the label "1.9" of GCMC is crossed by the dashed line; in panel c "1.3" is crossed by the dashed line and its marker by the dotted line. In panel a "17.6" and "15.8" run past the right end of the axis and almost reach panel b.
- The CI bars are hidden behind most markers; say "CIs smaller than the symbols are not visible".
- Caption does not say that the column "geometry" includes the cell mass (needed to reach 18 and 12 inputs), and does not explain the rows "K(x) without energies" and "K(x) without Usat" (3.2). The dotted line is explained in the legend only, the dashed line in the caption only.
- "GCMC at 8 pressures" in the figure, "eight" in the text. Row labels and column heads set K, U, N upright; the text sets them in italics.
- The light-blue shading has a white gap between the matrix and panel a.

**Figure 3 (p. 8).**
- Caption and legend together explain all lines; the shading is explained twice (caption and the label in panel c).
- Missing: the note that at 250 K the reference isotherms are reliable only to approximately 10 bar (1.3), and that GCMC and the models use different first-order extrapolations (1.4).
- "8 pressures" in the legend.

**Figure 4 (p. 9).**
- Caption explains symbols through the legends. Not explained: the diagonal line (equality). The condition labels ("1 to 0.1 bar", "1 bar, 15% CO2", "1 bar, equimolar") are in gray; the style asks for near-black text.
- In panel a the cloud near 5 mol/kg touches the lower right corner of the legend: check that no point is covered. In panel d the label "22" sits directly under the legend box.
- The blue circles are drawn over the orange squares and hide part of them where the points are dense.

**Figure 5 (p. 13).**
- Overlap in panel b: "limit, 32" is crossed by the dotted line of "This work"; "7.7" and "1.2" touch the left axis; "equal cost" starts on the dotted line of hMOF.
- Caption does not explain circles against squares (only the line styles are in the legend), the vertical dotted lines, or "K(x) route". The values 7.7, 22, 31 for 200 training MOFs are not in the text.
- Panel a: "GCMC, 22 pressures, 29.2*" is not mentioned in the text, while the GCMC routes that the text discusses (five pressures, 6.6; three pressures, 4.0) are not shown; "(32)" and the dashed bar are a leftover (1.18).

**Table 1 (p. 12).**
- Title repeats "Isotherms" ("Median RMSRE of the Isotherms for the Routes to the Isotherms of a MOF").
- Note a: "278 to 318 K were tested against GCMC" (3.4); add the truncation at 250 K (1.3). "Inputs, number of input quantities" sits in note b, which belongs to another column. The dashes are not explained.
- TMMC row: simulations and cost do not match (1.18). Errors of rows e, f, g are emulated; the two blocks "Predicted MPD" and "Simulated isotherm" then suggest that the second block was simulated. Head the second block "Simulated isotherm (emulated errors)".
- Row order differs from Figure 2 (3.1).

---

## 5. Supporting Information (changed sections)

**S2.1 (S-p. 5 to 6).** Consistent with eqs 1 to 3. "this is the quantity that the regressors predict at the nodes" (term, 3.2). The relation P_N of the main text is not covered (1.12). Figure S1 caption: "with the first step from a Widom insertion" uses "first step" for K(0).

**S4 (S-p. 11 to 13).** Numbers agree with the Methods. Figure S5b labels the validation set "early stopping only" while S5.1 says "the validation set was not used": add "by the GBT models; it was used for early stopping of the networks of Section S6". The Methods compare duplicates by density, unit-cell mass, and energy; S4 adds the supercell.

**S5 (S-p. 14 to 24).**
- S5.1 title "Representation and Predictors": "predictor" where "model" is meant.
- "two earlier routes without a saturation simulation" (SI L343, L460) and "earlier route(s)" in the notes of Tables S6, S8, S24: "earlier" refers to the history of the manuscript, which a reader does not know. Write "two simpler routes" and say why they are listed. The tables are not uniform: Table S6 and S8 list both routes, Table S7 only "geometry and Widom inputs", Tables S9, S20, S24 only "geometry", and S5.5 quotes only the first.
- "Nearest training MOF" (with and without KH) is a row of Tables S6 to S9 and S24 but is never defined; SI L343 only says how its distance is taken. Add one sentence or remove the rows.
- S5.8 (SI L510): "the regressors of g were trained". The symbol g is defined in S2.2 as (N+1) a_ins(N); here it is a leftover of an earlier target. Write "the regressors of the K(x) model".
- S5.5: clear and consistent with the Methods. "like the extended model" (term). Add the comparison with the extended K(x) model (1.5). The statement of S2.5 that predicted and reference MPDs "have the same Nmax ... the same truncation on both sides" does not hold for the Widom-only model, whose Nmax is predicted.
- S5.6 to S5.10: "the extended model" approximately ten times, also in the head of Table S28; "saturation energy" as the name of Usat (S5.5, S5.7).
- S5.7, sentence from numbers.tex (line 1222): "which has about ten times as many structures" ("about" before a number). The factor is 1,633 to 172 groups.
- S5.10: "indicates whether a prediction can be trusted" against Spearman coefficients of 0.20 to 0.29 in the next sentences. Soften.
- S5.11: clear; states the supercell rule that the main text lacks (2.3). "(8 input quantities)" in S5.5: spell out.

**S7 (S-p. 27 to 29).** Tables S18 and S19 agree with Table 1 and Figure 3. S7 gives other reasons for "favorable to GCMC" than p. 13 of the main text (window and source of the points against equilibration, cost grid, heat noise); align the two. S7.1 holds the two caveats that the main text needs (1.4). A sentence begins with "And" (SI L672). Column head "Langmuir model" in Table S18 and the section title use "Langmuir" for the fitted isotherm model (3.2).

**S8 (S-p. 29 to 33).**
- "The predictors of Section S5" (SI L701): "models".
- "first-order extrapolation" five times (SI L699, L701, L716, L721, L736) beside "first-order form" (L744, L761): the term table has "first-order form".
- Eq S8 uses fugacity f, Pi(N; T, f), epsilon(N), and Delta beta, while eq 3 of the main text and S2.1 use P, Pi_N(T,P), epsilon_N in kelvin. One notation.
- Table S23 is on the grid 318, 348, 373, 398 K, Tables S21 and S22 on 350 and 400 K; the column "Second" of Table S21 already gives the medians. Recompute Table S23 at 350, 373, 400 K or drop its medians.
- The truncation numbers at 250 K (36%, 58%, 92%) are here only; they belong beside the headline errors (1.3).

**S9 (S-p. 33 to 38).**
- "the Langmuir model with one or two sites" (SI L814); "Henry constants" (L826); gas order CO2, N2, CH4 throughout S9.2; "affinity k0" beside b_k and the site index k (L816).
- Notes of Table S24: "earlier route". Figure S8: axis "TMMC reference", legend "Langmuir".
- S9.2 reports that the fit to the K(x) isotherms has the model type of the reference fit for 82% of the MOFs and that the fitted heats differ by up to 3.3 kJ/mol with relative weighting; neither is in the main text (1.17).
- S9.3 agrees with p. 10 of the main text.

**S10 (S-p. 38 to 42).**
- S10.1 and Figure S9 still lead with GCMC at three temperatures (32 core-hours; break-even at 16,000 to 19,000 MOFs; panel a shows only "GCMC, 3 temperatures") and add in the last sentence that the figures "do not account for GCMC with isosteric heats". In version 36 the GCMC route is one temperature with isosteric heats. Lead with one temperature and give three temperatures as the upper bound; the same for the dashed bar of Figure 5a.
- S10 states that TMMC with the 30,000 cycles of GCMC would cost approximately 39 core-hours per MOF. The main text says only that "shorter TMMC simulations were not tested" (p. 12); the number qualifies the 262 core-hours of the Abstract and could be given there in one clause.
- N is the number of MOFs here and the number of molecules elsewhere (3.1). "The regression is negligible" (SI L894): "the cost of the regression".
