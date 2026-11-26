#!/bin/bash
# Version 89, second stream (one thread): controls recomputed with the inputs from Widom insertions of 10,000 cycles. Status lines in /home/claude/x/v14/c/logs_v89/ctl.log.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
LOG=/home/claude/x/v14/c/logs_v89/ctl.log
run() { d=$1; shift; name=$1; cd $d || exit 1; s=$(date +%s); python3 "$@" > log89_${name%.py}_$(echo "${@:2}" | tr ' /' '__' | cut -c1-40).txt 2>&1; echo "$(basename $d) $* EXIT=$? WALL_S=$(( $(date +%s) - s ))" >> $LOG; }
B=/home/claude/x/v48/calc_B; C=/home/claude/x/v48/calc_C; D=/home/claude/x/v48/calc_D; S=/home/claude/x/v48/calc_S; A=/home/claude/x/v47/calc_A
for f in b1_test.py b1b_alpha.py b2_temperature.py b3_cv.py b3b_tail.py b4_learning.py b5_target.py b5b_target_cv.py b6_coefficients.py b6_verify.py b7_extended.py; do run $B $f; done
echo CALC_B_DONE >> $LOG
for f in c1_window.py c2_second_order.py c3_monotonic.py c4_ranges.py check_independent.py; do run $C $f; done
echo CALC_C_DONE >> $LOG
run $D d1_reproduce.py
for p in A B C; do run $D d234_variants.py $p; done
run $D d4_perm_check.py
run $D d5_cv.py 0 1 2 3 4
run $D d5_pressure.py
echo CALC_D_PART_DONE >> $LOG
run /home/claude/x/v89/calc_A89 cv_folds89.py
echo CALC_A_CV_DONE >> $LOG
