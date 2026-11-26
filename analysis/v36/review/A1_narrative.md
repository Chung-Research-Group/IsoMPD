# A1. Narrative review of the MPD manuscript (version 35) for a JACS Au Article

Material read: `main.tex` (v35) and the built PDF, `main_numbers_out.txt`, the last section of `SUMMARY_v14.md` (pilot of 22 Nov 2026), the three IsoMPD documents, and the style guide. Nothing was edited.

Counts used below are mine (each formula counts as one word; citations and red notes excluded): abstract 307; Introduction 1,096; Methods 4,080; Results and Discussion 6,469; Conclusions 979; captions and table notes 1,297. The manuscript has 13 display items (8 figures, 5 tables), 11 numbered equations, 69 references, and 43 PDF pages. The first result is on PDF page 14.

## 0. Bottom line

1. The manuscript has one idea that a broad reader can keep: an isotherm is fixed at its two ends by two short simulations, and only the shape between the ends has to be learned. This idea is now in the Methods (the paragraph "Closed forms and the empirical closure") and in the middle of a 485-word Introduction paragraph. It needs to open the Results.
2. The length comes from three mechanisms, not from the amount of science: (a) 4,080 words of Methods before the first result; (b) every Results subsection reports the same four or five predictors in turn; (c) the same items are shown twice (Table 1 and Figure 4; Table 4 and Figure 7) and stated up to four times (recommended models, limitations).
3. A text of approximately 6,500 words with six display items is reachable without removing a result. Most cuts are moves to SI sections that already exist.
4. Two claims of the headline rest on tests that are still open: the range of 250 to 350 K (note T1, GCMC at 250 and 350 K) and the link to process simulation (note P2, cyclic process re-evaluation). For JACS Au these two are worth more than any further model variant.
5. The honest boundary (GCMC at eight pressures is more accurate for one isotherm at one temperature) is a strength of the paper if it is stated once and early. It also means that the story cannot be led by accuracy or by cost.

## 1. Main message, supporting claims, and the sections that serve them

### Main message (one sentence)

Four numbers from two short simulations, which describe the two ends of the isotherm (Henry coefficient and Widom energy at zero loading; loading and energy per molecule at saturation), are sufficient to predict the MPD of CO2, CH4, or N2 in a MOF, so that one prediction gives the isotherms from 0.05 to 100 bar and from 250 to 350 K with median errors of 1.9% to 7.1%, because only the shape of the Widom insertion factor K(N) between the two ends has to be learned.

A point for the wording: the manuscript itself reports that the MPDs are predicted less accurately than the isotherms (root-mean-square error of ln K of 0.43, 0.27, and 0.07). The thesis is therefore safer when it is stated for the isotherms ("determine the isotherms to within ...") than as "fix most of the MPD".

### Supporting claims

| # | Claim | Evidence (numbers of record) | Current sections that serve it |
| --- | --- | --- | --- |
| 1 | The MPD written as K(N) has two ends that are known exactly from inexpensive simulations. The Langmuir model is one fixed shape between them. A learned shape removes most of the Langmuir error. | K(x) model 6.9 / 4.7 / 2.2 against Langmuir 17.6 / 12.2 / 6.4 (relative reduction 60 / 61 / 65%); with the two limits as the only inputs 9.2 / 6.2 / 3.0 | Methods "MPD, Insertion Factor, and Isotherm"; Results "The Widom Insertion and the Saturation Simulation Fix Most of the MPD"; Figures 1 and 4, Table 1 |
| 2 | One predicted MPD with predicted macrostate energies gives the isotherms at other temperatures with nearly constant error. | 250 to 350 K: 5.9-7.1 / 4.2-5.0 / 1.9-2.6; reference MPD with predicted energies 0.5 / 0.3 / 0.2 at 278 K | "Isotherms at Other Temperatures", paragraphs 1 and 2; Figure 5a-c |
| 3 | The Widom insertion is the input that the tested descriptors do not replace. The saturation simulation can be replaced by a prediction when the pressure is low. | Without the Henry coefficient 15.8 / 11.5 / 12.1; 21 to 35 inputs with the Henry coefficient 7.2 / 4.8 / 2.0; new Widom-only route 9.9 / 7.2 / 3.9, equal to the K(x) model below 1 bar | "What Descriptors of the Structure Add"; "Inputs from the Other Two Gases and the Pore Geometry"; "Saturation Loading from the Pore Geometry" (to be replaced) |
| 4 | The predictions carry over to what a process simulator takes. | Spearman 0.92 to 0.98 for six quantities; fitted models: working capacities 9% and 11%, competitive selectivities 3% to 8% with relative weighting (15% to 20% unweighted) | "Process-Relevant Quantities"; "Isotherm Models for Process Simulation"; Figure 6, Tables 2 and 3 |
| 5 | Cost and boundary: the inputs cost 3% of TMMC; GCMC at eight pressures is more accurate for one isotherm at one temperature; the training set is paid back only for large sets. | 8.413 against 262.20 core-hours; GCMC at eight pressures 1.9 / 1.9 / 1.3 at 10.60 core-hours; factors 5, 10, 20 at 9,593, 23,514, and 85,684 MOFs | "Cost and Comparison with GCMC at a Few Pressures"; "Cost Including the Training Set"; Figures 7 and 8, Tables 4 and 5 |

A framing that the manuscript has but does not use: the four inputs are two pairs of end points. The Henry coefficient and the saturation loading are the two ends of K(N), which sets the pressure dependence. The Widom energy and the saturation energy are the two ends of the energy per molecule, which sets the temperature dependence. The sentence that says this is in Methods, "K(x) model" ("the mean energies per molecule at the two ends of the loading range"). It explains "four numbers" in one line and belongs in the Introduction and in Figure 1.

### Sections that do not serve these claims, or serve them at a length out of proportion

