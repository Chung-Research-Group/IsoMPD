# Analysis

This folder holds the scripts that train and evaluate the models of the article and its Supporting Information (SI). The article is "IsoMPD: Predicting Macrostate Probability Distributions of Gas Adsorption in Metal–Organic Frameworks" (Siah, Hassan, Baek, and Chung). It is prepared for submission to J. Chem. Theory Comput. The scripts write the tables and the figures of the article and the SI. The folder also holds the CSV tables that the scripts wrote. The text of the article and the SI is not in this repository. The package ([`src/isompd`](../src/isompd)) does not use this folder. [`examples/benchmark/reproduce_test_set.py`](../examples/benchmark/reproduce_test_set.py) reproduces the test-set errors of Table 1 from the packaged models.

This folder is an archive. Do not move or rename a script or a data file.

## Folders

```text
analysis/
├── README.md          this index
├── pipeline/          evaluation chain of the article (workspace folder /home/claude/x/v14/c)
│   ├── *.py, *.sh     predictions, errors, tables, and run order (see the table below)
│   ├── ext_cv/        five-fold cross-validation over clusters of related MOFs, with per-MOF errors
│   ├── retrain/       retraining of the network baselines (rank-30 bases, PCA+MLP, DeepONet)
│   ├── wf/            isotherm-model fits with the fit procedure of the group's process simulations
│   ├── si/            SI analyses, table rows, cited numbers, and figures (see si/README.txt)
│   ├── figs/          figure scripts of the main text and the SI, with their helpers
│   ├── tables/        CSV outputs of the chain
│   ├── data_v48/      metadata of the MOFs (split)
│   └── data_v49/      GCMC validation data
└── studies/           one folder per study: scripts, results/, and a README
    ├── data_split/
    ├── learner_and_target/
    ├── evaluation_window/
    ├── widom_only_model/
    ├── widom_insertion_length/
    ├── gcmc_benchmark_mofs/
    ├── gcmc_test_mofs/
    ├── model_checks/
    └── computational_cost/
```

The tables and the figures of the article come from the files in `pipeline/tables/` and from the results of the studies.

## Main scripts of the pipeline

| Topic | Scripts in `pipeline/` |
| --- | --- |
| Predictions and errors of all models | `metrics_c.py`, `routes.py`, `load_c.py` |
| Temperature range and second-order form | `temp_range.py`, `var_model.py`, `truncation.py` |
| Inputs and ablations | `ext_ablation.py`, `usat_kx.py`, `k0_rule.py` |
| Descriptor baselines | `descriptor_pilot.py`, `descriptor_pilot2.py` |
| Learning curve and computational cost | `learning_curve.py`, `learning_cost.py`, `cost_c.py` |
| Measured GCMC cost of the 20 test MOFs | `gcmc20_cost.py` |
| Isotherm-model fits | `ext_fit*.py`, `fit_isotherm_error.py` |
| Selectivities at 5 and 10 bar, and IAST | `ext_fit_hp.py`, `iast_hp.py` |
| Table 1 | `make_tables.py` |
| Run order | `run_v48.sh`, `run_v48b.sh`, `run_rest.sh` |

## Studies

Each study folder has a README with the method, the scripts, and the result files. [studies/README.md](studies/README.md) gives the former folders of the studies.

