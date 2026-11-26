# Data split and clusters

Clusters of related structures, the split into training, validation, and test sets, near-twin checks between the sets, and the cross-validation folds.

Used in: SI: Data Set and Split; Clusters of Related Structures, Sets, and Cross-Validation (tables of the sets and of random sets of clusters).

## Scripts

| File | Content | Ran in the workspace as |
| --- | --- | --- |
| `a1_twins.py` | A1: near-twin relation between the test MOFs and the training (and validation) MOFs. | `/home/claude/x/v47/a1_twins.py` |
| `a3_cv.py` | A3: grouped five-fold cross-validation over all 2,064 MOFs at 298 K, K(x) model (variant "baseline") and extended K(x) model (variant "A") of ext_cv/common.py. | `/home/claude/x/v47/a3_cv.py` |
| `common_a.py` | Shared definitions of Task A (near-twin structures across the data split). | `/home/claude/x/v47/common_a.py` |
| `cv_folds89.py` | Version 89: the cross-validations with other folds (x/v47/calc_A/a3_cv.py) repeated with the inputs from the Widom insertions of 10,000 cycles. | `/home/claude/x/v89/calc_A89/cv_folds89.py` |
| `make_data_root.py` | Data root of version 48: /home/claude/repo_v48/data mirrors /home/claude/repo_v14c/data with symbolic links, except the files with the split and the groups. | `/home/claude/x/v48/work/make_data_root.py` |
| `make_netdata.py` | Data directories for the retraining of the network baselines (students' code): the structures of the new training, validation, and test sets only (the unused structures are left out, because the code needs every structure in one of the ... | `/home/claude/x/v48/work/make_netdata.py` |
| `s2_clusters.py` | Clusters and split of version 48 (data root repo_v48; groups are clusters). | `/home/claude/x/v48/calc_S/s2_clusters.py` |
| `s3_cv_more.py` | Langmuir model for all 2,064 structures at 298 K (no fitted parameter), next to the cross-validation of record of the K(x) model and the extended model. | `/home/claude/x/v48/calc_S/s3_cv_more.py` |

## Results

| File | Former location |
| --- | --- |
| `results/a1_counts.csv` | `tables/v48/a1_counts.csv` |
| `results/a3_per_structure.csv` | `v47/a3_per_structure.csv` |
| `results/a3_per_structure_widom10k.csv` | `v89/calc_A89/a3_per_structure.csv` |
| `results/cluster_assignment.csv` | `v47/cluster_assignment.csv` |
| `results/s2_by_mof.csv` | `v48/calc_S/s2_by_mof.csv` |
| `results/s2_counts.csv` | `v48/calc_S/s2_counts.csv` |
| `results/s2_cv_folds.csv` | `v48/calc_S/s2_cv_folds.csv` |
| `results/s2_random_sets.csv` | `v48/calc_S/s2_random_sets.csv` |
| `results/s2_subsets.csv` | `v48/calc_S/s2_subsets.csv` |
| `results/s2_training_sets.csv` | `v48/calc_S/s2_training_sets.csv` |
| `results/s3_cv_langmuir_by_mof.csv` | `v48/calc_S/s3_cv_langmuir_by_mof.csv` |
| `results/s3_cv_models.csv` | `v48/calc_S/s3_cv_models.csv` |

The scripts read and write absolute paths of the workspace in which they ran (see `../../README.md`).
