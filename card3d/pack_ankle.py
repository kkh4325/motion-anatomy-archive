# -*- coding: utf-8 -*-
"""Pack the right lower leg and foot of BodyParts3D (bones, fibularis muscles, skin) for the small 3D figure of the ankle card.
Input: the BodyParts3D STL folder (not in the repository). Output: card3d/ankle_mesh.json (metres; x forward, y up, z to the person's right), CC BY-SA 2.1 JP like the source.
usage: python3 -I card3d/pack_ankle.py BP3D_ASSETS_DIR"""
import sys,json,base64,pathlib
import numpy as np, trimesh, fast_simplification
A=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(__file__).resolve().parent/'ankle_mesh.json'
M=np.array([[0,-1,0],[0,0,1],[-1,0,0]],float)*0.001
def load(p):
    m=trimesh.load(p,force='mesh'); m.merge_vertices(); m.vertices=m.vertices@M.T; return m
fma=lambda i:load(A/f'BodyParts3D_data/stl/FMA{i}.stl')
def dec(m,n):
    if len(m.faces)<=n: return m
    v,f=fast_simplification.simplify(m.vertices.astype(float),m.faces.astype(np.int64),target_count=n); return trimesh.Trimesh(v,f,process=False)
def cut(m,y0):   # keep what lies below y0
    f=m.faces[(m.vertices[m.faces][:,:,1]<y0).all(1)]; u,i=np.unique(f,return_inverse=True); return trimesh.Trimesh(m.vertices[u],i.reshape(-1,3),process=False)
C=np.array([.058,.052,.082])                      # one centre for the whole ankle (the source study did not separate the two joints)
ss=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def follow(v,a,b): return ss(v[:,1]-.45*np.clip(v[:,0]-.07,0,None),a,b)      # 0 = moves with the foot, 1 = with the shank
P=[('tibia','shank',[24477],3000),('fibula','shank',[24480],2000),('talus','talus',[24482],1500),('foot','foot',[24497,24528,24500,24521,24523,24525,24507,24509,24511,24513,24515],700),
   ('toes','foot',[43253,32650,32634,32642,32652,32636,32644,32654,32638,32646,32656,32640,230986,32658],160),('femur','shank',[24474],1200),('fibularis','soft',[22552,22554],3000),('achilles','soft',[258847],1200),('skin','soft',None,11000)]
V=[];I=[];W=[];parts=[];nv=0
for name,grp,ids,n in P:
    ms=[dec(fma(i),1500 if i==24497 else n) for i in ids] if ids else [dec(cut(load(A/'post/FMA7163_right_leg_isolated_remesh_25k.stl'),.56),n)]
    m=trimesh.util.concatenate(ms); v=np.asarray(m.vertices); f=np.asarray(m.faces)
    w={'shank':np.ones(len(v)),'foot':np.zeros(len(v)),'talus':np.full(len(v),.5)}.get(grp)
    if w is None: w=follow(v,.030,.115) if name=='skin' else follow(v,.028,.075)
    parts.append(dict(name=name,grp=grp,v0=nv,nv=len(v),i0=sum(map(len,I))*3,ni=len(f)*3)); V.append(v);I.append(f);W.append(w);nv+=len(v); print(name,len(v),len(f))
v=np.concatenate(V); lo,hi=v.min(0),v.max(0); q=np.round((v-lo)/(hi-lo)*65535).astype('<u2'); idx=np.concatenate(I).astype('<u4' if max(p['nv'] for p in parts)>65535 else '<u2')
# ligament ends on the bone surfaces: anterior talofibular and calcaneofibular
fib,tal,cal=fma(24480),fma(24482),fma(24497); near=lambda m,p:trimesh.proximity.closest_point(m,[p])[0][0]
lig=dict(atfl=[near(fib,[.062,.050,.104]),near(tal,[.079,.050,.094])],cfl=[near(fib,[.049,.041,.104]),near(cal,[.034,.020,.101])])
b=lambda a:base64.b64encode(a.tobytes()).decode()
OUT.write_text(json.dumps(dict(attribution='BodyParts3D, (c) The Database Center for Life Science, CC BY-SA 2.1 JP; decimated',centre=C.tolist(),lo=lo.tolist(),hi=hi.tolist(),parts=parts,lig={k:[p.round(4).tolist() for p in x] for k,x in lig.items()},v=b(q),i=b(idx),w=b(np.round(np.concatenate(W)*255).astype('u1')))))
print(lig,OUT.stat().st_size)
