# Computational cost

CPU times of the delivered runs, the relative speed of the processor classes, the cost of the inputs with the short Widom insertions, and the cost ratios for larger databases. The measured cost of GCMC for the 20 test MOFs is computed by `../../pipeline/gcmc20_cost.py` from `results/item10_gcmc_timing_by_mof.csv`. All 1,440 GCMC runs used the nodes SG01 to SG10 (`results/item13_node_hardware_complete.csv`).

Used in: Main text: Computational Cost. SI: Computational Cost.

## Scripts

| File | Content | Ran in the workspace as |
| --- | --- | --- |
| `cost10k.py` | Version 88: the cost of the inputs is that of Widom insertions of 10,000 cycles (three gases in one simulation, measured for the 2,064 MOFs on 25 Nov) plus the saturation simulations. | `/home/claude/x/v88/work/cost10k.py` |
| `cpu_check.py` | Delivery of 25 Nov: CPU time and hostname of each run (2,064 MOFs). | `/home/claude/x/v87/work/cpu_check.py` |
| `node_speed.py` | Relative speed of the processor classes from the TMMC states: for three consecutive macrostates (N-d, N, N+d) of one MOF and gas, with the outer two on processor class A and the middle one on class B, ln[t(N)] - mean(ln[t(N-d)], ... | `/home/claude/x/v87/work/node_speed.py` |

## Results

| File | Former location |
| --- | --- |
| `results/cost_extra.csv` | `tables/v59/cost_extra.csv` |
| `results/item10_gcmc_timing_by_mof.csv` | `/home/claude/thong_1201/item10_gcmc_timing_by_mof.csv` (delivered on 1 Dec 2026): CPU time of GCMC at eight pressures and three temperatures and of the inputs, for each of the 20 test MOFs |
| `results/item13_node_hardware_complete.csv` | `/home/claude/thong_1201/item13_node_hardware_complete.csv` (delivered on 1 Dec 2026): processors of the 16 nodes |

The scripts read and write absolute paths of the workspace in which they ran (see `../../README.md`).
