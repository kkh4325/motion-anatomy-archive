import numpy as np,sys,json,struct,os
sys.path.insert(0,'/home/user/gait-card')
from osim_fk import *
base='/tmp/claude-0/s/229636618750/scratchpad/dl/opensim-models/'
out='/home/user/gait-card/viewer/'
G=base+'Pipelines/Gait2392_Simbody/'
m=Model(base+'Models/Gait2392_Simbody/subject01_simbody_adjusted.osim')
# ---------- meshes -> binary
binparts=[]; off=0
def add(arr):
    global off
    b=arr.tobytes(); o=off; binparts.append(b); off+=len(b); return o,len(b)
bodies_json=[]
for bn in m.body_order:
    B=m.bodies[bn]; meshes=[]
    for me in B['meshes']:
        pts,tris=parse_vtp(base+'Geometry/'+me['file'])
        pts=(pts*me['scale'].astype(np.float32)).astype(np.float32)
        po,pl=add(pts.ravel()); io,il=add(tris.astype(np.uint32).ravel())
        meshes.append({'file':me['file'],'color':me['color'],'opacity':me['opacity'],'nv':len(pts),'nt':len(tris),'pos':[po,pl],'idx':[io,il]})
    bodies_json.append({'name':bn,'meshes':meshes})
import base64; bin_b64=base64.b64encode(b''.join(binparts)).decode()
# ---------- model json
def spec_of(ax): return ax['spec']
# topological joint order
order=[]; placed={'ground'}; pend=list(m.joints)
while pend:
    rest=[]
    for J in pend:
        if J['parent'] in placed: order.append(J); placed.add(J['child'])
        else: rest.append(J)
    pend=rest
joints_json=[]
for J in order:
    jj={'name':J['name'],'type':J['type'],'parent':J['parent'],'child':J['child'],'X_PF':J['X_PF'].ravel().tolist(),'X_CM':J['X_CM'].ravel().tolist(),'coords':J['coords']}
    if J['type']=='CustomJoint': jj['axes']=[{'name':a['name'],'coords':a['coords'],'axis':a['axis'].tolist(),'f':a['spec']} for a in J['axes']]
    joints_json.append(jj)
coords_json=[{'name':c,'motion':m.coords[c]['motion'],'default':m.coords[c]['default']} for c in m.coord_names]
markers_json=[{'name':k['name'],'body':k['body'],'loc':k['loc'].tolist()} for k in m.markers]
muscles_json=[]
for M in m.muscles:
    pts=[]
    for P in M['points']:
        p={'type':P['type'][0],'body':P['body']}  # P/C/M
        if P['type']!='MovingPathPoint': p['loc']=P['loc'].tolist()
        if P['type']=='ConditionalPathPoint': p['coord']=P['coord']; p['range']=P['range'].tolist()
        if P['type']=='MovingPathPoint': p['xc']=P['xc']; p['f']=[P['fx'][i][1] for i in range(3)]
        pts.append(p)
    muscles_json.append({'name':M['name'],'Fmax':M['Fmax'],'Lopt':M['Lopt'],'Lts':M['Lts'],'penn':M['penn'],'points':pts})
# ---------- motion
hdr,ik,indeg=read_sto(G+'subject01_walk1_ik.mot')
t0,t1=0.5,2.5
sel=(ik[:,0]>=t0-1e-6)&(ik[:,0]<=t1+1e-6); ik=ik[sel]; times=ik[:,0]
q={}
for ci,cn in enumerate(hdr[1:]):
    v=ik[:,ci+1].copy()
    if cn in m.coords and m.coords[cn]['motion']=='rot' and indeg: v=np.radians(v)
    q[cn]=v
for c in m.coord_names:
    if c not in q: q[c]=np.full(len(times),m.coords[c]['default'])
# activations from CMC
sh,st,_=read_sto(G+'OutputReference/ResultsCMC/subject01_walk1_states.sto')
act={}
for M in m.muscles:
    col=M['name']+'.activation'
    if col in sh:
        v=np.interp(times,st[:,0],st[:,sh.index(col)],left=np.nan,right=np.nan)
        v[(times<st[0,0])|(times>st[-1,0])]=np.nan
        act[M['name']]=[None if np.isnan(x) else round(float(x),3) for x in v]
# GRF
gh,grf,_=read_sto(G+'subject01_walk1_grf.mot')
def gcol(n): return np.interp(times,grf[:,0],grf[:,gh.index(n)])
grf_json={'r':{'F':np.stack([gcol('ground_force_vx'),gcol('ground_force_vy'),gcol('ground_force_vz')],1).round(1).tolist(),'P':np.stack([gcol('ground_force_px'),gcol('ground_force_py'),gcol('ground_force_pz')],1).round(4).tolist()},
          'l':{'F':np.stack([gcol('1_ground_force_vx'),gcol('1_ground_force_vy'),gcol('1_ground_force_vz')],1).round(1).tolist(),'P':np.stack([gcol('1_ground_force_px'),gcol('1_ground_force_py'),gcol('1_ground_force_pz')],1).round(4).tolist()}}
# experimental markers
tt,trc=read_trc(G+'subject01_walk1.trc')
exp={}
for n,arr in trc.items():
    vals=[]
    for ti in times:
        k=int(np.argmin(np.abs(tt-ti))); p=arr[k]
        vals.append(None if np.isnan(p).any() else p.round(4).tolist())
    exp[n]=vals
# reference FK for self-test (frames 0 and 60)
ref={}
for fi in (0,60):
    qq={c:float(q[c][fi]) for c in q}; X=m.fk(qq)
    ref[str(fi)]={b:X[b][:3,3].round(5).tolist() for b in m.body_order}
    ref[str(fi)]['_musc_soleus_r']=m.muscle_points([M for M in m.muscles if M['name']=='soleus_r'][0],qq,X).round(5).tolist()
    ref[str(fi)]['_musc_rect_fem_r']=m.muscle_points([M for M in m.muscles if M['name']=='rect_fem_r'][0],qq,X).round(5).tolist()
mass=sum(m.bodies[b].get('mass',0) for b in m.body_order)
motion={'name':'subject01_walk1','rate_hz':60,'time':times.round(4).tolist(),'q':{c:np.round(q[c],5).tolist() for c in m.coord_names},
 'activation':act,'grf':grf_json,'exp_markers':exp,'events':{'r':{'HS':[0.607,1.84],'TO':[1.423]},'l':{'HS':[1.235,2.447],'TO':[0.807,2.037]}},
 'cmc_range':[round(st[0,0],3),round(st[-1,0],3)],'mass_kg':round(mass,1),'ref':ref}
scene={'bin_base64':bin_b64,'model':m.name,'source':'subject01_simbody_adjusted.osim (gait2392, OpenSim example)','bodies':bodies_json,'joints':joints_json,'coords':coords_json,'markers':markers_json,'muscles':muscles_json}
json.dump(scene,open(out+'scene.json','w'),separators=(',',':'))
json.dump(motion,open(out+'motion.json','w'),separators=(',',':'))
print('frames',len(times),'bin',off,'act muscles',len(act),'cmc',motion['cmc_range'])
os.system('ls -la '+out)
