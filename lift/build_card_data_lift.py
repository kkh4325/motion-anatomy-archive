# -*- coding: utf-8 -*-
"""card_data_stoop.json / card_data_squat.json for the lifting card. Angles, joint moments and their parts from lift/run_dynamics_lift.py; muscle activation from the static optimization;
EMG from emg/process_emg_lift.py. The lumbar moment is split into upper-body weight, object and movement (rest); heavier objects are an estimate for the SAME movement (only the weight and
inertia of the object change).   usage: python3 lift/build_card_data_lift.py stoop|squat"""
import sys,json,numpy as np,opensim as osim,math
from scipy.signal import savgol_filter
K=sys.argv[1]; HOME='/home/user/gait-card'; SIM=f'{HOME}/rajagopal_sim'; osim.Logger.setLevelString('off'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry'); G=9.80665
EV=json.load(open(f'{HOME}/lift/lift_events.json')); TR=EV['trials'][K]; per=TR['duration_s']; DY=json.load(open(f'{HOME}/lift/dynamics_lift.json')); IK=json.load(open(f'{HOME}/lift/scale_ik_summary_lift.json')); S=json.load(open(f'{HOME}/trunk/so_{K}.json')); E=json.load(open(f'{HOME}/emg/emg_{K}_envelopes.json'))
def tab(p): T=osim.TimeSeriesTable(p); L=list(T.getColumnLabels()); return np.array(T.getIndependentColumn()),{c:T.getDependentColumn(c).to_numpy() for c in L},T
tq,Q,TQ=tab(f'{SIM}/CMC/{K}/kinematics_{K}.sto'); ti,I,_=tab(f'{SIM}/ID/results_{K}/inverse_dynamics_{K}.sto'); tg,F,_=tab(f'{SIM}/ExpData/grf_{K}.mot'); tp=np.arange(101)/100*per; mass=DY['mass_kg']; BW=mass*G
rnd=lambda a,n=2:[round(float(x),n) for x in a]; q=lambda c,s=1: rnd(s*np.interp(tp,tq,Q[c]),1); mo=lambda c,s=1: s*np.interp(tp,ti,I[c]); f=lambda c: np.interp(tp,tg,F[c])
# ---- positions: lumbar joint, mass centre of everything above it, hands, joints for the figure
m=osim.Model(f'{SIM}/CMC/{K}/subject_{K}_adjusted.osim'); st=m.initSystem(); cs=m.getCoordinateSet(); L=list(TQ.getColumnLabels()); B=m.getBodySet(); UP=['torso']+[f'{b}_{s}' for b in ('humerus','ulna','radius','hand') for s in 'rl']
pos={k:[] for k in ('lumbar','upcom','com','hand','hip','knee_r','knee_l','ankle_r','ankle_l','toe_r','toe_l','heel_r','heel_l','shoulder','elbow_r','elbow_l','wrist_r','wrist_l','neck','hip_r','hip_l')}; g=lambda b,l=(0,0,0): B.get(b).findStationLocationInGround(st,osim.Vec3(*l)).to_numpy(); incl=[]; pinc=[]
mu=sum(B.get(b).getMass() for b in UP); bj=m.getJointSet().get('back')
for t in tp:
    r=[np.interp(t,tq,Q[c]) for c in L]
    for c,v in zip(L,r):
        k=cs.get(c)
        if not k.getDefaultLocked(): k.setValue(st,math.radians(v) if k.getMotionType()==1 else v,False)
    m.assemble(st); m.realizePosition(st)
    pos['lumbar'].append(bj.getParentFrame().getPositionInGround(st).to_numpy()); pos['upcom'].append(sum(B.get(b).getMass()*B.get(b).findStationLocationInGround(st,B.get(b).getMassCenter()).to_numpy() for b in UP)/mu); pos['com'].append(m.calcMassCenterPosition(st).to_numpy())
    for s in 'rl':
        for n,b in (('hip','femur'),('knee','tibia'),('ankle','talus')): pos[f'{n}_{s}'].append(g(f'{b}_{s}'))
        pos[f'toe_{s}'].append(g(f'toes_{s}',(0.05,-0.01,0))); pos[f'heel_{s}'].append(g(f'calcn_{s}',(-0.01,0,0))); pos[f'elbow_{s}'].append(g(f'ulna_{s}')); pos[f'wrist_{s}'].append(g(f'hand_{s}'))
    pos['hip'].append((pos['hip_r'][-1]+pos['hip_l'][-1])/2); sh=(g('humerus_r')+g('humerus_l'))/2; pos['shoulder'].append(sh); nk=g('torso',(-0.02,0.44,0)); pos['neck'].append(nk)
    u=B.get('torso').getTransformInGround(st).R(); up=np.array([u.get(i,1) for i in range(3)]); incl.append(math.degrees(math.atan2(up[0],up[1]))); u=B.get('pelvis').getTransformInGround(st).R(); up=np.array([u.get(i,1) for i in range(3)]); pinc.append(math.degrees(math.atan2(up[0],up[1])))
pos['hand']=[(np.array([np.interp(t,tg,F[f'l_hand_force_p{x}']) for x in 'xyz'])+np.array([np.interp(t,tg,F[f'r_hand_force_p{x}']) for x in 'xyz']))/2 for t in tp]
P={k:np.array(v) for k,v in pos.items() if len(v)}
# ---- lumbar extension moment and its parts (positive = the back muscles have to hold the trunk up)
ML=mo('lumbar_extension_moment'); Mw=mu*G*(P['upcom'][:,0]-P['lumbar'][:,0]); hx,hy=[-(f(f'l_hand_force_v{x}')+f(f'r_hand_force_v{x}')) for x in 'xy']; Mo_=hy*(P['hand'][:,0]-P['lumbar'][:,0])-hx*(P['hand'][:,1]-P['lumbar'][:,1])   # force of the hands on the object -> moment needed at the lumbar joint
m0=EV['object']['mass_kg']; heavy={str(x):ML+Mo_*(x/m0-1) for x in (2,5,10,15,20)}; lo=TR['liftoff_pct']; raising=np.arange(101)>=lo-4
pk=lambda a: {'peak':round(float(np.max(a)),1),'pct':int(np.argmax(a))}
HE=-(mo('hip_flexion_r_moment')+mo('hip_flexion_l_moment')); KE=-(mo('knee_angle_r_moment')+mo('knee_angle_l_moment')); AP=-(mo('ankle_angle_r_moment')+mo('ankle_angle_l_moment'))
# ---- phases: bend down | take hold | raise | hold
hh=P['hand'][:,1]; lean=np.array(incl); i0=int(np.argmax(np.abs(lean-lean[:8].mean())>5)); tq2=TR['liftoff_s']; i1=int(np.argmax(hh<hh.min()+0.03)); i2=round(lo); upright=[i for i in range(i2,101) if abs(lean[i]-lean[-1])<5 and np.interp(tp[i],tq,Q['knee_angle_r'])<15][0]; ie=max(i2+8,upright)
B_=[0,i0,i1,i2,ie,100]; NM=[('ST','Standing','서 있기'),('DN','Reaching down','내려가기'),('GR','Grasping','물건 잡기'),('UP','Raising','들어 올리기'),('HD','Bringing to the chest','가슴 높이로 가져오기')]
ph=[{'abbr':a,'name':n,'ko':k,'start':B_[i],'end':B_[i+1],'dur_ms':round(1000*per*(B_[i+1]-B_[i])/100)} for i,(a,n,k) in enumerate(NM) if B_[i+1]>B_[i]]
act={}; musc={'glut_max':['glmax1','glmax2','glmax3'],'glut_med':['glmed1','glmed2','glmed3'],'rect_fem':['recfem'],'vasti':['vasmed','vasint','vaslat'],'vaslat':['vaslat'],'hamstrings':['semimem','semiten','bflh'],'semiten':['semiten'],'gasmed':['gasmed'],'gaslat':['gaslat'],'soleus':['soleus'],'tib_ant':['tibant'],'add_mag':['addmagDist','addmagIsch','addmagMid','addmagProx']}
for sd in 'rl':
    for k,ms in musc.items(): act[f'{k}_{sd}']=rnd(np.mean([S['legs'][f'{x}_{sd}']['cycle'] for x in ms],axis=0),3)
VAL=[]
for n,k in (('TA','tib_ant'),('GASMED','gasmed'),('GASLAT','gaslat'),('RF','rect_fem'),('ST','semiten'),('VL','vaslat')):
    for sd,d in (('r','channels'),('l','left')):
        a=np.array(act[f'{k}_{sd}']); e=np.array(E[d][n]['cycle']); VAL.append({'channel':n,'side':sd,'r':round(float(np.corrcoef(a,e)[0,1]),2) if a.std()>0.02 and e.std()>0.02 else None,'so_peak':round(float(a.max()),2),'so_pct':int(a.argmax()),'emg_peak':E[d][n]['peak'],'emg_pct':E[d][n]['peak_pct']})
Fv=f('l_ground_force_vy')+f('r_ground_force_vy'); peakL=int(np.argmax(ML)); D=P['hand'][:,0]-P['lumbar'][:,0]; U=P['upcom'][:,0]-P['lumbar'][:,0]
out={'trial':K,'source':{'dataset':EV['dataset'],'file':EV['file'],'cycle':{'start_s':0.0,'end_s':per,'duration_s':round(per,3)},'window_source_s':TR['window_source_s']},'subject':EV['subject'],'object':EV['object'],'liftoff_pct':round(lo,1),'phases':ph,
 'angles':{'trunk_inclination':rnd(lean,1),'pelvis_inclination':rnd(pinc,1),'lumbar_flexion':q('lumbar_extension',-1),**{f'{n}_{s}':q(c.format(s)) for s in 'rl' for n,c in (('hip_flexion','hip_flexion_{}'),('knee_flexion','knee_angle_{}'),('ankle_dorsiflexion','ankle_angle_{}'))}},
 'moments_Nm':{'lumbar_extension':rnd(ML,1),'lumbar_from_upper_body_weight':rnd(Mw,1),'lumbar_from_object':rnd(Mo_,1),'lumbar_from_movement':rnd(ML-Mw-Mo_,1),'hip_extension_both':rnd(HE,1),'knee_extension_both':rnd(KE,1),'ankle_plantarflexion_both':rnd(AP,1)},
 'moments_sides_Nm':{f'{n}_{s}':rnd(-mo(c.format(s)),1) for s in 'rl' for n,c in (('hip_extension','hip_flexion_{}_moment'),('knee_extension','knee_angle_{}_moment'),('ankle_plantarflexion','ankle_angle_{}_moment'))},
 'peaks':{'lumbar':pk(ML),'hip_both':pk(HE),'knee_both':pk(KE),'knee_flexor_side':{'peak':round(float(KE.min()),1),'pct':int(KE.argmin())},'ankle_both':pk(AP),'trunk_inclination':pk(lean),'lumbar_flexion':pk(np.interp(tp,tq,-Q['lumbar_extension'])),'knee_flexion':pk((np.interp(tp,tq,Q['knee_angle_r'])+np.interp(tp,tq,Q['knee_angle_l']))/2),'hip_flexion':pk((np.interp(tp,tq,Q['hip_flexion_r'])+np.interp(tp,tq,Q['hip_flexion_l']))/2),'ankle_dorsiflexion':pk((np.interp(tp,tq,Q['ankle_angle_r'])+np.interp(tp,tq,Q['ankle_angle_l']))/2)},
 'at_lumbar_peak':{'pct':peakL,'upper_body_Nm':round(float(Mw[peakL]),1),'object_Nm':round(float(Mo_[peakL]),1),'movement_Nm':round(float((ML-Mw-Mo_)[peakL]),1),'upper_body_arm_cm':round(float(U[peakL]*100),1),'object_arm_cm':round(float(D[peakL]*100),1)},'at_liftoff':{'object_arm_cm':round(float(D[round(lo)]*100),1),'upper_body_arm_cm':round(float(U[round(lo)]*100),1),'lumbar_Nm':round(float(ML[round(lo)]),1)},
 'upper_body_kg':round(mu,2),'com_travel_m':{'body':round(float(np.ptp(P['com'][:,1])),3),'upper_body':round(float(np.ptp(P['upcom'][:,1])),3)},
 'heavier_estimate':{k:{'lumbar_peak_Nm':round(float(v.max()),1),'pct':int(v.argmax())} for k,v in heavy.items()},
 'grf_BW':{'total':rnd(Fv/BW,3),'left':rnd(f('l_ground_force_vy')/BW,3),'right':rnd(f('r_ground_force_vy')/BW,3),'peak':round(float(Fv.max()/BW),2),'peak_pct':int(Fv.argmax())},
 'activation':act,'back_arm':S.get('back_arm_correction'),'trunk_so':{'method':S['method'],'lumbar_reserve_Nm':S['lumbar_reserve_Nm'],'residuals':S['residuals'],'groups_ko':S['groups_ko'],'groups':{a:{sd:{k:v for k,v in d.items() if not k.startswith('act_t')} for sd,d in x.items()} for a,x in S['trunk'].items()}},
 'emg':{k:E[k] for k in ('norm','source')}|{s:{n:{k:v for k,v in d.items() if k!='env'} for n,d in E[s].items()} for s in ('channels','left')},'validation':VAL,
 'simulation':{'tool':'OpenSim 4.6 (Python API, 2026-12-28)','mass_kg':round(mass,2),'force_factor':round(DY['force_factor'],3),'residuals':DY['residuals'][K],'torso_com_shift_m':DY['torso_com_shift_m'],'ik_rms_cm':IK['trials'][K]['ik_rms_cm_tracked_markers'],'functional_knee':IK['functional_knee']},
 'figure':{k:[[round(float(x),3) for x in v[i]] for i in range(0,101)] for k,v in P.items() if k in ('lumbar','upcom','hand','hip','knee_r','ankle_r','toe_r','heel_r','shoulder','elbow_r','wrist_r','neck')}}
json.dump(out,open(f'{HOME}/card_data_{K}.json','w'),ensure_ascii=False)
print(K,'phases',[(p['abbr'],p['start'],p['end'],p['dur_ms']) for p in ph],'liftoff',lo); print(' peaks',{k:tuple(v.values()) for k,v in out['peaks'].items()}); print(' lumbar',out['at_lumbar_peak'],out['at_liftoff'],'upper',mu.__round__(1)); print(' heavier',out['heavier_estimate'],out['com_travel_m'],out['grf_BW']['peak'],out['grf_BW']['peak_pct'])
