#!/bin/sh
# Post-CMC chain for the sit-to-stand trial (key sts): states fix -> EMG validation -> (viewer export + mesh binding || trunk SO) -> SO summary
# -> card data -> motion merge. Then run build_cards.py. Usage: sh sts/finish_sts.sh <log dir>
set -e
cd /home/user/gait-card
S=${1:?log dir}
test -f rajagopal_sim/CMC/sts/results/cmc_Actuation_force.sto || { echo "CMC results missing"; exit 1; }
python3 trunk/fix_states.py rajagopal_sim/CMC/sts/results/cmc_states.sto rajagopal_sim/CMC/sts/results/cmc_states_fixed.sto
python3 emg/validate_emg_cmc2.py sts > $S/validate_sts.out 2>&1; tail -1 $S/validate_sts.out
(sh trunk/build_sts_viewer.sh > $S/viewer_sts_build.out 2>&1) & VPID=$!
python3 trunk/transplant_trunk.py sts > $S/so_sts.out 2>&1; tail -2 $S/so_sts.out
python3 trunk/so_summary.py sts > $S/so_summary_sts.out 2>&1; tail -3 $S/so_summary_sts.out
python3 build_card_data.py sts > $S/card_data_sts.out 2>&1; cat $S/card_data_sts.out
wait $VPID; echo "viewer build finished $(date +%T)"
python3 trunk/merge_motion.py sts
echo "CHAIN DONE $(date +%T)"
