#!/bin/sh
# Export the stair-ASCENT trial (Camargo 2021 AB25, same subject/staircase/trial as the descent card) for the viewer and rebuild the
# BodyParts3D bindings for this trial's adjusted model. Times are read from stairs_up/stairsup_events.json (viewer window RFS1-0.01 .. RFS2+0.04 = the CMC window end).
set -e
cd /home/user/gait-card
export GC_ARM_REF=/home/user/gait-card/mesh GC_VIEWER=/home/user/gait-card/viewer_stairsup GC_REST=/home/user/gait-card/rajagopal_sim/rest_pose_stairsup.json GC_MESHDIR=/home/user/gait-card/mesh_stairsup
mkdir -p $GC_VIEWER $GC_MESHDIR
echo "== export scene/motion $(date +%T)"
T0=$(python3 -c "import json;e=json.load(open('stairs_up/stairsup_events.json'));print(round(e['RFS1']-0.01,3))")
T1=$(python3 -c "import json;e=json.load(open('stairs_up/stairsup_events.json'));print(round(e['RFS2']+0.04,3))")
EVJ=$(python3 -c "import json;e=json.load(open('stairs_up/stairsup_events.json'));print(json.dumps({k:e[k] for k in ('RFS1','RFS2','r_TO','r_HS','l_HS','l_TO')}))")
echo "viewer window $T0-$T1 events $EVJ"
python3 export_rajagopal.py --model rajagopal_sim/CMC/stairsup/subject_stairsup_adjusted.osim --states rajagopal_sim/CMC/stairsup/results/cmc_states_fixed.sto --grf rajagopal_sim/ExpData/grf_stairsup.mot --trc rajagopal_sim/ExpData/motion_capture_stairsup.trc --emg emg/emg_stairsup_envelopes.json --t0 $T0 --t1 $T1 --rate 60 --out $GC_VIEWER --geomdirs rajagopal_sim/Geometry --events "$EVJ"
echo "== rest pose $(date +%T)"; python3 rajagopal_sim/export_rest.py rajagopal_sim/CMC/stairsup/subject_stairsup_adjusted.osim $GC_REST
cd mesh
echo "== rest_bones $(date +%T)"; python3 rest_bones.py
echo "== register $(date +%T)"; python3 register.py
echo "== register_torso $(date +%T)"; python3 register_torso.py
echo "== bind_muscles $(date +%T)"; python3 bind_muscles.py
echo "== sdf $(date +%T)"; python3 sdf.py
echo "== bind_collision $(date +%T)"; python3 bind_collision.py
echo "== bind_skin $(date +%T)"; python3 bind_skin.py
cp /home/user/gait-card/viewer/three.min.js $GC_VIEWER/
echo "== DONE $(date +%T)"; ls -la $GC_VIEWER
