# -*- coding: utf-8 -*-
"""Net joint moments of the throwing arm by Newton-Euler (forearm + hand + ball, then + upper arm), from the marker-based kinematics (IK) and the scaled model's
segment inertia. The model's elbow has no varus-valgus freedom, so inverse dynamics cannot report the varus moment; this does. Compared with the authors' values.
usage: python3 pitch/arm_moments.py <signals dir>"""
import os; K=os.environ.get('GC_PK','pitch'); KS='' if K=='pitch' else '_'+K   # key of the pitching trial: pitch (Card 07), pitch2 (Card 08)
import opensim as osim, numpy as np, sys, json, csv
HOME='/home/user/gait-card'; sys.path.insert(0,HOME); from osim_fk import read_sto; osim.Logger.setLevelString('error'); SIM=f'{HOME}/rajagopal_sim'
EV=json.load(open(f'{HOME}/pitch/{K}_events.json')); e=EV['events']; SP=EV['session_pitch']
m=osim.Model(f'{SIM}/Scale/subject_scaled_{K}.osim'); s=m.initSystem(); h,q,_=read_sto(f'{SIM}/IK/results_{K}/ik_output_{K}.mot'); cs=m.getCoordinateSet(); bs=m.getBodySet(); k0=int(np.searchsorted(q[:,0],EV['view_window'][0])); q=q[k0:]; t=q[:,0]; dt=t[1]-t[0]
cl=[(cs.get(c),i,cs.get(c).getMotionType()!=1) for i,c in enumerate(h) if i]; B=['torso','humerus_r','ulna_r','radius_r','hand_r']; R={b:[] for b in B}; O={b:[] for b in B}
for r in q:
    for co,i,tr in cl: co.setValue(s,r[i] if tr else np.radians(r[i]),False)
    m.assemble(s); m.realizePosition(s)
    for b in B: X=bs.get(b).getTransformInGround(s); R[b].append([[X.R().get(i,j) for j in range(3)] for i in range(3)]); O[b].append([X.p().get(i) for i in range(3)])
R={b:np.array(v) for b,v in R.items()}; O={b:np.array(v) for b,v in O.items()}; g=np.array([0,-9.80665,0])
def skew2(W): return np.stack([W[:,2,1]-W[:,1,2],W[:,0,2]-W[:,2,0],W[:,1,0]-W[:,0,1]],1)/2
def seg(b):
    bo=bs.get(b); M=bo.getMass(); mc=bo.getMassCenter(); c=np.array([mc.get(i) for i in range(3)]); I=bo.getInertia(); mo=I.getMoments(); pr=I.getProducts(); J=np.array([[mo.get(0),pr.get(0),pr.get(1)],[pr.get(0),mo.get(1),pr.get(2)],[pr.get(1),pr.get(2),mo.get(2)]])
    C=O[b]+R[b]@c; A=np.gradient(np.gradient(C,dt,axis=0),dt,axis=0); w=skew2(np.gradient(R[b],dt,axis=0)@R[b].transpose(0,2,1)); al=np.gradient(w,dt,axis=0); Jg=R[b]@J@R[b].transpose(0,2,1)
    return M,C,A,np.einsum('nij,nj->ni',Jg,al)+np.cross(w,np.einsum('nij,nj->ni',Jg,w))
gh,gd,_=read_sto(f'{SIM}/ExpData/grf_{K}.mot'); G=lambda n:np.interp(t,gd[:,0],gd[:,gh.index(n)]); FB=np.column_stack([G(f'ball_force_v{a}') for a in 'xyz']); PB=np.column_stack([G(f'ball_force_p{a}') for a in 'xyz'])
def joint(E,segs):
    Mo=-np.cross(PB-E,FB); F=-FB
    for b in segs: M,C,A,H=seg(b); f=M*(A-g); Mo=Mo+np.cross(C-E,f)+H; F=F+f
    return Mo,F
