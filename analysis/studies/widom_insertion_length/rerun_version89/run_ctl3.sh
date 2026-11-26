#!/bin/bash
# Version 89, third stream (one thread). Starts when the main chain has written PART2_DONE. Status lines in /home/claude/x/v14/c/logs_v89/ctl.log.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
LOG=/home/claude/x/v14/c/logs_v89/ctl.log; RL=/home/claude/x/v14/c/logs_v89/run.log
run() { d=$1; shift; name=$(basename $1); cd $d || exit 1; s=$(date +%s); python3 "$@" > log89_${name%.py}_$(echo "${@:2}" | tr ' /' '__' | rev | cut -c1-30 | rev).txt 2>&1; echo "$(basename $d) $* EXIT=$? WALL_S=$(( $(date +%s) - s ))" >> $LOG; }
while ! grep -q PART2_DONE $RL; do sleep 10; done
run /home/claude/x/v59/calc_iso iso_control.py
echo ISO_DONE >> $LOG
run /home/claude/x/v89/out_pilot /home/claude/x/v75/work/pilot_extra_input.py
run /home/claude/x/v89/out_pilot /home/claude/x/v75/work/pilot_step1.py
echo PILOT_DONE >> $LOG
