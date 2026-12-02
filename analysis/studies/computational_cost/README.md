# Computational cost

This study gives the CPU times of the delivered runs and the relative speed of the processor classes. It gives the cost of the inputs with the short Widom insertions and the cost ratios for larger databases. [`pipeline/gcmc20_cost.py`](../../pipeline/gcmc20_cost.py) computes the measured cost of GCMC for the 20 test MOFs from `results/item10_gcmc_timing_by_mof.csv`. All 1,440 GCMC runs used the nodes SG01 to SG10 (`results/item13_node_hardware_complete.csv`).

## Use in the article

- Main text: Computational Cost.
- SI: Computational Cost.

## Scripts

| File | What it does | Former path |
| --- | --- | --- |
| `cost10k.py` | Version 88: rewrites the cost tables. The inputs are Widom insertions of 10,000 cycles (measured for the 2,064 MOFs on 25 Nov) plus the saturation simulations. | `/home/claude/x/v88/work/cost10k.py` |
| `cpu_check.py` | Delivery of 25 Nov: CPU time and host of each run (2,064 MOFs). Costs per MOF by calculation type, and a comparison of the node classes. | `/home/claude/x/v87/work/cpu_check.py` |
| `node_speed.py` | Relative speed of the processor classes from consecutive TMMC macrostates that ran on different classes, and the costs per MOF with and without this normalization. | `/home/claude/x/v87/work/node_speed.py` |

## Results

| File | Contents | Former path |
| --- | --- | --- |
| `results/cost_extra.csv` | Mean, median, and quartiles of the TMMC and input costs per MOF, cost ratios for larger databases, and the cost of the training set | `tables/v59/cost_extra.csv` |
| `results/item10_gcmc_timing_by_mof.csv` | Delivered on 1 Dec 2026. CPU time of GCMC at eight pressures and three temperatures, and of the inputs, for each of the 20 test MOFs | `/home/claude/thong_1201/item10_gcmc_timing_by_mof.csv` |
| `results/item13_node_hardware_complete.csv` | Delivered on 1 Dec 2026. Processors of the 16 nodes | `/home/claude/thong_1201/item13_node_hardware_complete.csv` |

The scripts read and write absolute paths of the workspace. See [Workspace paths](../../README.md#workspace-paths).