EL=O['ulna_r']; SH=O['humerus_r']; ME,FE=joint(EL,['ulna_r','radius_r','hand_r']); MS,FS=joint(SH,['humerus_r','ulna_r','radius_r','hand_r'])
loc=lambda b,V: np.einsum('nji,nj->ni',R[b],V)
me=loc('humerus_r',ME); ms=loc('humerus_r',MS); fe=loc('humerus_r',FE); fs=loc('torso',FS); fsh=loc('humerus_r',FS)
_ax=np.cross(R['humerus_r'][:,:,2],O['hand_r']-EL); _ax/=np.linalg.norm(_ax,axis=1)[:,None]; var=np.einsum('ni,ni->n',ME,_ax); rot=ms[:,1]                                       # varus axis = perpendicular to the flexion axis and to the forearm; humerus y = long axis: internal rotation +
FM=[r for r in csv.DictReader(open(f'{sys.argv[1]}/forces_moments.csv')) if r['session_pitch']==SP]; ta=np.array([float(r['time']) for r in FM]); a=lambda k:np.array([float(r[k] or 'nan') for r in FM])
w=(t>e['fp_10'])&(t<e['MIR']+0.05); wa=(ta>e['fp_10'])&(ta<e['MIR']+0.05)
def pk(x,tt,ww): v=np.where(ww,x,np.nan); i=int(np.nanargmax(np.abs(v))); return round(float(v[i]),1),round(float(tt[i]),3)
print('ours  elbow varus',pk(var,t,w),'shoulder IR',pk(rot,t,w),'elbow long-axis force',pk(fe[:,1],t,w),'shoulder long-axis force',pk(fsh[:,1],t,w),'elbow flex',pk(me[:,2],t,w))
print('ours  shoulder force |F|',pk(np.linalg.norm(FS,axis=1),t,w),'elbow |F|',pk(np.linalg.norm(FE,axis=1),t,w))
for k in ('elbow_moment_x','elbow_moment_y','elbow_moment_z','shoulder_upper_arm_moment_x','shoulder_upper_arm_moment_y','shoulder_upper_arm_moment_z','elbow_force_x','elbow_force_y','elbow_force_z','shoulder_upper_arm_force_x','shoulder_upper_arm_force_y','shoulder_upper_arm_force_z'):
    if k in FM[0]: print('  authors',k,pk(a(k),ta,wa))
o=a('elbow_moment_y'); s_=np.sign(pk(o,ta,wa)[0]); vi=np.interp(ta[wa],t,var*np.sign(pk(var,t,w)[0])); print('elbow varus r',round(float(np.corrcoef(vi,o[wa]*s_)[0,1]),3),'rms diff',round(float(np.sqrt(np.mean((vi-o[wa]*s_)**2))),1))
np.savez(f'{HOME}/pitch/arm_moments{KS}.npz',t=t,varus=var*np.sign(pk(var,t,w)[0]),shoulder_ir=rot*np.sign(pk(rot,t,w)[0]))
if len(sys.argv)>2:
    A=np.column_stack([a(f'elbow_moment_{k}') for k in 'xyz']); AS=np.column_stack([a(f'shoulder_upper_arm_moment_{k}') for k in 'xyz'])
    ax=np.cross(R['humerus_r'][:,:,2],(O['hand_r']-EL)); ax/=np.linalg.norm(ax,axis=1)[:,None]; vf=np.einsum('ni,ni->n',ME,ax)
    for x in np.arange(1.40,1.62,.012):
        i=int(np.argmin(abs(t-x))); j=int(np.argmin(abs(ta-x))); print(f'{x:.3f} elbow ours hum',me[i].round(),'forearm-frame varus',round(vf[i]),'authors',A[j].round(),'| norm',round(np.linalg.norm(me[i])),round(np.linalg.norm(A[j])),' || shoulder ours',ms[i].round(),'authors',AS[j].round(),'norm',round(np.linalg.norm(ms[i])),round(np.linalg.norm(AS[j])))
