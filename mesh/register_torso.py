import os
"""Register BodyParts3D torso / arm / hand bones to the Rajagopal rest-pose bones (similarity ICP), extending bone_transforms.json.
Init: previous global similarity (_global) from the lower-limb registration; arm bones are initialised from the parent's fit, with a
search over rotations about the segment axis to escape local minima on long bones."""
import numpy as np, trimesh, json
from trimesh.registration import icp
BP='/tmp/claude-0/s/229636618750/scratchpad/dl/bp3d/assets/BodyParts3D_data/stl/'
M=np.array([[0,-1,0],[0,0,1],[-1,0,0]],float)*0.001
def load(f):
    m=trimesh.load(BP+f'{f}.stl' if str(f).startswith('BP') else BP+f'FMA{f}.stl',force='mesh'); m.vertices=m.vertices@M.T; return m
R=np.load(os.environ.get('GC_MESHDIR','/home/user/gait-card/mesh')+'/rest_bones.npz')
def target(name): return trimesh.Trimesh(R[name+'_v'],R[name+'_f'],process=False)
BT=json.load(open(os.environ.get('GC_MESHDIR','/home/user/gait-card/mesh')+'/bone_transforms.json')); Tg=np.array(BT['_global'])
groups={
 'torso':[12519,12520,12521,12522,12523,12524,12525,9165,9187,9209,9248,9922,9945,9968,9991,10014,10037,10059,10081,13072,13073,13074,13075,13076,
          7857,7882,7909,7957,8066,8175,8229,8283,8364,8445,8531,8533,7987,8012,8039,8148,8093,8202,8256,8310,8391,8472,8532,8534,'BP28','BP24',7486,7487,7488,
          13395,13396,13322,13323,52734,52788,52789,52735,52738,52739,52736,52748,53649,53650,52892,52893],
 'humerus_r':[23130],'ulna_r':[23467],'radius_r':[23464],
 'hand_r':[24435,24437,24439,24441,24443,23725,24446,24448,24464,24466,24468,24470,24472,24450,24451,24452,24453,24454,24455,24456,24457,24458,24459,24460,24461,24462,24463]}
src={g:trimesh.util.concatenate([load(f) for f in ids]) for g,ids in groups.items()}
tgt={g:target(g) for g in groups}
for g in groups: print(f'{g:10s} src verts {len(src[g].vertices):7d} extent {src[g].extents.round(3)}  tgt verts {len(tgt[g].vertices):6d} extent {tgt[g].extents.round(3)}',flush=True)
def fit(g,init,n=5000,it=80):
    pts=src[g].sample(n)
    T,tr,c=icp(pts,tgt[g],initial=init,threshold=1e-7,max_iterations=it,reflection=False,scale=True)
    _,d,_=tgt[g].nearest.on_surface(tr); return T,float(np.sqrt(np.mean(d**2))),float(d.max()),float(np.cbrt(abs(np.linalg.det(T[:3,:3]))))
def axis_rot(T,axis_pts,ang):
    """rotate source about the axis through axis_pts (in source coords) before applying T"""
    a=axis_pts[1]-axis_pts[0]; a/=np.linalg.norm(a); c=axis_pts.mean(0)
    Rm=trimesh.transformations.rotation_matrix(ang,a,c); return T@Rm
out={}
# GC_ARM_REF: mesh dir whose arm registration is sound (mesh/ = walk). Free-scale ICP on the thin arm bones can collapse to scale ~0; with this set the arm bones are not fitted anew.
AR=os.environ.get('GC_ARM_REF'); REF=(np.load(AR+'/rest_bones.npz'),json.load(open(AR+'/bone_transforms.json'))) if AR else None
# torso: init from global similarity
T,rms,mx,sc=fit('torso',Tg,n=12000,it=120); print(f'torso      ICP rms {1000*rms:5.1f} mm max {1000*mx:5.1f} scale {sc:.3f}',flush=True); out['torso']=T
# arms: chain init; search rotations about the long axis
def long_axis(g):
    v=src[g].vertices; c=v.mean(0); u,s,vt=np.linalg.svd(v-c,full_matrices=False); a=vt[0]; return np.array([c-a*0.1,c+a*0.1])
prev=out['torso']
for g in ['humerus_r','ulna_r','radius_r','hand_r']:
    if REF:   # same generic bone mesh in both subjects: carry the reference registration over with the vertex-to-vertex similarity, no ICP
        from trimesh.registration import procrustes
        A=REF[0][g+'_v']; B=R[g+'_v']; assert A.shape==B.shape; X,_,_=procrustes(A,B,reflection=False,scale=True); T=X@np.array(REF[1][g]); tr=trimesh.transform_points(src[g].sample(6000),T)
        _,d,_=tgt[g].nearest.on_surface(tr); sc=float(np.cbrt(abs(np.linalg.det(T[:3,:3])))); assert 0.7<sc<1.4,(g,sc)
        print(f'{g:10s} from reference: rms {1000*np.sqrt(np.mean(d**2)):5.1f} mm max {1000*d.max():5.1f} scale {sc:.3f}',flush=True); out[g]=T; prev=T; continue
    best=None
    for ang in np.deg2rad([0,45,90,135,180,225,270,315]):
        init=axis_rot(prev,long_axis(g if g!='hand_r' else 'radius_r'),ang) if g!='hand_r' else axis_rot(prev,long_axis('radius_r'),ang)
        try: T,rms,mx,sc=fit(g,init,n=3000,it=60)
        except Exception as e: print(g,'fail',e); continue
        if best is None or rms<best[1]: best=(T,rms,mx,sc,np.rad2deg(ang))
    T,rms,mx,sc,ang=best; T,rms,mx,sc=fit(g,T,n=6000,it=100)
    print(f'{g:10s} ICP rms {1000*rms:5.1f} mm max {1000*mx:5.1f} scale {sc:.3f} (init rot {ang:.0f} deg)',flush=True); out[g]=T; prev=T
for k,v in out.items(): BT[k]=v.tolist()
json.dump(BT,open(os.environ.get('GC_MESHDIR','/home/user/gait-card/mesh')+'/bone_transforms.json','w'))
print('saved',list(out.keys()))
