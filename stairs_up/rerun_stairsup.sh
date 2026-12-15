#!/bin/sh
# Re-run the stair-ascent chain from IK after a change in the exported marker/GRF files: IK -> dynamics setups -> RRA/CMC/ID pipeline (background) -> finish_stairsup.sh.
set -e
cd /home/user/gait-card
S=/tmp/claude-0/s/229636618750/scratchpad
echo "== IK $(date +%T)"; python3 stairs_up/make_ik_up.py > $S/ik_stairsup.out 2>&1; grep -i "rms\|marker error\|summary" $S/ik_stairsup.out | tail -3
echo "== dynamics setups $(date +%T)"; python3 stairs_up/make_dynamics_up.py > $S/dyn_stairsup.out 2>&1; tail -2 $S/dyn_stairsup.out
rm -f $S/pipeline_stairsup.out
echo "== pipeline start $(date +%T)"; (cd rajagopal_sim && python3 run_pipeline_stairsup.py > $S/pipeline_stairsup.out 2>&1) &
sleep 5
exec sh stairs_up/finish_stairsup.sh