| Folder | Question it answers | Main results file | Used in the article |
| --- | --- | --- | --- |
| [data_split](studies/data_split/README.md) | Which MOFs are related, how are they split, and do the errors depend on the split and the folds? | `results/s3_cv_models.csv` | Main text: Table 1 (cross-validation). SI: Data Set and Split. |
| [learner_and_target](studies/learner_and_target/README.md) | Does another learner or another target change the errors of the K(x) model? | `results/b1_test.csv` | SI: mean-curve baseline in Table S9 (Section S5.3). |
| [evaluation_window](studies/evaluation_window/README.md) | How do the largest macrostate, the second-order term, and the pressure range change the errors? | `results/c1_window.csv` | Main text: Accuracy at 298 K, Temperature Range. SI: Temperature Extrapolation. |
| [widom_only_model](studies/widom_only_model/README.md) | How accurate is the Widom-only model, and how stable is its first stage? | `results/widom_only_cv.csv` | Main text: Table 1 (cross-validation), Contributions of the Inputs. SI: Widom-only Model. |
| [widom_insertion_length](studies/widom_insertion_length/README.md) | Do Widom insertions of 10,000 cycles give the same errors as those of 100,000 cycles? | `results/s20_from_pipeline.csv` | SI: Length of the Widom Insertions. |
| [gcmc_benchmark_mofs](studies/gcmc_benchmark_mofs/README.md) | Do the corrected GCMC isotherms of N2 in ZIF-9 and UiO-66 change the comparison with GCMC? | `results/zif9_n2_298_corrected.csv`, `results/UiO66_N2_298K_GCMC_corrected.csv` | SI: Comparison with GCMC. |
| [gcmc_test_mofs](studies/gcmc_test_mofs/README.md) | How do the reference and predicted MPDs of 20 test MOFs agree with GCMC from 250 to 350 K? | `results/gcmc20_summary.csv` | Main text: Accuracy at 298 K, Temperature Range, Computational Cost. SI: Test MOFs between 250 and 350 K. |
| [model_checks](studies/model_checks/README.md) | Does the prediction depend on the supercell, and how well do the predicted MPDs agree with the reference MPDs? | `results/mpd_parity.csv` | SI: Representation and Models; Errors of the Predicted MPDs. |
| [computational_cost](studies/computational_cost/README.md) | What do the inputs, TMMC, and GCMC cost, and how fast are the processor classes? | `results/cost_extra.csv` | Main text and SI: Computational Cost. |

## Workspace paths

The scripts ran in the workspace of the authors. They keep the absolute paths of that workspace (`/home/claude/...`).

- A path `/home/claude/x/v14/c/<path>` is `pipeline/<path>` here.
- A path `/home/claude/x/vNN/...` is in a folder of `studies/`. The README of each study gives the former path of each file.
- The SI scripts read the results of the studies from `tables/v48`, `tables/v59`, `tables/v64`, and `tables/v89` of the workspace. `studies/widom_insertion_length/rerun_version89/post_ctl.sh` made the copies in `tables/v48`, `tables/v59`, and `tables/v64`. Here, these files are in the `results/` folders of the studies.

To run a script in a different location, change the paths at the top of the script. Point them to the data record.

## Data

The scripts read the simulation results: reference MPDs from TMMC, Widom insertions, saturation simulations, and GCMC benchmarks. These results are not in this repository. They will be deposited on Zenodo upon publication.

The branch `derived-data` holds the data that the scripts derived from the simulation results:

- reference MPDs reassembled with the Widom K(0)
- macrostate energies and variances
- both sets of Widom insertions
- clusters and split
- test-set predictions

The branch `delivered-data` holds the files that the students delivered:

- Thong Siah: the released data tree, Widom insertions, saturation energies, GCMC reruns, the GCMC of 20 test MOFs with raw outputs, and CPU times
- Muhammad Hassan: the isotherm-model fits and the PVSA evaluations of the process study

In November 2026, these files were removed from this folder. They remain in the history of the repository.

- run logs, backups, and superseded drafts
- scripts that only edited or checked the manuscript
- figure scripts of figures that are no longer in the article
- pilots and checks whose results are not in the article
- duplicates, and tables that no script reads

## Versions that changed numbers

| Version | Change | Scripts |
| --- | --- | --- |
| v87 to v89 | All models retrained and evaluated with inputs from Widom insertions of 10,000 cycles. These are the numbers of record. The insertions of 100,000 cycles give only the K(0) of the reference MPDs. | `studies/widom_insertion_length/retrain10k.py`, `studies/widom_insertion_length/swap_widom.py`, `studies/data_split/cv_folds89.py` |
| v97 | Independent check of the values of the extended K(x) model in the main text, with the packaged models and the per-MOF results | `studies/model_checks/verify_A.py` |

Numbers of record, median RMSRE in % (CO2 / CH4 / N2):

| Evaluation | Extended K(x) model | K(x) model | Langmuir model |
| --- | --- | --- | --- |
| Cross-validation | 6.4 / 4.8 / 2.3 | 8.1 / 5.7 / 2.6 | 20.0 / 12.0 / 6.6 |
| Test set | 5.7 / 4.9 / 2.2 | 6.9 / 5.6 / 2.6 | |
| Against GCMC, 20 test MOFs | 6.2 / 5.7 / 3.1 | 7.4 / 6.6 / 4.1 | |
