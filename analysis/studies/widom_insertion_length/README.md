# Length of the Widom insertions

Models with the inputs from Widom insertions of 10,000 cycles (the models of the article) against those with 100,000 cycles, the check of the delivered short insertions, and the drivers of the recomputation of version 89 with the short insertions.

Used in: SI: Length of the Widom Insertions (table of the models with inputs from 10,000 and 100,000 cycles).

## Scripts

| File | Content | Ran in the workspace as |
| --- | --- | --- |
| `README_item3.txt` | Item 3: 206 MOFs, three gases (CO2, CH4, N2), 298 K, 10000 production cycles. | `/home/claude/x/v64/work/README_item3.txt` |
| `rerun_version89/post_ctl.sh` | Version 89: copies the recomputed control tables into the directories that the generators read (tables/v48, tables/v59, tables/v64). | `/home/claude/x/v89/work/post_ctl.sh` |
| `rerun_version89/run_ctl.sh` | Version 89, second stream (one thread): controls recomputed with the inputs from Widom insertions of 10,000 cycles. | `/home/claude/x/v89/work/run_ctl.sh` |
| `rerun_version89/run_ctl2.sh` | Version 89, second stream, part 2 (one thread). | `/home/claude/x/v89/work/run_ctl2.sh` |
| `rerun_version89/run_ctl2b.sh` | Version 89, second stream, part 2 (without the isotherm-target control and the pilot, which run in run_ctl3.sh) (one thread). | `/home/claude/x/v89/work/run_ctl2b.sh` |
| `rerun_version89/run_ctl3.sh` | Version 89, third stream (one thread). | `/home/claude/x/v89/work/run_ctl3.sh` |
| `rerun_version89/run_rest.sh` | Version 89: rest of the chain of run_v48b.sh, sequential, after the cross-validation (ext_cv/run2_cv.py) has finished. | `/home/claude/x/v89/work/run_rest.sh` |
| `rerun_version89/run_step.sh` | Recomputation for version 89 (inputs from Widom insertions of 10,000 cycles). | `/home/claude/x/v89/work/run_step.sh` |
| `retrain10k.py` | K(x) and extended K(x) models with the Widom inputs (K(0), U_W) of all MOFs from insertions of 10,000 cycles, against the same models with the inputs of 100,000 cycles. | `/home/claude/x/v87/work/retrain10k.py` |
| `short_widom.py` | Item 3: the models with the Henry coefficient and the Widom energy from short insertions (10,000 cycles, three gases in one run) for the 201 test MOFs. | `/home/claude/x/v64/work/short_widom.py` |
| `swap_widom.py` | Version 89 (rebasing): the Widom inputs of the data root become those of the insertions with 10,000 cycles. | `/home/claude/x/v88/work/swap_widom.py` |
| `verify_s20.py` | Version 89: Table S20 (models with inputs from 10,000 and from 100,000 Widom cycles) recomputed from the pipeline outputs of the two states (new: current tables; old: x/v88/backup_state and x/v89/backup). | `/home/claude/x/v89/work/verify_s20.py` |
| `widom_check.py` | Delivery of 25 Nov: Widom insertions of 10,000 cycles (three gases in one run, 298 K) for the 2,064 MOFs. | `/home/claude/x/v87/work/widom_check.py` |

## Results

| File | Former location |
| --- | --- |
| `results/retrain10k_CH4.csv` | `v87/work/retrain10k_CH4.csv` |
| `results/retrain10k_CO2.csv` | `v87/work/retrain10k_CO2.csv` |
| `results/retrain10k_N2.csv` | `v87/work/retrain10k_N2.csv` |
| `results/s20_from_pipeline.csv` | `tables/v89/s20_from_pipeline.csv` |
| `results/short_widom.csv` | `tables/v64/short_widom.csv` |
| `results/short_widom_by_mof.csv` | `tables/v64/short_widom_by_mof.csv` |
| `results/widom_KH_10000.csv` | `v89/work/widom_KH_10000.csv` |

The scripts read and write absolute paths of the workspace in which they ran (see `../../README.md`).
