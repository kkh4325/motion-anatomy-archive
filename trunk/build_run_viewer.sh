#!/bin/sh
# Export the running trial for the viewer and rebuild the BodyParts3D bindings for the run-scaled model.
set -e
cd /home/user/gait-card
export GC_ARM_REF=/home/user/gait-card/mesh GC_VIEWER=/home/user/gait-card/viewer_run GC_REST=/home/user/gait-card/rajagopal_sim/rest_pose_run.json GC_MESHDIR=/home/user/gait-card/mesh_run
mkdir -p $GC_VIEWER $GC_MESHDIR
echo "== export scene/motion $(date +%T)"
python3 export_rajagopal.py --model rajagopal_sim/CMC/run/subject_run_adjusted.osim --states rajagopal_sim/CMC/run/results/cmc_states_fixed.sto --grf rajagopal_sim/ExpData/grf_run.mot --trc rajagopal_sim/ExpData/motion_capture_run.trc --emg emg/emg_run_envelopes.json --t0 0.86 --t1 1.535 --rate 60 --out $GC_VIEWER --geomdirs rajagopal_sim/Geometry --events '{"RFS1":0.863,"RFS2":1.546,"r_TO":[0.415,1.103,1.796],"r_HS":[0.871,1.555],"l_HS":[0.515,1.215,1.889],"l_TO":[0.756,1.451,2.134]}'
echo "== rest pose $(date +%T)"; python3 rajagopal_sim/export_rest.py rajagopal_sim/CMC/run/subject_run_adjusted.osim $GC_REST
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
