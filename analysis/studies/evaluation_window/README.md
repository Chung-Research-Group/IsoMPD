# Evaluation window and temperature

This study measures how the evaluation window and the temperature extrapolation change the errors of the test MOFs. It gives the errors with and without the pressures at which the largest macrostate is reached. It measures the change of the reference isotherms by the second-order term. It counts the MPDs whose step pressure does not increase, and it gives the errors in three pressure ranges.

## Use in the article

- Main text: Accuracy at 298 K (MPDs whose step pressure does not increase, `results/c3_monotonic.csv`); Temperature Range.
- SI: Temperature Extrapolation (table of the errors without the truncated pressures).

## Scripts

| File | What it does | Former path |
| --- | --- | --- |
| `c1_window.py` | C1: RMSRE on the full evaluation window, and on the pressures at which the largest macrostate holds less than 1% of the probability. The filter uses the reweighted reference MPD, or both the reference and the predicted MPD. | `/home/claude/x/v48/calc_C/c1_window.py` |
| `c2_second_order.py` | C2: change of the reference isotherms of the test MOFs by the second-order term of the temperature extrapolation. | `/home/claude/x/v48/calc_C/c2_second_order.py` |
| `c3_monotonic.py` | C3: finds the MPDs for which P_N = P0 (N + 1)/K(N) (eq 5) does not increase strictly with N. | `/home/claude/x/v48/calc_C/c3_monotonic.py` |
| `c4_ranges.py` | C4: RMSRE of the test MOFs in three pressure ranges of the evaluation window, at 250, 298, and 350 K. | `/home/claude/x/v48/calc_C/c4_ranges.py` |
| `check_independent.py` | Recomputes some numbers of task C without `lib_c.py` and compares them with the CSV files. | `/home/claude/x/v48/calc_C/check_independent.py` |
| `lib_c.py` | Shared functions of the task C scripts. | `/home/claude/x/v48/calc_C/lib_c.py` |
| `make_report.py` | Writes `report.md` (not in this repository) from the CSV files of task C. It does no calculation. | `/home/claude/x/v48/calc_C/make_report.py` |

## Results

| File | Contents | Former path |
| --- | --- | --- |
| `results/c1_affected.csv` | Errors of the MOFs that lose pressures to the 1% filter | `v48/calc_C/c1_affected.csv` |
| `results/c1_by_mof.csv` | RMSRE of each MOF, temperature, and model on the three windows | `v48/calc_C/c1_by_mof.csv` |
| `results/c1_fixed_set.csv` | Medians on fixed sets of MOFs, with and without the filter | `v48/calc_C/c1_fixed_set.csv` |
| `results/c1_sensitivity.csv` | Medians for other thresholds and other minimum numbers of pressures | `v48/calc_C/c1_sensitivity.csv` |
| `results/c1_window.csv` | Medians on the three windows, by gas, temperature, and model | `v48/calc_C/c1_window.csv` |
| `results/c2_second_order.csv` | Change of the reference isotherms by the second-order term, by gas and temperature | `v48/calc_C/c2_second_order.csv` |
| `results/c3_by_mpd.csv` | Each MPD whose step pressure does not increase strictly | `v48/calc_C/c3_by_mpd.csv` |
| `results/c3_monotonic.csv` | Number of these MPDs in each set of reference and predicted MPDs | `v48/calc_C/c3_monotonic.csv` |
| `results/c3_reference_spacing.csv` | Spacing between the kinks of ln K of the reference MPDs | `v48/calc_C/c3_reference_spacing.csv` |
| `results/c3_variants.csv` | Counts for the models of the package and for variants of the nodes | `v48/calc_C/c3_variants.csv` |
| `results/c4_ranges.csv` | Medians in three pressure ranges, by gas, temperature, model, and filter | `v48/calc_C/c4_ranges.csv` |

The scripts read and write absolute paths of the workspace. See [Workspace paths](../../README.md#workspace-paths).
