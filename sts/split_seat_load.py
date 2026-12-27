# -*- coding: utf-8 -*-
"""Split the reconstructed seat reaction between the pelvis (ischial contact) and the two thighs for CMC and ID of the sit-to-stand trial (sts).
The seat's centre of pressure lies 3-9 cm in front of the hip joints, so part of the load passes through the thighs; with all of it on the pelvis the model must
hold the thighs up with the hip flexors. Lever rule along x between an ischial contact 3 cm behind the hip centre and a thigh contact at mid-thigh (20 cm in front
of the hip centre, assumed), equal left/right. Whatever moment the split changes is given back as a free torque on the pelvis, so the total seat wrench on the
body (and the RRA solution) is unchanged. Writes ExpData/grf_sts_split.mot and grf_sts_split.xml next to the CMC and ID setups; the total force stays in grf_sts.mot.
usage: python3 sts/split_seat_load.py   (after RRA)"""
import opensim as osim, numpy as np, math, json, re
from scipy.signal import butter, filtfilt
osim.Logger.setLevelString('error'); SIM='/home/user/gait-card/rajagopal_sim'; ISCH,THIGH=-0.03,0.20
def rd(p):
    L=open(p).read().split('\n'); i=[k for k,l in enumerate(L) if l.startswith('time')][-1]; return L[:i],[h.strip() for h in L[i].split('\t')],np.array([[float(x) for x in l.split()] for l in L[i+1:] if l.strip()])
_,H,Q=rd(f'{SIM}/RRA/sts/results_rra_3/rra_sts_3_Kinematics_q.sto'); head,HG,G=rd(f'{SIM}/ExpData/grf_sts.mot'); t=G[:,0]
m=osim.Model(f'{SIM}/RRA/sts/subject_sts_rra3.osim'); s=m.initSystem(); cs=m.getCoordinateSet(); nm=[cs.get(i).getName() for i in range(cs.getSize())]
ti=np.arange(Q[0,0],Q[-1,0],0.01); hip=[]
for T in ti:
    q=[np.interp(T,Q[:,0],Q[:,k]) for k in range(1,len(H))]
    for h,v in zip(H[1:],q):
        if h in nm and not cs.get(h).getDefaultLocked(): cs.get(h).setValue(s,math.radians(v) if cs.get(h).getMotionType()==1 else v,False)
    m.assemble(s); m.realizePosition(s); hip.append(np.r_[[m.getJointSet().get('hip_'+a).getChildFrame().getPositionInGround(s).to_numpy() for a in 'rl']])
hip=np.array(hip); up=lambda v: np.interp(t,ti,v); g=lambda a,k: G[:,HG.index(f'S_ground_{a}_{k}')]
F=np.c_[g('force','vx'),g('force','vy'),g('force','vz')]; P=np.c_[g('force','px'),g('force','py'),g('force','pz')]; T0=np.c_[g('torque','x'),g('torque','y'),g('torque','z')]
hr,hl=[np.c_[[up(hip[:,k,j]) for j in range(3)]].T for k in (0,1)]; hx=(hr[:,0]+hl[:,0])/2; on=F[:,1]>1
f=np.clip((P[:,0]-hx-ISCH)/(THIGH-ISCH),0,1); b,a=butter(2,6/(0.5/np.median(np.diff(t)))); last=np.where(on)[0][-1]; f[last+1:]=f[last]; f=np.clip(filtfilt(b,a,f),0,1)
FT=0.5*f[:,None]*F; FP=F-2*FT; y=np.full(len(t),P[0,1]); PT=[np.c_[h[:,0]+THIGH,y,h[:,2]] for h in (hr,hl)]; PP=np.c_[hx+ISCH,y,P[:,2]]
TP=T0+np.cross(P,F)-np.cross(PP,FP)-sum(np.cross(p,FT) for p in PT); TP[~on]=0; FT[~on]=0; FP[~on]=0
cols={'S_ground_force_v':FP,'S_ground_force_p':PP,'SR_ground_force_v':FT,'SR_ground_force_p':PT[0],'SL_ground_force_v':FT,'SL_ground_force_p':PT[1],'S_ground_torque_':TP}
keep=[i for i,h in enumerate(HG) if not h.startswith('S_')]; names=[HG[i] for i in keep]+[k+c for k in cols for c in 'xyz']; D=np.c_[G[:,keep],*cols.values()]
txt='\n'.join(re.sub(r'nColumns=\d+',f'nColumns={len(names)}',l) for l in head)+'\n'+'\t'.join(names)+'\n'+'\n'.join('\t'.join(f'{v:.10g}' for v in r) for r in D)+'\n'; open(f'{SIM}/ExpData/grf_sts_split.mot','w').write(txt)
for d in ('CMC/sts','ID'):
    x=open(f'{SIM}/{d}/grf_sts.xml').read(); blk=re.findall(r'<ExternalForce name="[^"]+">.*?</ExternalForce>',x,re.S); sb=[b for b in blk if 'S_ground_force' in b and 'pelvis' in b]; assert len(sb)==1; sb=sb[0]; add=''
    for sd,A in (('r','SR'),('l','SL')):
        nb=re.sub(r'name="[^"]+"',f'name="seat_thigh_{sd}"',sb,count=1); nb=re.sub(r'(<applied_to_body>)[^<]*',rf'\1femur_{sd}',nb); nb=nb.replace('S_ground_force_',A+'_ground_force_'); nb=re.sub(r'<torque_identifier>[^<]*</torque_identifier>','<torque_identifier></torque_identifier>',nb); add+='\n'+nb
    x=x.replace(sb,sb+add).replace('grf_sts.mot','grf_sts_split.mot'); open(f'{SIM}/{d}/grf_sts_split.xml','w').write(x)
    for n in ('cmc_setup_sts.xml','id_setup_sts.xml'):
        p=f'{SIM}/{d}/{n}'
        try: u=open(p).read()
        except FileNotFoundError: continue
        open(p,'w').write(u.replace('<external_loads_file>grf_sts.xml','<external_loads_file>grf_sts_split.xml'))
pre=on&(t<0.9*t[last]); R={'method':'lever rule between an ischial contact 3 cm behind and a thigh contact 20 cm in front of the hip centre (assumed), equal left/right','thigh_share_start_min_median_max':[round(float(v),2) for v in (f[0],f[pre].min(),np.median(f[pre]),f[pre].max())],'thigh_force_each_start_N':round(float(FT[0,1])),'pelvis_torque_added_max_Nm':round(float(np.abs(TP-T0)[pre].max()),1)}
print(R); p='/home/user/gait-card/sts/sts_events.json'; E=json.load(open(p)); E['seat_reconstruction']['thigh_split']=R; json.dump(E,open(p,'w'),indent=1)
