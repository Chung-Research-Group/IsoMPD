# GCMC of the benchmark MOFs

Corrected GCMC isotherms of N2 in ZIF-9 and UiO-66 at 298 K (framework charges read from the CIF) and the benchmark comparison file that includes them.

Used in: SI: Comparison with GCMC (four benchmark MOFs).

## Scripts

| File | Content | Ran in the workspace as |
| --- | --- | --- |
| `README_uio66_rerun.txt` | UiO-66 N2 298 K GCMC rerun | `/home/claude/x/v63/work/README.txt` |
| `make_bench_json.py` | Benchmark comparison data of version 63: validation_comparisons.json with the GCMC loadings of N2 at 298 K in ZIF-9 (runs of 22 Nov 2026) and in UiO-66 (runs sent on 23 Nov 2026) replaced by the runs with framework charges from the CIF. | `/home/claude/x/v63/work/make_bench_json.py` |
| `parse_raspa.py` | Reads the RASPA 2 outputs of the corrected GCMC runs (ZIF-9, N2, 298 K): version, cycles, largest framework charge, pressure, and the average absolute loading in mol/kg with its error. | `/home/claude/x/v49/work/parse_raspa.py` |
| `uio66_check.py` | Check the rerun of the GCMC isotherm of N2 in UiO-66 at 298 K against its table and report the settings (data only). | `/home/claude/x/v63/work/uio66_check.py` |
| `zif9_check.py` | Effect of the corrected GCMC isotherm of N2 in ZIF-9 at 298 K (framework charges on) on the comparison of the reference MPD with GCMC. | `/home/claude/x/v49/work/zif9_check.py` |

## Results

| File | Former location |
| --- | --- |
| `results/UiO66_N2_298K_GCMC_corrected.csv` | `v63/work/UiO66_N2_298K_GCMC_corrected.csv` |
| `results/zif9_n2_298_corrected.csv` | `v49/work/zif9_n2_298_corrected.csv` |

The scripts read and write absolute paths of the workspace in which they ran (see `../../README.md`).
