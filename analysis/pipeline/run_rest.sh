#!/bin/bash
# Recomputation after the removal of the Br structures and with the saturation energies as inputs (22 Nov 2026). Runs after the cross-validation and the retraining of the networks.
cd /home/claude/x/v14/c || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
L=logs_v35; mkdir -p $L
run() { name=$1; shift; s=$(date +%s); "$@" > $L/$name.log 2>&1; echo "$name EXIT=$? WALL_S=$(( $(date +%s) - s ))" >> $L/run_rest.log; }
until grep -q "^total" ext_cv/run2_cv.log; do sleep 10; done; echo "CV done" >> $L/run_rest.log
run ext_ablation python3 -I ext_ablation.py
run temp_range python3 -I temp_range.py
run var_model python3 -I var_model.py
run transfer_gas python3 -I transfer_gas.py
run cost_c python3 -I cost_c.py
run learning_curve python3 -I learning_curve.py
run learning_cost python3 -I learning_cost.py
run domain_distance python3 -I domain_distance.py
until grep -q ALL_DONE retrain/logs/run_all.log; do sleep 10; done; echo "retraining done" >> $L/run_rest.log
run metrics_c python3 -I metrics_c.py
run proc_c python3 -I proc_c.py
run ext_route python3 -I ext_route.py
run ext_ablation2 python3 -I ext_ablation.py
run sparse_scan python3 -I sparse_scan.py
run pressure_split python3 -I pressure_split.py
run mpd_error python3 -I mpd_error.py
run closures python3 -I closures.py
run truncation python3 -I truncation.py
run noise_geow python3 -I noise_geow.py
run fit_P python3 -I ext_fit_port.py P uniform free
run fit_Pb python3 -I ext_fit_port.py Pb biased free
run fit_Pctl python3 -I ext_fit_port.py Pctl uniform free 3 11
run fit_Pord python3 -I ext_fit_port.py Pord uniform same
run control python3 -I wf/control.py Pctl P
run fit_Px python3 -I ext_fit_port_x.py Px uniform free
run fie_P python3 -I fit_isotherm_error.py P
run fie_Px python3 -I fit_isotherm_error.py Px
echo ALL_REST_DONE >> $L/run_rest.log
