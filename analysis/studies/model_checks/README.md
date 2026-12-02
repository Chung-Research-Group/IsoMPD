# Checks of the model

This study checks the K(x) model. It tests the dependence of the predicted isotherm on the supercell. It computes R2 over the (P, T) surface, for comparison with models that report R2. It compares the predicted and the reference MPDs. It also checks independently the values of the extended K(x) model in the main text.

## Use in the article

- SI: Representation and Models.
- SI: Errors of the Predicted MPDs (figure of the MPD parity).

## Scripts

| File | What it does | Former path |
| --- | --- | --- |
| `check_referee.py` | Version 37: supercell dependence of the predicted isotherm, and errors of the test MOFs whose pore-limiting diameter is below the kinetic diameter of the gas. | `/home/claude/x/v37/check_referee.py` |
| `r2_surface.py` | R2 of the total loading over the (P, T) surface of the test MOFs, for comparison with models that report R2 (for example SorbIIT). | `/home/claude/x/v37/r2_surface.py` |
| `verify_A.py` | Independent check of the values of the extended K(x) model that version 95 added to the main text, with the package and the per-MOF results. | `/home/claude/x/v97/work/verify_A.py` |

## Results

| File | Contents | Former path |
| --- | --- | --- |
| `results/mpd_parity.csv` | Agreement of the predicted and the reference ln Π of the test MOFs, by gas. [`pipeline/figs/fig_mpd_si.py`](../../pipeline/figs/fig_mpd_si.py) writes this file. | `tables/v89/mpd_parity.csv` |

The scripts read and write absolute paths of the workspace. See [Workspace paths](../../README.md#workspace-paths).
