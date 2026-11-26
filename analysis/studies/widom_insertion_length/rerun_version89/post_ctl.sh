#!/bin/bash
# Version 89: copies the recomputed control tables into the directories that the generators read (tables/v48, tables/v59, tables/v64). Run after CALC_D_DONE, CALC_S_DONE, GCMC_DONE, ISO_DONE.
T=/home/claude/x/v14/c/tables; set -e
for f in b1_test.csv b2_temperature.csv b3_cv.csv b3_cv_tail.csv b4_learning.csv b5_target.csv b5_target_cv.csv b6_coefficients_CH4.csv b6_coefficients_CO2.csv b6_coefficients_N2.csv; do cp -p /home/claude/x/v48/calc_B/$f $T/v48/; done
for f in c1_window.csv c2_second_order.csv c3_monotonic.csv c4_ranges.csv; do cp -p /home/claude/x/v48/calc_C/$f $T/v48/; done
for f in d5_cv.csv d5_pressure_test.csv d_results.csv; do cp -p /home/claude/x/v48/calc_D/$f $T/v48/; done
for f in s2_by_mof.csv s2_counts.csv s2_cv_folds.csv s2_random_sets.csv s2_subsets.csv s2_training_sets.csv s3_cv_models.csv; do cp -p /home/claude/x/v48/calc_S/$f $T/v48/; done
cp -p /home/claude/x/v59/calc_iso/iso_control.csv $T/v59/
cp -p /home/claude/x/v89/out_gcmc/gcmc20_by_case.csv /home/claude/x/v89/out_gcmc/gcmc20_summary.csv $T/v64/
ls -l --time-style=+%H:%M $T/v48 | awk 'NR>1{print $6, $7}' | tr '\n' ' '