- Methods before the Results (4,080 words): force field, Br, assembly of the MPDs, fitting procedure.
- "Reference MPDs and Their Agreement with GCMC", paragraphs 2 and 3 (the Widom K(0) check, MFU-5, ZIF-9) and Figure 3: quality control of the training data. One sentence with the median of 1.5% is what the claims need.
- Figure 2 (data set and split).
- "Isotherms at Other Temperatures", paragraphs 3 to 5 (second-order form at 400 K, largest macrostate below 250 K, "Three kinds of data").
- "Cost Including the Training Set", paragraph 5 (ToBaCCo and hMOF) and Table 5. The projections assume a transfer that was not tested.
- "Recommended Models": every number in it is given elsewhere.
- Conclusions: a second Results section (41 percentages and 88 numerals in 979 words), paragraphs 4 and 5 most of all.

### Why the story does not stand out now

- Order. The thesis is the first sentence of a 485-word paragraph that also holds the method, the data, the list of models, and three roadmap sentences. The concept is explained in Methods. The first number of the K(x) model is on page 16.
- The same list of predictors in every subsection. Results and Discussion holds 360 percentages in 6,469 words (one in 18 words) and 47 triples of the form "x%, y%, and z%". The triple 6.9 / 4.7 / 2.2 appears five times in the document (abstract and captions included), "250 to 350" eight times, "eight pressures" ten times, "1,653" nine times. The choice of models is stated in four places (Figure 4 and its caption, "Inputs from the Other Two Gases" paragraph 2, "Recommended Models", Conclusions paragraph 5). Repetition has already produced one inconsistency: models without the Henry coefficient have errors of "12% to 23%" in "Recommended Models" and "12% to 26%" in the Conclusions.
- Limitations in at least seven paragraphs (benchmark paragraph 3; temperature paragraphs 2, 4, and 5; cost paragraph 4; training-set paragraph 6; Conclusions paragraph 5).
- Terms. The route without GCMC has five names ("Widom-only route", "N_max from geometry", "K(x), 8 inputs", "saturation loading from geometry", `kx-geometry`). The weighting of the fit has four ("second weighting", "biased weights", "weights low pressures", `relative`). "Reference model of this work" (for the four-input model) collides with "reference MPD".

### Two alternative headlines, and why I do not recommend them

- Cost as the headline ("MPDs at 3% of the cost of TMMC"). It is the reading closest to the earlier plan of the paper. Against it: at the size of this data set the factor with the training set included is 1.23, and GCMC at eight pressures gives one isotherm more accurately at 10.60 against 8.413 core-hours. A referee will see this in Figure 7. Cost has to be the fifth claim, with the boundary stated by the authors.
- The Widom-only route as the headline ("isotherms from Widom insertions alone"). It is the least expensive route and the most direct for a reader. Against it: it is a pilot (no variance model, no test with short insertions, not in the package), its error at 10 bar and above is approximately twice that of the K(x) model, and it needs the three gases. It is the second message, and it strengthens the first: one end is simulated, the other is predicted.

### Fit to JACS Au (plain statement)

The guidelines ask for an advance in the top 10% of a subfield, with conceptual novelty, written for an audience wider than that of a specialized journal (Section 2). The concept (two exact ends and a learned closure) meets the second requirement if it is put first. The risk at the editorial stage is the reading "an isotherm correlation for three gases with a generic force field that is less accurate than eight GCMC points". The text reduces this risk only by stating the boundary itself and by showing the two things that GCMC at eight pressures does not give at that cost: several temperatures from one calculation (T1 needed) and a route that ends in simulator input files (P2 and IsoMPD). Whether this is enough for JACS Au is an editorial judgment that I cannot settle from the manuscript.

## 2. JACS Au author guidelines

Sources (read on 22 Nov 2026 through a fetch tool that summarizes the page; the page was read in two parts, and quoted fragments are as the tool returned them):

- JACS Au author guidelines, "Last updated: October 15, 2026": https://researcher-resources.acs.org/publish/author_guidelines?coden=jaaucr (PDF version: https://researcher-resources.acs.org/publish/author_guidelines/pdf?coden=jaaucr)
- ACS "Guidelines for Table of Contents/Abstract Graphics", updated February 28, 2024: https://pubsapp.acs.org/paragonplus/submission/toc_abstract_graphics_guidelines.pdf

