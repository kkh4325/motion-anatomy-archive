import os
"""Per-vertex collision candidates for the path-bound lower-limb muscle meshes (muscles_mesh.json) against the knee bones,
plus the SDF grids -> viewer/collision.json. A vertex gets up to 2 candidate bones (same side, within 6 cm at rest, not rigidly
attached to that bone) and an allowed depth = min(rest signed distance, 1 mm): motion may not push it deeper than it sits at rest."""
import numpy as np, json, base64
from scipy.ndimage import map_coordinates
MM=json.load(open(os.environ.get('GC_VIEWER','/home/user/gait-card/viewer')+'/muscles_mesh.json'))
mb=base64.b64decode(MM['bin_base64']); nV=MM['nV']
VD=np.frombuffer(mb,np.float32,count=nV*12).reshape(nV,12); LID=np.frombuffer(mb,np.uint16,count=nV,offset=MM['lineIdxOff'])
rest=MM['restBodies']; lines=MM['lines']; lineNames=MM['lineNames']
# rest ground positions: pO is in the origin body frame
P=np.zeros((nV,3))
for li,n in enumerate(lineNames):
    sel=LID==li; L=lines[n]; R=np.array(rest[L['origin']]['R']); p=np.array(rest[L['origin']]['p']); P[sel]=VD[sel,0:3]@R.T+p
S=np.load(os.environ.get('GC_MESHDIR','/home/user/gait-card/mesh')+'/collision_sdf.npz')
BONES=['femur_r','tibia_r','patella_r','femur_l','tibia_l','patella_l']
def sdf_at(b,X):
    lo=S[b+'_lo']; h=float(S[b+'_h'][0]); dims=S[b+'_dims']; g=S[b+'_sd'].astype(np.float32)*1e-4
    c=((X-lo)/h).T; inside=np.all((c>=0)&(c<=(dims-1)[:,None]),axis=0)
    d=np.full(len(X),1.0,np.float32); d[inside]=map_coordinates(g,c[:,inside],order=1,mode='nearest'); return d
CAND=np.full((nV,2),255,np.uint8); DEP=np.zeros((nV,2),np.float32); MARG=0.001
for bi,b in enumerate(BONES):
    side=b[-1]; R=np.array(rest[b]['R']); p=np.array(rest[b]['p']); X=(P-p)@R   # body-local
    d=sdf_at(b,X)
    for k in np.where(d<0.06)[0]:
        L=lines[lineNames[LID[k]]]
        if not lineNames[LID[k]].endswith('_'+side): continue
        wo,wi=VD[k,7],VD[k,8]
        if (wo>=0.999 and L['origin']==b) or (wi>=0.999 and L['insertion']==b): continue
        slot=0 if CAND[k,0]==255 else (1 if CAND[k,1]==255 else -1)
        if slot<0: continue
        CAND[k,slot]=bi; DEP[k,slot]=min(d[k],MARG)
n1=(CAND[:,0]!=255).sum(); n2=(CAND[:,1]!=255).sum(); print('flagged vertices',n1,'with 2 bones',n2,'| rest-inside (<-1mm):',int(((DEP<-0.001)&(CAND!=255)).sum()))
for bi,b in enumerate(BONES): print(b,'candidates',int((CAND==bi).sum()))
# per-muscle summary of flagged counts
for me in MM['meshes']:
    c=(CAND[me['vOff']:me['vOff']+me['nV'],0]!=255).sum()
    if c: print(f"  {me['name']:14s} {c:5d}/{me['nV']}")
def pad4(x): return x+b'\0'*((-len(x))%4)
buf=b''; bones=[]
for b in BONES:
    bones.append({'name':b,'lo':S[b+'_lo'].tolist(),'h':float(S[b+'_h'][0]),'dims':S[b+'_dims'].tolist(),'off':len(buf)}); buf+=pad4(S[b+'_sd'].tobytes())
candOff=len(buf); buf+=pad4(CAND.tobytes()); depOff=len(buf); buf+=pad4(DEP.tobytes())
json.dump({'bones':bones,'nV':int(nV),'candOff':candOff,'depOff':depOff,'marginM':MARG,'bin_base64':base64.b64encode(buf).decode()},open(os.environ.get('GC_VIEWER','/home/user/gait-card/viewer')+'/collision.json','w'))
print('collision.json bin MB',round(len(buf)/1e6,2))
