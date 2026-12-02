# Length of the Widom insertions

This study compares the models with inputs from Widom insertions of 10,000 cycles (the models of the article) and of 100,000 cycles. It checks the delivered short insertions. The folder `rerun_version89/` holds the drivers of the recomputation of version 89 with the short insertions.

## Use in the article

- SI: Length of the Widom Insertions (table of the models with inputs from 10,000 and 100,000 cycles).

## Scripts

| File | What it does | Former path |
| --- | --- | --- |
| `retrain10k.py` | K(x) and extended K(x) models with the Widom inputs (K(0), U_W) of all MOFs from 10,000 cycles, against the same models with 100,000 cycles. | `/home/claude/x/v87/work/retrain10k.py` |
| `short_widom.py` | Item 3: the models of the article with the Henry coefficient and the Widom energy from short insertions (10,000 cycles) for the 201 test MOFs. | `/home/claude/x/v64/work/short_widom.py` |
| `swap_widom.py` | Version 89: replaces the Widom inputs of the data root with those of the insertions of 10,000 cycles. The long values stay in the same files. | `/home/claude/x/v88/work/swap_widom.py` |
| `verify_s20.py` | Version 89: recomputes Table S14 of the article, Section S5.7 (models with inputs from 10,000 and from 100,000 Widom cycles; the file name keeps the former table number S20) from the pipeline outputs of the two states. | `/home/claude/x/v89/work/verify_s20.py` |
| `widom_check.py` | Delivery of 25 Nov: checks the Widom insertions of 10,000 cycles (three gases in one run, 298 K) for the 2,064 MOFs. | `/home/claude/x/v87/work/widom_check.py` |
| `rerun_version89/post_ctl.sh` | Version 89: copies the recomputed control tables into the folders that the generators read (`tables/v48`, `tables/v59`, `tables/v64`). | `/home/claude/x/v89/work/post_ctl.sh` |
| `rerun_version89/run_ctl.sh` | Version 89, second stream (one thread): recomputes the controls with the inputs from Widom insertions of 10,000 cycles. | `/home/claude/x/v89/work/run_ctl.sh` |
| `rerun_version89/run_ctl2.sh` | Version 89, second stream, part 2 (one thread). | `/home/claude/x/v89/work/run_ctl2.sh` |
| `rerun_version89/run_ctl2b.sh` | Version 89, second stream, part 2 (one thread), without the isotherm-target control and the pilot, which run in `run_ctl3.sh`. | `/home/claude/x/v89/work/run_ctl2b.sh` |
| `rerun_version89/run_ctl3.sh` | Version 89, third stream (one thread). | `/home/claude/x/v89/work/run_ctl3.sh` |
| `rerun_version89/run_rest.sh` | Version 89: rest of the chain of `run_v48b.sh`, in sequence, after the cross-validation (`ext_cv/run2_cv.py`). | `/home/claude/x/v88/work/run_rest.sh` |
| `rerun_version89/run_step.sh` | Recomputation for version 89 (inputs from Widom insertions of 10,000 cycles): runs one step and writes its log. | `/home/claude/x/v88/work/run_step.sh` |

## Delivery note

| File | Contents | Former path |
| --- | --- | --- |
| `README_item3.txt` | Note of Item 3: 206 MOFs, three gases (CO2, CH4, N2), 298 K, 10,000 production cycles | `/home/claude/x/v64/item3_zip/README.txt` |

## Results

| File | Contents | Former path |
| --- | --- | --- |
| `results/retrain10k_CH4.csv` | Medians of the models with inputs from 10,000 and 100,000 cycles, cross-validation and test set, CH4 | `v87/work/retrain10k_CH4.csv` |
| `results/retrain10k_CO2.csv` | The same, CO2 | `v87/work/retrain10k_CO2.csv` |
| `results/retrain10k_N2.csv` | The same, N2 | `v87/work/retrain10k_N2.csv` |
| `results/s20_from_pipeline.csv` | Medians with inputs from 10,000 and 100,000 cycles, and their paired differences (`verify_s20.py`) | `tables/v89/s20_from_pipeline.csv` |
| `results/short_widom.csv` | Test-set medians with the short insertions as inputs (Item 3) | `tables/v64/short_widom.csv` |
| `results/short_widom_by_mof.csv` | The same for each test MOF (Item 3) | `tables/v64/short_widom_by_mof.csv` |
| `results/widom_KH_10000.csv` | Henry coefficient of each MOF and gas from the insertions of 10,000 cycles | `v88/work/widom_KH_10000.csv` |

The scripts read and write absolute paths of the workspace. See [Workspace paths](../../README.md#workspace-paths).
