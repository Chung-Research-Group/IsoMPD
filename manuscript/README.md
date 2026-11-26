# Manuscript

LaTeX sources of the article "IsoMPD: Predicting Macrostate Probability Distributions of Gas Adsorption in Metal–Organic
Frameworks" (Thong Siah, Muhammad Hassan, and Yongchul G. Chung), version 99 of 26 November 2026, prepared for submission to
J. Chem. Theory Comput.

```
main.tex, si.tex           main text and Supporting Information
refs.bib                   references of both documents
figures_v14/, figures_si_v14/   figures (PDF), drawn by ../analysis/figs
tables_v14/, si_tables_v14/     table bodies and numbers, written by ../analysis/make_tables.py and ../analysis/si/si_tables.py
main_refs.tex, si_refs.tex      numbers of the items that one document cites in the other
mk_main_refs.py, mk_si_refs.py, merge_combined.py
pdf/                       compiled main text and Supporting Information of this version
README_build.txt           build commands and the changes of each version
```

Build (see README_build.txt):

```
pdflatex si && bibtex si && pdflatex si && pdflatex si
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

The cover letter is not part of this repository.
