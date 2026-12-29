# -*- coding: utf-8 -*-
"""Hamstring demand just before foot contact at three running speeds, same runners (Card 10).
Data: Fukuchi RK, Fukuchi CA, Duarte M. PeerJ 2017;5:e3298, doi 10.7717/peerj.3298, files doi 10.6084/m9.figshare.4543435 (CC BY). Raw files are not in this repository.
Uses the authors' time-normalised curves (*processed.txt: joint angles, moments per kg, powers per kg; both legs averaged) and the belt forces (*forces.txt) for the stride time.
Only the 28 runners reported in the paper (RBDS001-028). Of the runners added to the archive later, 029, 030 and 032 carry one and the same force file for all three speeds and are left out; the others have no 2.5 and 4.5 m/s pair. Muscle-tendon length: hip (3 axes) and knee angle put on the generic Rajagopal 2016 geometry, divided by the length standing upright (all angles 0);
no subject-specific scaling, so read it as relative stretch. Only group values are written.
usage: python3 -I hamstring/analyse_speed.py DATA_DIR OUT_JSON MODEL_OSIM"""
import sys,glob,os,json,re,numpy as np,opensim as osim
osim.Logger.setLevelString('Off'); D,OUT,MODEL=sys.argv[1:4]; V=('25','35','45'); M=('bflh_r','semimem_r','semiten_r')
CH={'hip_flexion':'hipAngZ','knee_flexion':'kneeAngZ','ankle_dorsiflexion':'ankleAngZ','hip_moment':'hipMomZ','knee_moment':'kneeMomZ','knee_power':'kneePow','hip_power':'hipPow','ha':'hipAngX','hr':'hipAngY','grf':'grfY'}
def stride_time(p):
    """two steps = one stride; step time from the autocorrelation of the vertical belt force (300 Hz, 30 s). Counting landings fails where the belt force never settles to zero."""
    a=np.genfromtxt(p,skip_header=1,delimiter='\t'); x=a[:,2]-a[:,2].mean(); c=np.correlate(x,x,'full')[len(x)-1:]; lo,hi=int(.26*300),int(.48*300); k=lo+c[lo:hi].argmax()
    y0,y1,y2=c[k-1:k+2]; return 2*(k+.5*(y0-y2)/(y0-2*y1+y2))/300
S=[]; ID=[]
for f in sorted(glob.glob(D+'/*processed.txt')):
    h=open(f).readline().rstrip('\r\n').split('\t')
    if len(h)<145 or int(re.search(r'RBDS(\d+)',f).group(1))>28: continue
    A=np.genfromtxt(f,skip_header=1,delimiter='\t'); s=re.search(r'RBDS\d+',f).group(0)
    leg=np.array([[[A[:,h.index(L+c+v)] for c in CH.values()] for L in 'RL'] for v in V]); S.append(leg); ID.append(s)
S=np.array(S); print('runners',len(ID),'missing outside grf',np.isnan(np.delete(S,9,3)).sum())
T=np.array([[stride_time(f'{D}/{s}runT{v}forces.txt') for v in V] for s in ID]); print('stride time',T.mean(0),T.min(0),T.max(0))
m=osim.Model(MODEL); st=m.initSystem(); C=m.updCoordinateSet()
for c in C:
    if not c.isConstrained(st): c.setValue(st,0,False)
m.assemble(st); L0=np.array([m.getMuscles().get(n).getLength(st) for n in M]); k=list(CH); q=lambda n:k.index(n)
co=[C.get(x) for x in('hip_flexion_r','hip_adduction_r','hip_rotation_r','knee_angle_r')]; mu=[m.getMuscles().get(n) for n in M]
def mt(hf,ha,hr,kf):
    for c,v in zip(co,(hf,ha,hr,max(kf,0))): c.setValue(st,np.radians(v),False)
    m.assemble(st); m.realizePosition(st); return [x.getLength(st) for x in mu]
n=len(ID); Le=np.zeros((n,3,3,101))
for i in range(n):
    for v in range(3):
        a=S[i,v].mean(0)
        Le[i,v]=(np.array([mt(*x) for x in zip(a[q('hip_flexion')],a[q('ha')]*0,a[q('hr')]*0,a[q('knee_flexion')])])/L0).T   # frontal and transverse hip angles left out: axis signs differ by leg and matter little here
W=S.mean(2); dt=T/100; R=np.gradient(Le,axis=-1)/dt[:,:,None,None]   # 1/s
late=slice(60,101); pk=lambda x,f:f(x[...,late],-1)
hip=-W[:,:,q('hip_moment')]; kn=-W[:,:,q('knee_moment')]; kp=-W[:,:,q('knee_power')]
work=np.trapezoid(np.clip(kp[...,late],0,None),axis=-1)*dt
E={'hip_extension_moment_Nm_kg':pk(hip,np.max),'knee_flexion_moment_Nm_kg':pk(kn,np.max),'knee_absorbed_power_W_kg':pk(kp,np.max),'knee_absorbed_work_J_kg':work,'bf_length_max':pk(Le[:,:,0],np.max),'bf_stretch_rate_max':pk(R[:,:,0],np.max),'hip_flexion_max':pk(W[:,:,q('hip_flexion')],np.max)}
at={'hip_extension_moment_pct':hip[...,late].argmax(-1)+60,'knee_absorbed_power_pct':kp[...,late].argmax(-1)+60,'bf_length_pct':Le[:,:,0,late].argmax(-1)+60,'bf_stretch_rate_pct':R[:,:,0,late].argmax(-1)+60}
out={'source':'Fukuchi 2017, doi 10.7717/peerj.3298 (CC BY)','n':n,'speeds_m_s':[2.5,3.5,4.5],'stride_s':{'mean':T.mean(0).round(3).tolist(),'sd':T.std(0,ddof=1).round(3).tolist()},
 'late_swing':{a:{'mean':x.mean(0).round(3).tolist(),'sd':x.std(0,ddof=1).round(3).tolist(),'n_larger_fast_than_slow':int((x[:,2]>x[:,0]).sum())} for a,x in E.items()},'timing_pct':{a:{'median':np.median(x,0).tolist(),'iqr':[np.percentile(x,p,axis=0).round(1).tolist() for p in(25,75)]} for a,x in at.items()},
 'curves':{**{a:W[:,:,q(a)].mean(0).round(3).tolist() for a in('hip_flexion','knee_flexion','ankle_dorsiflexion')},'hip_extension_moment':hip.mean(0).round(3).tolist(),'knee_flexion_moment':kn.mean(0).round(3).tolist(),'knee_absorbed_power':kp.mean(0).round(3).tolist(),
  'bf_length':Le[:,:,0].mean(0).round(4).tolist(),'sm_length':Le[:,:,1].mean(0).round(4).tolist(),'st_length':Le[:,:,2].mean(0).round(4).tolist(),'bf_rate':R[:,:,0].mean(0).round(3).tolist()}}
json.dump(out,open(OUT,'w'),ensure_ascii=False,separators=(',',':'))
for a,x in out['late_swing'].items(): print(a,x)
for a,x in out['timing_pct'].items(): print(a,x)
