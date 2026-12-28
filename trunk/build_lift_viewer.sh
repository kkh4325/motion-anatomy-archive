#!/bin/sh
# Export both lifts (keys stoop, squat) for ONE viewer and build the BodyParts3D bindings once: both lifts use the same scaled model, so scene.json, meshes and skins are shared and
# only the movement differs (viewer_lift/motion.json = stoop, viewer_lift/motion_squat.json = squat). Kinematics: 5 Hz low-passed IK (no RRA, no CMC).
# usage: sh trunk/build_lift_viewer.sh [export|bind]
set -e
cd /home/user/gait-card
export GC_ARM_REF=/home/user/gait-card/mesh GC_VIEWER=/home/user/gait-card/viewer_lift GC_REST=/home/user/gait-card/rajagopal_sim/rest_pose_lift.json GC_MESHDIR=/home/user/gait-card/mesh_lift
mkdir -p $GC_VIEWER $GC_MESHDIR; W=${1:-all}
if [ $W != bind ]; then
rm -f $GC_VIEWER/motion_pre_so.json $GC_VIEWER/motion_squat_pre_so.json; T=$(mktemp -d)
for k in stoop squat; do
( EV=$(python3 -c "import json;T=json.load(open('lift/lift_events.json'))['trials']['$k'];print(json.dumps({'RFS1':0.0,'RFS2':T['duration_s'],'r_TO':[],'r_HS':[],'l_HS':[],'l_TO':[],'liftoff':T['liftoff_s']}))")
  T1=$(python3 -c "import json;print(json.load(open('lift/lift_events.json'))['trials']['$k']['duration_s']+0.001)")
  python3 export_rajagopal.py --model rajagopal_sim/CMC/$k/subject_${k}_adjusted.osim --ik rajagopal_sim/CMC/$k/kinematics_$k.sto --grf rajagopal_sim/ExpData/grf_$k.mot --trc rajagopal_sim/ExpData/motion_capture_$k.trc --emg emg/emg_${k}_envelopes.json --t0 0 --t1 $T1 --rate 60 --out $T/$k --geomdirs rajagopal_sim/Geometry --events "$EV" > $T/$k.log 2>&1 || { tail -5 $T/$k.log; exit 1; } ) &
done; wait
cp $T/stoop/scene.json $T/stoop/motion.json $GC_VIEWER/; cp $T/squat/motion.json $GC_VIEWER/motion_squat.json; tail -n 2 $T/stoop.log $T/squat.log; rm -r $T
fi
if [ $W != export ]; then
python3 rajagopal_sim/export_rest.py rajagopal_sim/CMC/stoop/subject_stoop_adjusted.osim $GC_REST
cd mesh
for s in rest_bones register register_torso bind_muscles sdf bind_collision bind_skin; do echo "== $s $(date +%T)"; python3 $s.py; done
cp /home/user/gait-card/viewer/three.min.js $GC_VIEWER/
fi
echo "== DONE $(date +%T)"
