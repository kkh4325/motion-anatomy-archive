# -*- coding: utf-8 -*-
"""Measured head movement for the pitching viewers: pitch/<key>_head.json (merged into motion.json by pitch/viewer_meta_pitch.py).
The Rajagopal model has no neck: skull and trunk are one body, so the face turned with the trunk (48-58 degrees away from the measured gaze at foot contact, 71-75 at the highest knee).
Head orientation = rigid fit of the four headband markers (20 Hz low-pass) to the standing trial, in which the face is assumed to look level and straight along
the headband. The rotation of the head relative to the model's trunk is shared by eight joints (C7-T1 ... occiput-C1, fractions FR); the viewer (v14) turns each
cervical vertebra and the skull rigidly and blends the neck muscles by height. Display only: inverse dynamics and static optimization still use one trunk + head body.
usage: GC_PK=pitch|pitch2 python3 -I pitch/head_motion.py <raw dir with the athlete's c3d files>"""
import ezc3d,json,sys,os,base64,numpy as np
from scipy.signal import butter,sosfiltfilt
from scipy.spatial.transform import Rotation as Ro
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
K=os.environ.get('GC_PK','pitch'); HOME='/home/user/gait-card'; RAW=sys.argv[1]; TR=json.load(open(f'{HOME}/pitch/trials.json'))[K]
AX=np.array([[1,0,0],[0,0,1],[0,-1,0]],float); HD=['LFHD','RFHD','LBHD','RBHD']; FR=[.08,.09,.10,.10,.10,.09,.30,.14]   # C7-T1, C6-7, C5-6, C4-5, C3-4, C2-3, C1-2, C0-1
def mk(f):
    c=ezc3d.c3d(f); P=c['data']['points'][:3]; L=c['parameters']['POINT']['LABELS']['value']; return {l:P[:,i].T@AX.T for i,l in enumerate(L)},c['parameters']['POINT']['RATE']['value'][0]
def kabsch(A,B):
    a,b=A-A.mean(0),B-B.mean(0); U,_,V=np.linalg.svd(a.T@b); return V.T@np.diag([1,1,np.sign(np.linalg.det(V.T@U.T))])@U.T
