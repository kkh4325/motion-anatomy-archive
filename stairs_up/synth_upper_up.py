#!/usr/bin/env python3
"""Synthetic (NOT measured) upper-body motion for the stair-ASCENT 3D viewer (copy of stairs/synth_upper.py with the ascent trial's files, cycle and a larger forward lean).

The Camargo 2021 dataset has no torso/arm markers, so the OpenSim pipeline ran with the
lumbar and shoulder coordinates locked (torso rigid on the pelvis, arms at the side).
For *visualization only* this script
  1. writes an unlocked copy of the adjusted model (subject_stairsup_viz.osim),
  2. writes a states file whose lumbar/arm columns hold a smooth synthetic pattern:
       torso kept near-vertical with a constant forward lean (counter-rotating pelvis tilt,
       70 % of pelvis list, 50 % of pelvis rotation), arms swinging anti-phase to the
       ipsilateral leg (5 deg +/- 7 deg flexion, 8 deg abduction, elbow 25 deg +/- 5 deg),
  3. recomputes ground transforms of torso/arm bodies at the viewer frame times and splices
     them into viewer motion files, keeping the original (fixed) transforms under 'bodies_fixed'
     so the viewer can toggle between the two.
Leg kinematics, kinetics, muscle paths and activations are untouched.
"""
import sys, json, re, numpy as np, pathlib
import opensim as osim

HOME=pathlib.Path('/home/user/gait-card'); SIM=HOME/'rajagopal_sim/CMC/stairsup'
MODEL_IN=SIM/'subject_stairsup_adjusted.osim'; MODEL_VIZ=SIM/'subject_stairsup_viz.osim'
STO_IN=SIM/'results/cmc_states_fixed.sto'; STO_OUT=SIM/'results/cmc_states_upper.sto'
_E=json.load(open(HOME/'stairs_up/stairsup_events.json')); RFS1,PERIOD=_E['RFS1'],_E['cycle_s']   # right foot strike, cycle duration (s) from the ascent events
LEAN_DEG=10.0                                 # constant forward lean of the torso in ground
K_LIST,K_ROT=0.7,0.5                          # fraction of pelvis list / rotation compensated at the lumbar joint
ARM_OFF,ARM_AMP,ARM_ABD=6.0,9.0,8.0           # deg: arm flexion offset, swing amplitude, abduction
ELB_OFF,ELB_AMP=26.0,6.0                      # deg: elbow flexion offset, amplitude
UPPER=['torso','humerus_r','ulna_r','radius_r','hand_r','humerus_l','ulna_l','radius_l','hand_l']
UNLOCK=['lumbar_extension','lumbar_bending','lumbar_rotation','arm_flex_r','arm_add_r','arm_rot_r','elbow_flex_r','pro_sup_r',
        'wrist_flex_r','wrist_dev_r','arm_flex_l','arm_add_l','arm_rot_l','elbow_flex_l','pro_sup_l','wrist_flex_l','wrist_dev_l']
D2R=np.pi/180

# ---------- 1. unlocked visualization model
txt=MODEL_IN.read_text()
n=0
for c in UNLOCK:
    m=re.search(r'(<Coordinate name="%s">.*?<locked>)true(</locked>)'%c,txt,re.S)
    if m: txt=txt[:m.start(2)-4]+'false'+txt[m.start(2):]; n+=1
txt=txt.replace('<Model name="','<Model name="viz_',1)
MODEL_VIZ.write_text(txt); print('unlocked',n,'coordinates ->',MODEL_VIZ.name)
model=osim.Model(str(MODEL_VIZ)); st0=model.initSystem()
cs=model.getCoordinateSet()
for c in UNLOCK: assert not cs.get(c).getLocked(st0), c

# ---------- helpers: torso orientation in ground as (forward lean, right lean, left yaw) in degrees
def body_angles(st,body='torso'):
    model.realizePosition(st); R=model.getBodySet().get(body).getTransformInGround(st).R()
    up=np.array([R.get(0,1),R.get(1,1),R.get(2,1)]); fw=np.array([R.get(0,0),R.get(1,0),R.get(2,0)])
    return np.degrees([np.arctan2(up[0],up[1]), np.arctan2(up[2],up[1]), np.arctan2(-fw[2],fw[0])])
def set_coords(st,vals):
    for k,v in vals.items(): cs.get(k).setValue(st,v,False)
    model.assemble(st); model.realizePosition(st)
