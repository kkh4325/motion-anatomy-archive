#!/bin/sh
# Export the stair-descent trial (Camargo 2021 AB25 on the Rajagopal 2016 model) for the viewer and rebuild the BodyParts3D bindings for the stairs-scaled model.
set -e
cd /home/user/gait-card
export GC_ARM_REF=/home/user/gait-card/mesh GC_VIEWER=/home/user/gait-card/viewer_stairs GC_REST=/home/user/gait-card/rajagopal_sim/rest_pose_stairs.json GC_MESHDIR=/home/user/gait-card/mesh_stairs
mkdir -p $GC_VIEWER $GC_MESHDIR
echo "== export scene/motion $(date +%T)"
python3 export_rajagopal.py --model rajagopal_sim/CMC/stairs/subject_stairs_adjusted.osim --states rajagopal_sim/CMC/stairs/results/cmc_states_fixed.sto --grf rajagopal_sim/ExpData/grf_stairs.mot --trc rajagopal_sim/ExpData/motion_capture_stairs.trc --emg emg/emg_stairs_envelopes.json --t0 84.853 --t1 86.013 --rate 60 --out $GC_VIEWER --geomdirs rajagopal_sim/Geometry --events '{"RFS1":84.863,"RFS2":85.973,"r_TO":[85.517],"r_HS":[84.863,85.973],"l_HS":[85.445],"l_TO":[84.962,86.107]}'
echo "== rest pose $(date +%T)"; python3 rajagopal_sim/export_rest.py rajagopal_sim/CMC/stairs/subject_stairs_adjusted.osim $GC_REST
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
