#!/bin/sh
# Post-CMC chain for the stand-to-sit trial (key sit): states fix -> EMG validation -> (viewer export + mesh binding || trunk SO) -> SO summary
# -> card data -> motion merge. Then run build_cards.py. Usage: sh sit/finish_sit.sh <log dir>
set -e
cd /home/user/gait-card
S=${1:?log dir}
test -f rajagopal_sim/CMC/sit/results/cmc_Actuation_force.sto || { echo "CMC results missing"; exit 1; }
python3 trunk/fix_states.py rajagopal_sim/CMC/sit/results/cmc_states.sto rajagopal_sim/CMC/sit/results/cmc_states_fixed.sto
python3 emg/validate_emg_cmc2.py sit > $S/validate_sit.out 2>&1; tail -1 $S/validate_sit.out
(sh trunk/build_sit_viewer.sh > $S/viewer_sit_build.out 2>&1) & VPID=$!
python3 trunk/transplant_trunk.py sit > $S/so_sit.out 2>&1; tail -2 $S/so_sit.out
python3 trunk/so_summary.py sit > $S/so_summary_sit.out 2>&1; tail -3 $S/so_summary_sit.out
python3 build_card_data.py sit > $S/card_data_sit.out 2>&1; cat $S/card_data_sit.out
wait $VPID; echo "viewer build finished $(date +%T)"
python3 trunk/merge_motion.py sit
echo "CHAIN DONE $(date +%T)"
