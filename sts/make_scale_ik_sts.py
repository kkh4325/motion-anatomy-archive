# -*- coding: utf-8 -*-
"""Scale + IK for the Gait120 sit-to-stand trial (key sts) on the Rajagopal 2016 model. Plug-in-Gait markers (39, one lateral knee and ankle marker per leg).
Segment scale factors are computed here from the standing (T-pose) trial and passed as manual scales, because the arms are abducted with the elbows bent in that
trial (marker-pair measurements across the shoulder and elbow would be wrong). Hip joint centres: mean of the Harrington 2007 and Davis 1991 regressions.
The marker placer then fits the markers to the standing trial. Wrists locked (hand markers not modelled).
usage: python3 sts/make_scale_ik_sts.py"""
import opensim as osim, numpy as np, json, os, re, collections
HOME='/home/user/gait-card'; SIM=f'{HOME}/rajagopal_sim'; EV=json.load(open(f'{HOME}/sts/sts_events.json')); SU=EV['subject']
osim.Logger.setLevelString('info'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry')
MASS=EV['mass']['kg']; T0,T1=EV['window']; S0,S1=0.0,0.09; STAT=SU['height_m']/1.70                       # generic model stature 1.70 m
trc=osim.TimeSeriesTableVec3(f'{SIM}/ExpData/static_sts.trc'); S={n:trc.getRowAtIndex(0)[i].to_numpy()/1000 for i,n in enumerate(trc.getColumnLabels())}
gm=osim.Model(f'{SIM}/generic_unscaled.osim'); gs=gm.initSystem(); GM=gm.getMarkerSet()
gl=lambda n: GM.get(n).getLocationInGround(gs).to_numpy()
d=lambda a,b: float(np.linalg.norm(a-b)); mid=lambda a,b: (a+b)/2
r=0.007; KW,AW=SU['knee_width_m'],SU['ankle_width_m']
# ---- segment lengths: subject (joint centres offset from the lateral markers by half the joint width + marker radius, along the lateral axis) vs generic
R={}
R['pelvis_x']=d(mid(S['RASI'],S['LASI']),mid(S['RPSI'],S['LPSI']))/d(mid(gl('RASI'),gl('LASI')),mid(gl('RPSI'),gl('LPSI')))
R['pelvis_z']=d(S['RASI'],S['LASI'])/d(gl('RASI'),gl('LASI')); R['pelvis_y']=(R['pelvis_x']+R['pelvis_z'])/2
for s_,sg in (('r',-1),('l',1)):
    U=s_.upper(); K=S[f'{U}KNE']+[0,0,sg*(KW/2+r)]; A=S[f'{U}ANK']+[0,0,sg*(AW/2+r)]; g=lambda b: gm.getBodySet().get(f'{b}_{s_}').getPositionInGround(gs).to_numpy()
    R[f'femur_{s_}']=d(S[f'{U}_HJC'],K)/d(g('femur'),g('tibia')); R[f'tibia_{s_}']=d(K,A)/d(g('tibia'),g('talus'))
    R[f'foot_{s_}']=np.hypot(*(S[f'{U}TOE']-S[f'{U}HEE'])[[0,2]])/0.212                                      # generic heel skin -> 2nd metatarsal head (dorsal), horizontal
R['leg']=np.mean([R[k] for k in ('femur_r','femur_l','tibia_r','tibia_l')])
for k in ('femur','tibia','foot'): R[k]=(R[k+'_r']+R[k+'_l'])/2
R['torso']=d(S['C7'],mid(S['RPSI'],S['LPSI']))/d(gl('C7'),mid(gl('RPSI'),gl('LPSI')))
fa=lambda U,sg: d(S[f'{U}ELB']+[-0.0,-(SU['elbow_width_m']/2+r) if False else 0,0],mid(S[f'{U}WRA'],S[f'{U}WRB']))
R['forearm']=(fa('R',1)+fa('L',1))/2/0.255; R['humerus']=STAT; R['stature']=STAT
print('ratios',{k:round(float(v),3) for k,v in R.items()})
SCALE={'pelvis':(R['pelvis_x'],R['pelvis_y'],R['pelvis_z']),'torso':(R['torso'],)*3}
for s_ in 'rl':
    for b in ('femur','patella'): SCALE[f'{b}_{s_}']=(R['femur'],)*3
    SCALE[f'tibia_{s_}']=(R['tibia'],)*3
    for b in ('talus','calcn','toes'): SCALE[f'{b}_{s_}']=(R['foot'],)*3
    SCALE[f'humerus_{s_}']=(R['humerus'],)*3
    for b in ('ulna','radius','hand'): SCALE[f'{b}_{s_}']=(R['forearm'],)*3
# ---- marker set (generic frames); trunk and head markers from the standing geometry relative to C7, divided by the torso scale
C7=np.array([-0.085,0.435,0.0017]); rel=lambda n:(C7+(S[n]-S['C7'])*[1,1,1]/R['torso']).round(4)
MK=[(n,'torso',rel(n)) for n in ('LFHD','RFHD','LBHD','RBHD','T10','CLAV','STRN','RBAK')]+[('C7','torso',C7),('RSHO','torso',(-0.003,0.435,0.150)),('LSHO','torso',(-0.003,0.435,-0.150))]
MK+=[('RASI','pelvis',(0.0095,0.0181,0.1285)),('LASI','pelvis',(0.0095,0.0181,-0.1285)),('RPSI','pelvis',(-0.155,0.035,0.045)),('LPSI','pelvis',(-0.155,0.035,-0.045))]
for U,s_,z in (('R','r',1),('L','l',-1)):
    hh,ht=S[f'{U}HEE'][1]/R['foot'],S[f'{U}TOE'][1]/R['foot']
    MK+=[(f'{U}UPA',f'humerus_{s_}',(0,-0.15,z*0.045)),(f'{U}ELB',f'humerus_{s_}',(0.005,-0.284,z*0.048)),(f'{U}FRM',f'radius_{s_}',(0.01,-0.13,z*0.03)),
         (f'{U}WRA',f'radius_{s_}',(0.0005,-0.225,z*0.05)),(f'{U}WRB',f'radius_{s_}',(-0.022,-0.225,-z*0.022)),
         (f'{U}_HJC',f'femur_{s_}',(0,0,0)),(f'{U}THI',f'femur_{s_}',(0.01,-0.15,z*0.08)),(f'{U}KNE',f'femur_{s_}',(0,-0.404,z*(KW/2+r)/R['femur'])),
         (f'{U}TIB',f'tibia_{s_}',(-0.01,-0.17,z*0.06)),(f'{U}ANK',f'tibia_{s_}',(-0.002,-0.3888,z*(AW/2+r+0.006)/R['tibia'])),
         (f'{U}HEE',f'calcn_{s_}',(-0.027,hh-0.012,z*-0.004)),(f'{U}TOE',f'calcn_{s_}',(0.184,ht-0.012,z*-0.006))]
FIX=('_HJC','RSHO','LSHO')
W ={'ASI':8,'PSI':10,'KNE':10,'ANK':10,'HEE':10,'TOE':10,'THI':1,'TIB':2,'C7':8,'T10':6,'CLAV':8,'STRN':6,'RBAK':1,'SHO':2,'UPA':1,'ELB':5,'FRM':1,'WR':5,'HD':0.2,'HJC':0}
WP={'ASI':10,'PSI':10,'KNE':8,'ANK':10,'HEE':10,'TOE':10,'THI':0,'TIB':0,'C7':10,'T10':2,'CLAV':8,'STRN':2,'RBAK':0,'SHO':1,'UPA':0,'ELB':5,'FRM':0,'WR':5,'HD':0,'HJC':5}
wt=lambda n,W: next(v for k,v in W.items() if k in n)
open(f'{SIM}/Scale/markerset_sts.xml','w').write('<OpenSimDocument Version="40000"><MarkerSet name="pig_rajagopal"><objects>\n'+''.join(f'<Marker name="{n}"><socket_parent_frame>/bodyset/{b}</socket_parent_frame><location>{l[0]:.5f} {l[1]:.5f} {l[2]:.5f}</location><fixed>{"true" if any(f in n for f in FIX) else "false"}</fixed></Marker>\n' for n,b,l in MK)+'</objects><groups/></MarkerSet></OpenSimDocument>')
# generic copy whose default arm posture is the T-pose of the standing trial (start value for the marker placer)
g2=osim.Model(f'{SIM}/generic_unscaled.osim'); cs=g2.updCoordinateSet()
for s_ in 'rl':
    for n,v in (('arm_add',-85),('elbow_flex',85),('pro_sup',85)): c=cs.get(f'{n}_{s_}'); c.setDefaultValue(float(np.radians(v)))
g2.finalizeConnections(); g2.printToXML(f'{SIM}/Scale/tmp_generic_tpose.osim')
task=lambda W: ''.join(f'<IKMarkerTask name="{n}"><apply>{"true" if wt(n,W)>0 else "false"}</apply><weight>{wt(n,W)}</weight></IKMarkerTask>' for n,_,_ in MK)
COORD0=''.join(f'<IKCoordinateTask name="{c}"><apply>true</apply><weight>{w}</weight><value_type>manual_value</value_type><value>0</value></IKCoordinateTask>' for c,w in (('subtalar_angle_r',.1),('subtalar_angle_l',.1),('mtp_angle_r',1),('mtp_angle_l',1),('lumbar_bending',.05),('lumbar_rotation',.05),('hip_rotation_r',.02),('hip_rotation_l',.02)))
open(f'{SIM}/Scale/scale_setup_sts.xml','w').write(f'''<?xml version="1.0" encoding="UTF-8" ?>
<OpenSimDocument Version="40000"><ScaleTool name="subject_scale_sts">
 <mass>{MASS}</mass><height>{SU['height_m']*1000}</height><age>{SU['age']}</age><notes>Gait120 {SU['id']}; manual segment scales from the standing trial (see sts/make_scale_ik_sts.py)</notes>
 <GenericModelMaker><model_file>tmp_generic_tpose.osim</model_file><marker_set_file>markerset_sts.xml</marker_set_file></GenericModelMaker>
 <ModelScaler><apply>true</apply><scaling_order> manualScale</scaling_order><MeasurementSet><objects/><groups/></MeasurementSet>
  <ScaleSet><objects>{''.join(f'<Scale><segment>{b}</segment><scales> {v[0]:.5f} {v[1]:.5f} {v[2]:.5f}</scales><apply>true</apply></Scale>' for b,v in SCALE.items())}</objects><groups/></ScaleSet>
  <marker_file>../ExpData/static_sts.trc</marker_file><time_range> {S0} {S1}</time_range><preserve_mass_distribution>true</preserve_mass_distribution>
  <output_model_file>subject_scaled_sts_noMP.osim</output_model_file><output_scale_file>scaleSet_applied_sts.xml</output_scale_file></ModelScaler>
 <MarkerPlacer><apply>true</apply><IKTaskSet><objects>{task(WP)}{COORD0}</objects><groups/></IKTaskSet><marker_file>../ExpData/static_sts.trc</marker_file><time_range> {S0} {S1}</time_range>
  <output_motion_file>scale_output_sts.mot</output_motion_file><output_model_file>subject_scaled_sts_raw.osim</output_model_file><output_marker_file>subject_scaled_sts_markerset.xml</output_marker_file><max_marker_movement>-1</max_marker_movement></MarkerPlacer>
</ScaleTool></OpenSimDocument>''')
LOG=f'{SIM}/opensim_pipeline_sts.log'; open(LOG,'w').close()
os.chdir(f'{SIM}/Scale'); osim.Logger.removeFileSink(); osim.Logger.addFileSink(LOG); osim.ScaleTool('scale_setup_sts.xml').run()
sc=osim.Storage('scale_output_sts.mot'); lb=[sc.getColumnLabels().get(i) for i in range(sc.getColumnLabels().getSize())]; stand={n:round(sc.getStateVector(0).getData().get(i-1),2) for i,n in enumerate(lb) if i}
print('standing pose',stand)
# ---- wrists locked; default pose restored
m=osim.Model('subject_scaled_sts_raw.osim'); cs=m.updCoordinateSet(); LOCK=['wrist_flex_r','wrist_flex_l','wrist_dev_r','wrist_dev_l']
g0=osim.Model(f'{SIM}/generic_unscaled.osim')
for i in range(cs.getSize()): c=cs.get(i); c.setDefaultValue(g0.getCoordinateSet().get(c.getName()).getDefaultValue())
for n in LOCK: c=cs.get(n); c.setDefaultValue(0.0); c.setDefaultLocked(True)
fs=m.updForceSet(); off=[]
for i in range(fs.getSize()):
    ca=osim.CoordinateActuator.safeDownCast(fs.get(i))
    if ca is not None and ca.get_coordinate() in LOCK: ca.set_appliesForce(False); off.append(fs.get(i).getName())
m.finalizeConnections(); st=m.initSystem(); m.printToXML('subject_scaled_sts.osim')
mass=sum(m.getBodySet().get(i).getMass() for i in range(m.getBodySet().getSize())); print('mass',round(mass,2),'actuators off',off)
mv={}
for n,b,l in MK: mv[n]=round(float(np.linalg.norm(m.getMarkerSet().get(n).get_location().to_numpy()-np.array(l)*np.array(SCALE.get(b,(1,1,1))))*100),1)
print('placer marker moves (cm)',mv)
# ---- IK
os.makedirs(f'{SIM}/IK/results_sts',exist_ok=True); os.chdir(f'{SIM}/IK'); ik=osim.InverseKinematicsTool(); ik.setName('sts'); ik.set_model_file('../Scale/subject_scaled_sts.osim'); ik.set_marker_file('../ExpData/motion_capture_sts.trc')
ik.set_time_range(0,T0); ik.set_time_range(1,T1); ik.set_output_motion_file('results_sts/ik_output_sts.mot'); ik.set_report_errors(True); ik.set_results_directory('results_sts'); ik.set_accuracy(1e-6); q=ik.upd_IKTaskSet()
for n,_,_ in MK:
    if wt(n,W)>0: k=osim.IKMarkerTask(); k.setName(n); k.setWeight(wt(n,W)); k.setApply(True); q.cloneAndAppend(k)
for n,w in (('arm_rot_r',.01),('arm_rot_l',.01),('mtp_angle_r',1),('mtp_angle_l',1)):
    k=osim.IKCoordinateTask(); k.setName(n); k.setWeight(w); k.setApply(True); k.setValueType(osim.IKCoordinateTask.ManualValue); k.setValue(0.0); q.cloneAndAppend(k)
ik.printToXML('ik_setup_sts.xml'); p0=os.path.getsize(LOG); osim.InverseKinematicsTool('ik_setup_sts.xml').run()
txt=open(LOG).read()[p0:]; rms=[float(x) for x in re.findall(r'marker error: RMS = ([\d.e+-]+)',txt)]; mx=re.findall(r'max = ([\d.e+-]+) \((\w+)\)',txt)
print('IK frames',len(rms),'RMS mean cm',round(100*np.mean(rms),2),'max of RMS',round(100*max(rms),2),'worst',collections.Counter(b for _,b in mx).most_common(5),'max err',max(float(v) for v,_ in mx))
A=osim.TimeSeriesTable('results_sts/ik_output_sts.mot'); rng={c:(round(float(A.getDependentColumn(c).to_numpy()[0]),1),round(float(A.getDependentColumn(c).to_numpy().max()),1),round(float(A.getDependentColumn(c).to_numpy()[-1]),1)) for c in A.getColumnLabels()}
for c,v in rng.items(): print(f'  {c:18s} start {v[0]:7.1f} max {v[1]:7.1f} end {v[2]:7.1f}')
json.dump({'ratios':{k:float(v) for k,v in R.items()},'scales':{k:list(map(float,v)) for k,v in SCALE.items()},'mass_kg':mass,'locked':LOCK,'actuators_disabled':off,'ik_rms_cm_mean':100*float(np.mean(rms)),'ik_rms_cm_max':100*max(rms),'marker_weights':W,'placer_weights':WP,'standing_pose_deg':stand,'placer_moves_cm':mv,'angles_start_max_end_deg':rng},open(f'{HOME}/sts/scale_ik_summary_sts.json','w'),indent=1)
