# -*- coding: utf-8 -*-
"""RRA/CMC/ID setups for the OpenBiomechanics pitch (key pitch) from the running setups. Changes against running: kinematics are not filtered again (markers were
filtered at 20 Hz; the arm needs that band), stiffer tracking of trunk and arms (the throwing arm turns at thousands of deg/s), external loads = rear foot (rubber
plate), lead foot (landing plate) and the 145 g ball in the throwing hand until release (force = m(g-a) from the wrist and finger markers).
The lead foot stands off the plates until it leaves the ground, so the dynamics start after lead-foot lift-off. usage: python3 pitch/make_dynamics_pitch.py"""
import os; K=os.environ.get('GC_PK','pitch')   # key of the pitching trial: pitch (Card 07), pitch2 (Card 08)
import opensim as osim, json, re, os, sys, numpy as np
osim.Logger.setLevelString('error'); HOME='/home/user/gait-card'; SIM=f'{HOME}/rajagopal_sim'; sys.path.insert(0,HOME); from osim_fk import read_trc, read_sto
EV=json.load(open(f'{HOME}/pitch/{K}_events.json')); e=EV['events']; DE=EV['data_end']
T,X=read_trc(f'{SIM}/ExpData/motion_capture_{K}.trc'); lift=float(T[np.argmax((X['LTOE'][:,1]>X['LTOE'][:60,1].mean()+0.03)&(X['LHEE'][:,1]>X['LHEE'][:60,1].mean()+0.03))])
R0,R1=round(lift+0.02,3),round(DE-0.012,3); C0,C1=round(R0+0.005,3),round(R1-0.01,3); EV.update({'lead_foot_off':lift,'rra_window':[R0,R1],'cmc_window':[C0,C1]}); va,vb=json.load(open(f'{HOME}/pitch/trials.json'))[K].get('view_start_s') or round(C0+0.014,2),round(C1-0.011,2)   # Card 08 starts 0.25 s before the highest knee, like Card 07
EV['view_window']=[va,vb]; EV['phases_s']={'start':va,'hands_apart':json.load(open(f'{HOME}/pitch/trials.json'))[K]['hands_apart_s'],'foot_contact':EV['events']['fp_100'],'mer':EV['events']['MER'],'release':EV['events']['BR'],'decel_end':round(EV['events']['BR']+(json.load(open(f'{HOME}/pitch/trials.json'))[K]['decel_s'] or (vb-EV['events']['BR'])/3),4),'end':vb};   # six phases as in DiGiovine 1992; hands apart = distance between the two hand markers starts to grow (trials.json, read off the markers)
print('lead foot off',lift,'RRA',R0,R1,'CMC',C0,C1)
# ---- ball
W=(X['RWRA']+X['RWRB'])/2; D=X['RFIN']-W; P=W+D/np.linalg.norm(D,axis=1)[:,None]*0.16; dt=T[1]-T[0]; acc=np.gradient(np.gradient(P,dt,axis=0),dt,axis=0); MB=0.145
fade=np.clip((e['BR']+0.002-T)/0.008,0,1)[:,None]; FB=MB*(np.array([0,-9.80665,0])-acc)*fade; EV['ball']={'mass_kg':MB,'peak_reaction_on_hand_N':float(np.linalg.norm(FB,axis=1).max())}; print('ball reaction peak N',EV['ball'])
json.dump(EV,open(f'{HOME}/pitch/{K}_events.json','w'),indent=1)
h,g,_=read_sto(f'{SIM}/ExpData/grf_{K}.mot'); h=[c for c in h if not c.startswith('ball_')]; g=g[:,:len(h)]; add=np.column_stack([np.interp(g[:,0],T,FB[:,k]) for k in range(3)]+[np.interp(g[:,0],T,P[:,k]) for k in range(3)]+[np.zeros(len(g))]*3)
cols=h+[f'ball_force_v{a}' for a in 'xyz']+[f'ball_force_p{a}' for a in 'xyz']+[f'ball_torque_{a}' for a in 'xyz']; G=np.column_stack([g,add])
with open(f'{SIM}/ExpData/grf_{K}.mot','w') as f: f.write(f'grf_{K}.mot\nversion=1\nnRows={len(G)}\nnColumns={len(cols)}\ninDegrees=yes\nendheader\n'+'\t'.join(cols)+'\n'); np.savetxt(f,G,fmt='%.6f',delimiter='\t')
for d in (f'RRA/{K}',f'CMC/{K}',f'ID/results_{K}'): os.makedirs(f'{SIM}/{d}',exist_ok=True)
ext=lambda n,b,i: f'<ExternalForce name="{n}"><applied_to_body>{b}</applied_to_body><force_expressed_in_body>ground</force_expressed_in_body><point_expressed_in_body>ground</point_expressed_in_body><force_identifier>{i}_force_v</force_identifier><point_identifier>{i}_force_p</point_identifier><torque_identifier>{i}_torque_</torque_identifier><data_source_name>Unassigned</data_source_name></ExternalForce>'
xml=lambda dat: f'<?xml version="1.0" encoding="UTF-8" ?>\n<OpenSimDocument Version="40000"><ExternalLoads name="grf_{K}"><objects>\n'+'\n'.join([ext('RightFoot_ExternalForce','calcn_r','ground').replace('ground_force_v','ground_force_r_v').replace('ground_force_p','ground_force_r_p').replace('ground_torque_','ground_torque_r_'),ext('LeftFoot_ExternalForce','calcn_l','ground').replace('ground_force_v','ground_force_l_v').replace('ground_force_p','ground_force_l_p').replace('ground_torque_','ground_torque_l_'),ext('Ball_ExternalForce','hand_r','ball')])+f'\n</objects><groups/><datafile>{dat}</datafile></ExternalLoads></OpenSimDocument>'
for d,p in ((f'RRA/{K}',f'../../ExpData/grf_{K}.mot'),(f'CMC/{K}',f'../../ExpData/grf_{K}.mot'),('ID',f'../ExpData/grf_{K}.mot')): open(f'{SIM}/{d}/grf_{K}.xml','w').write(xml(p))
# ---- model, tasks, actuators
m=osim.Model(f'{SIM}/Scale/subject_scaled_{K}.osim')
for n in ('clav_elev_r','clav_prot_r','clav_elev_l','clav_prot_l'):   # ideal girdle motors, like the model's own arm motors
    a=osim.CoordinateActuator(n); a.setName(n.replace('clav','girdle')); a.setOptimalForce(10); a.setMinControl(-float('inf')); a.setMaxControl(float('inf')); m.addForce(a)
