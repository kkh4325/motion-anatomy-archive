#!/bin/sh
# Post-CMC chain for the Lencioni step-ascent trial (key stairsup2): states fix -> EMG validation -> (viewer export + mesh binding || trunk SO)
# -> SO summary -> card data -> motion merge -> cards. Run after rajagopal_sim/run_pipeline_stairsup2.py (or rerun_cmc_stairsup2.py) wrote
# rajagopal_sim/CMC/stairsup2/results/cmc_Actuation_force.sto. No synthetic upper body (trunk/arms are measured).
set -e
cd /home/user/gait-card
S=/tmp/claude-0/s/229636618750/scratchpad
test -f rajagopal_sim/CMC/stairsup2/results/cmc_Actuation_force.sto || { echo "CMC results missing"; exit 1; }
echo "== fix states $(date +%T)"; python3 trunk/fix_states.py rajagopal_sim/CMC/stairsup2/results/cmc_states.sto rajagopal_sim/CMC/stairsup2/results/cmc_states_fixed.sto
echo "== validate $(date +%T)"; python3 emg/validate_emg_cmc2.py stairsup2 > $S/validate_stairsup2.out 2>&1; tail -1 $S/validate_stairsup2.out
echo "== viewer build (background) $(date +%T)"; (sh trunk/build_stairsup2_viewer.sh > $S/viewer_stairsup2_build.out 2>&1) &
VPID=$!
if [ "$SKIP_SO" = "1" ] && [ -f rajagopal_sim/CMC/stairsup2/results_so/so_stairsup2_StaticOptimization_activation.sto ]; then echo "== trunk SO skipped (already done)"; else echo "== trunk SO $(date +%T)"; python3 trunk/transplant_trunk.py stairsup2 > $S/so_stairsup2.out 2>&1; tail -2 $S/so_stairsup2.out; fi
echo "== SO summary $(date +%T)"; python3 trunk/so_summary.py stairsup2 > $S/so_summary_stairsup2.out 2>&1; tail -3 $S/so_summary_stairsup2.out
echo "== card data $(date +%T)"; python3 build_card_data.py stairsup2 > $S/card_data_stairsup2.out 2>&1; tail -2 $S/card_data_stairsup2.out
wait $VPID; echo "== viewer build finished $(date +%T)"; grep -c "==" $S/viewer_stairsup2_build.out
echo "== merge motion $(date +%T)"; python3 trunk/merge_motion.py stairsup2
echo "== cards $(date +%T)"; python3 build_cards.py > $S/build_cards.out 2>&1; tail -7 $S/build_cards.out
echo "CHAIN DONE $(date +%T)"
