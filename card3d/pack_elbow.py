# -*- coding: utf-8 -*-
"""Pack a skeleton with the throwing-arm muscles and its motion for the 3D figures of the elbow card.
Bones and muscles: BodyParts3D (STL folder not in the repository), placed on the scaled model of viewer_pitch. Motion: viewer_pitch/motion.json (OpenBiomechanics pitch 2859_2), resampled to 5 ms.
usage: python3 -I card3d/pack_elbow.py BP3D_ASSETS_DIR  -> card3d/elbow_mesh.json"""
import sys,json,base64,pathlib
import numpy as np, trimesh, fast_simplification
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro, Slerp
A=pathlib.Path(sys.argv[1]); ROOT=pathlib.Path(__file__).resolve().parent.parent
M=np.array([[0,-1,0],[0,0,1],[-1,0,0]],float)*0.001
def load(i):
    m=trimesh.load(A/f'BodyParts3D_data/stl/FMA{i}.stl',force='mesh') if str(i).isdigit() else trimesh.load(A/f'BodyParts3D_data/stl/{i}.stl',force='mesh'); m.merge_vertices(); m.vertices=m.vertices@M.T; return m
def dec(m,n):
    if len(m.faces)<=n: return m
    v,f=fast_simplification.simplify(m.vertices.astype(float),m.faces.astype(np.int64),target_count=int(n)); return trimesh.Trimesh(v,f,process=False)
BT={k:np.array(v) for k,v in json.load(open(ROOT/'mesh_pitch/bone_transforms.json')).items()}
MS=json.load(open(ROOT/'viewer_pitch/muscles_skin.json')); REST={k:(np.array(v['R']),np.array(v['p'])) for k,v in MS['restBodies'].items()}; del MS
MO=json.load(open(ROOT/'viewer_pitch/motion.json')); BT['scapula_r']=BT['torso']
C=[12525,12524,12523,12522,12521,12520,12519]      # C7 ... C1
SKULL=[52734,52788,52789,52735,52738,52739,52736,52748,53649,53650,52892,52893,53647,53648,52740,52749]; TSP=[9165,9187,9209,9248,9922,9945,9968,9991,10014,10037,10059,10081,13072,13073,13074,13075,13076]
RIB=[7857,7882,7909,7957,8066,8175,8229,8283,8364,8445,8531,8533,7987,8012,8039,8148,8093,8202,8256,8310,8391,8472,8532,8534,7486,7487,7488]
HAND=[24435,24437,24439,24441,24443,23725,24446,24448,24464,24466,24468,24470,24472,24450,24451,24452,24453,24454,24455,24456,24457,24458,24459,24460,24461,24462,24463]
TOES=[43253,32634,32636,32638,32640,32642,32644,32646,230986,32650,32652,32654,32656,32658]; FOOT=[24497,24528,24500,24521,24523,24525,24507,24509,24511,24513,24515]
B=[('pelvis',[16586,16202],900,0),('torso',TSP,130,0),('torso',RIB,130,0),('head',SKULL,350,0),('scapula_r',[13395,13322],700,1),('humerus_r',[23130],500,1),('ulna_r',[23467],300,1),('radius_r',[23464],300,1),('hand_r',HAND,60,1),
   ('femur_r',[24474],500,1),('patella_r',[24486],80,1),('tibia_r',[24477,24480],350,1),('talus_r',[24482],150,1),('calcn_r',FOOT,90,1),('toes_r',TOES,40,1)]+[(f'c{i+1}',[f],120,0) for i,f in enumerate(C)]
names=[]; bid=lambda n:(names.append(n) if n not in names else None,names.index(n))[1]
par=lambda n:'torso' if n=='head' or (n[0]=='c' and n[1:].isdigit()) else n
V=[];F=[];W=[];Bi=[];parts=[];ext={}
def add(kind,v,f,bs,w):
    parts.append(dict(name=kind,v0=sum(map(len,V)),nv=len(v),i0=sum(map(len,F))*3,ni=len(f)*3)); V.append(v);F.append(f);Bi.append(bs);W.append(w)
def local(v,n):
    n=par(n); R,p=REST[n]; return (v-p)@R
def place(v,n):
    T=BT[par(n)]; return v@T[:3,:3].T+T[:3,3]
