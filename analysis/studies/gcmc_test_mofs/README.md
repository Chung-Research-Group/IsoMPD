# GCMC of 20 test MOFs

This study compares GCMC isotherms of 20 test MOFs at 250, 298, and 350 K with the reference MPDs and the predicted MPDs. It scans the raw outputs of the GCMC runs. It also tests routes from GCMC alone. One route moves a fit at 298 K to other temperatures with a Widom heat. Another route fits one heat per gas.

## Use in the article

- Main text: Accuracy at 298 K, Temperature Range, Computational Cost.
- SI: Test MOFs between 250 and 350 K.

## Scripts

| File | What it does | Former path |
| --- | --- | --- |
| `g1.py` | Note G1: routes from GCMC alone for the 20 test MOFs, tested out of sample against GCMC, next to the K(x) model. | `/home/claude/x/v70/work/g1.py` |
| `g1_ext.py` | Errors of the extended K(x) model against GCMC for the 20 test MOFs, with the definitions of `g1.py`. | `/home/claude/x/v72/work/g1_ext.py` |
| `gcmc20.py` | Item 1: GCMC of 20 test MOFs (three gases; 250, 298, 350 K; eight pressures, 0.05 to 100 bar) against the reference and predicted MPDs. | `/home/claude/x/v64/work/gcmc20.py` |
| `item1_scan.py` | Reads every RASPA output of the Item 1 archive without unpacking it and compares it with the table of the student. | `/home/claude/x/v64/work/item1_scan.py` |

## Delivery note

| File | Contents | Former path |
| --- | --- | --- |
| `README_item1.txt` | Note of Item 1: 20 MOFs x 3 gases x 3 temperatures x 8 pressures = 1,440 completed runs | `/home/claude/x/v64/item1_zip/README.txt` |

## Results

| File | Contents | Former path |
| --- | --- | --- |
| `results/g1_summary.csv` | Medians and 90th percentiles of the GCMC routes and the K(x) model against GCMC (G1) | `v89/out_gcmc/g1_summary.csv` |
| `results/gcmc20_by_case.csv` | RMSRE against GCMC for each MOF, gas, and temperature | `v89/out_gcmc/gcmc20_by_case.csv` |
| `results/gcmc20_summary.csv` | Medians against GCMC by gas and temperature | `v89/out_gcmc/gcmc20_summary.csv` |
| `results/gcmc_20_MOFs.csv` | The 20 test MOFs, with their saturation loadings and supercells | `v37/student_request/gcmc_20_MOFs.csv` |

The scripts read and write absolute paths of the workspace. See [Workspace paths](../../README.md#workspace-paths).
