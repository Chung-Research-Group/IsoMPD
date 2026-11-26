# Analysis scripts of the article

This directory holds the scripts that train and evaluate the models and produce the tables and figures of the article
"IsoMPD: Predicting Macrostate Probability Distributions of Gas Adsorption in Metal–Organic Frameworks" (Siah, Hassan, and
Chung; prepared for submission to J. Chem. Theory Comput.) and of its Supporting Information, together with the CSV tables that these
scripts wrote. The text of the article and of the Supporting Information is not in this repository.

The scripts were run in the workspace of the authors. They read and write absolute paths of that workspace
(`/home/claude/...`), and they read the simulation results (reference MPDs from TMMC, Widom insertions, saturation
simulations, GCMC benchmarks), which are not in this repository. These data will be deposited on Zenodo upon publication.
The data that the scripts derived from them (reference MPDs reassembled with the Widom K(0), macrostate energies and
variances, both sets of Widom insertions, clusters and split, test-set predictions) are on the branch `derived-data`.
The files delivered by the students are on the branch `delivered-data`: from Thong Siah the released data tree, Widom
insertions, saturation energies, GCMC reruns and the GCMC of 20 test MOFs with raw outputs, and CPU times; from Muhammad
Hassan the isotherm-model fits and the PVSA evaluations of the process study.
To run a script elsewhere, change the paths at its top and point them to the data record.

The package itself (`../src/isompd`) does not depend on anything in this directory. `../examples/benchmark/reproduce_test_set.py`
reproduces the test-set errors of Table 1 from the packaged models.

## Layout

```
*.py (top level)   evaluation pipeline: predictions and errors of all models (metrics_c.py, routes.py, load_c.py),
                   temperature range and second-order form (temp_range.py, var_model.py, truncation.py), inputs and
                   ablations (ext_ablation.py, usat_kx.py, k0_rule.py), descriptor baselines (descriptor_pilot*.py),
                   learning curve and computational cost (learning_curve.py, learning_cost.py, cost_c.py),
                   isotherm-model fits (ext_fit*.py, fit_isotherm_error.py), make_tables.py (Table 1)
ext_cv/            five-fold cross-validation over clusters of related structures; per-structure errors
                   (cv_per_structure.csv) of the K(x) model (baseline) and the extended K(x) model (A)
retrain/           driver of the retraining with inputs from Widom insertions of 10,000 cycles (see v87/work and v88/work)
tables/            CSV outputs of the pipeline; the SI tables and the figures are written from these files
si/                Supporting Information: si_extra.py and si_target_learner.py (analyses), si_tables.py (writes the
                   table bodies and the numbers that the text cites), si_figs.py
figs/              figure scripts of the main text and the SI (fig_*.py)
wf/                isotherm-model fits with the procedure of the process simulations of the group
data_v48, data_v49 metadata of the structures and GCMC validation data used by the pipeline
v36 ... v98        one folder per version of the analysis: scripts that recomputed a quantity, with the checks run
                   for that version
```

Run logs, backups, superseded drafts, scripts that only edited the manuscript, figure scripts of figures that are no longer
in the article, and tables that no script reads were removed (November 2026); they remain in the history of the repository. The version folders that held
pilots and checks whose results are not in the article (v65, v68, v74, v75, v84, v86, v92, the ZIF-20 archive check of v59)
and a duplicate of v98 (v97) were removed as well.

## Versions that changed numbers

- v87 to v89: all models retrained and evaluated with inputs from Widom insertions of 10,000 cycles (`v87/work/retrain10k.py`,
  `v88/work/swap_widom.py`, `v89/calc_A89`); these are the numbers of record. The insertions of 100,000 cycles give K(0) of
  the reference MPDs only.
- v98: independent check of the values of the extended K(x) model in the main text (`v98/work/verify_A.py`), with the
  packaged models and the per-structure results.

Numbers of record (median RMSRE in %, CO2/CH4/N2): cross-validation, extended K(x) model 6.4/4.8/2.3, K(x) model 8.1/5.7/2.6,
Langmuir model 20.0/12.0/6.6; test set, extended K(x) model 5.7/4.9/2.2, K(x) model 6.9/5.6/2.6; against GCMC for 20 test
MOFs, extended K(x) model 6.2/5.7/3.1, K(x) model 7.4/6.6/4.1.
