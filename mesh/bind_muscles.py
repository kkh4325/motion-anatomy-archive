import os
"""Bind BodyParts3D muscle meshes to the Rajagopal model: register into rest ground, decimate, and compute per-vertex
binding to the OpenSim muscle path (path-sweep coordinates) + rigid weights to origin/insertion bodies. Writes muscles_mesh.json."""
import numpy as np, trimesh, json, base64, sys
from scipy.spatial import cKDTree
import fast_simplification
BP='/tmp/claude-0/s/229636618750/scratchpad/dl/bp3d/assets/BodyParts3D_data/stl/'
M=np.array([[0,-1,0],[0,0,1],[-1,0,0]],float)*0.001
NS=33
rest=json.load(open(os.environ.get('GC_REST','/home/user/gait-card/rajagopal_sim/rest_pose.json')))
BT={k:np.array(v) for k,v in json.load(open(os.environ.get('GC_MESHDIR','/home/user/gait-card/mesh')+'/bone_transforms.json')).items() if not k.startswith('_')}
BT['patella_r']=BT['femur_r']
BONE_GROUPS={'pelvis':[16586,16202],'femur_r':[24474],'tibia_r':[24477,24480],'talus_r':[24482],'calcn_r':[24497,24528,24500,24521,24507,24509,24511,24513,24515],'patella_r':[24486]}
BONE_GROUPS['toes_r']=BONE_GROUPS['calcn_r']; del BONE_GROUPS['patella_r']
def load(fma):
    m=trimesh.load(BP+f'FMA{fma}.stl',force='mesh'); m.vertices=m.vertices@M.T; return m
bone_trees={}
for g,ids in BONE_GROUPS.items():
    if g=='toes_r': bone_trees[g]=bone_trees['calcn_r']; continue
    if g=='patella_r': continue
    mm=trimesh.util.concatenate([load(f) for f in ids]); bone_trees[g]=cKDTree(mm.sample(40000))
bone_trees['patella_r']=bone_trees['femur_r']
GROUPS=[('addbrev',22452,['addbrev']),('addlong',22456,['addlong']),('addmag',22459,['addmagDist','addmagIsch','addmagMid','addmagProx']),
 ('bflh',45888,['bflh']),('bfsh',45891,['bfsh']),('edl',22548,['edl']),('ehl',22546,['ehl']),('fdl',65016,['fdl']),('fhl',65014,['fhl']),
 ('gaslat',45960,['gaslat']),('gasmed',45957,['gasmed']),('glmax',22328,['glmax1','glmax2','glmax3']),('glmed',22330,['glmed1','glmed2','glmed3']),
 ('glmin',22332,['glmin1','glmin2','glmin3']),('grac',43883,['grac']),('iliacus',22322,['iliacus']),('perbrev',22554,['perbrev']),('perlong',22552,['perlong']),
 ('piri',22340,['piri']),('psoas',22342,['psoas']),('recfem',38928,['recfem']),('sart',22354,['sart']),('semimem',22448,['semimem']),('semiten',22358,['semiten']),
 ('soleus',22558,['soleus']),('tfl',22425,['tfl']),('tibant',22544,['tibant']),('tibpost',65018,['tibpost']),('vasint',38934,['vasint']),('vaslat',38930,['vaslat']),('vasmed',38932,['vasmed']),
 ('achilles',258847,['soleus','gasmed','gaslat'])]
TENDON={'achilles'}
def body_RT(name):
    b=rest['bodies'][name]; return np.array(b['R']),np.array(b['p'])
def resample(P,n=NS):
    P=np.asarray(P,float); seg=np.linalg.norm(np.diff(P,axis=0),axis=1); cum=np.concatenate([[0],np.cumsum(seg)]); L=cum[-1]
    s=np.linspace(0,L,n); out=np.stack([np.interp(s,cum,P[:,k]) for k in range(3)],1); return out,L
def perp(t,v):
    v=v-t*np.dot(t,v); n=np.linalg.norm(v); return v/n if n>1e-9 else np.cross(t,[0,1,0])/np.linalg.norm(np.cross(t,[0,1,0]))
def frames(C,n0):
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    N=np.zeros_like(C); N[0]=perp(T[0],n0)
    for i in range(1,len(C)): N[i]=perp(T[i],N[i-1])
    B=np.cross(T,N); return T,N,B
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mirror(v): v=v.copy(); v[:,2]*=-1; return v
lines={}
def line_info(name):
    if name in lines: return lines[name]
    mu=rest['muscles'][name]; C,L=resample(mu['pts']); ob,ib=mu['origin_body'],mu['insertion_body']
    Ro,po=body_RT(ob); T0=C[1]-C[0]; T0/=np.linalg.norm(T0)
    ref=np.array([1.,0,0]) if abs(T0[0])<0.9 else np.array([0,0,1.])
    N0=perp(T0,ref); n0_local=Ro.T@N0
    T,N,B=frames(C,N0); cum=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))])
    lines[name]={'C':C,'L':L,'T':T,'N':N,'B':B,'cum':cum,'origin':ob,'insertion':ib,'n0_local':n0_local}; return lines[name]
def closest_on_line(li,v):
    C=li['C']; A=C[:-1]; D=C[1:]-A; l2=(D*D).sum(1); t=np.clip(((v-A)*D).sum(1)/l2,0,1); P=A+t[:,None]*D; d=np.linalg.norm(P-v,axis=1); k=int(np.argmin(d))
    return d[k],k,t[k]