def bones(kind,L):
    vs=[];fs=[];bs=[];k=0
    for n,ids,q,mir in L:
        for i in ids:
            m=dec(load(i),q); g=place(np.asarray(m.vertices),n)
            for s in ([0,1] if mir and kind=='skeleton' else [0]):
                nn=n[:-2]+'_l' if s else n; x=g*[1,1,-1] if s else g; f=m.faces[:,::-1] if s else m.faces
                vs.append(local(x,nn)); fs.append(f+k); bs.append(np.full(len(x),bid(nn))); k+=len(x)
    b=np.concatenate(bs); add(kind,np.concatenate(vs),np.concatenate(fs),np.stack([b,b],1),np.full(k,255)); print(kind,k,sum(map(len,fs)))
bones('skeleton',B)
tree={n:cKDTree(trimesh.util.concatenate([load(i) for i in ids]).sample(30000)) for n,ids in dict(scapula_r=[13395,13322],humerus_r=[23130],ulna_r=[23467]).items()}
def muscle(kind,ids,bods,q):
    m=trimesh.util.concatenate([dec(load(i),q) for i in ids]); v=np.asarray(m.vertices); w=np.stack([1/(tree[b].query(v)[0]+.006)**2 for b in bods],1); o=np.argsort(-w,1)[:,:2]; r=np.arange(len(v))
    w2=w[r,o[:,0]]/(w[r,o[:,0]]+w[r,o[:,1]]); g=np.stack([place(v,b) for b in bods],1); ww=w/w.sum(1,keepdims=True); x=(g*ww[:,:,None]).sum(1)
    # rest position in the world; the page brings it into the frames of the two bodies
    bs=np.stack([np.array([bid(b) for b in bods])[o[:,0]],np.array([bid(b) for b in bods])[o[:,1]]],1); add(kind,x,np.asarray(m.faces),bs,np.round(w2*255).astype(int)); print(kind,len(v),len(m.faces))
muscle('arm',[37697,37695,37699,37686,37684,37668],['scapula_r','humerus_r','ulna_r'],420)
# ---- enlarged elbow: bones as they lie together in BodyParts3D (joint surfaces fit), metres from the elbow centre
hum,ul,ra=load(23130),load(23467),load(23464); h=np.asarray(hum.vertices); d=h[h[:,1]<1.095]; med,lat=d[d[:,2].argmin()],d[d[:,2].argmax()]
# flexion axis: cylinder fitted to the humeral surface that faces the ulna and radius
from scipy.optimize import least_squares
n=hum.vertex_normals; dd=np.minimum(cKDTree(ul.sample(40000)).query(h)[0],cKDTree(ra.sample(40000)).query(h)[0]); q=h[(dd<.004)&(h[:,1]<1.06)]; u0=(lat-med)/np.linalg.norm(lat-med)
def res(x):
    u=np.array([x[2],x[3],1.]); u/=np.linalg.norm(u); w=q-np.array([x[0],x[1],med[2]]); return np.linalg.norm(w-np.outer(w@u,u),axis=1)-x[4]
fit=least_squares(res,[.062,1.055,u0[0]/u0[2],u0[1]/u0[2],.010],loss='soft_l1',f_scale=.001); X=fit.x; ax=np.array([X[2],X[3],1.]); ax/=np.linalg.norm(ax)
hs=lambda y0,y1:h[(h[:,1]>y0)&(h[:,1]<y1)].mean(0); sd=hs(1.10,1.12)-hs(1.25,1.27); sd/=np.linalg.norm(sd); raw=90-np.degrees(np.arccos(abs(ax@sd)))
p_=ax-sd*(ax@sd); p_/=np.linalg.norm(p_); ax=p_*np.cos(np.radians(6))-sd*np.sin(np.radians(6)); print('fitted tilt',round(raw,1),'deg, set to 6')   # the short joint surface fixes the tilt poorly; 6 deg is the usual carrying tilt of the hinge
O0=np.array([X[0],X[1],med[2]]); CE=O0+ax*(((med+lat)/2-O0)@ax)
sh=lambda m,y0,y1:np.asarray(m.vertices)[(m.vertices[:,1]>y0)&(m.vertices[:,1]<y1)].mean(0)
hd=sh(hum,1.10,1.12)-sh(hum,1.25,1.27); fd=sh(ul,.84,.86)-sh(ul,.98,1.0); pr=lambda a:a-ax*(a@ax); hd,fd=pr(hd),pr(fd); flex0=float(np.degrees(np.arctan2(np.cross(hd,fd)@ax,hd@fd)))
print('axis',ax.round(3),'centre',CE.round(4),'radius mm',round(X[4]*1e3,1),'points',len(q),'fit rms mm',round(float(np.sqrt((res(X)**2).mean())*1e3),2),'bend in the source pose',round(flex0,1))
def near(kind,m,q,w):
    m=dec(m,q); v=np.asarray(m.vertices); add(kind,v-CE,np.asarray(m.faces),np.zeros((len(v),2),int),np.full(len(v),w*255)); print(kind,len(v))
