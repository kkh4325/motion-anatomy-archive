import os
"""Register BodyParts3D bones (mm, x=left, y=posterior, z=up) to the scaled Rajagopal bones in ground at the rest pose.
Outputs bone_transforms.json: per Rajagopal body, a 4x4 similarity transform mapping converted BP3D coords (m, OpenSim axes) -> rest ground."""
import numpy as np, trimesh, json, sys
from trimesh.registration import procrustes, icp
BP='/tmp/claude-0/s/229636618750/scratchpad/dl/bp3d/assets/BodyParts3D_data/stl/'
M=np.array([[0,-1,0],[0,0,1],[-1,0,0]],float)*0.001   # BP3D -> OpenSim axes, mm -> m
def load(fma):
    m=trimesh.load(BP+f'FMA{fma}.stl',force='mesh'); m.vertices=m.vertices@M.T; return m
R=np.load(os.environ.get('GC_MESHDIR','/home/user/gait-card/mesh')+'/rest_bones.npz')
def target(name): return trimesh.Trimesh(R[name+'_v'],R[name+'_f'],process=False)
groups={'pelvis':[16586,16202],'femur_r':[24474],'tibia_r':[24477,24480],'talus_r':[24482],'calcn_r':[24497,24528,24500,24521,24507,24509,24511,24513,24515],'patella_r':[24486]}
src={g:trimesh.util.concatenate([load(f) for f in ids]) for g,ids in groups.items()}
tgt={g:target(g) for g in groups}
for g in groups: print(f'{g:9s} src verts {len(src[g].vertices):6d} extent {src[g].extents.round(3)}  tgt extent {tgt[g].extents.round(3)}')
# global init: procrustes on bone centroids (pelvis, femur, tibia, calcn, talus)
keys=['pelvis','femur_r','tibia_r','talus_r','calcn_r']
A=np.array([src[k].centroid for k in keys]); B=np.array([tgt[k].centroid for k in keys])
Tg,_,cost=procrustes(A,B,reflection=False,scale=True); print('global init cost',round(float(cost),5),'scale',round(float(np.cbrt(np.linalg.det(Tg[:3,:3]))),4))
out={}
rng=np.random.default_rng(0)
for g in groups:
    pts=src[g].sample(4000) if len(src[g].faces)>0 else src[g].vertices
    T,transformed,c=icp(pts,tgt[g],initial=Tg,threshold=1e-6,max_iterations=60,reflection=False,scale=True)
    # residual: distance from transformed source samples to target surface
    _,d,_=tgt[g].nearest.on_surface(transformed); 
    sc=float(np.cbrt(abs(np.linalg.det(T[:3,:3]))))
    print(f'{g:9s} ICP rms {1000*np.sqrt(np.mean(d**2)):5.1f} mm  max {1000*d.max():5.1f} mm  scale {sc:.3f}')
    out[g]=T.tolist()
out['toes_r']=out['calcn_r']; out['_global']=Tg.tolist()
json.dump(out,open(os.environ.get('GC_MESHDIR','/home/user/gait-card/mesh')+'/bone_transforms.json','w'))
