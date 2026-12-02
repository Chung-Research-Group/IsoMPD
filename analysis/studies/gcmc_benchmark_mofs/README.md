# GCMC of the benchmark MOFs

This study corrects the GCMC isotherms of N2 in ZIF-9 and UiO-66 at 298 K. The corrected runs read the framework charges from the CIF. `make_bench_json.py` writes the benchmark comparison file with these runs. Here, this file is [`pipeline/data_v49/gcmc_validation/validation_comparisons.json`](../../pipeline/data_v49/gcmc_validation/validation_comparisons.json).

## Use in the article

- SI: Comparison with GCMC (four benchmark MOFs).

## Scripts

| File | What it does | Former path |
| --- | --- | --- |
| `make_bench_json.py` | Version 63: `validation_comparisons.json` with the corrected N2 loadings at 298 K: ZIF-9 (runs of 22 Nov 2026), UiO-66 (runs sent on 23 Nov 2026). | `/home/claude/x/v63/work/make_bench_json.py` |
| `parse_raspa.py` | Reads the RASPA 2 outputs of the corrected runs (ZIF-9, N2, 298 K) and compares them with the table of the student. | `/home/claude/x/v49/work/parse_raspa.py` |
| `uio66_check.py` | Checks the rerun of N2 in UiO-66 at 298 K against its table and reports the settings (data only). | `/home/claude/x/v63/work/uio66_check.py` |
| `zif9_check.py` | Effect of the corrected N2 isotherm of ZIF-9 at 298 K (framework charges on) on the comparison of the reference MPD with GCMC. | `/home/claude/x/v49/work/zif9_check.py` |

## Delivery note

| File | Contents | Former path |
| --- | --- | --- |
| `README_uio66_rerun.txt` | Note of the GCMC rerun of N2 in UiO-66 at 298 K | `/home/claude/x/v63/uio66_zip/README.txt` |

## Results

| File | Contents | Former path |
| --- | --- | --- |
| `results/UiO66_N2_298K_GCMC_corrected.csv` | Corrected GCMC isotherm of N2 in UiO-66 at 298 K: 22 pressures, absolute uptake, and RASPA uncertainty | `v63/uio66_zip/UiO66_N2_298K_GCMC_corrected.csv` |
| `results/zif9_n2_298_corrected.csv` | Earlier and corrected GCMC isotherms of N2 in ZIF-9 at 298 K, with the loading of the reference MPD | `v49/work/zif9_n2_298_corrected.csv` |

The scripts read and write absolute paths of the workspace. See [Workspace paths](../../README.md#workspace-paths).
