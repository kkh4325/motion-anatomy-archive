"""Shared helpers: inverse kinematics straight from the measured markers kept in a viewer motion.json (60 Hz)."""
import json,os,tempfile,numpy as np,opensim as osim
SIM='/home/user/gait-card/rajagopal_sim'; osim.Logger.setLevelString('Error')
osim.ModelVisualizer.addDirToGeometrySearchPaths(SIM+'/Geometry')
def ik(model_path,M,weights,unlock=(),smooth=8.0):
    """weights: function marker -> weight. Returns time, {coordinate: values (rad/m)} and per-frame marker RMS (cm)."""
    from scipy.signal import butter,filtfilt
    T=np.array(M['time']); names=[n for n in M['exp_markers'] if weights(n)>0]
    m=osim.Model(model_path); cs=m.updCoordinateSet()
    for c in unlock: cs.get(c).setDefaultLocked(False); cs.get(c).set_locked(False)
    m.finalizeConnections(); s=m.initSystem(); have=[m.getMarkerSet().get(i).getName() for i in range(m.getMarkerSet().getSize())]; names=[n for n in names if n in have]
    tab=osim.TimeSeriesTableVec3(); tab.setColumnLabels(names)
    b,a=butter(2,smooth/(M['rate_hz']/2)); X={}
    for n in names:
        q=np.array([[np.nan]*3 if v is None else v for v in M['exp_markers'][n]],float)
        for k in range(3):
            g=~np.isnan(q[:,k]); q[:,k]=np.interp(T,T[g],q[g,k])
        X[n]=filtfilt(b,a,q,axis=0)
    for i,t in enumerate(T): tab.appendRow(float(t),osim.RowVectorVec3([osim.Vec3(*map(float,X[n][i])) for n in names]))
    W=osim.SetMarkerWeights()
    for n in names: W.cloneAndAppend(osim.MarkerWeight(n,float(weights(n))))
    ref=osim.MarkersReference(tab,W); sol=osim.InverseKinematicsSolver(m,ref,osim.SimTKArrayCoordinateReference(),1000.0); sol.setAccuracy(1e-6)
    s.setTime(float(T[0])); sol.assemble(s); out={cs.get(i).getName():[] for i in range(cs.getSize())}; rms=[]
    for t in T:
        s.setTime(float(t)); sol.track(s); m.realizePosition(s)
        for c in out: out[c].append(cs.get(c).getValue(s))
        rms.append(100*np.sqrt(np.mean([sol.computeCurrentMarkerError(n)**2 for n in names])))
    return T,{c:np.array(v) for c,v in out.items()},np.array(rms)
def write_mot(path,T,C):
    ks=list(C); open(path,'w').write('Coordinates\nversion=1\nnRows=%d\nnColumns=%d\ninDegrees=no\nendheader\n'%(len(T),len(ks)+1)+'\t'.join(['time']+ks)+'\n'+'\n'.join('\t'.join(['%.6f'%t]+['%.8f'%C[k][i] for k in ks]) for i,t in enumerate(T))+'\n')