near('n_humerus',hum,7000,1);near('n_ulna',ul,3500,0);near('n_radius',ra,2700,0)
nr=lambda m,p:trimesh.proximity.closest_point(m,[p])[0][0]
fp=lambda m,c,d,w,n:np.array([nr(m,nr(m,c)+t*np.array(d)/np.linalg.norm(d)) for t in np.linspace(-w/2,w/2,n)])
lig=dict(med=med,lat=lat,ucl0=nr(hum,med+[.004,-.006,.004]),ucl1=nr(ul,med+[.006,-.034,.012]))
# fibres of the inner (ulnar collateral) ligament: front band to the sublime tubercle, back band fanning to the olecranon
fib_=dict(ant=[fp(hum,lig['ucl0'],[1,-.3,0],.007,8),fp(ul,lig['ucl1'],[1,-.6,0],.011,8)],post=[fp(hum,lig['ucl0']+[-.003,0,0],[1,-.3,0],.005,6),fp(ul,med+[-.012,-.018,.010],[.5,-1,0],.013,6)])
print({k:round(float(np.linalg.norm(v[0].mean(0)-v[1].mean(0)))*1e3,1) for k,v in fib_.items()},'mm'); L=dict(axis=ax.round(5).tolist(),flex0=round(flex0,2),**{k:(p-CE).round(5).tolist() for k,p in lig.items()})
L['fib']={k:[(x-CE).round(5).tolist() for x in v] for k,v in fib_.items()}; L['full0']=local(place(np.array([lig['ucl0']]),'humerus_r'),'humerus_r')[0].round(5).tolist()
# motion
T=np.arange(-150,61,5); t=MO['events']['mer']+T/1e3; tm=np.array(MO['time']); fr=[]
def tr(n):
    a=np.array(MO['bodies'][n]); return Slerp(tm,Ro.from_quat(a[:,:4]))(t),np.stack([np.interp(t,tm,a[:,4+k]) for k in range(3)],1)
H=MO['head']; hq=Slerp(tm,Ro.from_quat(np.array(H['q'])))(t); neck=[]; Q=Ro.identity(len(t)); p=np.zeros((len(t),3))
for piv,f in zip(H['piv'],H['fr']):
    piv=np.array(piv); p=p+Q.apply(piv); Q=Q*Ro.from_rotvec(hq.as_rotvec()*f); p=p-Q.apply(piv); neck.append((Q,p.copy()))
out=[]
for n in names:
    if par(n)!=n: R,q=tr('torso'); N=neck[7 if n=='head' else int(n[1:])-1]; q=q+R.apply(N[1]); R=R*N[0]
    else: R,q=tr(n)
    a=R.as_quat(); out.append(np.concatenate([a,q],1))
ball=[[None if x is None else round(float(x),4) for x in (MO['ball']['P'][int(np.argmin(abs(tm-s)))] or [None]*3)] for s in t]
v=np.concatenate(V); lo,hi=v.min(0),v.max(0); q=np.round((v-lo)/(hi-lo)*65535).astype('<u2'); b=lambda a:base64.b64encode(a.tobytes()).decode()
O=pathlib.Path(__file__).resolve().parent/'elbow_mesh.json'
O.write_text(json.dumps(dict(attribution='Bones and muscles: BodyParts3D, (c) The Database Center for Life Science, CC BY-SA 2.1 JP; decimated and placed on the Rajagopal 2016 model. Motion: OpenBiomechanics Project pitch 2859_2, CC BY-NC-SA 4.0; resampled',names=names,rest={n:[Ro.from_matrix(REST[par(n)][0]).as_quat().round(6).tolist(),REST[par(n)][1].round(5).tolist()] for n in names},t=T.tolist(),motion=np.stack(out,1).round(4).tolist(),ball=ball,lig=L,lo=lo.tolist(),hi=hi.tolist(),parts=parts,v=b(q),i=b(np.concatenate(F).astype('<u2')),w=b(np.concatenate(W).astype('u1')),b=b(np.concatenate(Bi).astype('u1')))))
print(L,O.stat().st_size,len(names))
