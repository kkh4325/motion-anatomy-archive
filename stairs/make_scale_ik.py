# -*- coding: utf-8 -*-
"""Write the Scale (measurement-based + manual torso/arms) and IK setups for the Camargo stair trial, run them, lock the trunk/arm
coordinates (no torso or arm markers in this dataset) and report marker errors. usage: python3 stairs/make_scale_ik.py"""
import opensim as osim, numpy as np, json, os, re, sys
SIM='/home/user/gait-card/rajagopal_sim'; EV=json.load(open('/home/user/gait-card/stairs/stairs_events.json'))
osim.Logger.setLevelString('info'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry')
MASS=EV['mass']['kg']; T0,T1=EV['window']; S0,S1=EV['static']['t']
# ---------------- marker set (Camargo names on Rajagopal 2016 bodies) ----------------
MK=[('R_ASIS','pelvis',(0.01,0.018,0.128)),('L_ASIS','pelvis',(0.01,0.018,-0.128)),('R_PSIS','pelvis',(-0.155,0.035,0.045)),('L_PSIS','pelvis',(-0.155,0.035,-0.045)),
    ('R_HJC','femur_r',(0,0,0)),('L_HJC','femur_l',(0,0,0)),
    ('R_Thigh_Upper','femur_r',(0.040,-0.100,0.108)),('R_Thigh_Front','femur_r',(0.066,-0.161,0.086)),('R_Thigh_Rear','femur_r',(0.014,-0.155,0.103)),('R_Knee_Lat','femur_r',(0,-0.404,0.05)),
    ('R_Shank_Upper','tibia_r',(-0.041,-0.153,0.081)),('R_Shank_Front','tibia_r',(-0.005,-0.198,0.071)),('R_Shank_Rear','tibia_r',(-0.056,-0.198,0.074)),('R_Ankle_Lat','tibia_r',(-0.005,-0.389,0.053)),
    ('R_Heel','calcn_r',(-0.025,0.02,-0.005)),('R_Toe_Lat','calcn_r',(0.145,0.025,0.059)),('R_Toe_Med','calcn_r',(0.175,0.02,-0.048)),('R_Toe_Tip','calcn_r',(0.205,0.03,-0.03)),
    ('L_Thigh_Upper','femur_l',(0.003,-0.120,-0.103)),('L_Thigh_Front','femur_l',(0.045,-0.166,-0.088)),('L_Thigh_Rear','femur_l',(-0.010,-0.178,-0.091)),('L_Knee_Lat','femur_l',(0,-0.404,-0.05)),
    ('L_Shank_Upper','tibia_l',(-0.035,-0.164,-0.083)),('L_Shank_Front','tibia_l',(0.001,-0.205,-0.063)),('L_Shank_Rear','tibia_l',(-0.049,-0.214,-0.075)),('L_Ankle_Lat','tibia_l',(-0.005,-0.389,-0.053)),
    ('L_Heel','calcn_l',(-0.025,0.02,0.005)),('L_Toe_Lat','calcn_l',(0.145,0.025,-0.059)),('L_Toe_Med','calcn_l',(0.175,0.02,0.048)),('L_Toe_Tip','calcn_l',(0.205,0.03,0.03))]
W={'ASIS':10,'PSIS':5,'Knee_Lat':10,'Ankle_Lat':10,'Heel':10,'Toe_Tip':10,'Toe_Lat':5,'Toe_Med':5,'Thigh':1,'Shank':1,'HJC':0}
def weight(n): return [w for k,w in W.items() if k in n][0]
ms='<OpenSimDocument Version="40000"><MarkerSet name="camargo_rajagopal"><objects>\n'+''.join(f'<Marker name="{n}"><socket_parent_frame>/bodyset/{b}</socket_parent_frame><location>{l[0]} {l[1]} {l[2]}</location><fixed>{"true" if "HJC" in n else "false"}</fixed></Marker>\n' for n,b,l in MK)+'</objects><groups/></MarkerSet></OpenSimDocument>'
os.makedirs(f'{SIM}/Scale',exist_ok=True); open(f'{SIM}/Scale/markerset_stairs.xml','w').write(ms)
# ---------------- generic distances vs subject (static) -> torso/arm manual factor and a report ----------------
gm=osim.Model(f'{SIM}/generic_unscaled.osim'); gm.updMarkerSet().clearAndDestroy()
for n,b,l in MK: gm.addMarker(osim.Marker(n,gm.getBodySet().get(b),osim.Vec3(*l)))
gm.finalizeConnections(); gs=gm.initSystem(); gm.realizePosition(gs)
G={n:np.array(gm.getMarkerSet().get(n).getLocationInGround(gs).to_numpy()) for n,_,_ in MK}
trc=osim.TimeSeriesTableVec3(f'{SIM}/ExpData/static_stairs.trc'); lab=list(trc.getColumnLabels())
S={n:np.mean([trc.getRowAtIndex(i)[lab.index(n)].to_numpy() for i in range(trc.getNumRows())],axis=0)/1000 for n in lab}
def ratio(pairs): return float(np.mean([np.linalg.norm(S[a]-S[b])/np.linalg.norm(G[a]-G[b]) for a,b in pairs]))
R={'pelvis_x':ratio([('R_ASIS','R_PSIS'),('L_ASIS','L_PSIS')]),'pelvis_z':ratio([('R_ASIS','L_ASIS')]),'femur_r':ratio([('R_HJC','R_Knee_Lat')]),'femur_l':ratio([('L_HJC','L_Knee_Lat')]),
   'tibia_r':ratio([('R_Knee_Lat','R_Ankle_Lat')]),'tibia_l':ratio([('L_Knee_Lat','L_Ankle_Lat')]),'foot_r':ratio([('R_Heel','R_Toe_Tip'),('R_Heel','R_Toe_Lat')]),'foot_l':ratio([('L_Heel','L_Toe_Tip'),('L_Heel','L_Toe_Lat')])}
s_torso=float(np.mean([R['femur_r'],R['femur_l'],R['tibia_r'],R['tibia_l']])); R['torso_arms_manual']=s_torso
print('measurement ratios:',{k:round(v,3) for k,v in R.items()})
# ---------------- Scale setup ----------------
def meas(name,pairs,bodies,axes='X Y Z'):
    return f'<Measurement name="{name}"><apply>true</apply><MarkerPairSet><objects>'+''.join(f'<MarkerPair><markers> {a} {b}</markers></MarkerPair>' for a,b in pairs)+'</objects></MarkerPairSet><BodyScaleSet><objects>'+''.join(f'<BodyScale name="{b}"><axes> {axes}</axes></BodyScale>' for b in bodies)+'</objects></BodyScaleSet></Measurement>\n'
M_=meas('pelvis_X',[('R_ASIS','R_PSIS'),('L_ASIS','L_PSIS')],['pelvis'],'X')+meas('pelvis_Z',[('R_ASIS','L_ASIS')],['pelvis'],'Z')+meas('pelvis_Y',[('R_ASIS','R_PSIS'),('L_ASIS','L_PSIS'),('R_ASIS','L_ASIS')],['pelvis'],'Y')
M_+=meas('femur_r',[('R_HJC','R_Knee_Lat')],['femur_r','patella_r'])+meas('femur_l',[('L_HJC','L_Knee_Lat')],['femur_l','patella_l'])+meas('tibia_r',[('R_Knee_Lat','R_Ankle_Lat')],['tibia_r'])+meas('tibia_l',[('L_Knee_Lat','L_Ankle_Lat')],['tibia_l'])
M_+=meas('foot_r',[('R_Heel','R_Toe_Tip'),('R_Heel','R_Toe_Lat')],['talus_r','calcn_r','toes_r'])+meas('foot_l',[('L_Heel','L_Toe_Tip'),('L_Heel','L_Toe_Lat')],['talus_l','calcn_l','toes_l'])
SC=''.join(f'<Scale><scales> {s_torso:.5f} {s_torso:.5f} {s_torso:.5f}</scales><segment>{b}</segment><apply>true</apply></Scale>' for b in ['torso','humerus_r','ulna_r','radius_r','hand_r','humerus_l','ulna_l','radius_l','hand_l'])
IKT=''.join(f'<IKMarkerTask name="{n}"><apply>{"true" if weight(n)>0 else "false"}</apply><weight>{weight(n)}</weight></IKMarkerTask>' for n,_,_ in MK)
scale=f'''<?xml version="1.0" encoding="UTF-8" ?>
<OpenSimDocument Version="40000">
<ScaleTool name="subject_scale_stairs">
 <mass>{MASS}</mass><height>-1</height><age>-1</age><notes>Camargo 2021 AB25; mass from level-ground GRF; torso/arms scaled by the mean leg factor (no torso markers)</notes>
 <GenericModelMaker><model_file>../generic_unscaled.osim</model_file><marker_set_file>markerset_stairs.xml</marker_set_file></GenericModelMaker>
 <ModelScaler><apply>true</apply><scaling_order> measurements manualScale</scaling_order>
  <MeasurementSet><objects>
{M_}  </objects><groups/></MeasurementSet>
  <ScaleSet><objects>{SC}</objects><groups/></ScaleSet>
  <marker_file>../ExpData/static_stairs.trc</marker_file><time_range> {S0} {S1}</time_range>
  <preserve_mass_distribution>true</preserve_mass_distribution>
  <output_model_file>subject_scaled_stairs_noMP.osim</output_model_file><output_scale_file>scaleSet_applied_stairs.xml</output_scale_file>
 </ModelScaler>
 <MarkerPlacer><apply>true</apply>
  <IKTaskSet><objects>{IKT}</objects><groups/></IKTaskSet>
  <marker_file>../ExpData/static_stairs.trc</marker_file><time_range> {S0} {S1}</time_range>
  <output_motion_file>scale_output_stairs.mot</output_motion_file><output_model_file>subject_scaled_stairs_raw.osim</output_model_file><output_marker_file>subject_scaled_stairs_markerset.xml</output_marker_file>
  <max_marker_movement>-1</max_marker_movement>
 </MarkerPlacer>
</ScaleTool></OpenSimDocument>'''
open(f'{SIM}/Scale/scale_setup_stairs.xml','w').write(scale)
os.chdir(f'{SIM}/Scale'); osim.Logger.removeFileSink(); osim.Logger.addFileSink(f'{SIM}/opensim_pipeline_stairs.log')
osim.ScaleTool('scale_setup_stairs.xml').run()
# ---------------- lock trunk & arm coordinates, disable their coordinate actuators ----------------
m=osim.Model('subject_scaled_stairs_raw.osim'); cs=m.updCoordinateSet()
LOCK={'lumbar_extension':0,'lumbar_bending':0,'lumbar_rotation':0,'arm_flex_r':0,'arm_add_r':0,'arm_rot_r':0,'elbow_flex_r':np.radians(20),'pro_sup_r':0,'arm_flex_l':0,'arm_add_l':0,'arm_rot_l':0,'elbow_flex_l':np.radians(20),'pro_sup_l':0}
for n,v in LOCK.items(): c=cs.get(n); c.setDefaultValue(float(v)); c.setDefaultLocked(True)
fs=m.updForceSet(); off=[]
for i in range(fs.getSize()):
    f=fs.get(i); ca=osim.CoordinateActuator.safeDownCast(f)
    if ca is not None and ca.get_coordinate() in LOCK: ca.set_appliesForce(False); off.append(f.getName())
m.finalizeConnections(); st=m.initSystem(); m.printToXML('subject_scaled_stairs.osim')
mass=sum(m.getBodySet().get(i).getMass() for i in range(m.getBodySet().getSize()))
print('scaled model mass',round(mass,2),'locked',list(LOCK),'actuators disabled',off)
# ---------------- IK ----------------
os.makedirs(f'{SIM}/IK/results_stairs',exist_ok=True); os.chdir(f'{SIM}/IK')
ik=osim.InverseKinematicsTool(); ik.setName('stairs'); ik.set_model_file('../Scale/subject_scaled_stairs.osim'); ik.set_marker_file('../ExpData/motion_capture_stairs.trc')
ik.set_time_range(0,T0); ik.set_time_range(1,T1); ik.set_output_motion_file('results_stairs/ik_output_stairs.mot'); ik.set_report_errors(True); ik.set_results_directory('results_stairs'); ik.set_accuracy(1e-5)
ts=ik.upd_IKTaskSet()
for n,_,_ in MK:
    if weight(n)>0: t=osim.IKMarkerTask(); t.setName(n); t.setWeight(weight(n)); t.setApply(True); ts.cloneAndAppend(t)
ik.printToXML('ik_setup_stairs.xml'); osim.InverseKinematicsTool('ik_setup_stairs.xml').run()
# marker errors
err=open(f'{SIM}/opensim_pipeline_stairs.log').read()
rms=[float(x) for x in re.findall(r'marker error: RMS = ([\d.e+-]+)',err)]; mx=re.findall(r'max = ([\d.e+-]+) \((\w+)\)',err)
print(f'IK frames {len(rms)} marker RMS mean {100*np.mean(rms[-400:]):.2f} cm (max of RMS {100*max(rms[-400:]):.2f}); worst markers',__import__("collections").Counter(m for _,m in mx[-400:]).most_common(4),'max err',max(float(v) for v,_ in mx[-400:]))
json.dump({'ratios':R,'mass_kg':mass,'locked':LOCK,'actuators_disabled':off,'ik_rms_cm_mean':float(100*np.mean(rms[-400:])),'ik_rms_cm_max':float(100*max(rms[-400:]))},open('/home/user/gait-card/stairs/scale_ik_summary.json','w'),indent=1,default=float)
