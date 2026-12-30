"""viewer_ankle/ligaments.json: right shank and foot bones and the three outer ankle ligaments (card3d/ankle_mesh.json, BodyParts3D) moved into the runner model's bodies with the
same registration as the muscle meshes (mesh_run/bone_transforms.json). Fibre rest lengths are those of the neutral ankle.   usage: python3 ankle/make_ligaments.py"""
import json,base64,numpy as np,pathlib
from scipy.spatial.transform import Rotation as R
H=pathlib.Path(__file__).resolve().parent.parent; A=json.loads((H/'card3d/ankle_mesh.json').read_text()); X=json.loads((H/'mesh_run/bone_transforms.json').read_text())
u=lambda k,t:np.frombuffer(base64.b64decode(A[k]),t); lo,hi=np.array(A['lo']),np.array(A['hi']); V=u('v','<u2').reshape(-1,3)/65535*(hi-lo)+lo; I=u('i','<u2')
REST={k:np.array(v['p']) for k,v in json.loads((H/'rajagopal_sim/rest_pose_run.json').read_text())['bodies'].items()}   # every body unrotated in the rest pose
def tr(b,p): M=np.array(X[b]); return np.asarray(p,float)@M[:3,:3].T+M[:3,3]                               # BodyParts3D -> room, rest pose
FROM={'tibia':('tibia_r','tibia_r'),'fibula':('tibia_r','tibia_r'),'talus':('talus_r','talus_r'),'heel':('calcn_r','calcn_r'),'foot':('calcn_r','calcn_r'),'toes':('toes_r','calcn_r')}
b=lambda a:base64.b64encode(a.tobytes()).decode(); bones=[]; N={}
for p in A['parts']:
    if p['name'] not in FROM: continue
    body,by=FROM[p['name']]; g=tr(by,V[p['v0']:p['v0']+p['nv']]); v=g-REST[body]; i=I[p['i0']:p['i0']+p['ni']]-(p['v0'] if I[p['i0']:p['i0']+p['ni']].max()>=p['nv'] else 0); N[p['name']]=g
    bones.append(dict(name=p['name'],body=body,v=b(v.astype('<f4')),i=b(i.astype('<u2'))))
KO={'atfl':'전거비인대','cfl':'종비인대','ptfl':'후거비인대'}; END={'atfl':'talus_r','cfl':'calcn_r','ptfl':'talus_r'}; L=[]
for k,(f,g) in A['lig'].items():
    a,c=tr('tibia_r',f),tr(END[k],g); r=np.linalg.norm(a-c,axis=1); L.append(dict(key=k,ko=KO[k],a=dict(body='tibia_r',p=(a-REST['tibia_r']).round(5).tolist()),b=dict(body=END[k],p=(c-REST[END[k]]).round(5).tolist()),rest=r.round(5).tolist())); print(k,'rest mm',(1e3*r).round(1))
from scipy.spatial import cKDTree as T
print('neutral gaps mm: tibia-talus %.1f, fibula-talus %.1f, talus-heel %.1f'%tuple(1e3*T(N[x]).query(N[y])[0].min() for x,y in (('tibia','talus'),('fibula','talus'),('talus','heel'))))
O=H/'viewer_ankle'; O.mkdir(exist_ok=True); (O/'ligaments.json').write_text(json.dumps(dict(attribution=A['attribution'],bones=bones,ligs=L),separators=(',',':'))); print((O/'ligaments.json').stat().st_size)
