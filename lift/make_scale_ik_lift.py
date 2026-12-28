# -*- coding: utf-8 -*-
"""Scale + IK for the two MMH lifts (keys stoop, squat; one scaled model, name lift) on the Rajagopal 2016 model. Plug-in-Gait markers (39, one lateral knee and ankle marker per leg).
The dataset has no static trial: the quiet standing between two lifts (arms hanging) is used instead. Segment scale factors are computed here and passed as manual scales. Hip joint centres: mean of the Harrington 2007 and Davis 1991 regressions.
The marker placer then fits the markers to the standing trial. Wrists locked (hand markers not modelled).
usage: python3 lift/make_scale_ik_lift.py"""
import opensim as osim, numpy as np, json, os, re, collections, sys
HOME='/home/user/gait-card'; SIM=f'{HOME}/rajagopal_sim'; EV=json.load(open(f'{HOME}/lift/lift_events.json')); SU=EV['subject']
osim.Logger.setLevelString('info'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry')
MASS=EV['mass']['kg']; S0,S1=0.0,0.09; STAT=SU['height_m']/1.70                       # generic model stature 1.70 m
trc=osim.TimeSeriesTableVec3(f'{SIM}/ExpData/static_lift.trc'); S={n:trc.getRowAtIndex(0)[i].to_numpy()/1000 for i,n in enumerate(trc.getColumnLabels())}
gm=osim.Model(f'{SIM}/generic_unscaled.osim'); gs=gm.initSystem(); GM=gm.getMarkerSet()
gl=lambda n: GM.get(n).getLocationInGround(gs).to_numpy()
d=lambda a,b: float(np.linalg.norm(a-b)); mid=lambda a,b: (a+b)/2
r=0.007; KW,AW=SU['knee_width_m'],SU['ankle_width_m']
sys.path.insert(0,f'{HOME}/lift'); from knee_centre import knee_centres
KC,KINFO=knee_centres(KW,AW); print('functional knee centres',KINFO); S['RKJC'],S['LKJC']=KC['R'],KC['L']
# ---- segment lengths: subject (joint centres offset from the lateral markers by half the joint width + marker radius, along the lateral axis) vs generic
R={}
R['pelvis_x']=d(mid(S['RASI'],S['LASI']),mid(S['RPSI'],S['LPSI']))/d(mid(gl('RASI'),gl('LASI')),mid(gl('RPSI'),gl('LPSI')))
R['pelvis_z']=d(S['RASI'],S['LASI'])/d(gl('RASI'),gl('LASI')); R['pelvis_y']=(R['pelvis_x']+R['pelvis_z'])/2
for s_,sg in (('r',-1),('l',1)):
    U=s_.upper(); K=KC[U]; A=S[f'{U}ANK']+[0,0,sg*(AW/2+r)]; g=lambda b: gm.getBodySet().get(f'{b}_{s_}').getPositionInGround(gs).to_numpy()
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
         (f'{U}_HJC',f'femur_{s_}',(0,0,0)),(f'{U}KJC',f'femur_{s_}',(0,-0.404,0)),(f'{U}THI',f'femur_{s_}',(0.01,-0.15,z*0.08)),(f'{U}KNE',f'femur_{s_}',(-KINFO[U]['marker_to_centre_forward_m'],-0.404+KINFO[U]['marker_to_centre_down_m']/R['femur'],z*(KW/2+r)/R['femur'])),
         (f'{U}TIB',f'tibia_{s_}',(-0.01,-0.17,z*0.06)),(f'{U}ANK',f'tibia_{s_}',(-0.002,-0.3888,z*(AW/2+r+0.006)/R['tibia'])),
         (f'{U}HEE',f'calcn_{s_}',(-0.027,hh-0.012,z*-0.004)),(f'{U}TOE',f'calcn_{s_}',(0.184,ht-0.012,z*-0.006))]