| Item | What the guidelines say | Consequence for this manuscript |
| --- | --- | --- |
| Abstract | Article abstracts are "typically limited to 300 words"; the checklist gives 200 / 300 words for Letter / Article. "New", "First", "Novel" and unsupported superlatives are disallowed. | Current abstract: 307 by my count, 300 by the project log. The draft in Section 5 has 296. |
| Keywords | 5 to 8 | Current: 8. |
| Sections | Standard Article format with section headings: "a proper Introduction, a complete Experimental Section (unless placed in the Supporting Information), Results, and Discussion". A Conclusion section "is recommended". | A condensed Methods section with the details in the SI is covered by the clause on the Supporting Information. |
| Order of sections; Methods at the end | Not stated. No ordered list of sections is given. | Not confirmed. I found no rule for or against Methods after the Conclusions. I did not check published JACS Au Articles. |
| Length | No word limit for Articles. Articles that exceed "the norm of ~10 journal pages" are said to contain detail that is not appropriate for a broad audience. No limit on the number of figures or tables is stated. | The current text is far above this norm. My estimate for the proposed version (6,500 words, six display items, 69 references with titles) is 10 to 12 journal pages. The conversion from words to pages is my assumption (approximately 1,000 words per page), not a figure from ACS. |
| Scope of an Article | A significant advance, characterized as "the top 10% of articles published annually in that field"; originality and conceptual novelty; routine extensions are declined or transferred. Text for "a wider audience". | See "Fit to JACS Au" in Section 1. |
| Title | No "New" or "Novel", no claim of precedence, no question, no acronyms unless broadly familiar. | The current title and the alternatives in Section 5 comply (MPD and MOF are spelled out). |
| TOC graphic | Required; 3.25 in by 1.75 in. TOC guidelines: sans serif, preferably 8 pt and not below 6 pt; original and unpublished; a quick impression "without providing specific results"; avoid a graphic that already appears in the text; avoid long phrases; label "For Table of Contents Only" on the last page. | Size is correct (234 by 126 pt). The current graphic gives specific results (5, 10, 20 times at 10k, 24k, 86k; parity plots of the 201 test MOFs), repeats the ln K panel of Figure 1c, and shows ">30 times", which holds only in the limit of a very large set (limit 32.2) or with 200 training MOFs at the hMOF size (30.7); with the full training set the factor at the hMOF size is 23.35. Redraw: ln K against loading with the two ends marked, then isotherms at several temperatures. |
| Figures | Single column up to 240 pt; double column 300 to 504 pt; maximum depth 660 pt with caption; lettering not below 4.5 pt in the final format; lines not below 0.5 pt. | Figures are 468 pt wide: within the double-column range. |
| References | Article titles must be included; any complete style. | Titles are included (achemso, articletitle=true). |
| AI tools | Use for text or images is disclosed in the Acknowledgments; substantial use is described in Methods or another appropriate section. | Red note A1 is open and must be filled before submission. |
| Data | ACS journals "strongly encourage" public data at publication; the page refers to the ACS Research Data Policy for Data Availability Statements. | Not confirmed whether a Data Availability Statement is mandatory for JACS Au or where it is placed. I did not read the Research Data Policy. |
| Template | Use of the Article template is encouraged, not required. | No action. |

Not confirmed, in one list: whether Methods may follow the Conclusions; whether the 300-word limit is enforced strictly ("typically"); how ACS counts "~10 journal pages"; whether a Data Availability Statement is mandatory; any rule on software licensing or code availability (none was found on the page).

Fallback if the editorial office asks for Methods before Results: keep the same condensed Methods (approximately 1,500 words) after the Introduction. The reader then meets the first result after approximately 2,200 words instead of 5,200.

## 3. New outline, word budget, and actions

### 3.1 Outline

| Code | Section | Words | Display items |
| --- | --- | --- | --- |
| N-I | Introduction (six paragraphs) | 700 | |
| N-R1 | The MPD between the Henry limit and saturation (concept; three numbered equations: K(N), K(0), reweighting) | 450 | Figure 1 (current Figure 1, revised) |
| N-R2 | Four numbers from two short simulations fix the isotherm at 298 K (K(x) model against the Langmuir model; ladder of 2, 3, and 4 inputs) | 650 | Figure 2 (current Figure 4, fewer rows) |
| N-R3 | One predicted MPD gives the isotherms from 250 to 350 K | 450 | Figure 3 (current Figure 5a-c; GCMC points of note T1) |
| N-R4 | From predicted MPDs to isotherm models for process simulators (ranking; fitted extended Langmuir model; weighting; IsoMPD; process re-evaluation of note P2) | 800 | Figure 4 (current Figure 6, three or four panels); Table 1 (current Tables 2 and 3 merged, four rows) |
| N-R5 | Which inputs are needed (structure descriptors without and with the Henry coefficient; extended model; Widom-only route; choice of model) | 650 | Figure 2 again |
| N-R6 | Cost and comparison with GCMC at eight pressures (per MOF; with the training set) | 650 | Figure 5 (current Figure 7a,b and Figure 8b) |
| N-R7 | Scope and limitations (one place) | 400 | |
| N-C | Conclusions (two paragraphs) | 300 | |
| N-M | Methods (structures and split; force field and simulations; reference MPDs; models; evaluation and fits; software) | 1,500 | |
| | Total | 6,550 | 5 figures, 1 table (a sixth figure only if note P2 gives one) |

Captions and table notes: at most 450 words in addition (now 1,297).

Rule that removes most of the repetition: N-R2 to N-R4 report the K(x) model with four inputs against the Langmuir model and nothing else. Every other predictor (2 and 3 inputs, extended, Widom-only, structure descriptors, networks) appears once, in N-R5, with one SI table that lists all predictors against all quantities (298 K, 250 to 350 K, process quantities, fits). Each number is then stated once in the body.

Display items that leave the main text: Figure 2 (data set), Figure 3 (benchmark), Table 1 (same medians as Figure 4; the confidence intervals go to the SI), Table 2 (full version), Table 4 (same content as Figure 7), Table 5, Figure 5d, Figure 8a,c,d.

Equations: three numbered equations in N-R1 (current eqs 2, 4, 6); eqs 1, 3, 7, 9, 10, 11 in Methods; eqs 5 and 8 inline.

### 3.2 Actions by paragraph

"Now" is the current word count. "Condense to N" gives the target. Destinations use the codes of 3.1.

**Abstract**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "Process models of adsorption-based separations need isotherms at many" | 307 | Replace by the draft of Section 5 (296) | 34 numerals; no mention of IsoMPD or of the Widom-only route; secondary results (16% to 27%; 9,600, 24,000, 86,000) take the place of the concept |

**Introduction (1,096 to 700)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "Adsorption-based separations such as postcombustion carbon capture and biogas" | 83 | Keep, light edit (85) | States the need in three sentences; see Section 5 |
| "In computational screening, isotherms are usually obtained from grand" | 164 | Condense to 120 | Keep the definition of the MPD and the exact pressure dependence; cut "takes a different route" and the pointer to the SI figure |
| "MPD-based isotherms have been validated for pure components and" | 112 | Condense to 80 | Two sentences of prior work, then the cost (262 core-hours; nine times GCMC at 22 pressures); the explanation of what TMMC samples is textbook detail |
| "Two properties of an adsorbate in a framework are" | 150 | Condense to 110 | Core of the idea; resolve note X1 here, because the group's earlier estimate of the saturation loading is the precedent of the Widom-only route |
| "Machine learning (ML) is widely used to reduce the" | 102 | Condense to 70 | Ends on the gap sentence once note M2 is resolved |
| "The aim of this work is a model that" | 485 | Replace by the draft of Section 5 (236); method walk-through moves to N-R1; list of models and roadmap deleted | Holds five functions in one paragraph; the style guide allows one or two roadmap sentences, and the paragraph has three |

