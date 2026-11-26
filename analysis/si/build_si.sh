#!/usr/bin/env bash
# Build the SI in /home/claude/paper/build14si (never in /home/claude/paper itself).
set -e
B=/home/claude/paper/build14si; P=/home/claude/paper
mkdir -p $B; rm -rf $B/figures_si_v14 $B/si_tables_v14; rm -f $B/si.bbl     # a bibliography of an earlier build stops the first pass when a citation was removed
[ -f $P/figures_v14/fig_concept.pdf ] && cp $P/figures_v14/fig_concept.pdf $P/figures_si_v14/figS_concept.pdf     # the concept figure is drawn by figs/fig_concept.py
[ -f $P/build14/main.aux ] && python3 -I $P/mk_main_refs.py $P/build14/main.aux $P/main_refs.tex > /dev/null     # numbers of the main-text items cited in the SI
cp $P/si.tex $P/refs.bib $P/main_refs.tex $B/; cp -r $P/figures_si_v14 $P/si_tables_v14 $B/
cd $B
pdflatex -interaction=nonstopmode -halt-on-error si.tex > pdflatex1.log 2>&1 || { tail -30 pdflatex1.log; exit 1; }
bibtex si > bibtex.log 2>&1 || { cat bibtex.log; exit 1; }
pdflatex -interaction=nonstopmode -halt-on-error si.tex > pdflatex2.log 2>&1
pdflatex -interaction=nonstopmode -halt-on-error si.tex > pdflatex3.log 2>&1
grep -c "Warning" si.log || true
grep -n "undefined\|Overfull\|multiply" si.log | head -40 || true
pdfinfo si.pdf | grep Pages
