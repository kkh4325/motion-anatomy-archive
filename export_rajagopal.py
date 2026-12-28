"""Export a per-frame scene from an OpenSim model + motion using the OpenSim API:
body transforms in ground, muscle path points (wrap arcs included), model/experimental markers, GRF, activations (CMC) and EMG."""
import opensim as osim, numpy as np, json, base64, sys, os, argparse
sys.path.insert(0,'/home/user/gait-card'); from osim_fk import parse_vtp, read_trc, read_sto
ap=argparse.ArgumentParser(); ap.add_argument('--model',required=True); ap.add_argument('--states',help='CMC states .sto'); ap.add_argument('--ik',help='IK .mot (fallback)')
ap.add_argument('--grf',required=True); ap.add_argument('--trc',required=True); ap.add_argument('--emg'); ap.add_argument('--t0',type=float,default=0.45); ap.add_argument('--t1',type=float,default=1.8)
ap.add_argument('--rate',type=float,default=60); ap.add_argument('--out',required=True); ap.add_argument('--geomdirs',nargs='*',default=[]); ap.add_argument('--events',default='{}')
A=ap.parse_args()
for d in A.geomdirs: osim.ModelVisualizer.addDirToGeometrySearchPaths(d)
model=osim.Model(A.model); s=model.initSystem()
times=np.arange(A.t0,A.t1+1e-9,1.0/A.rate)
coords=model.getCoordinateSet(); cnames=[coords.get(i).getName() for i in range(coords.getSize())]
# ---------- states per frame
if A.states:
    sto=osim.Storage(A.states)
    traj=osim.StatesTrajectory.createFromStatesStorage(model,sto,True,True,True)
    ttraj=np.array([traj.get(i).getTime() for i in range(traj.getSize())])
    def state_at(t):
        i=int(np.argmin(np.abs(ttraj-t))); st=traj.get(i); model.realizePosition(st); return st
    # activations from storage columns
    labels=[sto.getColumnLabels().get(i) for i in range(sto.getColumnLabels().getSize())]
    stt=np.array([sto.getStateVector(i).getTime() for i in range(sto.getSize())])
    def column(name):
        if name not in labels: return None
        j=labels.index(name)-1; v=np.array([sto.getStateVector(i).getData().get(j) for i in range(sto.getSize())]); return np.interp(times,stt,v)
else:
    hdr,ik,indeg=read_sto(A.ik); tik=ik[:,0]
    def state_at(t):
        st=s; st.setTime(t)
        for ci,cn in enumerate(cnames):
            if cn in hdr:
                v=np.interp(t,tik,ik[:,hdr.index(cn)]); c=coords.get(ci)
                if indeg and c.getMotionType()==1: v=np.radians(v)
                c.setValue(st,v,False)
        model.assemble(st); model.realizePosition(st); return st
    def column(name): return None
# ---------- bodies & meshes
bodies=[]; binparts=[]; off=0
def add(arr):
    global off
    b=arr.tobytes(); o=off; binparts.append(b); off+=len(b); return [o,len(b)]
bs=model.getBodySet(); bnames=[bs.get(i).getName() for i in range(bs.getSize())]
def mesh_list(frame):
    out=[]
    for k in range(frame.getPropertyByName('attached_geometry').size()):
        g=frame.get_attached_geometry(k); m=osim.Mesh.safeDownCast(g)
        if m is None: continue
        f=m.get_mesh_file(); sc=m.get_scale_factors(); sc=np.array([sc.get(0),sc.get(1),sc.get(2)])
        path=None
        for d in A.geomdirs+[os.path.dirname(A.model)]:
            p=os.path.join(d,f)
            if os.path.exists(p): path=p;break
        if path is None: print('  missing mesh',f); continue
        pts,tris=parse_vtp(path); pts=(pts*sc.astype(np.float32)).astype(np.float32)
        ap_=m.get_Appearance(); col=ap_.get_color(); 
        out.append({'file':f,'color':[col.get(0),col.get(1),col.get(2)],'opacity':ap_.get_opacity(),'nv':len(pts),'nt':len(tris),'pos':add(pts.ravel()),'idx':add(tris.astype(np.uint32).ravel())})
    return out
