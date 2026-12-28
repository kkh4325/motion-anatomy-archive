#!/bin/sh
# Export a pitching trial (OpenBiomechanics; key GC_PK = pitch (default) or pitch2) for the viewer and rebuild the BodyParts3D bindings for its model. Kinematics: last RRA pass (no CMC
# solution). 240 frames/s because the arm turns through acceleration in 36 ms. GC_GIRDLE=1: the model has collarbone + shoulder blade bodies.
# usage: sh trunk/build_pitch_viewer.sh [export|bind]   (no argument: both; the binding depends only on the model, not on the movement)
set -e
cd /home/user/gait-card; K=${GC_PK:-pitch}
export GC_ARM_REF=/home/user/gait-card/mesh GC_VIEWER=/home/user/gait-card/viewer_$K GC_REST=/home/user/gait-card/rajagopal_sim/rest_pose_$K.json GC_MESHDIR=/home/user/gait-card/mesh_$K GC_GIRDLE=1
mkdir -p $GC_VIEWER $GC_MESHDIR; W=${1:-all}; M=rajagopal_sim/CMC/$K/subject_${K}_adjusted.osim
if [ $W != bind ]; then
eval $(python3 -c "import json;E=json.load(open('pitch/${K}_events.json'));e=E['events'];a,b=E['view_window'];print('T0=%s T1=%s EV=\\''%(a,b)+json.dumps({'RFS1':a,'RFS2':b,'r_TO':[],'r_HS':[],'l_HS':[e['fp_100']],'l_TO':[],'mer':e['MER'],'release':e['BR']})+'\\'')")
rm -f $GC_VIEWER/motion_pre_so.json   # trunk/merge_motion.py keeps the raw export under this name; an old one would bring back the previous movement
python3 export_rajagopal.py --model $M --ik rajagopal_sim/RRA/$K/results_rra_2/rra_${K}_2_Kinematics_q.sto --grf rajagopal_sim/ExpData/grf_$K.mot --trc rajagopal_sim/ExpData/motion_capture_$K.trc --t0 $T0 --t1 $T1 --rate 240 --out $GC_VIEWER --geomdirs rajagopal_sim/Geometry --events "$EV"
fi
if [ $W != export ]; then
python3 rajagopal_sim/export_rest.py $M $GC_REST
cd mesh
for s in rest_bones register register_torso bind_muscles sdf bind_collision bind_skin; do echo "== $s $(date +%T)"; python3 $s.py; done
cp /home/user/gait-card/viewer/three.min.js $GC_VIEWER/
fi
echo "== DONE $(date +%T)"
