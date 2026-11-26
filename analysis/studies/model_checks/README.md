# Checks of the model

Dependence of the predicted isotherm on the supercell, R2 over the (P, T) surface for comparison with models that report R2, the parity of predicted and reference MPDs, and an independent check of the values of the extended K(x) model in the main text.

Used in: SI: Representation and Models, Errors of the Predicted MPDs (Figure of the MPD parity). Model card of the package (cell-size test).

## Scripts

| File | Content | Ran in the workspace as |
| --- | --- | --- |
| `check_referee.py` | Checks of the K(x) model (version 37, inputs per mass of the simulation cell): (A) dependence of the predicted isotherm on the supercell, for the K(x) model and for a K(x) regression with the inputs per simulation cell (the model of the ... | `/home/claude/x/v37/check_referee.py` |
| `r2_surface.py` | R2 of the total loading over the (P, T) surface for the test MOFs, for a comparison of metrics with models that report R2 (for example SorbIIT, J. | `/home/claude/x/v37/r2_surface.py` |
| `verify_A.py` | Independent check of the values of the extended K(x) model that version 95 added to the main text ([A] marks of the review copy). | `/home/claude/x/v98/work/verify_A.py` |

## Results

| File | Former location |
| --- | --- |
| `results/mpd_parity.csv` | `tables/v89/mpd_parity.csv` |

The scripts read and write absolute paths of the workspace in which they ran (see `../../README.md`).
