#!/bin/sh
# Post-pipeline chain for the stair-ascent trial: waits for run_pipeline_stairsup.py, then states fix -> EMG validation -> (viewer export + mesh binding || trunk SO)
# -> SO summary -> card data -> synthetic upper body -> motion merge -> regenerate the other viewers from the patched template -> cards.
set -e
cd /home/user/gait-card
S=/tmp/claude-0/s/229636618750/scratchpad
while pgrep -f run_pipeline_stairsup.py > /dev/null; do sleep 10; done
grep -q "ALL DONE" $S/pipeline_stairsup.out || { echo "pipeline did not finish cleanly"; exit 1; }
echo "== fix states $(date +%T)"; python3 trunk/fix_states.py rajagopal_sim/CMC/stairsup/results/cmc_states.sto rajagopal_sim/CMC/stairsup/results/cmc_states_fixed.sto
echo "== validate $(date +%T)"; python3 emg/validate_emg_cmc2.py stairsup > $S/validate_stairsup.out 2>&1; tail -1 $S/validate_stairsup.out
echo "== viewer build (background) $(date +%T)"; (sh trunk/build_stairsup_viewer.sh > $S/viewer_stairsup_build.out 2>&1) &
VPID=$!
echo "== trunk SO $(date +%T)"; python3 trunk/transplant_trunk.py stairsup > $S/so_stairsup.out 2>&1; tail -2 $S/so_stairsup.out
echo "== SO summary $(date +%T)"; python3 trunk/so_summary.py stairsup > $S/so_summary_stairsup.out 2>&1; tail -3 $S/so_summary_stairsup.out
echo "== card data $(date +%T)"; python3 build_card_data.py stairsup > $S/card_data_stairsup.out 2>&1; tail -2 $S/card_data_stairsup.out
wait $VPID; echo "== viewer build finished $(date +%T)"; grep -c "==" $S/viewer_stairsup_build.out
echo "== synthetic upper body $(date +%T)"; python3 stairs_up/synth_upper_up.py > $S/synth_stairsup.out 2>&1; tail -2 $S/synth_stairsup.out
echo "== merge motion $(date +%T)"; python3 trunk/merge_motion.py stairsup
for t in run stairs stairs2; do python3 trunk/merge_motion.py $t | tail -1; done
echo "== cards $(date +%T)"; python3 build_cards.py > $S/build_cards.out 2>&1; tail -6 $S/build_cards.out
echo "CHAIN DONE $(date +%T)"