**Methods, "MPD, Insertion Factor, and Isotherm" (1,070): subsection dissolved**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "This section collects the relations between the MPD, the" | 71 | Delete; one sentence on what is exact goes to N-R1 | Signpost paragraph |
| "MPD. Consider a rigid framework in a simulation cell" | 150 | Condense to 60, N-M (eq 1) | Definition is given in words in the Introduction |
| "The function K(N). The ratio of successive probabilities at" | 280 | Move to N-R1, condense to 200 (eqs 2 and 4); eq 3 to N-M; eq 5 inline | This is the concept that the reader needs before the first result |
| "Reweighting to other states. The MPD at another state" | 244 | Move to N-R1, condense to 90 (eq 6, one sentence on the second-order term); eq 7 and the remark on the largest macrostate to N-M | Needed for the temperature claim |
| "Closed forms and the empirical closure. The relations above" | 325 | Move to N-R1, condense to 130 | Keep the Langmuir model as one fixed function and the sentences "This is an empirical closure. Nothing in eqs ... implies ..."; the free-volume model and the earlier uses repeat Introduction paragraph 4 |

**Methods, "Reference MPDs from TMMC" (1,102 to approximately 500, N-M)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "Structures. Structures were taken from the 8,856 all-solvent-removed entries" | 55 | Keep (50), merge with the split | Needed |
| "Force field. Interactions were modeled with Lennard-Jones (LJ) and" | 244 | Condense to 90 | Element lists and parameter values are in SI tables; keep the statement that pressures are fugacities |
| "Saturation loadings and energies. The range of macrostates must" | 172 | Condense to 80 | Br in one clause with the SI pointer; note M4 must be resolved |
| "Widom insertions. For each gas and structure, a Widom" | 93 | Condense to 45 | Statistics of the Henry coefficients to the SI |
| "TMMC simulations. In grand canonical TMMC, every attempted insertion" | 186 | Condense to 90 (eq 9) | Keep the method name and cycle numbers |
| "Sparse sampling and assembly. One simulation per macrostate is" | 224 | Condense to 80 | The interpolation scheme is in the SI section on assembly; resolve note M23 |
| "Macrostate energies. The energy of each sampled macrostate" | 41 | Merge with the TMMC paragraph (25) | Two sentences |
| "Comparison with GCMC. To test the MPD-based isotherms, independent" | 87 | Condense to 40 | Result is one sentence in N-R2 |

**Methods, "Data Set and Split" (186)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "A model that is tested on a MOF nearly" | 186 | Condense to 80, N-M; Figure 2 to the SI | The grouped split matters for trust; the diagram does not carry a claim |

**Methods, "Models" (984 to approximately 430, N-M)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "K(x) model. Each reference MPD is represented by ln K" | 339 | Condense to 150 | One sentence on "physics-informed" instead of three; the sentence on the two ends of the energy moves to the Introduction and N-R1 |
| "Saturation loading from geometry. To remove the saturation GCMC" | 75 | Replace by the new Widom-only route (90) | Superseded; the geometry route becomes an SI variant |
| "Extended K(x) model. In this data set the three" | 102 | Condense to 45 | |
| "Langmuir model. The lattice form with N_s = N_sat," | 173 | Condense to 45 | Noninteger capacity, other capacities, and the free-volume form are SI material |
| "Models with structure descriptors. To measure what descriptors of" | 130 | Condense to 45 | |
| "GCMC at a few pressures with an isotherm fit." | 165 | Condense to 55 | Say in the first sentence that the route is emulated |

**Methods, "Evaluation" (738 to approximately 310, N-M), plus a new software paragraph (80)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "The isotherm error was measured by the RMSRE of" | 176 | Condense to 80 (eq 10) | One sentence for the window; note M25 |
| "Errors were averaged over the structures of each parent" | 49 | Keep (40) | |
| "Quantities that are used to rank adsorbents were computed" | 109 | Condense to 50 | |
| "Process models take the isotherms as a fitted model." | 292 | Condense to 100 (eq 11); steps of the procedure to the SI | Name the two weightings as in the package (uniform, relative); note P1 |
| "Computational costs are central processing unit times of the" | 112 | Condense to 40 | |

**Results, "Reference MPDs and Their Agreement with GCMC" (556): subsection removed**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "The reference MPDs are the training data and the" | 166 | Condense to 70, opening of N-R2 | One fact is needed: median RMSRE of 1.5% for the three gases at three temperatures |
| "Two observations support the use of the Widom Henry" | 129 | Move to SI (section on the Widom K(0)) | Quality control |
| "Two cases stand out. For CO2 in MFU-5 the" | 261 | Move to SI; one sentence in N-R7 | Two structures out of 2,064 take 261 words |

Figure 3 moves to the SI.

**Results, "The Widom Insertion and the Saturation Simulation Fix Most of the MPD" (918 to 650, N-R2)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "Figure 1c shows what the model has to learn," | 183 | Keep, condense to 120 | Best paragraph of the Results: one MOF, in the order of its numbers; the check of the 14 nodes goes to N-M |
| "Table 1 and Figure 4 list the inputs of" | 526 | Condense to 250, two paragraphs | Nine points in one paragraph. Keep: errors against Langmuir, paired difference in one clause, fitted capacity in one sentence, tail and spurious steps in one sentence. To SI: free-volume form, error of ln K. Transfer between gases: one sentence in N-R7 |
| "The two energies lower the errors. Without both among" | 209 | Condense to 100 | Present as a ladder for the same test set: Langmuir 17.6, then K(x) with 2, 3, and 4 inputs 9.2, 8.0, 6.9 (CO2); cross-validation and energy errors in one clause with the SI pointer |

