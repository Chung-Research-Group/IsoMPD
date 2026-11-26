#!/bin/bash
# Version 89, second stream, part 2 (one thread). Starts when run_ctl.sh has written CALC_A_CV_DONE. Status lines in /home/claude/x/v14/c/logs_v89/ctl.log.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
LOG=/home/claude/x/v14/c/logs_v89/ctl.log; RL=/home/claude/x/v14/c/logs_v89/run.log
run() { d=$1; shift; name=$(basename $1); cd $d || exit 1; s=$(date +%s); python3 "$@" > log89_${name%.py}_$(echo "${@:2}" | tr ' /' '__' | rev | cut -c1-30 | rev).txt 2>&1; echo "$(basename $d) $* EXIT=$? WALL_S=$(( $(date +%s) - s ))" >> $LOG; }
while ! grep -q CALC_A_CV_DONE $LOG; do sleep 10; done
S=/home/claude/x/v48/calc_S; D=/home/claude/x/v48/calc_D; T=/home/claude/x/v64/item1_zip/item1_GCMC_results.csv; G=/home/claude/x/v89/out_gcmc
run $S s2_clusters.py
run $S s3_cv_more.py
echo CALC_S_DONE >> $LOG
run $G /home/claude/x/v64/work/gcmc20.py $T $G
run $G /home/claude/x/v70/work/g1.py $T $G/g1_summary.csv
run $G /home/claude/x/v72/work/g1_ext.py $T
echo GCMC_DONE >> $LOG
run /home/claude/x/v59/calc_iso iso_control.py
echo ISO_DONE >> $LOG
while ! grep -q "^widom_only_cv EXIT" $RL; do sleep 10; done
run $D d5_cv.py agg
run $D d_assemble.py
echo CALC_D_DONE >> $LOG
run /home/claude/x/v89/out_pilot /home/claude/x/v75/work/pilot_extra_input.py
run /home/claude/x/v89/out_pilot /home/claude/x/v75/work/pilot_step1.py
echo PILOT_DONE >> $LOG
