Supporting Information (SI): how to make the tables and figures again

Run the scripts from this folder with python3 -I. One core is sufficient.
The scripts read and write absolute paths of the workspace (see ../../README.md, Workspace paths).

1. si_extra.py
   Extra analyses. Writes ../tables/si_*.csv.
   Needs ../tables/routes_{gas}.pkl. Run it again after metrics_c.py changes a predictor.

2. si_target_learner.py
   Control of the target against the learner, with the refitted rank-30 bases.
   Writes ../tables/si_target_learner_{gas}.csv.

3. si_figs.py [names]
   Figures in /home/claude/paper/figures_si_v14: k0 (figS_k0), bench (figS_gcmc), nsat (figS_nsat).
   figS_concept.pdf is a copy of figures_v14/fig_concept.pdf (../figs/fig_concept.py). build_si.sh copies it.
   ../figs/fig_structures.py draws figS1_structures.pdf from the structure files.

4. si_tables.py
   Table rows and text numbers in /home/claude/paper/si_tables_v14. The script empties this folder first.
   Assembles /home/claude/paper/si.tex from parts/s00.tex to parts/s10.tex without s06 and s07,
   and adds the bibliography on a new page.
   Edit the parts, not si.tex. The script stops if a statement of the text does not agree with the tables.
   It runs si_v48.py in its namespace (tables and numbers of the controls of version 48).
   Section S7.2 of the SI (part s09.tex; the assert messages of the script call it S9.2) needs these files:
   - ../tables/c_extfitwf_{P,Pord,Pb}_{metrics,params}.csv and ../tables/c_extfitwf_P_control.csv
     (P: the fit procedure as it is, main text). ../ext_fit_port.py writes them with ../wf/wrapper_port.py
     (the Python port of the MATLAB fit procedure) and ../wf/control.py.
   - ../wf/validate_port.csv (the port against fits made with the original code).
   - ../wf/rev2.csv (order of the sites in those fits).

5. build_si.sh
   Runs pdflatex and bibtex in /home/claude/paper/build14si. Writes si.pdf.

si.tex needs the folders si_tables_v14/ and figures_si_v14/ and the file refs.bib in its folder.
build_si.sh, the folder parts/, and refs.bib are not in this repository.

Sections of the SI of the article and their parts:
S1 simulation details (s01), S2 assembly and K(0) (s02), S3 comparison with GCMC (s03),
S4 data set and split (s04), S5 models (s05), S6 temperature extrapolation (s08),
S7 process-relevant quantities, isotherm-model fits, and the package (s09), S8 computational cost (s10).
The parts s06 (basis-coefficient networks) and s07 (GCMC with a Langmuir fit) are not in the SI.
Some assert messages of si_tables.py use the former section numbers.
