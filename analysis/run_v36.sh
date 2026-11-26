#!/bin/bash
# Recomputation for version 36: the Widom-only model (route kn3_geow) replaces the earlier route; other routes are unchanged.
cd /home/claude/x/v14/c || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
L=logs_v36; mkdir -p $L; : > $L/run.log
run() { name=$1; shift; s=$(date +%s); "$@" > $L/$name.log 2>&1; echo "$name EXIT=$? WALL_S=$(( $(date +%s) - s ))" >> $L/run.log; }
run metrics_c python3 -I metrics_c.py
run proc_c python3 -I proc_c.py
run ext_route python3 -I ext_route.py
run temp_range python3 -I temp_range.py
run pressure_split python3 -I pressure_split.py
run noise_geow python3 -I noise_geow.py
run fit_P python3 -I ext_fit_port.py P uniform free &
run fit_Pb python3 -I ext_fit_port.py Pb biased free &
wait
run fit_Pord python3 -I ext_fit_port.py Pord uniform same &
run fit_Pctl python3 -I ext_fit_port.py Pctl uniform free 3 11 &
wait
run control python3 -I wf/control.py Pctl P
run fie_P python3 -I fit_isotherm_error.py P
echo ALL_V36_DONE >> $L/run.log
