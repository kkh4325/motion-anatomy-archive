#!/bin/sh
# Export the Lencioni 2019 step-ASCENT trial (Subject22 StepUp 52, measured trunk and arms; key stairsup2) for the viewer and rebuild the
# BodyParts3D bindings for the stairsup2 model (same subject/Scale as stairs2, RRA-adjusted copy). Times: CMC window start .. RFS2+0.045 s.
set -e
cd /home/user/gait-card
export GC_ARM_REF=/home/user/gait-card/mesh GC_VIEWER=/home/user/gait-card/viewer_stairsup2 GC_REST=/home/user/gait-card/rajagopal_sim/rest_pose_stairsup2.json GC_MESHDIR=/home/user/gait-card/mesh_stairsup2
mkdir -p $GC_VIEWER $GC_MESHDIR
echo "== export scene/motion $(date +%T)"
python3 export_rajagopal.py --model rajagopal_sim/CMC/stairsup2/subject_stairsup2_adjusted.osim --states rajagopal_sim/CMC/stairsup2/results/cmc_states_fixed.sto --grf rajagopal_sim/ExpData/grf_stairsup2.mot --trc rajagopal_sim/ExpData/motion_capture_stairsup2.trc --emg emg/emg_stairsup2_envelopes.json --t0 2.375 --t1 4.09 --rate 60 --out $GC_VIEWER --geomdirs rajagopal_sim/Geometry --events '{"RFS1":2.37,"RFS2":4.045,"r_TO":[3.531],"r_HS":[2.37,4.045],"l_HS":[3.25],"l_TO":[2.705]}'
echo "== rest pose $(date +%T)"; python3 rajagopal_sim/export_rest.py rajagopal_sim/CMC/stairsup2/subject_stairsup2_adjusted.osim $GC_REST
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
