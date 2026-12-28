import os
"""Rajagopal (scaled, adjusted) bone meshes in ground at the default pose -> rest_bones.npz"""
import json, base64, numpy as np
scene=json.load(open(os.environ.get('GC_VIEWER','/home/user/gait-card/viewer')+'/scene.json')); rest=json.load(open(os.environ.get('GC_REST','/home/user/gait-card/rajagopal_sim/rest_pose.json')))
bin_=base64.b64decode(scene['bin_base64'])
out={}
for B in scene['bodies']:
    if B['name'] not in rest['bodies'] or not B['meshes']: continue   # shoulder girdle bodies of the pitching model carry no mesh
    R=np.array(rest['bodies'][B['name']]['R']); p=np.array(rest['bodies'][B['name']]['p'])
    V=[];F=[];off=0
    for me in B['meshes']:
        pos=np.frombuffer(bin_,dtype=np.float32,count=me['pos'][1]//4,offset=me['pos'][0]).reshape(-1,3).astype(np.float64)
        idx=np.frombuffer(bin_,dtype=np.uint32,count=me['idx'][1]//4,offset=me['idx'][0]).reshape(-1,3)
        V.append(pos@R.T+p); F.append(idx+off); off+=len(pos)
    V=np.vstack(V); F=np.vstack(F); out[B['name']+'_v']=V; out[B['name']+'_f']=F
    print(f"{B['name']:12s} verts {len(V):6d} faces {len(F):6d} bbox min {V.min(0).round(3)} max {V.max(0).round(3)}")
np.savez_compressed(os.environ.get('GC_MESHDIR','/home/user/gait-card/mesh')+'/rest_bones.npz',**out)