vbuf=[]; lidx=[]; ibuf=[]; meshes=[]; line_names=[]; voff=0
def line_id(n):
    if n not in line_names: line_names.append(n)
    return line_names.index(n)
for side in ['r','l']:
    for gname,fma,lnames in GROUPS:
        m=load(fma); area=m.area
        target=int(np.clip(area*60000,500,3200))
        if len(m.faces)>target:
            pts,fcs=fast_simplification.simplify(m.vertices.astype(np.float64),m.faces.astype(np.int64),target_count=target)
            m=trimesh.Trimesh(pts,fcs,process=True)
        m.remove_unreferenced_vertices()
        V=m.vertices.copy()
        # bodies involved (right-side names), blended similarity transforms into rest ground
        ln_r=[n+'_r' for n in lnames]; bodies=[]
        for n in ln_r:
            for b in rest['muscles'][n]['bodies']:
                if b not in bodies: bodies.append(b)
        W=np.zeros((len(V),len(bodies)))
        for j,b in enumerate(bodies):
            d,_=bone_trees[b].query(V); W[:,j]=1.0/(d+0.01)**2
        W/=W.sum(1,keepdims=True)
        Vg=np.zeros_like(V)
        for j,b in enumerate(bodies):
            T=BT[b]; Vg+=W[:,[j]]*((V@T[:3,:3].T)+T[:3,3])
        if side=='l': Vg=mirror(Vg); faces=m.faces[:,::-1].copy()
        else: faces=m.faces.copy()
        m2=trimesh.Trimesh(Vg,faces,process=False); nrm=m2.vertex_normals.copy()
        lns=[n+'_'+side for n in lnames]
        # per-vertex binding to the nearest line of the group
        infos=[line_info(n) for n in lns]
        nV=len(Vg); data=np.zeros((nV,12),np.float32); lid=np.zeros(nV,np.uint16)
        for vi in range(nV):
            v=Vg[vi]; best=None
            for q,li in enumerate(infos):
                d,k,t=closest_on_line(li,v)
                if best is None or d<best[0]: best=(d,k,t,q)
            d,k,t,q=best; li=infos[q]; C=li['C']
            Cs=C[k]+(C[k+1]-C[k])*t; s=(li['cum'][k]+(li['cum'][k+1]-li['cum'][k])*t)/li['L']
            Tv=li['T'][k]*(1-t)+li['T'][k+1]*t; Nv=li['N'][k]*(1-t)+li['N'][k+1]*t; Bv=li['B'][k]*(1-t)+li['B'][k+1]*t
            dv=v-Cs; u=dv@Nv; w=dv@Bv; a=dv@Tv
            wo=1-smooth(0.08,0.32,s); wi=smooth(0.68,0.92,s)
            if k==0 and t<=0 and a<0: wo=1.0
            if k==len(C)-2 and t>=1 and a>0: wi=1.0
            if gname in TENDON: wo,wi=0.0,0.0  # tendon mesh follows the path fully (its ends are near the bones anyway)
            Ro,po=body_RT(li['origin']); pO=Ro.T@(v-po); nO=Ro.T@nrm[vi]
            data[vi,0:3]=pO; data[vi,3:7]=(s,u,w,a); data[vi,7:9]=(wo,wi); data[vi,9:12]=nO; lid[vi]=line_id(lns[q])
        vbuf.append(data); lidx.append(lid); ibuf.append((faces+voff).astype(np.uint32))
        meshes.append({'name':gname+'_'+side,'side':side,'lines':lns,'tendon':gname in TENDON,'vOff':voff,'nV':nV,'iOff':int(sum(len(x) for x in ibuf[:-1]))*3,'nI':int(len(faces))*3,'faces_orig':int(len(load(fma).faces)) if side=='r' else None})
        voff+=nV
        print(f"{gname}_{side}: faces {len(faces)} verts {nV} bodies {bodies} s-range {data[:,3].min():.2f}-{data[:,3].max():.2f} |u,w| max {np.abs(data[:,4:6]).max():.3f} a-range {data[:,6].min():.3f}..{data[:,6].max():.3f}",flush=True)
V=np.vstack(vbuf); LI=np.concatenate(lidx); I=np.vstack(ibuf).ravel()
buf=V.tobytes()+LI.tobytes()+I.tobytes()
out={'attribution':'Muscle surface meshes: BodyParts3D, © The Database Center for Life Science, licensed under CC Attribution-Share Alike 2.1 Japan; registered to the Rajagopal 2016 model and deformed along OpenSim muscle paths.',
 'nV':int(len(V)),'vFloats':12,'lineIdxOff':len(V.tobytes()),'idxOff':len(V.tobytes())+len(LI.tobytes()),'nIdx':int(len(I)),
 'lineNames':line_names,'lines':{n:{'restC':np.round(lines[n]['C'],5).tolist(),'restT':np.round(lines[n]['T'],5).tolist(),'restN':np.round(lines[n]['N'],5).tolist(),'restB':np.round(lines[n]['B'],5).tolist(),'restL':float(lines[n]['L']),'origin':lines[n]['origin'],'insertion':lines[n]['insertion'],'n0_local':lines[n]['n0_local'].tolist()} for n in line_names},
 'restBodies':{k:{'R':v['R'],'p':v['p']} for k,v in rest['bodies'].items()},'meshes':meshes,'bin_base64':base64.b64encode(buf).decode()}
json.dump(out,open(os.environ.get('GC_VIEWER','/home/user/gait-card/viewer')+'/muscles_mesh.json','w'))
print('total verts',len(V),'faces',len(I)//3,'bin MB',len(buf)/1e6)
