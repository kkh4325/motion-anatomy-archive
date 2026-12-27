#!/bin/sh
# Export the Lencioni 2019 step-descent trial (Subject22, measured trunk and arms) for the viewer and rebuild the BodyParts3D bindings for the stairs2-scaled model.
set -e
cd /home/user/gait-card
export GC_ARM_REF=/home/user/gait-card/mesh GC_VIEWER=/home/user/gait-card/viewer_stairs2 GC_REST=/home/user/gait-card/rajagopal_sim/rest_pose_stairs2.json GC_MESHDIR=/home/user/gait-card/mesh_stairs2
mkdir -p $GC_VIEWER $GC_MESHDIR
echo "== export scene/motion $(date +%T)"
python3 export_rajagopal.py --model rajagopal_sim/CMC/stairs2/subject_stairs2_adjusted.osim --states rajagopal_sim/CMC/stairs2/results/cmc_states_fixed.sto --grf rajagopal_sim/ExpData/grf_stairs2.mot --trc rajagopal_sim/ExpData/motion_capture_stairs2.trc --emg emg/emg_stairs2_envelopes.json --t0 2.045 --t1 3.415 --rate 60 --out $GC_VIEWER --geomdirs rajagopal_sim/Geometry --events '{"RFS1":2.04,"RFS2":3.365,"r_TO":[2.931],"r_HS":[2.04,3.365],"l_HS":[2.735],"l_TO":[2.185]}'
echo "== rest pose $(date +%T)"; python3 rajagopal_sim/export_rest.py rajagopal_sim/CMC/stairs2/subject_stairs2_adjusted.osim $GC_REST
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
