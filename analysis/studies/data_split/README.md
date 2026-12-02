# Data split and clusters

This study groups related MOFs into clusters and splits the MOFs into training, validation, and test sets. It finds near-twins between the sets. It measures the errors with other training sets, other test sets, and other cross-validation folds.

## Use in the article

- Main text: Table 1, cross-validation of the Langmuir, K(x), and extended K(x) models (`results/s3_cv_models.csv`, read by `pipeline/make_tables.py`).
- SI: Data Set and Split; Clusters of Related Structures, Sets, and Cross-Validation (tables of the sets and of random sets of clusters).

## Scripts

| File | What it does | Former path |
| --- | --- | --- |
| `a1_twins.py` | A1: finds near-twins between the test MOFs and the training (and validation) MOFs. | `/home/claude/x/v47/calc_A/a1_twins.py` |
| `a3_cv.py` | A3: grouped five-fold cross-validation over all 2,064 MOFs at 298 K, K(x) model (variant "baseline") and extended K(x) model (variant "A"). | `/home/claude/x/v47/calc_A/a3_cv.py` |
| `common_a.py` | Shared definitions of task A (near-twin structures across the data split). | `/home/claude/x/v47/calc_A/common_a.py` |
| `cv_folds89.py` | Version 89: repeats the cross-validations of `a3_cv.py` with the same folds and the inputs from Widom insertions of 10,000 cycles. | `/home/claude/x/v89/calc_A89/cv_folds89.py` |
| `make_data_root.py` | Makes the data root of version 48: `/home/claude/repo_v48/data` links to `/home/claude/repo_v14c/data`, except the files of the split and the groups. | `/home/claude/x/v48/work/make_data_root.py` |
| `make_netdata.py` | Writes the data folders for the retraining of the network baselines (students' code). The folders hold only the new training, validation, and test sets. | `/home/claude/x/v48/work/make_netdata.py` |
| `s2_clusters.py` | Clusters and split of version 48: test errors for three training sets, cross-validation with other folds, and random test sets from the cross-validation. | `/home/claude/x/v48/calc_S/s2_clusters.py` |
| `s3_cv_more.py` | Langmuir model for all 2,064 MOFs at 298 K (no fitted parameter), next to the cross-validation of record of the K(x) and extended K(x) models. | `/home/claude/x/v48/calc_S/s3_cv_more.py` |

## Results

| File | Contents | Former path |
| --- | --- | --- |
| `results/a1_counts.csv` | Test MOFs and groups with a near-twin in the training or validation set, by criterion | `tables/v48/a1_counts.csv` |
| `results/a3_per_structure.csv` | RMSRE at 298 K of each MOF for three definitions of the folds | `v47/calc_A/a3_per_structure.csv` |
| `results/a3_per_structure_widom10k.csv` | The same, with the inputs from Widom insertions of 10,000 cycles | `v89/calc_A89/a3_per_structure.csv` |
| `results/cluster_assignment.csv` | Group, cluster, set, and folds of each MOF | `v47/calc_A/cluster_assignment.csv` |
| `results/s2_by_mof.csv` | RMSRE of each test MOF for the three training sets | `v48/calc_S/s2_by_mof.csv` |
| `results/s2_counts.csv` | Counts of the clusters and the sets | `v48/calc_S/s2_counts.csv` |
| `results/s2_cv_folds.csv` | Cross-validation medians with other folds and seeds | `v48/calc_S/s2_cv_folds.csv` |
| `results/s2_random_sets.csv` | Medians of random test sets from the cross-validation, and the percentile of the test set | `v48/calc_S/s2_random_sets.csv` |
| `results/s2_subsets.csv` | Medians on subsets of the test set for each training set | `v48/calc_S/s2_subsets.csv` |
| `results/s2_training_sets.csv` | Test-set medians for the three training sets, with the differences to the training set of record | `v48/calc_S/s2_training_sets.csv` |
| `results/s3_cv_langmuir_by_mof.csv` | Cross-validated RMSRE of the Langmuir model for each MOF | `v48/calc_S/s3_cv_langmuir_by_mof.csv` |
| `results/s3_cv_models.csv` | Cross-validation medians of the Langmuir, K(x), and extended K(x) models | `v48/calc_S/s3_cv_models.csv` |

The scripts read and write absolute paths of the workspace. See [Workspace paths](../../README.md#workspace-paths).