Table 1 moves to the SI; Figure 4 becomes Figure 2 with nine rows (Langmuir; K(x) with 2, 3, 4 inputs; Widom-only; extended; descriptors without and with the Henry coefficient; GCMC at eight pressures).

**Results, "Isotherms at Other Temperatures from One Predicted MPD" (924 to 450, N-R3)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "Process models need isotherms at more than one temperature." | 334 | Condense to 170 | Report the K(x) model and the Langmuir model; the five variants go to N-R5 and the SI table |
| "How far the MPD at 298 K can be" | 205 | Condense to 110 | Replace "remains to be made" by the result of note T1 |
| "The second-order form can also be applied to the" | 175 | Condense to 60 | One result (400 K: 6.3 / 3.8 / 2.0 against 9.2 / 4.9 / 3.7) and its scope; rest to SI |
| "Below 298 K the range of macrostates is a" | 133 | Condense to 45, move to N-R7 | Limitation |
| "Three kinds of data would extend the range further." | 77 | Delete | Repeats the limitations and the last sentence of the Conclusions |

Figure 5d moves to the SI.

**Results, "Process-Relevant Quantities" (353 to 190, N-R4)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "For screening, the ranking of the MOFs matters more" | 189 | Condense to 110 | K(x) and Langmuir only |
| "The practical question for a first screening stage is" | 164 | Condense to 80 | Keep the sentence that a shortlist of this size does not separate the K(x) model from the Langmuir model; it is a partial failure stated by the authors |

**Results, "Isotherm Models for Process Simulation" (675 to 320, N-R4, plus IsoMPD 100 and note P2 120)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "A process model does not take the isotherms point" | 164 | Condense to 70 | |
| "With the K(x) model, the working capacities from the" | 312 | Condense to 130 | The comparison of whole-isotherm errors belongs in the table |
| "The agreement of the selectivities depends on the weighting" | 199 | Keep, condense to 120 | A finding that a user can act on. Make the relative weighting the main result (see Section 4) |

Tables 2 and 3 merge into one table with four rows (Langmuir, K(x), Widom-only, extended).

**Results, "Inputs from the Other Two Gases and the Pore Geometry" (387 to 160, N-R5)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "The simulations of the other two gases and the" | 302 | Condense to 120 | Ablation of the input groups to the SI |
| "The extended model has the cost of the K(x)" | 85 | Condense to 40, merge with the choice of model | |

**Results, "What Descriptors of the Structure Add" (396 to 190, N-R5, placed first)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "A model with many more descriptors of the structure" | 189 | Condense to 90 | |
| "Without the Henry coefficient, the errors are two to" | 207 | Condense to 100 | Networks in one clause; control of target against learner to the SI; keep the last sentence |

**Results, "Saturation Loading from the Pore Geometry" (187)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "The saturation GCMC simulation can be avoided at a" | 187 | Replace by the new Widom-only paragraph (200), N-R5 | Superseded by the pilot of 22 Nov |

**Results, "Cost and Comparison with GCMC at a Few Pressures" (826 to 320 in N-R6, 200 in N-R7)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "Table 4 and Figure 7 set the cost of" | 139 | Condense to 80 | |
| "The fair comparison is not with the reference MPD" | 209 | Keep, condense to 130 | The comparison that a referee asks for first |
| "Its advantages lie elsewhere. First, the inputs do not" | 185 | Condense to 110 | Update the numbers of the Widom-only route |
| "Several limitations restrict the use of the predicted MPDs." | 293 | Move to N-R7, condense to 200 | Core of the single limitations section; outlook on machine-learned potentials in two sentences |

Table 4 moves to the SI.

**Results, "Cost Including the Training Set" (898 to 285 in N-R6, 70 in N-R7)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "The costs per MOF given above exclude the training" | 66 | Condense to 40 | |
| "The number of training MOFs can be far smaller" | 167 | Condense to 70 | One result: 200 training MOFs |
| "The total cost follows from these numbers (Figure 8a)." | 180 | Condense to 90 | Formula in one sentence |
| "Relative to GCMC at eight pressures and three temperatures" | 108 | Condense to 50 | |
| "Figure 8c,d applies these costs to two databases of" | 198 | Move to SI; one sentence (35) with its condition | Projection for structures on which the model was not tested |
| "The figures also assume that the model transfers to" | 179 | Condense to 70, move to N-R7 | Limitation |

Table 5 and Figure 8a,c,d move to the SI.

**Results, "Recommended Models" (330)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "Two models of Table 1 are recommended, and the" | 330 | Condense to 100; last paragraph of N-R5 (three models) | Fourth statement of the same choice |

**Conclusions (979 to 300, two paragraphs)**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "We developed a model that predicts the macrostate probability" | 147 | Condense to 60 | |
| "Four numbers from two short simulations fix most of" | 203 | Condense to 90 | |
| "The predicted MPDs carry over to the quantities that" | 123 | Condense to 50 | |
| "The inputs of the K(x) model cost 8.4 core-hours" | 255 | Condense to 60 | |
| "Further inputs improve the model where they are available." | 251 | Condense to 40 | New material (machine-learned potentials) belongs in N-R7 |

**Associated Content**

| Paragraph | Now | Action | Reason |
| --- | --- | --- | --- |
| "The MPDs, macrostate energies and their variances, Widom results," | 72 | Rewrite (90) | Contains "open-source package"; see Section 4 |
| "Simulation details and force field; reweighting of one MPD" | 115 | Update after the moves | |

## 4. Where the two new items belong

### 4.1 IsoMPD: approximately 300 words in total, no display item of its own