def hand_pos(st,side):
    model.realizePosition(st); p=model.getBodySet().get('hand_'+side).getPositionInGround(st); return np.array([p.get(0),p.get(1),p.get(2)])

# sign conventions, found numerically instead of assumed
st=model.initSystem(); set_coords(st,{})
base=body_angles(st); s={}
for coord,idx in (('lumbar_extension',0),('lumbar_bending',1),('lumbar_rotation',2)):
    set_coords(st,{coord:10*D2R}); s[coord]=float(np.sign(body_angles(st)[idx]-base[idx])); set_coords(st,{coord:0})
for coord,idx in (('pelvis_tilt',0),('pelvis_list',1),('pelvis_rotation',2)):
    set_coords(st,{coord:10*D2R}); s[coord]=float(np.sign(body_angles(st)[idx]-base[idx])); set_coords(st,{coord:0})
for side in 'rl':
    h0=hand_pos(st,side)
    set_coords(st,{'arm_flex_'+side:20*D2R}); s['arm_flex_'+side]=float(np.sign(hand_pos(st,side)[0]-h0[0])); set_coords(st,{'arm_flex_'+side:0})
    set_coords(st,{'arm_add_'+side:20*D2R}); dz=hand_pos(st,side)[2]-h0[2]; s['arm_add_'+side]=float(np.sign(dz if side=='r' else -dz)); set_coords(st,{'arm_add_'+side:0})
print('sign conventions (+1 = coordinate positive gives forward lean / right lean / left yaw / hand forward / abduction):'); print(' ',s)

# ---------- 2. synthetic states
L=STO_IN.read_text().split('\n'); ih=[k for k,l in enumerate(L) if l.startswith('endheader')][0]
hdr=L[ih+1].split('\t'); rows=[l for l in L[ih+2:] if l.strip()]; D=np.array([[float(x) for x in l.split('\t')] for l in rows])
t=D[:,0]; col={h:i for i,h in enumerate(hdr)}
def V(c): return D[:,col[c]]
ptilt=V('/jointset/ground_pelvis/pelvis_tilt/value'); plist=V('/jointset/ground_pelvis/pelvis_list/value'); prot=V('/jointset/ground_pelvis/pelvis_rotation/value')
# torso-in-ground angles produced by the pelvis alone (lumbar 0), per row
ang=np.zeros((len(t),3))
for i in range(len(t)):
    set_coords(st,{'pelvis_tilt':ptilt[i],'pelvis_list':plist[i],'pelvis_rotation':prot[i]}); ang[i]=body_angles(st)
tgt=np.stack([np.full(len(t),LEAN_DEG), (1-K_LIST)*ang[:,1], (1-K_ROT)*ang[:,2]],1)   # desired torso angles in ground
lum=np.zeros((len(t),3))
for j,c in enumerate(['lumbar_extension','lumbar_bending','lumbar_rotation']): lum[:,j]=s[c]*(tgt[:,j]-ang[:,j])*D2R
# one Newton-like refinement (rotations compose non-additively)
for i in range(len(t)):
    set_coords(st,{'pelvis_tilt':ptilt[i],'pelvis_list':plist[i],'pelvis_rotation':prot[i],'lumbar_extension':lum[i,0],'lumbar_bending':lum[i,1],'lumbar_rotation':lum[i,2]})
    a=body_angles(st)
    for j,c in enumerate(['lumbar_extension','lumbar_bending','lumbar_rotation']): lum[i,j]+=s[c]*(tgt[i,j]-a[j])*D2R
phi=(t-RFS1)/PERIOD; cph=np.cos(2*np.pi*phi)
syn={'lumbar_extension':lum[:,0],'lumbar_bending':lum[:,1],'lumbar_rotation':lum[:,2],
     'arm_flex_r':s['arm_flex_r']*(ARM_OFF-ARM_AMP*cph)*D2R,'arm_flex_l':s['arm_flex_l']*(ARM_OFF+ARM_AMP*cph)*D2R,
     'arm_add_r':s['arm_add_r']*ARM_ABD*D2R*np.ones_like(t),'arm_add_l':s['arm_add_l']*ARM_ABD*D2R*np.ones_like(t),'arm_rot_r':0*t,'arm_rot_l':0*t,
     'elbow_flex_r':(ELB_OFF-ELB_AMP*cph)*D2R,'elbow_flex_l':(ELB_OFF+ELB_AMP*cph)*D2R,
     'pro_sup_r':0*t,'pro_sup_l':0*t,'wrist_flex_r':0*t,'wrist_flex_l':0*t,'wrist_dev_r':0*t,'wrist_dev_l':0*t}