bodies.append({'name':'ground','meshes':mesh_list(model.getGround())})
for i in range(bs.getSize()): bodies.append({'name':bnames[i],'meshes':mesh_list(bs.get(i))})
print('bodies',len(bodies),'mesh bytes',off)
# ---------- muscles static
mus=model.getMuscles(); mnames=[mus.get(i).getName() for i in range(mus.getSize())]
muscles=[{'name':n,'Fmax':mus.get(i).getMaxIsometricForce(),'Lopt':mus.get(i).getOptimalFiberLength(),'Lts':mus.get(i).getTendonSlackLength(),'penn':mus.get(i).getPennationAngleAtOptimalFiberLength()} for i,n in enumerate(mnames)]
# ---------- markers
ms=model.getMarkerSet(); mknames=[ms.get(i).getName() for i in range(ms.getSize())]
ttrc,trc=read_trc(A.trc)
# ---------- GRF
gh,grf,_=read_sto(A.grf)
def gcol(n): return np.interp(times,grf[:,0],grf[:,gh.index(n)]) if n in gh else np.zeros(len(times))
grf_json={}
for side,pre in (('r','ground_force_r_'),('l','ground_force_l_'),('s','S_ground_force_')):   # s = reconstructed seat force (sit-to-stand only)
    if pre+'vy' not in gh and f'{side.upper()}_ground_force_vy' in gh: pre=f'{side.upper()}_ground_force_'   # Camargo-style column names
    if pre+'vy' not in gh and f'{side}_ground_force_vy' in gh: pre=f'{side}_ground_force_'   # lifts: also hand forces in the file (not shown)
    if f'{pre}vy' not in gh and side=='s': continue
    grf_json[side]={'F':np.stack([gcol(pre+'vx'),gcol(pre+'vy'),gcol(pre+'vz')],1).round(1).tolist(),'P':np.stack([gcol(pre+'px'),gcol(pre+'py'),gcol(pre+'pz')],1).round(4).tolist()}
# ---------- per frame
body_tf={n:[] for n in bnames}; mus_pts={n:[] for n in mnames}; model_mk={n:[] for n in mknames}; npts_stat=[]
for fi,t in enumerate(times):
    st=state_at(t)
    for i,n in enumerate(bnames):
        X=bs.get(i).getTransformInGround(st); q=X.R().convertRotationToQuaternion(); p=X.p()
        body_tf[n].append([round(q.get(1),6),round(q.get(2),6),round(q.get(3),6),round(q.get(0),6),round(p.get(0),5),round(p.get(1),5),round(p.get(2),5)])
    for i,n in enumerate(mnames):
        gp=mus.get(i).getGeometryPath(); arr=gp.getCurrentPath(st); pts=[]
        for k in range(arr.getSize()):
            pp=arr.get(k); loc=pp.getLocationInGround(st); P=[loc.get(0),loc.get(1),loc.get(2)]
            wp=osim.PathWrapPoint.safeDownCast(pp)
            if wp is not None:
                wpath=wp.getWrapPath(st); fr=wp.getParentFrame()
                if wpath.getSize()>0:
                    for w in range(wpath.getSize()):
                        v=wpath.get(w); g=fr.findStationLocationInGround(st,v); pts.append([g.get(0),g.get(1),g.get(2)])
                    continue
            pts.append(P)
        # dedupe near-identical consecutive points
        clean=[pts[0]]
        for P in pts[1:]:
            if np.linalg.norm(np.array(P)-np.array(clean[-1]))>0.0015: clean.append(P)
        mus_pts[n].append(np.round(np.array(clean).ravel(),4).tolist()); npts_stat.append(len(clean))
    for i,n in enumerate(mknames):
        loc=ms.get(i).getLocationInGround(st); model_mk[n].append([round(loc.get(0),4),round(loc.get(1),4),round(loc.get(2),4)])
    if fi%20==0: print('frame',fi,'/',len(times),'t=%.3f'%t,flush=True)
print('path points per muscle: mean %.1f max %d'%(np.mean(npts_stat),max(npts_stat)))
# ---------- activations
act={}
for n in mnames:
    v=column('/forceset/%s/activation'%n)
    if v is not None: act[n]=np.round(v,3).tolist()
print('activation columns',len(act))
# ---------- EMG
emg=None
if A.emg:
    E=json.load(open(A.emg)); et=np.array(E['time']); emg={'channels':{},'map':{}}
    for ch,d in E['channels'].items(): emg['channels'][ch]=np.round(np.interp(times,et,np.array(d['env'])),3).tolist()
    emg['cycle']={ch:d['cycle'] for ch,d in E['channels'].items()}; emg['events']=E['events']; emg['norm']=E['norm']
# experimental markers
exp={}
for n,arr in trc.items():
    exp[n]=[None if np.isnan(arr[int(np.argmin(np.abs(ttrc-t)))]).any() else arr[int(np.argmin(np.abs(ttrc-t)))].round(4).tolist() for t in times]
mass=sum(bs.get(i).getMass() for i in range(bs.getSize()))
scene={'model':model.getName(),'source':os.path.basename(A.model),'bin_base64':base64.b64encode(b''.join(binparts)).decode(),'bodies':bodies,'muscles':muscles,'markers':mknames}
motion={'name':os.path.basename(A.states or A.ik),'rate_hz':A.rate,'time':times.round(4).tolist(),'mass_kg':round(mass,2),'events':json.loads(A.events),
        'bodies':body_tf,'muscles':mus_pts,'model_markers':model_mk,'exp_markers':exp,'grf':grf_json,'activation':act,'emg':emg}
os.makedirs(A.out,exist_ok=True)
json.dump(scene,open(os.path.join(A.out,'scene.json'),'w'),separators=(',',':')); json.dump(motion,open(os.path.join(A.out,'motion.json'),'w'),separators=(',',':'))
print('written',A.out, [ (f,os.path.getsize(os.path.join(A.out,f))) for f in ('scene.json','motion.json')])
