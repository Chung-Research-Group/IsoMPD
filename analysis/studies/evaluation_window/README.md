# Evaluation window and temperature

Errors over the evaluation window with and without the pressures at which the largest macrostate is reached, the change of the reference isotherms by the second-order term, MPDs whose step pressure does not increase, and errors in three pressure ranges.

Used in: Main text: Temperature Range. SI: Temperature Extrapolation (table of the errors without the truncated pressures).

## Scripts

| File | Content | Ran in the workspace as |
| --- | --- | --- |
| `c1_window.py` | C1: RMSRE of the isotherms of the test MOFs on (a) the full evaluation window, (b) the pressures at which the reweighted reference MPD holds less than 1% of its probability in its largest macrostate, (c) the pressures at which this ... | `/home/claude/x/v48/calc_C/c1_window.py` |
| `c2_second_order.py` | C2: change of the reference isotherms of the test MOFs by the second-order term of the temperature extrapolation. | `/home/claude/x/v48/calc_C/c2_second_order.py` |
| `c3_monotonic.py` | C3: for which MPDs is P_N = P0 (N + 1)/K(N) (eq 5) not strictly increasing with N? D(N) = ln K(N) - ln(N + 1) = ln Pi(N + 1) - ln Pi(N), N = 0 .. | `/home/claude/x/v48/calc_C/c3_monotonic.py` |
| `c4_ranges.py` | C4: RMSRE of the isotherms of the test MOFs restricted to three pressure ranges of the evaluation window, at 250, 298, and 350 K. | `/home/claude/x/v48/calc_C/c4_ranges.py` |
| `check_independent.py` | Independent recomputation of a few numbers of task C without lib_c (plain loops, R.loading and scipy logsumexp), compared with the CSV files. | `/home/claude/x/v48/calc_C/check_independent.py` |
| `lib_c.py` | Shared functions of the task C scripts (calc_C). | `/home/claude/x/v48/calc_C/lib_c.py` |
| `make_report.py` | Writes report.md from the CSV files of task C (no calculation; every number of the report is read from a CSV file of calc_C). | `/home/claude/x/v48/calc_C/make_report.py` |

## Results

| File | Former location |
| --- | --- |
| `results/c1_affected.csv` | `v48/calc_C/c1_affected.csv` |
| `results/c1_by_mof.csv` | `v48/calc_C/c1_by_mof.csv` |
| `results/c1_fixed_set.csv` | `v48/calc_C/c1_fixed_set.csv` |
| `results/c1_sensitivity.csv` | `v48/calc_C/c1_sensitivity.csv` |
| `results/c1_window.csv` | `v48/calc_C/c1_window.csv` |
| `results/c2_second_order.csv` | `v48/calc_C/c2_second_order.csv` |
| `results/c3_by_mpd.csv` | `v48/calc_C/c3_by_mpd.csv` |
| `results/c3_monotonic.csv` | `v48/calc_C/c3_monotonic.csv` |
| `results/c3_reference_spacing.csv` | `v48/calc_C/c3_reference_spacing.csv` |
| `results/c3_variants.csv` | `v48/calc_C/c3_variants.csv` |
| `results/c4_ranges.csv` | `v48/calc_C/c4_ranges.csv` |

The scripts read and write absolute paths of the workspace in which they ran (see `../../README.md`).
