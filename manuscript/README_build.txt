Version 99 (26 Nov 2026), submission version for J. Chem. Theory Comput. ACS-style LaTeX (article class, achemso bibliography).
Order of the main text: Introduction, Theory and Methods, Results and Discussion, Conclusions. Six figures and one table.
Change from version 98 (asked by the corresponding author): Data and Software Availability names the directory analysis of
mtap-research/IsoMPD for the scripts (no longer github.com/siahthong/MPD_MLprediction). No other change.
Change of version 98 from version 97: the second-order form at 400 K is given for the extended K(x) model first (5.2%, 4.1%, 2.0%; SI table of the
second-order form), as in the rest of the Results. No other change.
Change of version 97 from version 95 (asked by the corresponding author): abstract in 7 sentences (229 words, none over 44 words) that starts from TMMC.
No other change (version 96 had the same abstract in 5 sentences).
Changes of version 95 from version 94:
- The extended K(x) model is presented first wherever both models are reported (thesis of the Introduction, Results, Scope), as in the
  abstract and the Conclusions. Values of the extended K(x) model that are new in the main text come from the SI tables (test set as
  one draw, related structures, 90th percentiles, mean absolute errors, temperatures, truncation, process-relevant quantities, fits).
  Analyses that exist for the K(x) model only (errors of the MPDs, second-order form at 400 K) are named as such.
- Abstract rewritten for readers from adsorption modeling, experiment, and process engineering (8 sentences in version 95).
- Theory and Methods step by step: what each quantity means before it is used, what each term of an equation does, and the four steps
  of a prediction. Equations are unchanged.
- Cover letter: no sentence on the AI tool (the disclosure is in the Acknowledgments and the Methods).
Changes of version 94 from version 93:
- One term, "computational cost", in the main text, the SI, Table 1, Figure 6b, Figure S8, and the cover letter.
- Flow from paragraph to paragraph and from sentence to sentence, after a review by five reviewers (reports in the analysis archive, v94).
  Subsection "Inputs and Regression Target" is now "Contributions of the Inputs".
Change of version 93 from version 92: the title and the abstract have the first page, and the Introduction starts on a new page.
Changes of version 92 from version 91 (asked by the corresponding author):
- Title: "IsoMPD: Predicting Macrostate Probability Distributions of Gas Adsorption in Metal-Organic Frameworks" (11 words).
- Abstract: 5 sentences, 207 words (before: 10 sentences, 279 words). The guidelines of the journal ask for 3 to 4 sentences.
- Statement on the AI tool in the Acknowledgments shortened; one sentence in the Methods.
Changes of version 91 from version 90: no author notes; the pending process evaluation is not part of the text; equal contribution of
the first two authors; Data and Software Availability (upon publication; on request until then); seven subsections removed from the
SI with the sentences of the main text that rested on them; Ruthven free-volume baseline and the mapping to named forms of Aspen
Adsorption removed from the SI.
No number of a model, table, or figure that remains changed. Models and numbers of record are those of version 89: all models are
trained and evaluated with inputs from Widom insertions of 10,000 cycles; the insertions of 100,000 cycles give K(0) of the
reference MPDs only.
Numbers of record (median RMSRE in %, CO2/CH4/N2): cross-validation K(x) 8.1/5.7/2.6, extended K(x) 6.4/4.8/2.3, Langmuir 20.0/12.0/6.6;
test set K(x) 6.9/5.6/2.6, extended 5.7/4.9/2.2; against GCMC for 20 test MOFs K(x) 7.4/6.6/4.1, extended 6.2/5.7/3.1.
SI:          pdflatex si && bibtex si && pdflatex si && pdflatex si
Main text:   pdflatex main && bibtex main && pdflatex main && pdflatex main

The main text cites figures, tables, and sections of the SI with \SIref{label}. Their numbers are read from si_refs.tex.
After a change of the SI that moves a figure, table, or section, compile the SI and run
             python3 mk_si_refs.py si.aux si_refs.tex
before compiling the main text.
The SI cites figures and equations of the main text with \Mref{label}; their numbers are read from main_refs.tex
(python3 mk_main_refs.py main.aux main_refs.tex after a change of the main text that moves a figure or an equation).

References to figures and tables are blue (macros \floatref and \xfloatref in the preambles). Those to items of the same
document are links. For the combined file, compile both documents once more with the switch and join them (needs pypdf):
             pdflatex -jobname main "\def\combinedbuild{1}\input{main.tex}"      (twice, into a copy of the build directory)
             pdflatex -jobname si   "\def\combinedbuild{1}\input{si.tex}"        (twice)
             python3 merge_combined.py main.pdf main.aux si.pdf si.aux combined.pdf

main.tex reads figures_v14/ and tables_v14/tab_models.tex (written by make_tables.py of the analysis package).
si.tex reads figures_si_v14/ and si_tables_v14/ (written by si/si_tables.py, which executes si/si_v48.py, assembles si.tex from
si/parts/, and stops if a statement of the main text or of the SI no longer agrees with the result tables).