JP={'lumbar_extension':'back','lumbar_bending':'back','lumbar_rotation':'back'}
def path(c):
    if c in JP: return '/jointset/%s/%s'%(JP[c],c)
    side=c[-1]; base=c[:-2]
    j={'arm_flex':'acromial','arm_add':'acromial','arm_rot':'acromial','elbow_flex':'elbow','pro_sup':'radioulnar','wrist_flex':'radius_hand','wrist_dev':'radius_hand'}[base]
    return '/jointset/%s_%s/%s'%(j,side,c)
for c,v in syn.items():
    D[:,col[path(c)+'/value']]=v; D[:,col[path(c)+'/speed']]=np.gradient(v,t)
# clamp to coordinate ranges
for c in syn:
    r=cs.get(c).getRangeMin(),cs.get(c).getRangeMax(); v=D[:,col[path(c)+'/value']]
    assert v.min()>=r[0]-1e-9 and v.max()<=r[1]+1e-9, (c,np.degrees([v.min(),v.max()]),np.degrees(r))
out=L[:ih+2]+['\t'.join(('%.8f'%x) for x in row) for row in D]
STO_OUT.write_text('\n'.join(out)+'\n')
print('synthetic states ->',STO_OUT.name)
for c in ['lumbar_extension','lumbar_bending','lumbar_rotation','arm_flex_r','arm_flex_l','arm_add_r','elbow_flex_r']:
    v=np.degrees(syn[c]); print('  %-17s %6.1f .. %6.1f deg'%(c,v.min(),v.max()))

# ---------- 3. transforms at viewer frame times, spliced into the viewer motion files
sto=osim.Storage(str(STO_OUT)); traj=osim.StatesTrajectory.createFromStatesStorage(model,sto,True,True,True)
ttraj=np.array([traj.get(i).getTime() for i in range(traj.getSize())]); bs=model.getBodySet()
def tf(name,stt):
    X=bs.get(name).getTransformInGround(stt); q=X.R().convertRotationToQuaternion(); p=X.p()
    return [round(q.get(1),6),round(q.get(2),6),round(q.get(3),6),round(q.get(0),6),round(p.get(0),5),round(p.get(1),5),round(p.get(2),5)]
VD=HOME/'viewer_stairsup'
for fn in ['motion_pre_so.json','motion.json']:
    fp=VD/fn
    if not fp.exists(): print('skip',fn); continue
    M=json.load(open(fp)); times=np.array(M['time'])
    if 'bodies_fixed' not in M: M['bodies_fixed']={b:M['bodies'][b] for b in UPPER}      # keep the original (fixed) pose
    new={b:[] for b in UPPER}; chk=[]
    for tt in times:
        stt=traj.get(int(np.argmin(np.abs(ttraj-tt)))); model.realizePosition(stt)
        for b in UPPER: new[b].append(tf(b,stt))
        for b in ('pelvis','femur_r','tibia_l','calcn_r'):
            chk.append(np.max(np.abs(np.array(tf(b,stt))-np.array(M['bodies'][b][len(new['torso'])-1]))))
    for b in UPPER: M['bodies'][b]=new[b]
    fw=(np.array([body_angles(traj.get(int(np.argmin(np.abs(ttraj-tt))))) for tt in times]))
    M['upper_body']={'synthetic':True,'lean_deg':LEAN_DEG,'arm_flex_deg':[ARM_OFF-ARM_AMP,ARM_OFF+ARM_AMP],'arm_abd_deg':ARM_ABD,'elbow_deg':[ELB_OFF-ELB_AMP,ELB_OFF+ELB_AMP],
        'note':'몸통·팔 움직임은 측정이 아니라 보기 위한 합성 동작(이 데이터셋에는 상지 마커가 없음). 다리 역학·근육 계산에는 쓰이지 않음.'}
    json.dump(M,open(fp,'w'),ensure_ascii=False,separators=(',',':'))
    print('%s: upper bodies replaced (%d frames), lower-body transform max diff vs original %.2e; torso in ground: lean %.1f..%.1f, roll %.1f..%.1f, yaw %.1f..%.1f deg'%(
        fn,len(times),max(chk),fw[:,0].min(),fw[:,0].max(),fw[:,1].min(),fw[:,1].max(),fw[:,2].min(),fw[:,2].max()))
