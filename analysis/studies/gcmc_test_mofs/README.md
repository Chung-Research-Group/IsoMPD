# GCMC of 20 test MOFs

GCMC isotherms of 20 test MOFs at 250, 298, and 350 K against the reference MPDs and the predicted MPDs, the scan of the raw outputs, and the routes from GCMC alone (fit at 298 K moved with a Widom heat; fit with one heat per gas).

Used in: Main text: Accuracy at 298 K, Temperature Range, Computational Cost. SI: Test MOFs between 250 and 350 K.

## Scripts

| File | Content | Ran in the workspace as |
| --- | --- | --- |
| `README_item1.txt` | Item 1: 20 MOFs x 3 gases x 3 temperatures x 8 pressures = 1440 completed runs. | `/home/claude/x/v64/work/README_item1.txt` |
| `g1.py` | Note G1: routes from GCMC alone for the 20 test MOFs (GCMC at eight pressures and 250, 298, 350 K), tested out of sample against GCMC, next to the K(x) model. | `/home/claude/x/v70/work/g1.py` |
| `g1_ext.py` | Errors of the extended K(x) model against GCMC for the 20 test MOFs with the definitions of g1.py (RMSRE per MOF, median over the MOFs). | `/home/claude/x/v72/work/g1_ext.py` |
| `gcmc20.py` | Item 1: GCMC of 20 test MOFs (three gases; 250, 298, 350 K; eight pressures from 0.05 to 100 bar) against the reference MPDs and the predicted MPDs. | `/home/claude/x/v64/work/gcmc20.py` |
| `item1_scan.py` | Read every RASPA output of the Item 1 archive from the tar.gz without unpacking it (data only) and compare with the student's table. | `/home/claude/x/v64/work/item1_scan.py` |

## Results

| File | Former location |
| --- | --- |
| `results/g1_summary.csv` | `v89/work/g1_summary.csv` |
| `results/gcmc20_by_case.csv` | `v89/work/gcmc20_by_case.csv` |
| `results/gcmc20_summary.csv` | `v89/work/gcmc20_summary.csv` |
| `results/gcmc_20_MOFs.csv` | `v37/student_request/gcmc_20_MOFs.csv` |

The scripts read and write absolute paths of the workspace in which they ran (see `../../README.md`).
