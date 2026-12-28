#!/bin/sh
# Export the pitching trial (OpenBiomechanics 2859_2; key pitch) for the viewer and rebuild the BodyParts3D bindings for its model. Kinematics: last RRA pass (no CMC
# solution). 240 frames/s because the arm turns through acceleration in 36 ms. GC_GIRDLE=1: the model has collarbone + shoulder blade bodies.
# usage: sh trunk/build_pitch_viewer.sh [export|bind]   (no argument: both; the binding depends only on the model, not on the movement)
set -e
cd /home/user/gait-card
export GC_ARM_REF=/home/user/gait-card/mesh GC_VIEWER=/home/user/gait-card/viewer_pitch GC_REST=/home/user/gait-card/rajagopal_sim/rest_pose_pitch.json GC_MESHDIR=/home/user/gait-card/mesh_pitch GC_GIRDLE=1
mkdir -p $GC_VIEWER $GC_MESHDIR; W=${1:-all}; M=rajagopal_sim/CMC/pitch/subject_pitch_adjusted.osim
if [ $W != bind ]; then
python3 export_rajagopal.py --model $M --ik rajagopal_sim/RRA/pitch/results_rra_2/rra_pitch_2_Kinematics_q.sto --grf rajagopal_sim/ExpData/grf_pitch.mot --trc rajagopal_sim/ExpData/motion_capture_pitch.trc --t0 0.55 --t1 1.92 --rate 240 --out $GC_VIEWER --geomdirs rajagopal_sim/Geometry --events '{"RFS1":0.55,"RFS2":1.92,"r_TO":[],"r_HS":[],"l_HS":[1.425],"l_TO":[],"mer":1.5278,"release":1.5639}'
fi
if [ $W != export ]; then
python3 rajagopal_sim/export_rest.py $M $GC_REST
cd mesh
for s in rest_bones register register_torso bind_muscles sdf bind_collision bind_skin; do echo "== $s $(date +%T)"; python3 $s.py; done
cp /home/user/gait-card/viewer/three.min.js $GC_VIEWER/
fi
echo "== DONE $(date +%T)"
