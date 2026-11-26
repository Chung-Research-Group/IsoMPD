# Review of version 57 by four independent reviewers, and what went into version 58

Reviewers (separate sessions, read-only): referee (claims and theory), auditor (numbers and consistency), editor (language and flow of the main text),
SI and figures (SI text, captions, placement). Proposed edits: 38 + 26 + 40 + 40 = 144 (edits.json in each directory). Every proposal was checked before use:
match in the source, numbers, citation and reference commands, author notes; changed or added numbers were verified against the data of record.

## Applied
- Auditor: 24 of 26 (the two for a generated table went into the generator si_tables.py). Referee: 23 of 38 as proposed and 3 in a shorter form;
  12 were duplicates of the auditor's or redundant. Editor: 32 of 40 as proposed and 8 merged by hand into passages that the others had changed.
  SI and figures: 36 of 40 (4 duplicates).
- Numbers that were wrong (all in the SI, literal text that the version of the new split had not updated): S9.1 cost of the K(x) route 456,000 -> 413,000 and
  73,000 -> 72,000 core-hours, break-even 19,000 -> 17,000 and 2,400 -> 2,300 MOFs (three temperatures) and 200,000 -> 180,000 (one temperature), ToBaCCo
  0.55 -> 0.51 million (c_learning_cost.csv); S7 errors at 400 K with reference variances 6.2/3.9/1.7 -> 6.3/4.7/2.0 and "at most 0.3" -> "at most 0.5" points
  (c_var_model.csv); footnote of Table S13 1,633 -> 1,315 cluster means; headings of Table S16 "parent groups" -> "clusters".
- Main text, statements recalibrated: "each of them lowers the errors" (the CIs for U_W include zero); "Spearman coefficients below 0.65" -> 0.31 to 0.41 for one
  network; second-order term "at most 1.5%" -> 1.4% (as in the SI); the Langmuir model "has no fitted parameter" (abstract); "without open metal sites" (abstract);
  validation of the reference (level of the GCMC uncertainty; MFU-5); reference MPDs non-monotonic for 8, 1, 0 of the test MOFs; truncation at 250 K affects 74, 96,
  183 MOFs; nearest-MOF curve not resolved from the K(x) model for CH4 and N2; TMMC at equal length (39 against 32 core-hours); uncounted insertion trials of the TMMC
  code (SI S1.4) named in Scope and Limitations; Widom uncertainty above 10% for 67 structures (CO2); units in eq 4; sign of g; "primary measure of the accuracy"
  in place of "accuracy of record".
- Structure: Tables S9 and S10 swapped to the order of citation; Figure 4 placed at its first citation; captions of Figures 1 and 5 complete.

## Not applied: needs a decision or new work
1. TOC graphic: the label ">30x" compares the inputs with TMMC as run here and leaves out the training cost.
2. Control that is missing: a regression of the isotherm itself (loading at fixed reduced pressures) on the same four inputs, to test the statement that the
   accuracy comes from the representation through K. Minutes of computing.
3. TMMC with 30,000 cycles for the benchmark systems against GCMC (students), and the items already requested (T1, G1, P2, W1).
4. Drawings: axis scales in Figure 1c; Figure S1 title of panel b runs into the letter c; Figure S2a squares cover the panel; Figure S4 cannot show deviations of
   1.5% on logarithmic axes; label "limit, 32" in Figure S9b and "1.4" in Figure 6b touch a line; Figure S7d three shades of one color; K(x) upright in figure labels.
5. Tables: three formats for confidence intervals; footnote marker b on element symbols in Table S2; precision in Tables S30 and S31; Table S24 has no row for 250 K.
6. SI: S2.3 announces the comparison of the Widom K(0) with the Henry regime of GCMC without a result (si_k0_bench.csv has it); "GCMC at eight pressures" has no
   stated basis; main-text statements without a counterpart in the SI (example MOF of Figure 1c, 71% to 74%, 82% to 84%).
7. Open questions: "the factor of 3.8 is an upper estimate" (main text) against "this choice favors GCMC" (SI S9); random sets "with 206 structures or more" against
   a test set of 201; names of the four inputs (K(0) or K_H; N_sat or N_max) in Methods, Figure 1, Figure 3, and the SI; s07.tex is not compiled.
