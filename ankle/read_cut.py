"""A measured side-step cut (Nitschke et al. 2022, doi 10.5281/zenodo.6949012, CC BY 4.0; participant 07, trial0091: right foot planted, turn to the left) as joint angles for the viewer's body.
Writes ankle/cut_source.json (200 Hz, time 0 = the right foot touches). The recording was slower than the injured step, so time runs K times faster (stance 332 -> 290 ms).
The archive is not kept in the repository: unzip it and pass its folder.   usage: python3 ankle/read_cut.py DIR_WITH_PARTICIPANT_FOLDERS"""
import sys,json,numpy as np,opensim as osim
from scipy.spatial.transform import Rotation as R
osim.Logger.setLevelString('Off'); D=sys.argv[1]; S,TR='07','trial0091'; H='/home/user/motion-anatomy-archive/ankle/'
def mot(f):
    L=open(f).read().splitlines(); i=[k for k,l in enumerate(L) if l.startswith('time')][0]; return L[i].split(),np.array([[float(x) for x in l.split()] for l in L[i+1:] if l.strip()])
b=f'{D}/Participant_{S}/vcut/{TR}_'; h,C=mot(b+'inverse_methods_coordinates.mot'); _,G=mot(b+'measured_GRFs.mot'); MO=f'{D}/Participant_{S}/Participant_{S}.osim'
def trc(f):
    L=open(f).read().splitlines(); n=[x for x in L[3].split('\t')[2:] if x]; A=np.array([[float(x) if x.strip() else np.nan for x in (l.split('\t')+['']*200)[:2+3*len(n)]] for l in L[5:] if l.strip() and l.split('\t')[0].strip().isdigit()]); return A[:,1],{k:A[:,2+3*i:5+3*i]/1e3 for i,k in enumerate(n)}
# the archive's joint angles start at foot contact: the run-up is solved here from the measured markers with the same model, and compared with the archive where both exist
sys.path.insert(0,H+'../stairs'); from refit_lib import ik
tm,mk=trc(b+'measured_markers.trc'); g=(tm>=.0)&(tm<1.12); T,Q_,rms=ik(MO,dict(time=tm[g].tolist(),rate_hz=175.,exp_markers={k:[None if np.isnan(r).any() else r.tolist() for r in v[g]] for k,v in mk.items()}),lambda n:1,smooth=14)
m=osim.Model(MO); s=m.initSystem(); cs=m.getCoordinateSet(); bs=m.getBodySet(); rot=lambda n:cs.get(n).getMotionType()!=2
o_=C; C=np.c_[T,np.stack([np.degrees(Q_[n]) if rot(n) else Q_[n] for n in h[1:]],1)]; print('marker RMS cm',rms.mean().round(2),'difference from the archive, deg RMS',{n:round(float(np.sqrt(np.mean((np.interp(o_[:,0],T,C[:,h.index(n)])-o_[:,h.index(n)])**2))),1) for n in ('hip_flexion_r','knee_angle_r','ankle_angle_r','subtalar_angle_r','lumbar_bending')})
W=['pelvis','torso','femur_r','tibia_r','calcn_r','femur_l','tibia_l','calcn_l']; X={k:[] for k in W}; P={k:[] for k in W}
for r in C:
    for n,v in zip(h[1:],r[1:]):
        c=cs.get(n); c.setValue(s,float(v if c.getMotionType()==2 else np.radians(v)),False)
    m.realizePosition(s)
    for k in W: t=bs.get(k).getTransformInGround(s); q=t.R().convertRotationToQuaternion(); X[k].append([q.get(1),q.get(2),q.get(3),q.get(0)]); P[k].append([t.p().get(i) for i in range(3)])
X={k:R.from_quat(v) for k,v in X.items()}; P={k:np.array(v) for k,v in P.items()}
on=np.flatnonzero(G[:,2]>30); t0,t1=G[on[0],0],G[on[-1],0]; w=(G[:,0]>=t0)&(G[:,0]<=t1); K=(t1-t0)/.290; Fr=G[w][:,1:4]; print('stance ms',1e3*(t1-t0),'time factor',K)
v=np.gradient(P['pelvis'],T,axis=0); i0=np.argmin(abs(T-t0)); a=np.arctan2(-v[i0,2],v[i0,0]); Y=R.from_euler('y',-a); print('approach heading deg',np.degrees(a),'speed',np.hypot(*v[i0][[0,2]]))
o=P['calcn_r'][i0].copy(); o[1]=0
q={}; e=lambda A,Bb:np.unwrap((A.inv()*Bb).as_euler('ZXY'),axis=0)
z=np.unwrap((Y*X['pelvis']).as_euler('ZXY'),axis=0)
for j,c in enumerate(('pelvis_tilt','pelvis_list','pelvis_rotation')): q[c]=z[:,j]
for j,c in enumerate(('hip_flexion_r','hip_adduction_r','hip_rotation_r')): q[c]=e(X['pelvis'],X['femur_r'])[:,j]
for j,c in enumerate(('lumbar_extension','lumbar_bending','lumbar_rotation')): q[c]=e(X['pelvis'],X['torso'])[:,j]
for n in ('hip_flexion_l','hip_adduction_l','hip_rotation_l','ankle_angle_l','subtalar_angle_l','knee_angle_r','knee_angle_l')+tuple(f'{c}_{sd}' for sd in 'rl' for c in ('arm_flex','arm_add','arm_rot','elbow_flex','pro_sup')): q[n]=np.radians(C[:,h.index(n)])
for n in ('knee_angle_r','knee_angle_l'): q[n]*=np.sign(np.median(q[n]))
an=(X['tibia_r'].inv()*X['calcn_r']).as_euler('ZYX'); q['pf'],q['ir'],q['inv']=-an[:,0],an[:,1],an[:,2]
leg=np.linalg.norm(P['femur_r'][0]-P['tibia_r'][0])+np.linalg.norm(P['tibia_r'][0]-P['calcn_r'][0])
for n,A in (('pelvis',P['pelvis']),('foot_r',P['calcn_r']),('foot_l',P['calcn_l'])):
    A=Y.apply(A-o)
    for j,c in enumerate(('tx','ty','tz')): q[f'{n}_{c}']=A[:,j]
t=np.round(np.arange(-.2,.5001,.005),4); O={k:np.round(np.interp(t0+t*K,T,v),5).tolist() for k,v in q.items()}
g=np.stack([np.interp(t0+t*K,G[:,0],G[:,1+k],left=0,right=0) for k in range(3)],1); g=Y.apply(g)
json.dump(dict(source=__doc__.split('\n')[0],t=t.tolist(),time_factor=round(K,4),leg_m=round(float(leg),4),mass_kg=57.7,q=O,grf=np.round(g,1).tolist()),open(H+'cut_source.json','w'),separators=(',',':'))
d=lambda k:np.degrees(np.array(O[k]))[20::8].round(0)
print('ms',(1e3*t[20::8]).round()); [print(k,d(k)) for k in O if not k.startswith(('pelvis_t','foot','arm_rot','pro')) or k=='pelvis_tilt']; [print(k,np.array(O[k])[20::8].round(2)) for k in O if k.startswith(('pelvis_t','foot')) and k!='pelvis_tilt']; print('grf',g[40::6].round(0).tolist()); print('leg',leg)
