# -*- coding: utf-8 -*-
"""Scale + IK for the OpenBiomechanics pitch (key pitch) on the Rajagopal 2016 model (45 markers, medial and lateral elbow, knee and ankle markers).
Shoulder: the model's flexion-adduction-rotation sequence is singular at 90 deg of abduction, which is where a pitcher's arm is, so both shoulder joints get the
plane of elevation - elevation - axial rotation sequence (Y-X-Y). The coordinate names are kept so that the rest of the pipeline works, but for this key
arm_flex = plane of elevation (0 = out to the side, + = forward), arm_add = -(elevation), arm_rot = axial rotation (+ internal). Same body poses, other numbers.
Shoulder girdle: collarbone and shoulder blade are one light body per side (scapula_r/l) that turns about the sternoclavicular joint (clav_elev + = up, clav_prot + =
forward), driven by the acromion marker. Without it the rigid trunk of the model is dragged along by the arm. Not measured: the tilt of the blade on the rib cage.
Segment scales: joint-centre distances in the T-pose static trial. usage: python3 pitch/make_scale_ik_pitch.py"""
import os; K=os.environ.get('GC_PK','pitch')   # key of the pitching trial: pitch (Card 07), pitch2 (Card 08)
import opensim as osim, numpy as np, json, os, re, collections
HOME='/home/user/gait-card'; SIM=f'{HOME}/rajagopal_sim'; EV=json.load(open(f'{HOME}/pitch/{K}_events.json'))
osim.Logger.setLevelString('info'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry')
TR=json.load(open(f'{HOME}/pitch/trials.json'))[K]; MASS,HGT,AGE=TR['mass_kg'],TR['height_m'],TR['age']; T0,T1=0.0,round(EV['data_end']-1e-4,4); r=0.007
trc=osim.TimeSeriesTableVec3(f'{SIM}/ExpData/static_{K}.trc'); S={n:trc.getRowAtIndex(0)[i].to_numpy()/1000 for i,n in enumerate(trc.getColumnLabels())}
# ---- generic model with the Y-X-Y shoulder
s=open(f'{SIM}/generic_unscaled.osim',encoding='utf-8').read()
SC=(0.034,0.440,0.015); MG=1.0            # sternoclavicular joint in the generic torso frame (medial end of the registered collarbone), mass of each girdle body
for side,sg in (('r',1),('l',-1)):
    j=re.search(r'<CustomJoint name="acromial_%s">.*?</CustomJoint>'%side,s,re.S).group(0); n=j
    ax=re.findall(r'<axis>[^<]*</axis>',j)[:3]; new=[f'<axis>0 {sg} 0</axis>',f'<axis>{sg} 0 0</axis>',f'<axis>0 {sg} 0.002</axis>']   # 0.1 deg off the first axis: OpenSim refuses two identical axes
    pos=0; out=''
    for k in range(3): i=n.index('<axis>',pos); e=n.index('</axis>',i)+7; out+=n[pos:i]+new[k]; pos=e
    n=out+n[pos:]
    for c in ('arm_flex','arm_add','arm_rot'):
        b=re.search(r'<Coordinate name="%s_%s">.*?</Coordinate>'%(c,side),n,re.S).group(0)
        n=n.replace(b,re.sub(r'<clamped>true','<clamped>false',re.sub(r'<range>[^<]*</range>','<range>-4.7 4.7</range>',b)))
    # shoulder girdle body between torso and humerus
    i=n.index('<PhysicalOffsetFrame name="torso_offset">'); e=n.index('</PhysicalOffsetFrame>',i); fr=n[i:e]
    fr=fr.replace('/bodyset/torso',f'/bodyset/scapula_{side}'); fr=re.sub(r'<translation>[^<]*</translation>',f'<translation>{0.003155-SC[0]:.6f} {0.3715-SC[1]:.6f} {sg*(0.17-SC[2]):.6f}</translation>',fr); n=n[:i]+fr.replace('name="torso_offset"','name="girdle_offset"')+n[e:]
    n=n.replace('<socket_parent_frame>torso_offset<','<socket_parent_frame>girdle_offset<')
    cj=f'''<CustomJoint name="sternoclavicular_{side}"><socket_parent_frame>torso_offset</socket_parent_frame><socket_child_frame>scapula_{side}_offset</socket_child_frame>
<coordinates><Coordinate name="clav_elev_{side}"><default_value>0</default_value><range>-1.2 1.2</range><clamped>false</clamped></Coordinate><Coordinate name="clav_prot_{side}"><default_value>0</default_value><range>-1.2 1.2</range><clamped>false</clamped></Coordinate></coordinates>
<frames><PhysicalOffsetFrame name="torso_offset"><socket_parent>/bodyset/torso</socket_parent><translation>{SC[0]} {SC[1]} {sg*SC[2]}</translation><orientation>0 0 0</orientation></PhysicalOffsetFrame>
<PhysicalOffsetFrame name="scapula_{side}_offset"><socket_parent>/bodyset/scapula_{side}</socket_parent><translation>0 0 0</translation><orientation>0 0 0</orientation></PhysicalOffsetFrame></frames>
<SpatialTransform><TransformAxis name="rotation1"><coordinates>clav_elev_{side}</coordinates><axis>{-sg} 0 0</axis><LinearFunction name="function"><coefficients>1 0</coefficients></LinearFunction></TransformAxis>
<TransformAxis name="rotation2"><coordinates>clav_prot_{side}</coordinates><axis>0 {sg} 0</axis><LinearFunction name="function"><coefficients>1 0</coefficients></LinearFunction></TransformAxis>
<TransformAxis name="rotation3"><coordinates></coordinates><axis>0 0 1</axis><Constant name="function"><value>0</value></Constant></TransformAxis>
<TransformAxis name="translation1"><coordinates></coordinates><axis>1 0 0</axis><Constant name="function"><value>0</value></Constant></TransformAxis><TransformAxis name="translation2"><coordinates></coordinates><axis>0 1 0</axis><Constant name="function"><value>0</value></Constant></TransformAxis><TransformAxis name="translation3"><coordinates></coordinates><axis>0 0 1</axis><Constant name="function"><value>0</value></Constant></TransformAxis></SpatialTransform></CustomJoint>
'''
    s=s.replace(j,cj+n); print('shoulder',side,ax,'->',new)
    s=s.replace('<Body name="humerus_%s">'%side,f'<Body name="scapula_{side}"><mass>{MG}</mass><mass_center>-0.05 -0.03 {sg*0.10}</mass_center><inertia>0.0025 0.0025 0.0015 0 0 0</inertia></Body>\n<Body name="humerus_{side}">',1)
b=re.search(r'<Body name="torso">.*?</inertia>',s,re.S).group(0); s=s.replace(b,re.sub(r'<mass>[^<]*',lambda q:'<mass>%.4f'%(float(q.group(0)[6:])-2*MG),b))
for c in ('pelvis_tilt','pelvis_list','pelvis_rotation','elbow_flex_r','elbow_flex_l','pro_sup_r','pro_sup_l','wrist_flex_r','wrist_flex_l','wrist_dev_r','wrist_dev_l','lumbar_extension','lumbar_bending','lumbar_rotation','hip_rotation_r','hip_rotation_l','hip_adduction_r','hip_adduction_l','hip_flexion_r','hip_flexion_l','subtalar_angle_r','subtalar_angle_l','ankle_angle_r','ankle_angle_l'):
    b=re.search(r'<Coordinate name="%s">.*?</Coordinate>'%c,s,re.S).group(0); s=s.replace(b,re.sub(r'<locked>true','<locked>false',re.sub(r'<clamped>true','<clamped>false',b)) if c.startswith('wrist') else re.sub(r'<clamped>true','<clamped>false',b))
GEN=f'{SIM}/Scale/generic_{K}.osim'; open(GEN,'w',encoding='utf-8').write(s)
gm=osim.Model(GEN); gs=gm.initSystem(); GM=gm.getMarkerSet(); gl=lambda n: GM.get(n).getLocationInGround(gs).to_numpy()
d=lambda a,b: float(np.linalg.norm(a-b)); mid=lambda a,b:(a+b)/2; g=lambda b: gm.getBodySet().get(b).getPositionInGround(gs).to_numpy()
# ---- subject joint centres
ASI=mid(S['RASI'],S['LASI']); PSI=mid(S['RPSI'],S['LPSI']); pw=d(S['RASI'],S['LASI']); pd=d(ASI,PSI); leg=np.mean([d(S[f'{U}ASI'],mid(S[f'{U}ANK'],S[f'{U}MANK'])) for U in 'RL'])
ez=(S['RASI']-S['LASI'])/pw; ex=(ASI-PSI)-((ASI-PSI)@ez)*ez; ex/=np.linalg.norm(ex); ey=np.cross(ez,ex)
HJC={'R':ASI+ex*(-0.24*pd-0.0099)+ey*(-0.30*pw-0.0109)+ez*(0.33*pw+0.0073),'L':ASI+ex*(-0.24*pd-0.0099)+ey*(-0.30*pw-0.0109)-ez*(0.33*pw+0.0073)}   # Harrington 2007
JC={}
for U in 'RL': JC[U]={'hip':HJC[U],'knee':mid(S[f'{U}KNE'],S[f'{U}MKNE']),'ank':mid(S[f'{U}ANK'],S[f'{U}MANK']),'elb':mid(S[f'{U}ELB'],S[f'{U}MELB']),'wri':mid(S[f'{U}WRA'],S[f'{U}WRB']),'sho':S[f'{U}SHO']+np.array([0.0,-0.045,0.0])}
R={'pelvis_x':pd/d(mid(gl('RASI'),gl('LASI')),mid(gl('RPSI'),gl('LPSI'))),'pelvis_z':pw/d(gl('RASI'),gl('LASI'))}; R['pelvis_y']=(R['pelvis_x']+R['pelvis_z'])/2
two=lambda f: float(np.mean([f('R','r'),f('L','l')]))
R['femur']=two(lambda U,s_: d(JC[U]['hip'],JC[U]['knee'])/d(g(f'femur_{s_}'),g(f'tibia_{s_}'))); R['tibia']=two(lambda U,s_: d(JC[U]['knee'],JC[U]['ank'])/d(g(f'tibia_{s_}'),g(f'talus_{s_}')))
R['foot']=two(lambda U,s_: np.hypot(*(S[f'{U}TOE']-S[f'{U}HEE'])[[0,2]])/0.212)
R['torso']=d(S['C7'],PSI)/d(gl('C7'),mid(gl('RPSI'),gl('LPSI')))
R['humerus']=two(lambda U,s_: d(JC[U]['sho'],JC[U]['elb'])/d(g(f'humerus_{s_}'),g(f'ulna_{s_}'))); R['forearm']=two(lambda U,s_: d(JC[U]['elb'],JC[U]['wri'])/d(g(f'ulna_{s_}'),g(f'hand_{s_}')))
R['humerus_tpose']=R['humerus']; R['humerus']=float(os.environ.get('GC_HUM',R['humerus'])); GW=float(os.environ.get('GC_GW',0.1)); R['stature']=HGT/1.70; print('ratios',{k:round(v,3) for k,v in R.items()})
SCALE={'pelvis':(R['pelvis_x'],R['pelvis_y'],R['pelvis_z']),'torso':(R['torso'],)*3}
for s_ in 'rl':
    for b in ('femur','patella'): SCALE[f'{b}_{s_}']=(R['femur'],)*3
    SCALE[f'tibia_{s_}']=(R['tibia'],)*3
    for b in ('talus','calcn','toes'): SCALE[f'{b}_{s_}']=(R['foot'],)*3
    SCALE[f'humerus_{s_}']=(R['humerus'],)*3; SCALE[f'scapula_{s_}']=(R['torso'],)*3
    for b in ('ulna','radius','hand'): SCALE[f'{b}_{s_}']=(R['forearm'],)*3
C7=np.array([-0.085,0.435,0.0017]); rel=lambda n:(C7+(S[n]-S['C7'])/R['torso']).round(4)
MK=[(n,'torso',rel(n)) for n in ('LFHD','RFHD','LBHD','RBHD','T10','CLAV','STRN','RBAK')]+[('C7','torso',C7),('RSHO','scapula_r',(-0.037,-0.005,0.135)),('LSHO','scapula_l',(-0.037,-0.005,-0.135))]
MK+=[('RASI','pelvis',(0.0095,0.0181,0.1285)),('LASI','pelvis',(0.0095,0.0181,-0.1285)),('RPSI','pelvis',(-0.155,0.035,0.045)),('LPSI','pelvis',(-0.155,0.035,-0.045))]
for U,s_,z in (('R','r',1),('L','l',-1)):
    kw=d(S[f'{U}KNE'],S[f'{U}MKNE'])/2/R['femur']; aw=d(S[f'{U}ANK'],S[f'{U}MANK'])/2/R['tibia']; ew=d(S[f'{U}ELB'],S[f'{U}MELB'])/2/R['humerus']; ank=JC[U]['ank'][1]
    hh,ht=(S[f'{U}HEE'][1]-ank)/R['foot'],(S[f'{U}TOE'][1]-ank)/R['foot']
    MK+=[(f'{U}UPA',f'humerus_{s_}',(0,-0.15,z*0.045)),(f'{U}ELB',f'humerus_{s_}',(0.005,-0.286,z*ew)),(f'{U}MELB',f'humerus_{s_}',(0.005,-0.286,-z*ew)),(f'{U}FRM',f'radius_{s_}',(0.01,-0.13,z*0.03)),
         (f'{U}WRA',f'radius_{s_}',(0.0005,-0.225,z*0.05)),(f'{U}WRB',f'radius_{s_}',(-0.022,-0.225,-z*0.022)),(f'{U}FIN',f'hand_{s_}',(0.0,-0.075,z*0.015)),
         (f'{U}THI',f'femur_{s_}',(0.01,-0.15,z*0.08)),(f'{U}KNE',f'femur_{s_}',(0,-0.404,z*kw)),(f'{U}MKNE',f'femur_{s_}',(0,-0.404,-z*kw)),
         (f'{U}TIB',f'tibia_{s_}',(-0.01,-0.17,z*0.06)),(f'{U}ANK',f'tibia_{s_}',(-0.002,-0.3888,z*aw)),(f'{U}MANK',f'tibia_{s_}',(-0.002,-0.3888,-z*aw)),
         (f'{U}HEE',f'calcn_{s_}',(-0.027,0.042+hh,z*-0.004)),(f'{U}TOE',f'calcn_{s_}',(0.184,0.042+ht,z*-0.006))]
FIX=('RSHO','LSHO')
W ={'ASI':10,'PSI':10,'MKNE':8,'KNE':10,'MANK':8,'ANK':10,'HEE':10,'TOE':10,'THI':1,'TIB':1,'C7':8,'T10':8,'CLAV':8,'STRN':8,'RBAK':1,'SHO':2,'UPA':0.5,'MELB':10,'ELB':10,'FRM':1,'WR':10,'FIN':4,'HD':0.3}
WP={'ASI':10,'PSI':10,'MKNE':8,'KNE':8,'MANK':10,'ANK':10,'HEE':10,'TOE':10,'THI':0,'TIB':0,'C7':10,'T10':2,'CLAV':8,'STRN':2,'RBAK':0,'SHO':5,'UPA':0,'MELB':8,'ELB':8,'FRM':0,'WR':8,'FIN':1,'HD':0}
wt=lambda n,W: next(v for k,v in W.items() if k in n)
open(f'{SIM}/Scale/markerset_{K}.xml','w').write('<OpenSimDocument Version="40000"><MarkerSet name="obp_rajagopal"><objects>\n'+''.join(f'<Marker name="{n}"><socket_parent_frame>/bodyset/{b}</socket_parent_frame><location>{l[0]:.5f} {l[1]:.5f} {l[2]:.5f}</location><fixed>{"true" if n in FIX else "false"}</fixed></Marker>\n' for n,b,l in MK)+'</objects><groups/></MarkerSet></OpenSimDocument>')
g2=osim.Model(GEN); cs=g2.updCoordinateSet()
for s_ in 'rl':
    for n,v in (('arm_add',-88),('elbow_flex',10),('pro_sup',85)): cs.get(f'{n}_{s_}').setDefaultValue(float(np.radians(v)))
g2.finalizeConnections(); g2.printToXML(f'{SIM}/Scale/tmp_generic_tpose_{K}.osim')
task=lambda W: ''.join(f'<IKMarkerTask name="{n}"><apply>{"true" if wt(n,W)>0 else "false"}</apply><weight>{wt(n,W)}</weight></IKMarkerTask>' for n,_,_ in MK)
COORD0=''.join(f'<IKCoordinateTask name="{c}"><apply>true</apply><weight>{w}</weight><value_type>manual_value</value_type><value>0</value></IKCoordinateTask>' for c,w in (('subtalar_angle_r',.1),('subtalar_angle_l',.1),('mtp_angle_r',1),('mtp_angle_l',1),('lumbar_bending',.05),('lumbar_rotation',.05),('hip_rotation_r',.02),('hip_rotation_l',.02),('wrist_flex_r',1),('wrist_flex_l',1),('wrist_dev_r',1),('wrist_dev_l',1)))
open(f'{SIM}/Scale/scale_setup_{K}.xml','w').write(f'''<?xml version="1.0" encoding="UTF-8" ?>
<OpenSimDocument Version="40000"><ScaleTool name="subject_scale_{K}">
 <mass>{MASS}</mass><height>{HGT*1000}</height><age>{AGE}</age><notes>OpenBiomechanics session {TR['session_pitch'].split('_')[0]}; manual segment scales from the static trial (see pitch/make_scale_ik_pitch.py)</notes>
 <GenericModelMaker><model_file>tmp_generic_tpose_{K}.osim</model_file><marker_set_file>markerset_{K}.xml</marker_set_file></GenericModelMaker>
 <ModelScaler><apply>true</apply><scaling_order> manualScale</scaling_order><MeasurementSet><objects/><groups/></MeasurementSet>
  <ScaleSet><objects>{''.join(f'<Scale><segment>{b}</segment><scales> {v[0]:.5f} {v[1]:.5f} {v[2]:.5f}</scales><apply>true</apply></Scale>' for b,v in SCALE.items())}</objects><groups/></ScaleSet>
  <marker_file>../ExpData/static_{K}.trc</marker_file><time_range> 0 0.02</time_range><preserve_mass_distribution>true</preserve_mass_distribution>
  <output_model_file>subject_scaled_{K}_noMP.osim</output_model_file><output_scale_file>scaleSet_applied_{K}.xml</output_scale_file></ModelScaler>
 <MarkerPlacer><apply>true</apply><IKTaskSet><objects>{task(WP)}{COORD0}</objects><groups/></IKTaskSet><marker_file>../ExpData/static_{K}.trc</marker_file><time_range> 0 0.02</time_range>
  <output_motion_file>scale_output_{K}.mot</output_motion_file><output_model_file>subject_scaled_{K}_raw.osim</output_model_file><output_marker_file>subject_scaled_{K}_markerset.xml</output_marker_file><max_marker_movement>-1</max_marker_movement></MarkerPlacer>
</ScaleTool></OpenSimDocument>''')
LOG=f'{SIM}/opensim_pipeline_{K}.log'; open(LOG,'w').close()
os.chdir(f'{SIM}/Scale'); osim.Logger.removeFileSink(); osim.Logger.addFileSink(LOG); osim.ScaleTool(f'scale_setup_{K}.xml').run()
sc=osim.Storage(f'scale_output_{K}.mot'); lb=[sc.getColumnLabels().get(i) for i in range(sc.getColumnLabels().getSize())]; stand={n:round(sc.getStateVector(0).getData().get(i-1),2) for i,n in enumerate(lb) if i}
print('static pose',stand)
m=osim.Model(f'subject_scaled_{K}_raw.osim'); cs=m.updCoordinateSet()
for i in range(cs.getSize()): c=cs.get(i); c.setDefaultValue(gm.getCoordinateSet().get(c.getName()).getDefaultValue())
m.finalizeConnections(); st=m.initSystem(); m.printToXML(f'subject_scaled_{K}.osim'); mass=sum(m.getBodySet().get(i).getMass() for i in range(m.getBodySet().getSize()))
mv={n:round(float(np.linalg.norm(m.getMarkerSet().get(n).get_location().to_numpy()-np.array(l)*np.array(SCALE.get(b,(1,1,1))))*100),1) for n,b,l in MK}; print('mass',round(mass,2),'placer moves cm',mv)
# ---- IK
os.makedirs(f'{SIM}/IK/results_{K}',exist_ok=True); os.chdir(f'{SIM}/IK'); ik=osim.InverseKinematicsTool(); ik.setName(K); ik.set_model_file(f'../Scale/subject_scaled_{K}.osim'); ik.set_marker_file(f'../ExpData/motion_capture_{K}.trc')
ik.set_time_range(0,T0); ik.set_time_range(1,T1); ik.set_output_motion_file(f'results_{K}/ik_output_{K}.mot'); ik.set_report_errors(True); ik.set_report_marker_locations(True); ik.set_results_directory(f'results_{K}'); ik.set_accuracy(1e-6); q=ik.upd_IKTaskSet()
for n,_,_ in MK:
    if wt(n,W)>0: k=osim.IKMarkerTask(); k.setName(n); k.setWeight(wt(n,W)); k.setApply(True); q.cloneAndAppend(k)
for n,w in (('mtp_angle_r',.05),('mtp_angle_l',.05),('clav_elev_r',GW),('clav_elev_l',GW),('clav_prot_r',GW),('clav_prot_l',GW),('wrist_flex_r',.003),('wrist_dev_r',.003),('wrist_flex_l',.05),('wrist_dev_l',.05)):
    k=osim.IKCoordinateTask(); k.setName(n); k.setWeight(w); k.setApply(True); k.setValueType(osim.IKCoordinateTask.ManualValue); k.setValue(0.0); q.cloneAndAppend(k)
ik.printToXML(f'ik_setup_{K}.xml'); p0=os.path.getsize(LOG); osim.InverseKinematicsTool(f'ik_setup_{K}.xml').run()
txt=open(LOG).read()[p0:]; rms=[float(x) for x in re.findall(r'marker error: RMS = ([\d.e+-]+)',txt)]; mx=re.findall(r'max = ([\d.e+-]+) \((\w+)\)',txt)
print('IK frames',len(rms),'RMS mean cm',round(100*np.mean(rms),2),'max of RMS',round(100*max(rms),2),'at',np.argmax(rms)/360,'worst',collections.Counter(b for _,b in mx).most_common(6),'max err',max(float(v) for v,_ in mx))
json.dump({'ratios':R,'scales':{k:list(map(float,v)) for k,v in SCALE.items()},'mass_kg':mass,'height_m':HGT,'locked':[],'actuators_disabled':[],'ik_rms_cm_mean':100*float(np.mean(rms)),'ik_rms_cm_max':100*max(rms),'marker_weights':W,'placer_weights':WP,'static_pose_deg':stand,'placer_moves_cm':mv},open(f'{HOME}/pitch/scale_ik_summary_{K}.json','w'),indent=1)
