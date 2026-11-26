#!/bin/bash
# Wait for the retraining, rerun metrics and process metrics, redraw the figures and tables, then write the flag for the SI.
cd /home/claude/x/v14/c || exit 1
until grep -q ALL_DONE retrain/logs/run_all.log; do sleep 15; done
OMP_NUM_THREADS=1 python3 -I metrics_c.py > metrics_c.log 2>&1 || { echo METRICS_FAILED >> metrics_c.log; exit 1; }
OMP_NUM_THREADS=1 python3 -I proc_c.py > proc_c.log 2>&1 || { echo PROC_FAILED >> proc_c.log; exit 1; }
python3 -I make_tables.py > make_tables.log 2>&1
for f in fig_route fig_benchmark fig_accuracy fig_temperature fig_process fig_cost; do OMP_NUM_THREADS=1 python3 -I figs/$f.py > figs/$f.log 2>&1 || echo "FIG_FAILED $f" >> finalize.log; done
date > tables/METRICS_FINAL; echo FINAL_DONE >> finalize.log