m.finalizeConnections(); m.initSystem(); m.printToXML(f'{SIM}/Scale/subject_scaled_{K}_dyn.osim'); com=m.getBodySet().get('pelvis').getMassCenter().to_numpy()
present=set(re.findall(r'<CMC_Joint name="([^"]+)"',open(f'{SIM}/RRA/run/rra_tasks_run_1.xml').read())); print('tasks',len(present))
def tasks(src,dst,arm_w):
    s=open(src).read()
    def one(mm):
        b=mm.group(0); n=re.search('name="([^"]+)"',b).group(1)
        if n.startswith(('arm_','elbow_','pro_sup_')): b=re.sub(r'<weight>[^<]*',f'<weight> {arm_w}',b); b=re.sub(r'<kp>[^<]*','<kp> 3600',b); b=re.sub(r'<kv>[^<]*','<kv> 120',b)
        elif n.startswith('pelvis_t') and n!='pelvis_tilt': b=re.sub(r'<weight>[^<]*','<weight> %d'%(400 if n=='pelvis_ty' else 150),b)
        elif n.startswith('lumbar_'): b=re.sub(r'<kp>[^<]*','<kp> 900',b); b=re.sub(r'<kv>[^<]*','<kv> 60',b)
        return b
    s=re.sub(r'<CMC_Joint name=.*?</CMC_Joint>',one,s,flags=re.S)
    t0=re.search(r'<CMC_Joint name="pro_sup_r">.*?</CMC_Joint>',s,re.S).group(0); extra=''.join(t0.replace('pro_sup_r',n) for n in ('wrist_flex_r','wrist_dev_r','wrist_flex_l','wrist_dev_l','clav_elev_r','clav_prot_r','clav_elev_l','clav_prot_l') if f'name="{n}"' not in s)
    i=s.rindex('</CMC_Joint>')+12; open(dst,'w').write(s[:i]+extra+s[i:]); return len(re.findall('<CMC_Joint name=',s+extra))