| Place | Words | Content |
| --- | --- | --- |
| Abstract, last sentence | 19 | See draft |
| Introduction, last paragraph | 9 | "The trained models are distributed as the package IsoMPD." |
| N-R4, after the weighting paragraph | 100 | What the package returns, the default weighting, the export formats, the statement that the exports were not tested inside the simulators |
| N-M, "Software" | 80 | Version, the three models, NumPy for predictions and SciPy for the fit, distance to the training set and probability of the largest macrostate as built-in checks, script that reproduces the test-set errors |
| Data and software availability | 50 | Name, version, URL, license statement (when decided) |
| Figure 1 | | Replace the box "Screening" by the last step of the route: isotherm model and parameter files |

Draft for N-R4 (108 words):

> The trained models and this fitting procedure are distributed as the Python package IsoMPD. From the inputs of a MOF, the package returns the MPD and the isotherms at a chosen temperature, fits the extended Langmuir model, with relative weighting by default, and writes the parameters in the formats of Aspen Adsorption, gPROMS, and MATLAB. The exported files were not tested inside Aspen Adsorption or gPROMS; each file states the equation to which its parameters belong. For each prediction, the package reports the distance of the MOF to the training MOFs in the space of the inputs and the probability of the largest macrostate at a state point.

Points that the text and the package need to settle together:

- Weighting. The package fits with relative weighting by default, and the manuscript concludes that selectivities need it. Table 3, however, shows the unweighted fit, and the weighted fit is in an SI table. The main-text table needs the relative weighting as the main result and the uniform weighting as the comparison.
- Wording. No "open-source" while the license is undecided ("distributed as", "available at"). The current sentence in the Data Availability Statement says "open-source package". A repository without a license can be read but not reused, so the license needs to be decided before the repository is made public.
- Access. The repository is private until submission. Reviewers need access at submission (public repository, or an archive as Supporting Information for review only).
- Scope of the claim. "Writes parameter files for", not "works with". A test of one exported file in Aspen Adsorption or gPROMS would allow a stronger sentence; without it the sentence above is the limit.
- Consistency. The package has `kx-geometry`; the manuscript will report the new Widom-only route. The route of the article must be the route of the package, and `reproduce_test_set.py` must print its numbers. The prediction time differs between the two texts (0.003 core-seconds per MOF in the manuscript; approximately 7 ms for three gases in the model card). The citation in the README carries the current title.

### 4.2 Widom-only route with predicted saturation inputs: approximately 350 words, replacing 260

| Place | Words | Content |
| --- | --- | --- |
| Abstract | 34 | One sentence (see draft) |
| N-R5, own paragraph | 200 | Draft below |
| N-M, "Models" | 90 | Inputs (12 quantities), nested cross-validation, regressors trained on out-of-fold predicted values |
| N-R6 | 20 | Cost of the route in the cost paragraph |
| Conclusions | 25 | One sentence |
| Figure 2, Figure 5, Table 1 | | One row each, in place of the row "K(x), 8 inputs" |
| SI | | Model of the saturation inputs (ratio of predicted to simulated loading; error of the saturation energy against the spread), the geometry route as the earlier variant, the two variants that did not help |

It replaces the subsection "Saturation Loading from the Pore Geometry" (187 words), the Methods paragraph (75 words), and the numbers of the geometry route that are now given in eight other paragraphs.

Draft for N-R5 (227 words; numbers exactly as in the pilot section, to be rounded to one decimal after the final run):

> The saturation simulation can be replaced by a prediction. Gradient-boosted trees predict the saturation loading and the energy per molecule at saturation from the Widom results of the three gases and the geometric descriptors, and the K(x) regressors are trained on these predicted values, so that the Widom insertions are the only simulations for a new MOF. In a nested five-fold cross-validation over the 2,064 MOFs, the median RMSREs at 298 K are 9.81%, 7.29%, and 3.93%, against 7.60%, 5.10%, and 2.36% for the K(x) model with the simulated saturation inputs. The loss is confined to high pressure. Below 1 bar, the median absolute errors of the uptake are 6.8%, 2.3%, and 0.4%, against 7.0%, 2.5%, and 0.4% for the K(x) model. At 10 bar and above, they are 7.5%, 7.6%, and 5.4%, against 3.5%, 3.3%, and 2.8%. For the 201 test MOFs, the errors are 9.9%, 7.2%, and 3.9% at 298 K, 9.9%, 9.6%, and 5.6% at 250 K, and 7.4%, 5.9%, and 2.7% at 350 K. The CO2 working capacity between 1 and 0.1 bar is ranked with a Spearman coefficient of 0.96 and a median error of 11%, and that between 5 and 1 bar with 0.90 and 17%. A screening for a process that operates below 1 bar can therefore omit the saturation simulation. The uptake at 10 bar and above needs it.

What is missing before this paragraph can stand (from the pilot section, "Not done"):

- No test with short Widom insertions. The cost of 0.512 core-hours and "nearly unchanged errors" belong to the geometry route and cannot be carried over.
- No variance model, so no second-order temperature form for this route.
- No isotherm-model fits, so no competitive selectivities for the merged table.
- The route is not in the package.
- The route needs the Widom insertions of the three gases (12 input quantities). Like the extended model, it is tied to this set of gases, and the text needs to say so.
- Precedent. The group's earlier Xe/Kr screening estimated isotherm parameters with machine learning (red note X1). It needs to be cited where this route is introduced.

## 5. Title, abstract, first paragraph, and Conclusions

### 5.1 Title

Current: "Physics-Informed Machine Learning of Macrostate Probability Distributions for CO2, CH4, and N2 Adsorption in Metal–Organic Frameworks" (16 words). It complies with the JACS Au rules. Its weaknesses: (a) "physics-informed" has to be qualified twice in the text ("in a restricted sense"; "No physical law enters the loss function"), and a title that the text restricts invites the first referee comment; (b) it names the object (MPD), which most JACS Au readers do not know, and not what they obtain or why it works; (c) it does not cover IsoMPD or the process link, which is acceptable.