def pose_export(model_path,T,C,markers=True):
    """Body transforms, muscle path points and model markers (viewer format) for coordinate histories C at times T."""
    m=osim.Model(model_path) if isinstance(model_path,str) else model_path; cs=m.updCoordinateSet()
    for i in range(cs.getSize()): cs.get(i).setDefaultLocked(False)
    m.finalizeConnections(); s=m.initSystem(); bs,mu,mk=m.getBodySet(),m.getMuscles(),m.getMarkerSet()
    B={bs.get(i).getName():[] for i in range(bs.getSize())}; MU={mu.get(i).getName():[] for i in range(mu.getSize())}; MK={mk.get(i).getName():[] for i in range(mk.getSize())}
    v3=lambda v:[v.get(0),v.get(1),v.get(2)]
    for f in range(len(T)):
        for c,v in C.items(): cs.get(c).setValue(s,float(v[f]),False)
        m.assemble(s); m.realizePosition(s)
        for i in range(bs.getSize()):
            X=bs.get(i).getTransformInGround(s); q=X.R().convertRotationToQuaternion(); B[bs.get(i).getName()].append([round(q.get(k),6) for k in (1,2,3,0)]+[round(x,5) for x in v3(X.p())])
        for i in range(mu.getSize()):
            arr=mu.get(i).getGeometryPath().getCurrentPath(s); pts=[]
            for k in range(arr.getSize()):
                pp=arr.get(k); wp=osim.PathWrapPoint.safeDownCast(pp)
                if wp is not None and wp.getWrapPath(s).getSize()>0:
                    w=wp.getWrapPath(s); fr=wp.getParentFrame(); pts+=[v3(fr.findStationLocationInGround(s,w.get(j))) for j in range(w.getSize())]
                else: pts.append(v3(pp.getLocationInGround(s)))
            cl=[pts[0]]
            for p in pts[1:]:
                if np.linalg.norm(np.array(p)-cl[-1])>.0015: cl.append(p)
            MU[mu.get(i).getName()].append(np.round(np.ravel(cl),4).tolist())
        for i in range(mk.getSize()): MK[mk.get(i).getName()].append([round(x,4) for x in v3(mk.get(i).getLocationInGround(s))])
    return B,MU,MK
def toe_bend(M,contact=None,maxdeg=55):
    """Bend the toes up about the metatarsophalangeal axis so that they stay flat while the heel rises over a loaded foot. The models keep this joint
    locked, so this is display only (assumed, not measured). Toe tendons beyond the joint turn with it."""
    from scipy.spatial.transform import Rotation as R
    from scipy.ndimage import gaussian_filter1d
    T=np.array(M['time'])
    for sd in 'rl':
        C=np.array(M['bodies']['calcn_'+sd]); To=np.array(M['bodies']['toes_'+sd]); Rc=R.from_quat(C[:,:4]); X=Rc.as_matrix()
        pitch=np.degrees(np.arcsin(X[:,1,0])); F=np.array(M['grf'][sd]['F'])[:,1]; w=np.clip(gaussian_filter1d((F>25).astype(float),.018/(T[1]-T[0])),0,1) if contact is None else contact[sd]
        a=np.clip(-pitch*w,0,maxdeg); a=np.where(a>0,a-3*(1-np.exp(-a/3)),0)                                              # soft start
        J=Rc.inv().apply(To[:,4:7]-C[:,4:7]).mean(0); q=R.from_rotvec(np.radians(a)[:,None]*np.array([0,0,1.]))               # +z = toes up
        M['bodies']['toes_'+sd]=[[round(float(v),6) for v in (Rc[i]*q[i]).as_quat()]+M['bodies']['toes_'+sd][i][4:7] for i in range(len(T))]
        for n in ('edl','ehl','fdl','fhl'):
            for i in range(len(T)):
                p=np.array(M['muscles'][f'{n}_{sd}'][i]).reshape(-1,3); l=Rc[i].inv().apply(p-C[i,4:7]); k=l[:,0]>J[0]
                if k.any(): l[k]=q[i].apply(l[k]-J)+J; M['muscles'][f'{n}_{sd}'][i]=np.round((Rc[i].apply(l)+C[i,4:7]).ravel(),4).tolist()
    return M
def head_from_cheeks(M):
    """Measured nodding of the head relative to the trunk (deg, + = looking down) from the cheek and C7 markers of the step-descent subject."""
    from scipy.spatial.transform import Rotation as R
    g=lambda d,k:np.array([[np.nan]*3 if v is None else v for v in M[d][k]],float); T=np.array(M['bodies']['torso']); Rt=R.from_quat(T[:,:4])
    def p(d): v=Rt.inv().apply((g(d,'R_Cheek')+g(d,'L_Cheek'))/2-g(d,'C7')); return np.degrees(np.arctan2(v[:,1],v[:,0]))
    return p('model_markers')-p('exp_markers')
