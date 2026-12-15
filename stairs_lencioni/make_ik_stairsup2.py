# -*- coding: utf-8 -*-
"""IK for the Lencioni 2019 step-ASCENT trial (key stairsup2) on the model already scaled for the same subject's descent trial (stairs2:
measurement-based Scale + marker placer on the dataset's standing trial, which is the same recording for both trials). The scaled model is copied to
Scale/subject_scaled_stairsup2.osim so that the downstream scripts find it under the ascent key; marker weights and arm-rotation regularisation as for stairs2.
usage: python3 stairs_lencioni/make_ik_stairsup2.py"""
import opensim as osim, numpy as np, json, os, re, shutil
SIM='/home/user/gait-card/rajagopal_sim'; EV=json.load(open('/home/user/gait-card/stairs_lencioni/stairsup2_events.json'))
SK0=json.load(open('/home/user/gait-card/stairs_lencioni/scale_ik_summary_stairs2.json'))
osim.Logger.setLevelString('info'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry')
MASS=EV['mass']['kg']; T0,T1=EV['window']
for nm in ('subject_scaled_stairs2.osim','subject_scaled_stairs2_raw.osim','subject_scaled_stairs2_markerset.xml','scaleSet_applied_stairs2.xml','markerset_stairs2.xml'):
    shutil.copy(f'{SIM}/Scale/{nm}',f'{SIM}/Scale/{nm.replace("stairs2","stairsup2")}')
trc=osim.TimeSeriesTableVec3(f'{SIM}/ExpData/static_stairsup2.trc'); lab=list(trc.getColumnLabels())
S={n:np.mean([trc.getRowAtIndex(i)[lab.index(n)].to_numpy() for i in range(trc.getNumRows())],axis=0)/1000 for n in lab}
C7m=np.array([-0.085,0.435,0.0017])
def rel(n): return tuple((C7m+(S[n]-S['C7'])).round(4))    # standing trunk assumed upright and aligned with the torso frame
MK=[('R_Cheek','torso',rel('R_Cheek')),('L_Cheek','torso',rel('L_Cheek')),('C7','torso',(-0.085,0.435,0.0017)),('T_Kyph','torso',(-0.143,0.274,0.0)),
    ('R_Shoulder','torso',(-0.003,0.385,0.160)),('L_Shoulder','torso',(-0.003,0.385,-0.160)),   # subject's acromion markers sit ~5 cm below C7 (generic: 1 cm)
    ('R_Elbow','humerus_r',(0.015,-0.28,0.04)),('L_Elbow','humerus_l',(0.015,-0.28,-0.04)),('R_Wrist','ulna_r',(-0.01,-0.25,-0.025)),('L_Wrist','ulna_l',(-0.01,-0.25,0.025)),
    ('PSIS_MX','pelvis',(-0.155,0.035,0.0)),('R_ASIS','pelvis',(0.0095,0.0181,0.1285)),('L_ASIS','pelvis',(0.0095,0.0181,-0.1285)),('R_HJC','femur_r',(0,0,0)),('L_HJC','femur_l',(0,0,0)),
    ('R_Thigh','femur_r',(0.066,-0.270,0.0)),('L_Thigh','femur_l',(0.066,-0.270,0.0)),('R_Knee_Lat','femur_r',(0,-0.404,0.05)),('L_Knee_Lat','femur_l',(0,-0.404,-0.05)),
    ('R_FH','tibia_r',(-0.015,-0.045,0.075)),('L_FH','tibia_l',(-0.015,-0.045,-0.075)),('R_Shank','tibia_r',(0.065,-0.200,0.025)),('L_Shank','tibia_l',(0.065,-0.200,-0.025)),
    ('R_Ankle_Lat','tibia_r',(-0.005,-0.3888,0.053)),('L_Ankle_Lat','tibia_l',(-0.005,-0.3888,-0.053)),
    # foot markers: subject's standing geometry relative to the lateral malleolus marker (L/R averaged, foot axis yaw-aligned to the generic foot, +4.5 deg), expressed in calcn frame.
    # LAMB 'Toe1' = tip of the first toe (heel-Toe1 0.24 m, 9 cm distal of Meta5); LAMB heel marker sits at malleolus height (6.8 cm), not at the heel pad.
    ('R_Heel','calcn_r',(0.0188,0.0497,-0.0023)),('L_Heel','calcn_l',(0.0188,0.0497,0.0023)),('R_Toe1','calcn_r',(0.2562,0.0117,0.0149)),('L_Toe1','calcn_l',(0.2562,0.0117,-0.0149)),('R_Meta5','calcn_r',(0.1591,0.0027,0.0825)),('L_Meta5','calcn_l',(0.1591,0.0027,-0.0825))]
W={'ASIS':10,'PSIS_MX':10,'Knee_Lat':10,'Ankle_Lat':10,'Heel':10,'Toe1':10,'Meta5':5,'FH':3,'Thigh':2,'Shank':2,'C7':10,'Shoulder':8,'Elbow':8,'Wrist':8,'Cheek':0.2,'T_Kyph':3,'HJC':0}       # dynamic IK
WP={'ASIS':10,'PSIS_MX':10,'Knee_Lat':10,'Ankle_Lat':10,'Heel':10,'Toe1':10,'Meta5':5,'FH':0.2,'Thigh':0.2,'Shank':0.2,'C7':10,'Shoulder':8,'Elbow':2,'Wrist':2,'Cheek':0.1,'T_Kyph':1,'HJC':0}   # marker placer (static fit)
def weight(n,W=W): return [w for k,w in W.items() if k in n][0]

LOCK=SK0['locked']; off=SK0['actuators_disabled']; R=SK0['ratios']; HUM=SK0['humerus_manual_scale']; STAND=SK0['standing_pose_deg']
m=osim.Model(f'{SIM}/Scale/subject_scaled_stairsup2.osim'); m.initSystem(); mass=sum(m.getBodySet().get(i).getMass() for i in range(m.getBodySet().getSize()))
print('scaled model (copied from stairs2) mass',round(mass,2),'locked',list(LOCK),'actuators disabled',off)
LOGF=f'{SIM}/opensim_pipeline_stairsup2.log'
if os.path.exists(LOGF): os.remove(LOGF)
osim.Logger.removeFileSink(); osim.Logger.addFileSink(LOGF)
# ---------------- IK ----------------
os.makedirs(f'{SIM}/IK/results_stairsup2',exist_ok=True); os.chdir(f'{SIM}/IK')
ik=osim.InverseKinematicsTool(); ik.setName('stairsup2'); ik.set_model_file('../Scale/subject_scaled_stairsup2.osim'); ik.set_marker_file('../ExpData/motion_capture_stairsup2.trc')
ik.set_time_range(0,T0); ik.set_time_range(1,T1); ik.set_output_motion_file('results_stairsup2/ik_output_stairsup2.mot'); ik.set_report_errors(True); ik.set_results_directory('results_stairsup2'); ik.set_accuracy(1e-5)
ts=ik.upd_IKTaskSet()
for n,_,_ in MK:
    if weight(n)>0: t=osim.IKMarkerTask(); t.setName(n); t.setWeight(weight(n)); t.setApply(True); ts.cloneAndAppend(t)
for n in ('arm_rot_r','arm_rot_l'):
    t=osim.IKCoordinateTask(); t.setName(n); t.setWeight(0.01); t.setApply(True); t.setValueType(osim.IKCoordinateTask.ManualValue); t.setValue(0.0); ts.cloneAndAppend(t)
ik.printToXML('ik_setup_stairsup2.xml'); osim.InverseKinematicsTool('ik_setup_stairsup2.xml').run()
err=open(LOGF).read()
rms=[float(x) for x in re.findall(r'marker error: RMS = ([\d.e+-]+)',err)]; mx=re.findall(r'max = ([\d.e+-]+) \((\w+)\)',err)
nf=int((T1-T0)*200)+1
print(f'IK frames {len(rms)} marker RMS mean {100*np.mean(rms[-nf:]):.2f} cm (max of RMS {100*max(rms[-nf:]):.2f}); worst markers',__import__("collections").Counter(m_ for _,m_ in mx[-nf:]).most_common(5),'max err %.3f'%max(float(v) for v,_ in mx[-nf:]))
# joint angle ranges
sto=osim.Storage('results_stairsup2/ik_output_stairsup2.mot'); labs=[sto.getColumnLabels().get(i) for i in range(sto.getColumnLabels().getSize())]
rng={}
for c in ['pelvis_tilt','pelvis_list','pelvis_rotation','lumbar_extension','lumbar_bending','lumbar_rotation','arm_flex_r','arm_add_r','arm_rot_r','elbow_flex_r','arm_flex_l','arm_add_l','arm_rot_l','elbow_flex_l','hip_flexion_r','knee_angle_r','ankle_angle_r','hip_flexion_l','knee_angle_l','ankle_angle_l']:
    a=osim.ArrayDouble(); sto.getDataColumn(c,a); v=np.array([a.get(i) for i in range(a.getSize())]); rng[c]=(round(float(v.min()),1),round(float(v.max()),1)); print(f'  {c:18s} {v.min():7.1f} .. {v.max():7.1f} deg')
json.dump({'ratios':R,'mass_kg':mass,'locked':LOCK,'actuators_disabled':off,'model_from':'stairs2 (same subject, same standing trial; Scale not repeated)','ik_rms_cm_mean':float(100*np.mean(rms[-nf:])),'ik_rms_cm_max':float(100*max(rms[-nf:])),'angle_ranges_deg':rng,'marker_weights':W,'placer_weights':WP,'standing_pose_deg':STAND,'humerus_manual_scale':HUM},open('/home/user/gait-card/stairs_lencioni/scale_ik_summary_stairsup2.json','w'),indent=1,default=float)