Alternatives:

1. "Between Henry's Law and Saturation: Machine Learning of Macrostate Probability Distributions for CO2, CH4, and N2 Adsorption in Metal–Organic Frameworks" (20 words)
2. "Macrostate Probability Distributions of CO2, CH4, and N2 in Metal–Organic Frameworks Predicted from a Widom Insertion and One Saturation Simulation" (20 words)
3. "Adsorption Isotherms across Pressure and Temperature from Two Short Simulations: Machine-Learned Macrostate Probability Distributions for CO2, CH4, and N2 in Metal–Organic Frameworks" (22 words)

Preference: alternative 1. It names the idea (two limits and what lies between them), it stays true for both routes (simulated or predicted saturation inputs), it keeps the author's wording of the rest, and the title of version 18 began with the same phrase. Its key words can be carried into the first sentence of N-R1 and into the Conclusions, as the style guide asks for a title that makes a claim. Alternative 2 is the plainest but becomes inexact once the Widom-only route is a main result. Alternative 3 says what the reader obtains, but "across pressure and temperature" is wider than what was tested against GCMC (278 to 318 K). If the current title stays, define "physics-informed" once, in N-R1, and remove the second definition.

### 5.2 Abstract

Evaluation of the current abstract: accurate and scoped, and it states the comparison with GCMC, which needs to stay. It is at the limit (307 by my count), it carries 34 numerals, it follows the order of the sections, and the concept takes one sentence against five sentences of results. "Physics-informed" appears without its restriction. The two new items are absent.

Draft (296 words; limit: typically 300):

> Process models of adsorption-based separations need isotherms over a range of pressures and temperatures. The macrostate probability distribution (MPD) gives them from one calculation, but its computation by transition-matrix Monte Carlo cost 262 core-hours per metal–organic framework (MOF) for CO2, CH4, and N2. Here we predict the MPD from four numbers that two short simulations give at a cost of 8.4 core-hours. A Widom insertion gives the Henry coefficient and the adsorption energy at infinite dilution, and one grand canonical Monte Carlo (GCMC) simulation gives the loading and the energy per molecule at saturation. The Henry coefficient fixes the ratio of successive macrostate probabilities at zero loading, the saturation loading sets the range over which this ratio falls toward zero, and gradient-boosted trees trained on reference MPDs of 1,653 MOFs supply its shape in between. For 201 test MOFs, one predicted MPD gives the isotherms between 0.05 and 100 bar from 250 to 350 K with median root-mean-square relative errors of 5.9% to 7.1% (CO2), 4.2% to 5.0% (CH4), and 1.9% to 2.6% (N2) relative to the reference MPDs. The Langmuir model with the same two limits gives 14.3% to 20.2%, 12.1% to 12.9%, and 6.3% to 6.9%. When the saturation inputs are predicted from the Widom insertions of the three gases and the pore geometry, no GCMC simulation is needed, and the errors at 298 K are 9.9%, 7.2%, and 3.9%. Extended Langmuir models fitted to the predicted isotherms reproduce competitive selectivities within 3% to 8% when the fit weights low pressures. GCMC at eight pressures is more accurate for one isotherm (1.9%, 1.9%, and 1.3%) at 10.6 core-hours but must be repeated at each temperature. The package IsoMPD distributes the trained models and writes the fitted isotherm parameters for Aspen Adsorption, gPROMS, and MATLAB.

Sources of the numbers: 262 and 8.4 are 262.20 and 8.413 ("cost" block), rounded as in the current manuscript; 10.6 is 10.60; 1,653 and 201 ("data set"); 5.9-7.1 / 4.2-5.0 / 1.9-2.6 and 14.3-20.2 / 12.1-12.9 / 6.3-6.9 ("temperature", 250-350 K); 9.9 / 7.2 / 3.9 (pilot section, test set at 298 K); 3% to 8% (fits with the relative weighting, tag Pb, errors 5 3 8 5); 1.9 / 1.9 / 1.3 (GCMC k=8, noise 0.02).

Conditions: the Widom-only sentence holds only when the pilot is finished (Section 4.2). The phrase "relative to the reference MPDs" is new and is needed, because the reference at 250 and 350 K is the reweighted TMMC result and not an independent simulation. Without the Widom-only sentence the abstract has 262 words.

### 5.3 Introduction, first paragraph

Evaluation: the current paragraph is sound (83 words, three sentences, ends on the need for many structures). The Introduction fails in its last paragraph, not in its first. Two small points: "carbon capture" against "CO2 working capacity" later (one term), and "attractive" is an opinion word.

Draft (86 words; citations as in the current paragraph):

> Adsorption-based separations such as postcombustion CO2 capture and biogas upgrading are run as cyclic processes in which the pressure, the temperature, and the gas composition change between adsorption and regeneration. A process model therefore needs the adsorption isotherm of each gas over the whole operating range, and not the uptake at one state point, to predict purity, recovery, productivity, and energy use. The pore geometry and chemistry of metal–organic frameworks (MOFs) can be varied widely, so that these isotherms are needed for thousands of candidate structures.

### 5.4 Introduction, last paragraph

Evaluation of the current paragraph ("The aim of this work is a model that", 485 words): the thesis, the definition of K(N), the two routes of Figure 1a, the data set, the learning algorithm, the list of comparison models, three roadmap sentences, and the scope are in one paragraph. No sentence states the result.

Draft (236 words; the thesis is the last sentence):

