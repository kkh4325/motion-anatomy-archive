#!/bin/sh
# Export the Gait120 stand-to-sit trial (S013 StandToSit Trial04; key sit) for the viewer and rebuild the BodyParts3D bindings for its model.
# Times: CMC window (0.01 .. 1.668 s; exported 0.04 .. 1.665 after the start of the segment); the third force (S_ground_force) is the reconstructed seat force.
set -e
cd /home/user/gait-card
export GC_ARM_REF=/home/user/gait-card/mesh GC_VIEWER=/home/user/gait-card/viewer_sit GC_REST=/home/user/gait-card/rajagopal_sim/rest_pose_sit.json GC_MESHDIR=/home/user/gait-card/mesh_sit
mkdir -p $GC_VIEWER $GC_MESHDIR
echo "== export scene/motion $(date +%T)"
python3 export_rajagopal.py --model rajagopal_sim/CMC/sit/subject_sit_adjusted.osim --states rajagopal_sim/CMC/sit/results/cmc_states_fixed.sto --grf rajagopal_sim/ExpData/grf_sit.mot --trc rajagopal_sim/ExpData/motion_capture_sit.trc --emg emg/emg_sit_envelopes.json --t0 0.04 --t1 1.665 --rate 60 --out $GC_VIEWER --geomdirs rajagopal_sim/Geometry --events '{"RFS1":0.0,"RFS2":1.68,"r_TO":[],"r_HS":[0.0,1.68],"l_HS":[],"l_TO":[],"seat_contact":0.94}'
echo "== rest pose $(date +%T)"; python3 rajagopal_sim/export_rest.py rajagopal_sim/CMC/sit/subject_sit_adjusted.osim $GC_REST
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
