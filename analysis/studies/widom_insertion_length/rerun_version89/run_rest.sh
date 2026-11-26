#!/bin/bash
# Version 89: rest of the chain of run_v48b.sh, sequential, after the cross-validation (ext_cv/run2_cv.py) has finished.
R=/home/claude/x/v88/work/run_step.sh; cd /home/claude/x/v14/c
while pgrep -f "ext_cv/run2_cv.py" > /dev/null; do sleep 10; done
$R ext_ablation python3 -I ext_ablation.py
$R temp_range python3 -I temp_range.py
$R var_model python3 -I var_model.py
$R temp_range2 python3 -I temp_range.py
$R energy_nodes python3 -I energy_nodes_error.py
$R transfer_gas python3 -I transfer_gas.py
$R pressure_split python3 -I pressure_split.py
$R mpd_error python3 -I mpd_error.py
$R closures python3 -I closures.py
$R noise_geow python3 -I noise_geow.py
$R langmuir_capacity python3 -I langmuir_capacity.py
$R mean_shape python3 -I /home/claude/x/v36/mean_shape.py
$R domain_distance python3 -I domain_distance.py
$R check_referee python3 -I /home/claude/x/v37/check_referee.py
$R sat_models_test python3 -I /home/claude/x/v37/sat_models_test.py
$R r2_surface python3 -I /home/claude/x/v37/r2_surface.py
echo PART1_DONE >> logs_v89/run.log
$R learning_curve python3 -I learning_curve.py
$R learning_cost python3 -I learning_cost.py
$R fit_P python3 -I ext_fit_port.py P uniform free
$R fit_Pb python3 -I ext_fit_port.py Pb biased free
$R fit_Pord python3 -I ext_fit_port.py Pord uniform same
$R fit_Px python3 -I ext_fit_port_x.py Px uniform free
$R fit_Pxb python3 -I ext_fit_port_x.py Pxb biased free
$R fit_Pctl python3 -I ext_fit_port.py Pctl uniform free 3 11
$R control python3 -I wf/control.py Pctl P
$R fie_P python3 -I fit_isotherm_error.py P
$R fie_Px python3 -I fit_isotherm_error.py Px
$R si_extra python3 -I si/si_extra.py
$R widom_only_cv python3 -I /home/claude/x/v37/widom_only_cv.py
$R si_target_learner python3 -I si/si_target_learner.py
echo PART2_DONE >> logs_v89/run.log