X,fs=mk(f'{RAW}/{TR["file"]}'); S,_=mk(f'{RAW}/{TR["static"]}'); S={k:np.nanmean(v,0) for k,v in S.items()}
sos=butter(2,20/0.802/(fs/2),output='sos'); H=np.stack([sosfiltfilt(sos,X[h],axis=0) for h in HD],1); A=np.array([S[h] for h in HD])
f=(A[0]+A[1]-A[2]-A[3])/2; f[1]=0; f/=np.linalg.norm(f); F0=np.stack([f,[0,1,0],np.cross(f,[0,1,0])],1)           # standing head frame: x forward, y up, z right
M=json.load(open(f'{HOME}/viewer_{K}/motion.json')); mt=np.array(M['time']); T=np.array(M['bodies']['torso']); E=json.load(open(f'{HOME}/pitch/{K}_events.json'))['events']
t0=E.get('view_window',[0])[0] if 'view_window' in E else json.load(open(f'{HOME}/pitch/{K}_events.json'))['view_window'][0]; tt=mt-mt[0]+t0; fr=np.arange(len(H))/fs
Hq=np.stack([np.interp(tt,fr,H[:,i,d]) for i in range(4) for d in range(3)],1).reshape(-1,4,3)
Rh=Ro.from_matrix(np.array([kabsch(A,h)@F0 for h in Hq])); Rt=Ro.from_quat(T[:,:4]); rel=Rt.inv()*Rh; q=rel.as_quat(); 
for i in range(1,len(q)): q[i]*=np.sign(q[i]@q[i-1]) or 1
q*=np.sign(q[len(q)//2,3]) or 1
# vertex levels: 0 = trunk, 1..7 = C7..C1, 8 = skull
s=json.load(open(f'{HOME}/viewer_{K}/muscles_skin.json')); b=base64.b64decode(s['bin_base64']); O=s['offsets']; tb=[x for x in s['bones'] if x['body']=='torso'][0]; assert tb['vOff']==0
P=np.frombuffer(b,np.float32,tb['nV']*3,O['bP']).reshape(-1,3); I=np.frombuffer(b,np.uint32,tb['nI'],O['bI']+4*tb['iOff']).reshape(-1,3)
n,l=connected_components(coo_matrix((np.ones(2*len(I)),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),(len(P),)*2),False)
first=[np.where(l==i)[0][0] for i in range(n)]; order=np.argsort(first); cv=order[:7]; top=P[l==cv[0]][:,1].max(); cy=[P[l==c][:,1].mean() for c in cv]; assert all(np.diff(cy)<0),'first seven parts must be C1..C7'
lev=np.zeros(len(P)); 
for k,c in enumerate(cv): lev[l==c]=7-k
for i in range(n):
    p=P[l==i]
    if i in cv: continue
    if p[:,1].mean()>cy[0]+0.0 or (p[:,1].min()>cy[2]-.02 and p[:,0].mean()>.02): lev[l==i]=8                                   # skull and jaw
    elif p[:,1].min()>cy[3]-.0 and abs(p[:,2].mean())<.01 and p[:,0].mean()>.0: lev[l==i]=5                                  # hyoid
ctr=lambda c:(lambda p:np.array([np.median(p[p[:,0]>np.median(p[:,0])][:,0]),p[:,1].mean(),0.]))(P[l==c]); C=[ctr(c) for c in cv[::-1]]; T1=ctr(order[7])
C=[T1]+C; piv=[(C[i]+C[i+1])/2 for i in range(7)]+[np.array([C[7][0],top,0.])]
nV=s['nV']; PA=np.frombuffer(b,np.float32,nV*3,O['PA']).reshape(-1,3); PB=np.frombuffer(b,np.float32,nV*3,O['PB']).reshape(-1,3); BA=np.frombuffer(b,np.uint8,nV,O['BA']); BB=np.frombuffer(b,np.uint8,nV,O['BB']); ti=s['bodyNames'].index('torso')
yk=np.r_[piv[0][1]-.012,[c[1] for c in C[1:]],top+.012]; lv=np.zeros(nV); used=set()
for Q,B in ((PA,BA),(PB,BB)):
    w=np.where(B==ti,np.interp(Q[:,1],yk,np.arange(9)),0); lv=np.maximum(lv,w)
for m in s['meshes']:
    r=slice(m['vOff'],m['vOff']+m['nV']); nm=m['name'][:-2]
    if nm not in ('scm','splen_cap','splen_cerv','lev_scap','trap_up','semispinalis_th','trap_mid','longissimus','spinalis'): 
        if lv[r].max()>.5: used.add((nm,round(lv[r].max(),1)))
        lv[r]=0
print(K,'other muscles reaching neck height (left on the trunk):',used); u8=lambda a:base64.b64encode(np.round(a/8*255).astype(np.uint8).tobytes()).decode()
def chain(qr):                                                            # transform of the skull in trunk coordinates
    R=Ro.identity(); t=np.zeros(3); rv=qr.as_rotvec()
    for p,w in zip(piv,FR): t=R.apply(p)+t-(R*Ro.from_rotvec(rv*w)).apply(p); R=R*Ro.from_rotvec(rv*w)
    return R,t
# check: skull centre carried by the neck chain against the measured headband centre (constant offset removed)
off=[]; ang=rel.magnitude()*180/np.pi; g=[]
sk=P[lev==8].mean(0)
for i in range(len(tt)):
    R,t=chain(rel[i]); c=Rt[i].apply(R.apply(sk)+t)+T[i,4:7]; off.append(Rh[i].inv().apply(Hq[i].mean(0)-c)); d=Rt[i].inv().apply(Hq[i].mean(0)-(Rt[i].apply(sk)+T[i,4:7])); g.append(d)
off=np.array(off); g=np.array(g); print('headband centre vs skull: with neck rms %.1f cm (max %.1f) · without neck rms %.1f cm (max %.1f)'%tuple(100*x for a in (off,g) for x in (np.sqrt(((a-a.mean(0))**2).sum(1).mean()),np.sqrt(((a-a.mean(0))**2).sum(1)).max())))
gz=Rh.apply([1,0,0]); gt=Rt.apply([1,0,0]); y=lambda v:np.degrees(np.arctan2(-v[:,2],v[:,0])); pt=np.degrees(np.arcsin(gz[:,1])); chk={}
for k,e in (('knee_high',E['pkh']),('foot_contact',E['fp_100']),('mer',E['MER']),('release',E['BR'])):
    i=int(np.argmin(abs(tt-e))); chk[k]={'gaze_yaw_deg':round(float(y(gz)[i]),1),'gaze_pitch_deg':round(float(pt[i]),1),'old_yaw_deg':round(float(y(gt)[i]),1),'neck_deg':round(float(ang[i]),1)}; print(' ',k,chk[k])
print('  neck rotation max',ang.max().round(1))
json.dump({'q':np.round(q,5).tolist(),'fr':FR,'piv':np.round(piv,5).tolist(),'lb':u8(lev),'ls':u8(lv),'check':chk},open(f'{HOME}/pitch/{K}_head.json','w'),separators=(',',':'))
