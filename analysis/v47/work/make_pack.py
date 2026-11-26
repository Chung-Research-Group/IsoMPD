"""Write /home/claude/paper/pack_v47.sh from pack_v46.sh (names, README of the LaTeX bundle, sources and calculations of version 47)."""
s = open("/home/claude/paper/pack_v46.sh").read()
for a, b in (("out_v46", "out_v47"), ("latex_v46", "latex_v47"), ("MPD_manuscript_v46", "MPD_manuscript_v47"), ("MPD_SI_v46", "MPD_SI_v47"), ("MPD_v46_latex", "MPD_v47_latex"),
             ("MPD_v46_analysis", "MPD_v47_analysis"), ("analysis_v46", "analysis_v47"), ("Version 46 in", "Version 47 in")):
    assert a in s, a; s = s.replace(a, b)
END = "\nEO" + "F\n"
i0 = s.index("cat > $L/README_build.txt <<'EO" + "F'"); i1 = s.index(END, i0) + len(END)
README = "cat > $L/README_build.txt <<'EO" + "F'\n" + r"""Version 47 (23 Nov 2026), prepared for J. Chem. Theory Comput. ACS-style LaTeX (article class, achemso bibliography).
Order of the main text: Introduction, Theory and Methods, Results and Discussion, Conclusions. Six figures and one table.
Changes from version 46 (response to a check by five reviewers; the three models and their numbers of record are unchanged):
- title "IsoMPD: Predicting the Macrostate Probability Distribution of Adsorption between the Henry and Saturation Limits";
- the value claim rests on the range of state points, above all temperatures, that one predicted MPD covers; the Cost section
  compares the inputs with GCMC at eight pressures and three temperatures and states two reservations (no accuracy comparison
  with GCMC; GCMC with isosteric heats also reaches other temperatures); the Widom-only model is no longer proposed as a prescreen;
- new controls: test MOFs with a nearly identical training structure and a cross-validation over clusters (SI S4.1), ridge
  regression with a polynomial and a target without ln K(0) (SI S5.4), errors without the pressures at which the largest
  macrostate is reached (SI, temperature section), the first stage of the Widom-only model and its errors by pressure range (SI S5);
- eq 5 has the symbol P*_N and its condition; the Langmuir capacity is N_max/1.1 everywhere; RMSRE, CI, and GBT are defined at first use;
- Results under label headings; the fits are called fitted isotherm models; the package description moved to the Methods;
- Figures 1, 2, and 6 redrawn (labels; Figure 6a with the cost of GCMC at three temperatures); TOC graphic unchanged;
- SI: derivations of the binomial limit and of eq 9 (S2.1), corrected statements in S1.4 and on the distance to the training set,
  second-order table at 318, 350, 373, and 400 K, stale input counts and labels corrected.
Red notes [..] mark items the authors must supply or confirm (new: M30, A2, SI11; changed: G1).

SI:          pdflatex si && bibtex si && pdflatex si && pdflatex si
Main text:   pdflatex main && bibtex main && pdflatex main && pdflatex main

The main text cites figures, tables, and sections of the SI with \SIref{label}. Their numbers are read from si_refs.tex.
After a change of the SI that moves a figure, table, or section, compile the SI and run
             python3 mk_si_refs.py si.aux si_refs.tex
before compiling the main text.

main.tex reads figures_v14/ and tables_v14/tab_models.tex (written by make_tables.py of the analysis package).
si.tex reads figures_si_v14/ and si_tables_v14/ (written by si/si_tables.py, which executes si/si_v47.py, assembles si.tex from
si/parts/, and stops if a statement of the main text or of the SI no longer agrees with the result tables).
""" + "EO" + "F\n"
s = s[:i0] + README + s[i1:]
a = "(cd $O && zip -qr MPD_v47_analysis.zip analysis_v47 && rm -r analysis_v47)"; assert s.count(a) == 1
ADD = r"""mkdir -p $A/v47/tex $A/v47/work $A/tables/v47; cp /home/claude/x/v47/tex/*.tex $A/v47/tex/; cp /home/claude/x/v47/work/*.py /home/claude/x/v47/work/*.txt $A/v47/work/; cp /home/claude/x/v47/CALC_CONTEXT.md $A/v47/; cp /home/claude/x/v14/c/tables/v47/*.csv $A/tables/v47/
for d in A B C D; do mkdir -p $A/v47/calc_$d; cp /home/claude/x/v47/calc_$d/*.py /home/claude/x/v47/calc_$d/report.md $A/v47/calc_$d/; done
"""
s = s.replace(a, ADD + a)
open("/home/claude/paper/pack_v47.sh", "w").write(s)
print("pack_v47.sh written; lines that still mention v46:")
for l in s.splitlines():
    if "v46" in l: print("   ", l[:170])
