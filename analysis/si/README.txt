Supporting Information: how to regenerate (run from this directory with python3 -I; one core is enough)
1. si_extra.py            extra analyses -> ../tables/si_*.csv (needs ../tables/routes_{gas}.pkl; rerun after metrics_c.py changes a predictor)
2. si_target_learner.py   target-against-learner control with the refit rank-30 bases -> ../tables/si_target_learner_{gas}.csv
3. si_figs.py [names]     figures -> /home/claude/paper/figures_si_v14: k0 (figS_k0), bench (figS_gcmc), nsat (figS_nsat)
                          figS_concept.pdf is a copy of figures_v14/fig_concept.pdf (figs/fig_concept.py); build_si.sh copies it
                          figS1_structures.pdf is drawn by figs/fig_structures.py from the structure files
4. si_tables.py           table rows and text numbers -> /home/claude/paper/si_tables_v14 (the directory is emptied first);
                          assembles /home/claude/paper/si.tex from parts/s00.tex ... s10.tex and adds the bibliography on a new page
                          (edit the parts, not si.tex; the script stops if a statement of the text no longer agrees with the tables)
                          section S9.2 needs ../tables/c_extfitwf_{P,Pord,Pb}_{metrics,params}.csv and c_extfitwf_P_control.csv (P: procedure as it is, main text)
                          (../ext_fit_port.py with ../wf/wrapper_port.py, the Python port of the MATLAB fitting procedure; ../wf/control.py),
                          ../wf/validate_port.csv (port against fits made with the original code) and ../wf/rev2.csv (order of the sites in those fits)
5. build_si.sh            pdflatex + bibtex in /home/claude/paper/build14si -> si.pdf
si.tex needs the directories si_tables_v14/ and figures_si_v14/ and refs.bib next to it.
Sections: S1 simulation details, S2 assembly and K(0), S3 comparison with GCMC, S4 data set and split, S5 models, S6 basis-coefficient networks,
S7 GCMC with a Langmuir fit, S8 temperature extrapolation, S9 process-relevant quantities and isotherm-model fits, S10 cost.
