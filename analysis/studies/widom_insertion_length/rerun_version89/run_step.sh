#!/bin/bash
# Recomputation for version 89 (inputs from Widom insertions of 10,000 cycles). Usage: run_step.sh <name> <command ...>; log in logs_v89/<name>.log, status line in logs_v89/run.log.
# One thread per step: a second stream of control calculations (run_ctl.sh) runs at the same time on the other core of this two-core machine.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /home/claude/x/v14/c || exit 1; L=logs_v89; name=$1; shift; s=$(date +%s); "$@" > $L/$name.log 2>&1; echo "$name EXIT=$? WALL_S=$(( $(date +%s) - s ))" >> $L/run.log