> The aim of this work is to predict the MPD of a MOF from these inexpensive quantities. We write the MPD through the ratio of successive macrostate probabilities, K(N) = (N+1) Π(N+1)/Π(N), which is the Widom insertion factor at loading N. The Henry coefficient gives K(0) exactly, and K falls toward zero as the loading approaches saturation; the Langmuir model is one fixed shape between these two limits. We keep the exact relations between the MPD, the Widom insertion, and the isotherm and learn only the shape of K between the two limits. The training data are reference MPDs of CO2, CH4, and N2 in 1,653 MOFs from TMMC (Figure 1). The macrostate energies, which set the temperature dependence, are learned in the same way between the adsorption energy at infinite dilution and the energy per molecule at saturation. For 201 MOFs outside the training set, we report the isotherm errors from 250 to 350 K, the isotherm models fitted for process simulators, the inputs that can be omitted, and the cost relative to GCMC at a few pressures. The trained models are distributed as the package IsoMPD. The MPDs are for single components; mixtures are outside the scope of this work. Four numbers from two short simulations, which describe the two ends of the isotherm, determine the rest of it to within median errors of 6.9% (CO2), 4.7% (CH4), and 2.2% (N2) at 298 K.

Sources of the numbers: 1,653 and 201 ("data set"); 250 to 350 K ("temperature"); 6.9 / 4.7 / 2.2 ("accuracy at 298 K", kn3).

### 5.5 Conclusions

Evaluation: five paragraphs and 979 words that restate the Results in the order of the sections, with 88 numerals. New material appears (machine-learned potentials). The recommendation of models is given for the fourth time. A reader who reads only the Conclusions cannot tell which of the numbers is the result.

Plan (two paragraphs, 300 words, at most ten numbers):

1. What was shown (approximately 170 words). The thesis with the key words of the title and of the last sentence of the Introduction. Then, once each: K(x) model against Langmuir at 298 K (6.9 / 4.7 / 2.2 against 17.6 / 12.2 / 6.4); 250 to 350 K (5.9-7.1 / 4.2-5.0 / 1.9-2.6); the Widom-only route (9.9 / 7.2 / 3.9; equal below 1 bar); fitted models with relative weighting (competitive selectivities within 3% to 8%); cost (8.4 against 262 core-hours).
2. Boundary and next steps (approximately 130 words). GCMC at eight pressures is more accurate for one isotherm at one temperature, so the predicted MPD serves the first stage of a screening that needs several temperatures. Not tested: cyclic process simulation (unless note P2 is in), GCMC outside 278 to 318 K (unless note T1 is in), structures far from the training set, mixtures; a new adsorbate needs reference MPDs of its own. One sentence on energy models for which isotherms are costly. One sentence on IsoMPD.

## 6. The five changes that would most improve the story, in order

1. Put the idea first and the Methods last. Open the Results with a 450-word section on the two ends of K(N) (three equations, Figure 1), replace the last paragraph of the Introduction by a 236-word paragraph that ends on the thesis, and move a condensed Methods (1,500 words) behind the Conclusions, with the details in SI sections that already exist. The first result moves from page 14 to approximately page 4.
2. One predictor per section, variants once. Sections N-R2 to N-R4 compare the four-input K(x) model with the Langmuir model only. All other predictors appear in N-R5, with the new Widom-only route in place of the geometry route. Each number is stated once in the body. This removes most of the 360 percentages and the conflicting ranges.
3. Six display items in place of 13. Remove the two duplicates (Table 1 against Figure 4; Table 4 against Figure 7), merge Tables 2 and 3 into one table of four rows, join Figure 7 with Figure 8b, and move Figure 2, Figure 3, Table 5, Figure 5d, and Figure 8a,c,d to the SI. Redraw the TOC graphic without specific results.
4. Close the two tests on which the headline rests, and align the process link with the package. Note T1 (GCMC at 250 and 350 K, approximately 400 core-hours by the manuscript's own estimate) supports "250 to 350 K". Note P2 (process re-evaluation) supports "process". Make the relative weighting the main fit result, as in IsoMPD, and describe IsoMPD in approximately 300 words with its two caveats (exports not tested in the simulators; no "open-source").
5. State the boundary and the limits once. One section "Scope and limitations" (400 words) in place of seven paragraphs, the comparison with GCMC at eight pressures kept in full, the projections for ToBaCCo and hMOF reduced to one conditional sentence, "Recommended Models" merged into N-R5, and Conclusions of 300 words in two paragraphs. Fix one term per concept (Widom-only route; relative and uniform weighting; K(x) model) and a title that does not need a disclaimer.

## 7. Open items on which the new text depends

- Red notes that affect claims: T1 (temperature range), P2 (process), M2 (the sentence that no model has predicted the MPD of an unseen MOF), X1 (precedent for predicted saturation loadings), M4 (40 structures without a stated criterion), P1 (fits confirmed with the original code).
- Red notes required by the journal or for release: A1 (disclosure of AI tools in the Acknowledgments), M17 and M18 (data record), M29 (repository URL and license).
- Widom-only route: the items listed at the end of Section 4.2.
- A question that a referee can ask about claim 1: how much of the gain over the Langmuir model comes from one mean shape per gas, without any regression? The K(x) model with two inputs (9.2 / 6.2 / 3.0) and the Langmuir model with a fitted capacity (12.7 / 8.3 / 4.9) bracket this, but the mean training curve of g(x) per gas is not among the baselines. It is a short calculation and would make the first claim exact.

Notes on sources other than the files listed: the earlier plan of the paper (learning MPDs and costing them), and the author's earlier decisions that the cost table repeats the cost figure and goes to the SI, that the narrative is "several temperatures from one MPD, linked to the process", and that the usefulness for costly energy models stays in the text come from the user's memory store (file on this manuscript), not from the manuscript. They agree with the proposals above. Candidate for memory, learned from the ACS pages on 22 Nov 2026: JACS Au Article abstracts are typically limited to 300 words, the TOC graphic is 3.25 in by 1.75 in, and the guidelines name approximately 10 journal pages as the norm for an Article.