for k in (1,2): print('rra tasks',tasks(f'{SIM}/RRA/run/rra_tasks_run_3.xml',f'{SIM}/RRA/{K}/rra_tasks_{K}_{k}.xml',5))
print('cmc tasks',tasks(f'{SIM}/CMC/run/cmc_tasks.xml',f'{SIM}/CMC/{K}/cmc_tasks_{K}.xml',1))
s=open(f'{SIM}/RRA/run/rra_actuators.xml').read(); s=re.sub(r'<point>-0\.0699009 0 0</point>',f'<point>{com[0]:.6f} {com[1]:.6f} {com[2]:.6f}</point>',s)
a0=re.search(r'<CoordinateActuator name="pro_sup_r">.*?</CoordinateActuator>',s,re.S).group(0); extra=''.join(a0.replace('pro_sup_r',n) for n in ('wrist_flex_r','wrist_dev_r','wrist_flex_l','wrist_dev_l','clav_elev_r','clav_prot_r','clav_elev_l','clav_prot_l') if f'<coordinate>{n}</coordinate>' not in s); s=s.replace(a0,a0+extra)
# residuals: the body as a whole already follows the measured forces (momentum check in pitch/README.md); a little more residual force instead of a pelvis that drifts away from the markers
RES={'FX':2,'FY':2,'FZ':2,'MX':2,'MY':2,'MZ':2}
for n,v in RES.items(): s=re.sub(r'(<(?:Point|Torque)Actuator name="%s">.*?<optimal_force>)[^<]*'%n,lambda q_,v=v:q_.group(1)+str(v),s,count=1,flags=re.S)
open(f'{SIM}/RRA/{K}/rra_actuators_{K}.xml','w').write(s); print('rra actuators',re.findall(r'<(?:Coordinate|Point|Torque)Actuator name="([^"]+)"',s))
s=open(f'{SIM}/CMC/run/cmc_actuators.xml').read(); s=re.sub(r'<point>-0\.0699009 0 0</point>',f'<point>{com[0]:.6f} {com[1]:.6f} {com[2]:.6f}</point>',s); open(f'{SIM}/CMC/{K}/cmc_actuators_{K}.xml','w').write(s)
s=open(f'{SIM}/CMC/run/cmc_control_constraints.xml').read(); a0=re.search(r'<ControlLinear name="shoulder_flex_r\.excitation">.*?</ControlLinear>',s,re.S).group(0)
s=s.replace(a0,a0+''.join(a0.replace('shoulder_flex_r',n) for n in ('girdle_elev_r','girdle_prot_r','girdle_elev_l','girdle_prot_l'))); open(f'{SIM}/CMC/{K}/cmc_control_constraints_{K}.xml','w').write(s)
def sub(s,tag,val):
    assert re.search(r'<%s>[^<]*</%s>'%(tag,tag),s), tag
    return re.sub(r'<%s>[^<]*</%s>'%(tag,tag),f'<{tag}>{val}</{tag}>',s)
