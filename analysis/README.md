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
retrain/           driver of the retraining with inputs from Widom insertions of 10,000 cycles
                   (see studies/widom_insertion_length)
tables/            CSV outputs of the top-level pipeline; the SI tables and the figures are written from these files and
                   from the results of the studies
si/                Supporting Information: si_extra.py and si_target_learner.py (analyses), si_tables.py (writes the
                   table bodies and the numbers that the text cites), si_figs.py
figs/              figure scripts of the main text and the SI (fig_*.py) and their helpers
wf/                isotherm-model fits with the procedure of the process simulations of the group
data_v48, data_v49 metadata of the structures and GCMC validation data used by the pipeline
studies/           one folder per study, with its scripts, its results (results/), and a README that names the part
                   of the article that uses them (see studies/README.md)
```

The scripts keep the paths of the workspace in which they ran. A path `/home/claude/x/v14/c/<file>` is `<file>` here;
a path `/home/claude/x/vNN/...` is in a folder of `studies/`, whose README lists the former path of each file; and the
SI scripts read the results of the studies from `tables/v48`, `tables/v59`, `tables/v64`, and `tables/v89` of the workspace
(copies made by `studies/widom_insertion_length/rerun_version89/post_ctl.sh`), which are the `results/` folders here.

Run logs, backups, superseded drafts, scripts that only edited the manuscript, figure scripts of figures that are no longer
in the article, and tables that no script reads were removed (November 2026); they remain in the history of the repository. The version folders
(v36 to v98) were then sorted into the studies: folders that held pilots and checks whose results are not in the article
(v65, v68, v74, v75, v84, v86, v92, the ZIF-20 archive check of v59), duplicates, the tables of version 47, and scripts that
only checked the manuscript were removed.

## Versions that changed numbers

- v87 to v89: all models retrained and evaluated with inputs from Widom insertions of 10,000 cycles
  (`studies/widom_insertion_length/retrain10k.py` and `swap_widom.py`, `studies/data_split/cv_folds89.py`); these are the
  numbers of record. The insertions of 100,000 cycles give K(0) of
  the reference MPDs only.
- v98: independent check of the values of the extended K(x) model in the main text (`studies/model_checks/verify_A.py`),
  with the packaged models and the per-structure results.

Numbers of record (median RMSRE in %, CO2/CH4/N2): cross-validation, extended K(x) model 6.4/4.8/2.3, K(x) model 8.1/5.7/2.6,
Langmuir model 20.0/12.0/6.6; test set, extended K(x) model 5.7/4.9/2.2, K(x) model 6.9/5.6/2.6; against GCMC for 20 test
MOFs, extended K(x) model 6.2/5.7/3.1, K(x) model 7.4/6.6/4.1.
