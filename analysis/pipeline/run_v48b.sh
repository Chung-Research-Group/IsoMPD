#!/bin/bash
# Version 48, first lane restarted: ext_route.py needs the summary written by metrics_c.py. The cross-validation and the learning curve run in the lane started by run_v48.sh.
cd /home/claude/x/v14/c || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
L=logs_v48; : > $L/runb.log
run() { name=$1; shift; s=$(date +%s); "$@" > $L/$name.log 2>&1; echo "$name EXIT=$? WALL_S=$(( $(date +%s) - s ))" >> $L/runb.log; }
until grep -q ALL_DONE retrain/logs/run_all.log; do sleep 10; done; echo RETRAIN_DONE >> $L/runb.log
run metrics_c python3 -I metrics_c.py
run proc_c python3 -I proc_c.py
run ext_route python3 -I ext_route.py
until grep -q LANE2_CV_DONE $L/run.log; do sleep 10; done
run ext_ablation python3 -I ext_ablation.py
run temp_range python3 -I temp_range.py
run var_model python3 -I var_model.py
run temp_range2 python3 -I temp_range.py
run energy_nodes python3 -I energy_nodes_error.py
run transfer_gas python3 -I transfer_gas.py
run pressure_split python3 -I pressure_split.py
run mpd_error python3 -I mpd_error.py
run closures python3 -I closures.py
run noise_geow python3 -I noise_geow.py
run langmuir_capacity python3 -I langmuir_capacity.py
run mean_shape python3 -I /home/claude/x/v36/mean_shape.py
run domain_distance python3 -I domain_distance.py
run check_referee python3 -I /home/claude/x/v37/check_referee.py
run sat_models_test python3 -I /home/claude/x/v37/sat_models_test.py
run r2_surface python3 -I /home/claude/x/v37/r2_surface.py
echo LANE1A_DONE >> $L/runb.log
until grep -q LANE2_DONE $L/run.log; do sleep 10; done
run learning_cost python3 -I learning_cost.py
run fit_P python3 -I ext_fit_port.py P uniform free &
run fit_Pb python3 -I ext_fit_port.py Pb biased free &
wait
run fit_Pord python3 -I ext_fit_port.py Pord uniform same &
run fit_Px python3 -I ext_fit_port_x.py Px uniform free &
wait
run fit_Pxb python3 -I ext_fit_port_x.py Pxb biased free &
run fit_Pctl python3 -I ext_fit_port.py Pctl uniform free 3 11 &
wait
run control python3 -I wf/control.py Pctl P
run fie_P python3 -I fit_isotherm_error.py P
run fie_Px python3 -I fit_isotherm_error.py Px
run si_extra python3 -I si/si_extra.py
echo ALL_V48_DONE >> $L/runb.log