for k in (1,2):
    s=open(f'{SIM}/RRA/run/rra_setup_run_{k}.xml').read(); s=s.replace(f'name="rra_run_{k}"',f'name="rra_{K}_{k}"')
    s=sub(s,'model_file',f'../../Scale/subject_scaled_{K}_dyn.osim' if k==1 else f'subject_{K}_rra{k-1}.osim'); s=sub(s,'force_set_files',f'rra_actuators_{K}.xml'); s=sub(s,'results_directory',f'./results_rra_{k}'); s=sub(s,'initial_time',R0); s=sub(s,'final_time',R1)
    s=sub(s,'external_loads_file',f'grf_{K}.xml'); s=sub(s,'desired_kinematics_file',f'../../IK/results_{K}/ik_output_{K}.mot'); s=sub(s,'task_set_file',f'rra_tasks_{K}_{k}.xml'); s=sub(s,'output_model_file',f'subject_{K}_rra{k}.osim'); s=sub(s,'lowpass_cutoff_frequency',-1)
    if k>1: s=sub(s,'adjust_com_to_reduce_residuals','false')      # torso mass centre is moved once, by at most 3 cm (run_pipeline_pitch.py)
    open(f'{SIM}/RRA/{K}/rra_setup_{K}_{k}.xml','w').write(s)
s=open(f'{SIM}/CMC/run/cmc_setup_run.xml').read(); s=sub(s,'model_file',f'subject_{K}_adjusted.osim'); s=sub(s,'force_set_files',f'cmc_actuators_{K}.xml'); s=sub(s,'initial_time',C0); s=sub(s,'final_time',C1)
s=sub(s,'external_loads_file',f'grf_{K}.xml'); s=sub(s,'desired_kinematics_file',f'../../RRA/{K}/results_rra_2/rra_{K}_2_Kinematics_q.sto'); s=sub(s,'task_set_file',f'cmc_tasks_{K}.xml'); s=sub(s,'constraints_file',f'cmc_control_constraints_{K}.xml'); open(f'{SIM}/CMC/{K}/cmc_setup_{K}.xml','w').write(s)
s=open(f'{SIM}/ID/id_setup_run.xml').read(); s=s.replace('name="run"',f'name="{K}"'); s=sub(s,'results_directory',f'./results_{K}'); s=sub(s,'model_file',f'../CMC/{K}/subject_{K}_adjusted.osim'); s=sub(s,'time_range',f' {C0} {C1}'); s=sub(s,'external_loads_file',f'grf_{K}.xml'); s=sub(s,'coordinates_file',f'../RRA/{K}/results_rra_2/rra_{K}_2_Kinematics_q.sto')
open(f'{SIM}/ID/id_setup_{K}.xml','w').write(s)
# ID on the raw IK first: size of the residuals before RRA
s=sub(s,'model_file',f'../Scale/subject_scaled_{K}_dyn.osim'); s=sub(s,'coordinates_file',f'../IK/results_{K}/ik_output_{K}.mot'); s=sub(s,'output_gen_force_file','id_raw.sto'); open(f'{SIM}/ID/id_setup_{K}_raw.xml','w').write(s)
os.chdir(f'{SIM}/ID'); osim.InverseDynamicsTool(f'id_setup_{K}_raw.xml').run(); hh,q,_=read_sto(f'results_{K}/id_raw.sto')
for c in ('pelvis_tx_force','pelvis_ty_force','pelvis_tz_force','pelvis_tilt_moment','pelvis_list_moment','pelvis_rotation_moment','arm_rot_r_moment','arm_flex_r_moment','elbow_flex_r_moment','knee_angle_l_moment','knee_angle_r_moment','hip_flexion_l_moment'):
    v=q[:,hh.index(c)]; print(f'  {c:26s} rms {np.sqrt((v**2).mean()):7.1f}  min {v.min():8.1f} @{q[v.argmin(),0]:.3f} max {v.max():8.1f} @{q[v.argmax(),0]:.3f}')
