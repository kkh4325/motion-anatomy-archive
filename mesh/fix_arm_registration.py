# -*- coding: utf-8 -*-
"""Replace only the arm-bone registrations (humerus, ulna, radius, hand) in <mesh dir>/bone_transforms.json by the ones of a reference subject (mesh/ = walk).
Free-scale ICP on the thin arm bones had collapsed (hand scale 0.01-0.28 in the run and stair models). Both subjects use the same generic bone meshes, so the
reference registration is carried over with the vertex-to-vertex similarity transform. Torso, pelvis and leg entries are left untouched.
usage: python3 mesh/fix_arm_registration.py mesh_run [mesh_stairs ...]   then rebuild muscles_skin.json with mesh/bind_skin.py"""
import json,sys,pathlib,numpy as np
from trimesh.registration import procrustes
H=pathlib.Path('/home/user/gait-card'); REF=H/'mesh'; A=np.load(REF/'rest_bones.npz'); TA=json.load(open(REF/'bone_transforms.json')); sc=lambda T: float(np.cbrt(abs(np.linalg.det(np.array(T)[:3,:3]))))
for d in sys.argv[1:]:
    p=H/d/'bone_transforms.json'; B=np.load(H/d/'rest_bones.npz'); BT=json.load(open(p)); msg=[]
    for g in ('humerus_r','ulna_r','radius_r','hand_r'):
        a,b=A[g+'_v'],B[g+'_v']; assert a.shape==b.shape and (A[g+'_f']==B[g+'_f']).all(); X,_,_=procrustes(a,b,reflection=False,scale=True); T=X@np.array(TA[g]); assert 0.7<sc(T)<1.4,(d,g,sc(T))
        res=np.linalg.norm(a@X[:3,:3].T+X[:3,3]-b,axis=1).max()*1000; msg.append(f'{g} {sc(BT[g]):.3f}->{sc(T):.3f} (max misfit {res:.1f} mm)'); BT[g]=T.tolist()
    json.dump(BT,open(p,'w')); print(d,'|',' | '.join(msg))