FIX=('_HJC','KJC','RSHO','LSHO')
W ={'KJC':0,'ASI':8,'PSI':10,'KNE':10,'ANK':10,'HEE':10,'TOE':10,'THI':1,'TIB':2,'C7':8,'T10':6,'CLAV':8,'STRN':6,'RBAK':0.05,'SHO':2,'UPA':0.1,'ELB':5,'FRM':0.2,'WR':5,'HD':0.2,'HJC':0}
WP={'KJC':10,'ASI':10,'PSI':10,'KNE':2,'ANK':10,'HEE':10,'TOE':10,'THI':0,'TIB':0,'C7':10,'T10':2,'CLAV':8,'STRN':2,'RBAK':0,'SHO':1,'UPA':0,'ELB':5,'FRM':0,'WR':5,'HD':0,'HJC':5}
wt=lambda n,W: next(v for k,v in W.items() if k in n)
open(f'{SIM}/Scale/markerset_lift.xml','w').write('<OpenSimDocument Version="40000"><MarkerSet name="pig_rajagopal"><objects>\n'+''.join(f'<Marker name="{n}"><socket_parent_frame>/bodyset/{b}</socket_parent_frame><location>{l[0]:.5f} {l[1]:.5f} {l[2]:.5f}</location><fixed>{"true" if any(f in n for f in FIX) else "false"}</fixed></Marker>\n' for n,b,l in MK)+'</objects><groups/></MarkerSet></OpenSimDocument>')
# generic copy as start value for the marker placer
g2=osim.Model(f'{SIM}/generic_unscaled.osim'); cs=g2.updCoordinateSet()
g2.finalizeConnections(); g2.printToXML(f'{SIM}/Scale/tmp_generic_lift.osim')
task=lambda W: ''.join(f'<IKMarkerTask name="{n}"><apply>{"true" if wt(n,W)>0 else "false"}</apply><weight>{wt(n,W)}</weight></IKMarkerTask>' for n,_,_ in MK)
COORD0=''.join(f'<IKCoordinateTask name="{c}"><apply>true</apply><weight>{w}</weight><value_type>manual_value</value_type><value>0</value></IKCoordinateTask>' for c,w in (('subtalar_angle_r',.1),('subtalar_angle_l',.1),('mtp_angle_r',1),('mtp_angle_l',1),('lumbar_bending',.05),('lumbar_rotation',.05),('hip_rotation_r',.02),('hip_rotation_l',.02)))
open(f'{SIM}/Scale/scale_setup_lift.xml','w').write(f'''<?xml version="1.0" encoding="UTF-8" ?>
<OpenSimDocument Version="40000"><ScaleTool name="subject_scale_lift">
 <mass>{MASS}</mass><height>{SU['height_m']*1000}</height><age>{SU['age']}</age><notes>MMH {SU['id']}; manual segment scales from the standing trial (see lift/make_scale_ik_lift.py)</notes>
 <GenericModelMaker><model_file>tmp_generic_lift.osim</model_file><marker_set_file>markerset_lift.xml</marker_set_file></GenericModelMaker>
 <ModelScaler><apply>true</apply><scaling_order> manualScale</scaling_order><MeasurementSet><objects/><groups/></MeasurementSet>
  <ScaleSet><objects>{''.join(f'<Scale><segment>{b}</segment><scales> {v[0]:.5f} {v[1]:.5f} {v[2]:.5f}</scales><apply>true</apply></Scale>' for b,v in SCALE.items())}</objects><groups/></ScaleSet>
  <marker_file>../ExpData/static_lift.trc</marker_file><time_range> {S0} {S1}</time_range><preserve_mass_distribution>true</preserve_mass_distribution>
  <output_model_file>subject_scaled_lift_noMP.osim</output_model_file><output_scale_file>scaleSet_applied_lift.xml</output_scale_file></ModelScaler>
 <MarkerPlacer><apply>true</apply><IKTaskSet><objects>{task(WP)}{COORD0}</objects><groups/></IKTaskSet><marker_file>../ExpData/static_lift.trc</marker_file><time_range> {S0} {S1}</time_range>
  <output_motion_file>scale_output_lift.mot</output_motion_file><output_model_file>subject_scaled_lift_raw.osim</output_model_file><output_marker_file>subject_scaled_lift_markerset.xml</output_marker_file><max_marker_movement>-1</max_marker_movement></MarkerPlacer>
</ScaleTool></OpenSimDocument>''')
names=[n for n in S if n not in ('RKJC','LKJC')]+['RKJC','LKJC']; tb=osim.TimeSeriesTableVec3(); tb.setColumnLabels(names)      # static trial with the two knee centres added
for i in range(12):
    row=osim.RowVectorVec3(len(names))
    for k_,n in enumerate(names): row[k_]=osim.Vec3(*(S[n]*1000).tolist())
    tb.appendRow(i/120,row)
