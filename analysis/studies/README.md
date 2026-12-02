# Studies

Each folder holds the scripts of one study and their results. The [analysis index](../README.md) gives the question of each study, its main results file, and the parts of the article that use it.

```text
studies/<study>/
├── README.md      method, use in the article, scripts, and results
├── *.py, *.sh     scripts of the study
├── README_*.txt   delivery notes of the students (some studies only)
└── results/       CSV files that the scripts wrote
```

## Former folders

Until November 2026, these files were in one folder per version of the analysis (`v36` to `v97`).

| Folder | Content | Former folders |
| --- | --- | --- |
| [`data_split`](data_split/README.md) | Data split and clusters | `v47`, `tables/v48`, `v48`, `v89` |
| [`learner_and_target`](learner_and_target/README.md) | Learner and target of the K(x) model | `v36`, `v48`, `v59` |
| [`evaluation_window`](evaluation_window/README.md) | Evaluation window and temperature | `v48` |
| [`widom_only_model`](widom_only_model/README.md) | Widom-only model | `v37`, `v48` |
| [`widom_insertion_length`](widom_insertion_length/README.md) | Length of the Widom insertions | `tables/v64`, `v64`, `v87`, `v88`, `tables/v89`, `v89` |
| [`gcmc_benchmark_mofs`](gcmc_benchmark_mofs/README.md) | GCMC of the benchmark MOFs | `v49`, `v63` |
| [`gcmc_test_mofs`](gcmc_test_mofs/README.md) | GCMC of 20 test MOFs | `v37`, `v64`, `v70`, `v72`, `v89` |
| [`model_checks`](model_checks/README.md) | Checks of the model | `v37`, `tables/v89`, `v97` |
| [`computational_cost`](computational_cost/README.md) | Computational cost | `tables/v59`, `v87`, `v88` |

## Former paths

The tables of each study give the former path of each file in the workspace of the authors:

- A former path that starts with `/` is absolute.
- A former path that starts with `vNN/` is relative to `/home/claude/x/`.
- A former path that starts with `tables/` is relative to `/home/claude/x/v14/c/`, the workspace folder of [`../pipeline/`](../pipeline).

The scripts read and write absolute paths of the workspace. See [Workspace paths](../README.md#workspace-paths).
