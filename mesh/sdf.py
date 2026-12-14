import os
"""Signed-distance grids (body-local frame) for bones that muscles can penetrate: femur, tibia, patella (both sides).
Reads the model geometry from viewer/scene.json. Output: collision_sdf.npz with per-bone grid (int16, 0.1 mm units), origin, spacing, dims."""
import json, base64, numpy as np, trimesh, time
from scipy.spatial import cKDTree
scene=json.load(open(os.environ.get('GC_VIEWER','/home/user/gait-card/viewer')+'/scene.json')); bin_=base64.b64decode(scene['bin_base64'])
BONES=['femur_r','tibia_r','patella_r','femur_l','tibia_l','patella_l']
H=0.004; MARGIN=0.03
out={}
for B in scene['bodies']:
    if B['name'] not in BONES: continue
    V=[];F=[];off=0
    for me in B['meshes']:
        pos=np.frombuffer(bin_,dtype=np.float32,count=me['pos'][1]//4,offset=me['pos'][0]).reshape(-1,3).astype(np.float64)
        idx=np.frombuffer(bin_,dtype=np.uint32,count=me['idx'][1]//4,offset=me['idx'][0]).reshape(-1,3)
        V.append(pos);F.append(idx+off);off+=len(pos)
    m=trimesh.Trimesh(np.vstack(V),np.vstack(F),process=True)
    t0=time.time()
    lo=m.bounds[0]-MARGIN; hi=m.bounds[1]+MARGIN; dims=np.ceil((hi-lo)/H).astype(int)+1
    gx,gy,gz=[lo[k]+H*np.arange(dims[k]) for k in range(3)]
    G=np.stack(np.meshgrid(gx,gy,gz,indexing='ij'),-1).reshape(-1,3)
    # unsigned distance to surface + sign from angle-weighted pseudo-normal of closest point (robust for non-watertight meshes)
    cp,d,tid=trimesh.proximity.closest_point(m,G)
    # pseudo-normal: face normal, but blend with vertex normals of the triangle for edge/vertex hits
    fn=m.face_normals[tid]; tri=m.faces[tid]; vn=m.vertex_normals[tri]  # (n,3,3)
    # barycentric weights of cp in the triangle
    bary=trimesh.triangles.points_to_barycentric(m.triangles[tid],cp)
    pn=(vn*bary[:,:,None]).sum(1); pn=pn/np.maximum(1e-9,np.linalg.norm(pn,axis=1))[:,None]
    sgn=np.sign(((G-cp)*pn).sum(1)); sgn[sgn==0]=1
    sd=(d*sgn).reshape(dims)
    # a watertight check for information
    print(f"{B['name']:10s} watertight={m.is_watertight} faces={len(m.faces)} dims={dims} cells={G.shape[0]} inside={int((sd<0).sum())} t={time.time()-t0:.1f}s",flush=True)
    out[B['name']+'_sd']=np.clip(np.round(sd*1e4),-32000,32000).astype(np.int16)
    out[B['name']+'_lo']=lo; out[B['name']+'_dims']=dims; out[B['name']+'_h']=np.array([H])
np.savez_compressed(os.environ.get('GC_MESHDIR','/home/user/gait-card/mesh')+'/collision_sdf.npz',**out)
print('saved')