tb.addTableMetaDataString('DataRate','120'); tb.addTableMetaDataString('Units','mm'); osim.TRCFileAdapter.write(tb,f'{SIM}/ExpData/static_lift.trc')
LOG=f'{SIM}/opensim_pipeline_lift.log'; open(LOG,'w').close()
os.chdir(f'{SIM}/Scale'); osim.Logger.removeFileSink(); osim.Logger.addFileSink(LOG); osim.ScaleTool('scale_setup_lift.xml').run()
sc=osim.Storage('scale_output_lift.mot'); lb=[sc.getColumnLabels().get(i) for i in range(sc.getColumnLabels().getSize())]; stand={n:round(sc.getStateVector(0).getData().get(i-1),2) for i,n in enumerate(lb) if i}
stand={k.split('/')[-2]:round(v*(1 if '_t' in k.split('/')[-2][-3:] else 57.29578),1) for k,v in stand.items() if k.endswith('/value') and '/jointset/' in k}; print('standing pose',{k:v for k,v in stand.items() if abs(v)>1})
# ---- wrists locked; default pose restored
m=osim.Model('subject_scaled_lift_raw.osim'); cs=m.updCoordinateSet(); LOCK=['wrist_flex_r','wrist_flex_l','wrist_dev_r','wrist_dev_l']
g0=osim.Model(f'{SIM}/generic_unscaled.osim')
for i in range(cs.getSize()): c=cs.get(i); c.setDefaultValue(g0.getCoordinateSet().get(c.getName()).getDefaultValue())
for n in LOCK: c=cs.get(n); c.setDefaultValue(0.0); c.setDefaultLocked(True)
fs=m.updForceSet(); off=[]
for i in range(fs.getSize()):
    ca=osim.CoordinateActuator.safeDownCast(fs.get(i))
    if ca is not None and ca.get_coordinate() in LOCK: ca.set_appliesForce(False); off.append(fs.get(i).getName())
for n,lo,hi in (('knee_angle',0,140),('ankle_angle',-50,50),('arm_flex',-90,150)):                       # ranges of the 2023 model (Lai 2017); the 2016 limits stop at 120 and 30 deg
    for s_ in 'rl': c=cs.get(f'{n}_{s_}'); c.setRangeMin(float(np.radians(lo))); c.setRangeMax(float(np.radians(hi)))
