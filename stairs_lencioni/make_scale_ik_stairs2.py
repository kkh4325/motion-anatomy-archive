# -*- coding: utf-8 -*-
"""Scale (measurement-based, incl. trunk and arms) + IK for the Lencioni 2019 step-descent trial (key stairs2) on the Rajagopal 2016 model.
LAMB markers (29) are placed on the model bodies, the marker placer fits them to the subject's standing trial, trunk and arm coordinates stay
free (pro_sup and wrist locked: no hand markers; arm rotation lightly regularised toward 0). usage: python3 stairs_lencioni/make_scale_ik_stairs2.py"""
import opensim as osim, numpy as np, json, os, re
SIM='/home/user/gait-card/rajagopal_sim'; EV=json.load(open('/home/user/gait-card/stairs_lencioni/stairs2_events.json'))
osim.Logger.setLevelString('info'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry')
MASS=EV['mass']['kg']; T0,T1=EV['window']; S0,S1=0.0,0.095
# ---------------- LAMB markers on Rajagopal bodies (generic frames, metres); head/kyphosis markers from the subject's standing geometry relative to C7 ----------------
trc=osim.TimeSeriesTableVec3(f'{SIM}/ExpData/static_stairs2.trc'); lab=list(trc.getColumnLabels())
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
ms='<OpenSimDocument Version="40000"><MarkerSet name="lamb_rajagopal"><objects>\n'+''.join(f'<Marker name="{n}"><socket_parent_frame>/bodyset/{b}</socket_parent_frame><location>{l[0]} {l[1]} {l[2]}</location><fixed>{"true" if "HJC" in n else "false"}</fixed></Marker>\n' for n,b,l in MK)+'</objects><groups/></MarkerSet></OpenSimDocument>'
open(f'{SIM}/Scale/markerset_stairs2.xml','w').write(ms)
# ---------------- generic vs subject distances (report) ----------------
gm=osim.Model(f'{SIM}/generic_unscaled.osim'); gm.updMarkerSet().clearAndDestroy()
for n,b,l in MK: gm.addMarker(osim.Marker(n,gm.getBodySet().get(b),osim.Vec3(*l)))
gm.finalizeConnections(); gs=gm.initSystem(); gm.realizePosition(gs)
G={n:np.array(gm.getMarkerSet().get(n).getLocationInGround(gs).to_numpy()) for n,_,_ in MK}
def ratio(pairs): return float(np.mean([np.linalg.norm(S[a]-S[b])/np.linalg.norm(G[a]-G[b]) for a,b in pairs]))
R={'pelvis_x':ratio([('R_ASIS','PSIS_MX'),('L_ASIS','PSIS_MX')]),'pelvis_z':ratio([('R_ASIS','L_ASIS')]),'femur_r':ratio([('R_HJC','R_Knee_Lat')]),'femur_l':ratio([('L_HJC','L_Knee_Lat')]),
   'tibia_r':ratio([('R_Knee_Lat','R_Ankle_Lat')]),'tibia_l':ratio([('L_Knee_Lat','L_Ankle_Lat')]),'foot_r':ratio([('R_Heel','R_Toe1'),('R_Ankle_Lat','R_Toe1')]),'foot_l':ratio([('L_Heel','L_Toe1'),('L_Ankle_Lat','L_Toe1')]),
   'torso':ratio([('C7','PSIS_MX')]),'shoulder_width':ratio([('R_Shoulder','L_Shoulder')]),'humerus_r':ratio([('R_Shoulder','R_Elbow')]),'humerus_l':ratio([('L_Shoulder','L_Elbow')]),'forearm_r':ratio([('R_Elbow','R_Wrist')]),'forearm_l':ratio([('L_Elbow','L_Wrist')])}
for k in ('femur','tibia','foot','humerus','forearm'): R[k+'_mean']=0.5*(R[k+'_r']+R[k+'_l'])
HUM=1.03   # humerus: manual (stature-based); the LAMB shoulder marker is not at the model's acromion marker height, so Shoulder-Elbow would over-scale the upper arm
R['humerus_manual']=HUM
print('measurement ratios:',{k:round(v,3) for k,v in R.items()})
# ---------------- Scale setup ----------------
def meas(name,pairs,bodies,axes='X Y Z'):
    return f'<Measurement name="{name}"><apply>true</apply><MarkerPairSet><objects>'+''.join(f'<MarkerPair><markers> {a} {b}</markers></MarkerPair>' for a,b in pairs)+'</objects></MarkerPairSet><BodyScaleSet><objects>'+''.join(f'<BodyScale name="{b}"><axes> {axes}</axes></BodyScale>' for b in bodies)+'</objects></BodyScaleSet></Measurement>\n'
M_=meas('pelvis_X',[('R_ASIS','PSIS_MX'),('L_ASIS','PSIS_MX')],['pelvis'],'X')+meas('pelvis_Z',[('R_ASIS','L_ASIS')],['pelvis'],'Z')+meas('pelvis_Y',[('R_ASIS','PSIS_MX'),('L_ASIS','PSIS_MX'),('R_ASIS','L_ASIS')],['pelvis'],'Y')
M_+=meas('femur',[('R_HJC','R_Knee_Lat'),('L_HJC','L_Knee_Lat')],['femur_r','patella_r','femur_l','patella_l'])+meas('tibia',[('R_Knee_Lat','R_Ankle_Lat'),('L_Knee_Lat','L_Ankle_Lat')],['tibia_r','tibia_l'])
M_+=meas('foot',[('R_Heel','R_Toe1'),('R_Ankle_Lat','R_Toe1'),('L_Heel','L_Toe1'),('L_Ankle_Lat','L_Toe1')],['talus_r','calcn_r','toes_r','talus_l','calcn_l','toes_l'])
M_+=meas('torso',[('C7','PSIS_MX')],['torso'])
M_+=meas('forearm',[('R_Elbow','R_Wrist'),('L_Elbow','L_Wrist')],['ulna_r','radius_r','hand_r','ulna_l','radius_l','hand_l'])
IKT=''.join(f'<IKMarkerTask name="{n}"><apply>{"true" if weight(n,WP)>0 else "false"}</apply><weight>{weight(n,WP)}</weight></IKMarkerTask>' for n,_,_ in MK)
scale=f'''<?xml version="1.0" encoding="UTF-8" ?>
<OpenSimDocument Version="40000">
<ScaleTool name="subject_scale_stairs2">
 <mass>{MASS}</mass><height>{EV['height_m']*1000}</height><age>{EV['subject']['age']}</age><notes>Lencioni 2019 Subject{EV['subject']['id']}; measurement-based scaling incl. trunk and arms (LAMB markers); standing trial = dataset StandingData</notes>
 <GenericModelMaker><model_file>../generic_unscaled.osim</model_file><marker_set_file>markerset_stairs2.xml</marker_set_file></GenericModelMaker>
 <ModelScaler><apply>true</apply><scaling_order> measurements manualScale</scaling_order>
  <MeasurementSet><objects>
{M_}  </objects><groups/></MeasurementSet>
  <ScaleSet><objects><Scale><segment>humerus_r</segment><scales> {HUM} {HUM} {HUM}</scales><apply>true</apply></Scale><Scale><segment>humerus_l</segment><scales> {HUM} {HUM} {HUM}</scales><apply>true</apply></Scale></objects><groups/></ScaleSet>
  <marker_file>../ExpData/static_stairs2.trc</marker_file><time_range> {S0} {S1}</time_range>
  <preserve_mass_distribution>true</preserve_mass_distribution>
  <output_model_file>subject_scaled_stairs2_noMP.osim</output_model_file><output_scale_file>scaleSet_applied_stairs2.xml</output_scale_file>
 </ModelScaler>
 <MarkerPlacer><apply>true</apply>
  <IKTaskSet><objects>{IKT}</objects><groups/></IKTaskSet>
  <marker_file>../ExpData/static_stairs2.trc</marker_file><time_range> {S0} {S1}</time_range>
  <output_motion_file>scale_output_stairs2.mot</output_motion_file><output_model_file>subject_scaled_stairs2_raw.osim</output_model_file><output_marker_file>subject_scaled_stairs2_markerset.xml</output_marker_file>
  <max_marker_movement>-1</max_marker_movement>
 </MarkerPlacer>
</ScaleTool></OpenSimDocument>'''
open(f'{SIM}/Scale/scale_setup_stairs2.xml','w').write(scale)
os.chdir(f'{SIM}/Scale'); osim.Logger.removeFileSink(); osim.Logger.addFileSink(f'{SIM}/opensim_pipeline_stairs2.log')
osim.ScaleTool('scale_setup_stairs2.xml').run()
# ---------------- lock only the hand coordinates (no hand markers); keep trunk/arm actuators ----------------
m=osim.Model('subject_scaled_stairs2_raw.osim'); cs=m.updCoordinateSet()
LOCK={'pro_sup_r':0,'pro_sup_l':0,'wrist_flex_r':0,'wrist_flex_l':0,'wrist_dev_r':0,'wrist_dev_l':0}
for n,v in LOCK.items(): c=cs.get(n); c.setDefaultValue(float(v)); c.setDefaultLocked(True)
fs=m.updForceSet(); off=[]
for i in range(fs.getSize()):
    f=fs.get(i); ca=osim.CoordinateActuator.safeDownCast(f)
    if ca is not None and ca.get_coordinate() in LOCK: ca.set_appliesForce(False); off.append(f.getName())
m.finalizeConnections(); st=m.initSystem(); m.printToXML('subject_scaled_stairs2.osim')
mass=sum(m.getBodySet().get(i).getMass() for i in range(m.getBodySet().getSize()))
print('scaled model mass',round(mass,2),'locked',list(LOCK),'actuators disabled',off)
# ---------------- IK ----------------
os.makedirs(f'{SIM}/IK/results_stairs2',exist_ok=True); os.chdir(f'{SIM}/IK')
ik=osim.InverseKinematicsTool(); ik.setName('stairs2'); ik.set_model_file('../Scale/subject_scaled_stairs2.osim'); ik.set_marker_file('../ExpData/motion_capture_stairs2.trc')
ik.set_time_range(0,T0); ik.set_time_range(1,T1); ik.set_output_motion_file('results_stairs2/ik_output_stairs2.mot'); ik.set_report_errors(True); ik.set_results_directory('results_stairs2'); ik.set_accuracy(1e-5)
ts=ik.upd_IKTaskSet()
for n,_,_ in MK:
    if weight(n)>0: t=osim.IKMarkerTask(); t.setName(n); t.setWeight(weight(n)); t.setApply(True); ts.cloneAndAppend(t)
for n in ('arm_rot_r','arm_rot_l'):
    t=osim.IKCoordinateTask(); t.setName(n); t.setWeight(0.01); t.setApply(True); t.setValueType(osim.IKCoordinateTask.ManualValue); t.setValue(0.0); ts.cloneAndAppend(t)
ik.printToXML('ik_setup_stairs2.xml'); osim.InverseKinematicsTool('ik_setup_stairs2.xml').run()
iks=osim.InverseKinematicsTool('ik_setup_stairs2.xml'); iks.setName('stairs2_static'); iks.set_marker_file('../ExpData/static_stairs2.trc'); iks.set_time_range(0,S0); iks.set_time_range(1,S1); iks.set_output_motion_file('results_stairs2/ik_static_stairs2.mot'); iks.run()
sst=osim.Storage('results_stairs2/ik_static_stairs2.mot'); STAND={}
for c in ['pelvis_tilt','pelvis_list','pelvis_rotation','lumbar_extension','hip_flexion_r','hip_adduction_r','hip_rotation_r','knee_angle_r','ankle_angle_r','hip_flexion_l','knee_angle_l','ankle_angle_l','arm_flex_r','arm_add_r','elbow_flex_r']:
    a=osim.ArrayDouble(); sst.getDataColumn(c,a); STAND[c]=round(float(np.mean([a.get(i) for i in range(a.getSize())])),2)
print('standing pose (static IK, deg):',STAND)
err=open(f'{SIM}/opensim_pipeline_stairs2.log').read(); print('marker placer static fit:',re.findall(r'Frame at \(t = 0\):[^\n]*',err)[-1][:160])
rms=[float(x) for x in re.findall(r'marker error: RMS = ([\d.e+-]+)',err)]; mx=re.findall(r'max = ([\d.e+-]+) \((\w+)\)',err)
nf=int((T1-T0)*200)+1
print(f'IK frames {len(rms)} marker RMS mean {100*np.mean(rms[-nf:]):.2f} cm (max of RMS {100*max(rms[-nf:]):.2f}); worst markers',__import__("collections").Counter(m_ for _,m_ in mx[-nf:]).most_common(5),'max err %.3f'%max(float(v) for v,_ in mx[-nf:]))
# joint angle ranges
sto=osim.Storage('results_stairs2/ik_output_stairs2.mot'); labs=[sto.getColumnLabels().get(i) for i in range(sto.getColumnLabels().getSize())]
rng={}
for c in ['pelvis_tilt','pelvis_list','pelvis_rotation','lumbar_extension','lumbar_bending','lumbar_rotation','arm_flex_r','arm_add_r','arm_rot_r','elbow_flex_r','arm_flex_l','arm_add_l','arm_rot_l','elbow_flex_l','hip_flexion_r','knee_angle_r','ankle_angle_r','hip_flexion_l','knee_angle_l','ankle_angle_l']:
    a=osim.ArrayDouble(); sto.getDataColumn(c,a); v=np.array([a.get(i) for i in range(a.getSize())]); rng[c]=(round(float(v.min()),1),round(float(v.max()),1)); print(f'  {c:18s} {v.min():7.1f} .. {v.max():7.1f} deg')
json.dump({'ratios':R,'mass_kg':mass,'locked':LOCK,'actuators_disabled':off,'ik_rms_cm_mean':float(100*np.mean(rms[-nf:])),'ik_rms_cm_max':float(100*max(rms[-nf:])),'angle_ranges_deg':rng,'marker_weights':W,'placer_weights':WP,'standing_pose_deg':STAND,'humerus_manual_scale':HUM},open('/home/user/gait-card/stairs_lencioni/scale_ik_summary_stairs2.json','w'),indent=1,default=float)
