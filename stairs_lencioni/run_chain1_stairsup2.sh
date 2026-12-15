#!/bin/sh
# Ascent II (Lencioni StepUp, key stairsup2): left GRF reconstruction -> RRA x3 / force scaling / CMC / ID pipeline (foreground; ~20-30 min)
set -e
cd /home/user/gait-card
S=/tmp/claude-0/s/229636618750/scratchpad
echo "== left GRF $(date +%T)"; python3 stairs_lencioni/reconstruct_left_grf_up.py > $S/leftgrf_stairsup2.out 2>&1; grep -v "^\[" $S/leftgrf_stairsup2.out | tail -3 | cut -c1-600
echo "== pipeline start $(date +%T)"; cd rajagopal_sim && python3 run_pipeline_stairsup2.py > $S/pipeline_stairsup2.out 2>&1; tail -2 $S/pipeline_stairsup2.out
echo "CHAIN1 DONE $(date +%T)"