m.finalizeConnections(); st=m.initSystem(); m.printToXML('subject_scaled_lift.osim')
mass=sum(m.getBodySet().get(i).getMass() for i in range(m.getBodySet().getSize())); print('mass',round(mass,2),'actuators off',off)
mv={}
for n,b,l in MK: mv[n]=round(float(np.linalg.norm(m.getMarkerSet().get(n).get_location().to_numpy()-np.array(l)*np.array(SCALE.get(b,(1,1,1))))*100),1)
print('placer marker moves (cm)',mv)
# ---- IK
if 'scale' in sys.argv: sys.exit(0)
from scipy.signal import butter,filtfilt
OUTJ={}
for K in (sys.argv[1:] or ('stoop','squat')):
    T1=EV['trials'][K]['duration_s']; os.makedirs(f'{SIM}/IK/results_{K}',exist_ok=True); os.chdir(f'{SIM}/IK'); ik=osim.InverseKinematicsTool(); ik.setName(K); ik.set_model_file('../Scale/subject_scaled_lift.osim'); ik.set_marker_file(f'../ExpData/motion_capture_{K}.trc')
    ik.set_time_range(0,0.0); ik.set_time_range(1,T1); ik.set_output_motion_file(f'results_{K}/ik_output_{K}.mot'); ik.set_report_errors(True); ik.set_report_marker_locations(True); ik.set_results_directory(f'results_{K}'); ik.set_accuracy(1e-6); q=ik.upd_IKTaskSet()
    for n,_,_ in MK:
        if wt(n,W)>0: k=osim.IKMarkerTask(); k.setName(n); k.setWeight(wt(n,W)); k.setApply(True); q.cloneAndAppend(k)
    for n,w in (('arm_rot_r',.0002),('arm_rot_l',.0002),('mtp_angle_r',1),('mtp_angle_l',1)):
        k=osim.IKCoordinateTask(); k.setName(n); k.setWeight(w); k.setApply(True); k.setValueType(osim.IKCoordinateTask.ManualValue); k.setValue(0.0); q.cloneAndAppend(k)
    ik.printToXML(f'ik_setup_{K}.xml'); p0=os.path.getsize(LOG); osim.InverseKinematicsTool(f'ik_setup_{K}.xml').run()
    txt=open(LOG).read()[p0:]; rms=[float(x) for x in re.findall(r'marker error: RMS = ([\d.e+-]+)',txt)]; mx=re.findall(r'max = ([\d.e+-]+) \((\w+)\)',txt)
    print(K,'IK frames',len(rms),'RMS mean cm',round(100*np.mean(rms),2),'max of RMS',round(100*max(rms),2),'at frame',int(np.argmax(rms)),'worst',collections.Counter(b for _,b in mx).most_common(5),'max err',max(float(v) for v,_ in mx))
    from glob import glob
    ml=osim.TimeSeriesTable(sorted(glob(f'results_{K}/*ik_model_marker_locations.sto'))[-1]); ex=osim.TimeSeriesTableVec3(f'../ExpData/motion_capture_{K}.trc'); ERR={}
    for n,_,_ in MK:
        if wt(n,W)>0: ERR[n]=np.linalg.norm(np.stack([ml.getDependentColumn(f'{n}_t{x}').to_numpy() for x in 'xyz'],1)-np.array([ex.getDependentColumn(n)[i].to_numpy() for i in range(ex.getNumRows())])/1000,axis=1)*100
    body=[n for n in ERR if not any(f in n for f in ('RBAK','UPA','FRM','THI','HD'))]; BE=np.sqrt(np.mean([ERR[n]**2 for n in body],0)); print(K,'RMS over the',len(body),'weighted markers cm: mean',BE.mean().round(2),'max',BE.max().round(2),{n:(ERR[n].mean().round(1),ERR[n].max().round(1)) for n in ERR if ERR[n].max()>3})
    A=osim.TimeSeriesTable(f'results_{K}/ik_output_{K}.mot'); at=lambda c:A.getDependentColumn(c).to_numpy(); rng={c:(round(float(at(c)[0]),1),round(float(at(c).min()),1),round(float(at(c).max()),1),round(float(at(c)[-1]),1)) for c in A.getColumnLabels()}
    for c,v in rng.items():
        if c.endswith(('_r','tilt','extension')) and v[2]-v[1]>8: print(f'  {c:18s} start {v[0]:7.1f} min {v[1]:7.1f} max {v[2]:7.1f} end {v[3]:7.1f}')
    OUTJ[K]={'ik_rms_cm_tracked_markers':[round(float(BE.mean()),2),round(float(BE.max()),2)],'ik_rms_cm_mean':100*float(np.mean(rms)),'ik_rms_cm_max':100*max(rms),'angles_start_min_max_end_deg':rng}
json.dump({'ratios':{k:float(v) for k,v in R.items()},'scales':{k:list(map(float,v)) for k,v in SCALE.items()},'mass_kg':mass,'locked':LOCK,'functional_knee':KINFO,'actuators_disabled':off,'marker_weights':W,'placer_weights':WP,'standing_pose_deg':stand,'placer_moves_cm':mv,'trials':OUTJ},open(f'{HOME}/lift/scale_ik_summary_lift.json','w'),indent=1)
