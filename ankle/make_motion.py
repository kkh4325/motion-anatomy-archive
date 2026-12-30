"""Whole-body motion for the ankle-sprain viewer: viewer_ankle/motion_run.json (sprained step) and motion_run_ok.json (uninjured step), both while running straight ahead.
The viewer opens with make_motion_sprain.py; make_motion_cut.py is the uninjured cut.
Measured: ankle angles of the sprained and the uninjured steps and the forces (Kristianslund 2011, read from the figures); the runner's body (viewer_run, another person).
Assumed: everything that joins them. The foot is pinned to the floor at its outer edge, it takes about 4/5 of the inversion and half of the rotation (the shank takes the rest),
 the pelvis carries on over the foot, slows down and sinks, the trunk and arms react, and the left foot comes down early. How the turn is shared between the ankle joint and
 the joint below it (TALUS) is assumed too. Nothing after 240 ms was measured.
usage: python3 ankle/make_motion.py [out dir]"""
import sys,json,re; sys.path.insert(0,'/home/user/motion-anatomy-archive/stairs'); from refit_lib import *
from scipy.spatial.transform import Rotation as R
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator as Pch
from scipy.ndimage import gaussian_filter1d as gf
from scipy.interpolate import CubicHermiteSpline as CH
H='/home/user/motion-anatomy-archive'; OUT=sys.argv[1] if len(sys.argv)>1 else f'{H}/viewer_ankle'; os.makedirs(OUT,exist_ok=True)
MODEL=f'{SIM}/CMC/run/subject_run_adjusted.osim'; RUN=json.load(open(f'{H}/viewer_run/motion.json')); K=json.load(open(f'{H}/ankle/kristianslund_curves.json')); V0=3.82; PER=RUN['events']['RFS2']-RUN['events']['RFS1']
D2=np.pi/180; TALUS=dict(ir=.5,inv=.45); t=np.round(np.arange(-.2,.4501,.005),4); n=len(t); i0=int(np.argmin(abs(t)))
sm=lambda x,a,b:(lambda u:u*u*u*(u*(6*u-15)+10))(np.clip((x-a)/(b-a),0,1)); Q=lambda ax,a:R.from_rotvec(np.atleast_1d(a)[:,None]*D2*np.eye(3)['xyz'.index(ax)])
# ---- the runner: coordinates from the markers, repeated with a smooth Fourier fit (treadmill -> over ground)
wt=lambda m:1 if re.search('TH|TB|UA|FA',m) else 10
T,C,rms=ik(MODEL,RUN,wt,smooth=12); th=(T-RUN['events']['RFS1'])/PER; print('runner marker RMS cm',rms.mean().round(2))
A=lambda x,k=7:np.stack([np.ones_like(x)]+[f(2*np.pi*j*x) for j in range(1,k+1) for f in (np.cos,np.sin)],1)
RC={}
for c,v in C.items():
    if 'beta' in c: continue
    q=np.linalg.lstsq(np.c_[A(th),th-th.mean()],v,rcond=1e-6)[0]; RC[c]=q[:-1]
run=lambda c,x:A(np.asarray(x)/PER)@RC[c]
m=osim.Model(MODEL)
# ---- model with free ankle and subtalar rotations on the right
js=m.updJointSet()
for jn,ch in (('ankle_r','talus_r'),('subtalar_r','calcn_r')):
    j=js.get(jn); pf,cf=j.get_frames(0),j.get_frames(1); g=lambda f:(f.get_translation(),osim.Vec3(0)); pn={'ankle_r':'tibia_r','subtalar_r':'talus_r'}[jn]
    new=osim.GimbalJoint(jn+'3',m.getBodySet().get(pn),pf.get_translation(),osim.Vec3(0),m.getBodySet().get(ch),cf.get_translation(),osim.Vec3(0))
    for k,a in enumerate('xyz'): new.upd_coordinates(k).setName(f'{jn}_{a}'); new.upd_coordinates(k).setRangeMin(-3); new.upd_coordinates(k).setRangeMax(3)
    js.remove(j); m.addJoint(new)
fs=m.updForceSet()
for k in range(fs.getSize()-1,-1,-1):
    if osim.Muscle.safeDownCast(fs.get(k)) is None: fs.remove(k)
m.updControllerSet().clearAndDestroy()
cs=m.updCoordinateSet()
for k in range(cs.getSize()): cs.get(k).setDefaultLocked(False); cs.get(k).setDefaultClamped(False)
m.finalizeConnections(); s=m.initSystem(); bs=m.getBodySet(); names=[cs.get(k).getName() for k in range(cs.getSize())]
def tf(b):
    X=bs.get(b).getTransformInGround(s); q=X.R().convertRotationToQuaternion(); return R.from_quat([q.get(1),q.get(2),q.get(3),q.get(0)]),np.array([X.p().get(k) for k in range(3)])
def setq(d):
    for c,v in d.items(): cs.get(c).setValue(s,float(v),False)
    m.assemble(s); m.realizePosition(s)
zero={c:0. for c in names}
kn=np.arange(-5,126,2.5); FT=[];                                                        # tibia in the femur for each knee angle
for a in kn: setq({**zero,'knee_angle_r':a*D2}); Rf,pf=tf('femur_r'); Rt,pt=tf('tibia_r'); FT.append(np.r_[(Rf.inv()*Rt).as_rotvec(),Rf.inv().apply(pt-pf)])
FT=np.array(FT); ftr=lambda a:(lambda q:(R.from_rotvec(q[:3]),q[3:]))(np.array([np.interp(a,kn,FT[:,k]) for k in range(6)]))
setq(zero); Rp,pp=tf('pelvis'); HIPR=Rp.inv().apply(tf('femur_r')[1]-pp); HIPL=Rp.inv().apply(tf('femur_l')[1]-pp); Rt,pt=tf('tibia_r'); ANK=tf('talus_r')[1]-pt; SUB=tf('calcn_r')[1]-tf('talus_r')[1]; print('neutral foot turned vs shank deg',np.degrees((Rt.inv()*tf('calcn_r')[0]).magnitude()).round(2))
# ---- outline of the foot sole (bones of the viewer) in the heel-bone frame
sc=json.load(open(f'{H}/viewer_run/scene.json')); import base64; bb=base64.b64decode(sc['bin_base64']); TOE=tf('toes_r')[1]-tf('calcn_r')[1]; P=[]
for b,o in (('calcn_r',0*TOE),('toes_r',TOE)):
    for g in [x for x in sc['bodies'] if x['name']==b][0]['meshes']: P.append(np.frombuffer(bb,np.float32,g['nv']*3,g['pos'][0]).reshape(-1,3)+o)
P=np.concatenate(P); PAD=.006; EDGE=P[(P[:,0]>.09)&(P[:,0]<.16)]; EDGE=EDGE[np.argmax(EDGE[:,2]-.3*EDGE[:,1])]; print('outer edge point',EDGE.round(3),'foot length',np.ptp(P[:,0]).round(3))
foot_c=lambda Rs,ps,ta,ca:(ps+Rs.apply(ANK)+(Rs*ta).apply(SUB))                          # heel-bone origin from the shank
def rel(cond,x):                                                                        # ankle angles: runner before -120 ms, paper from -20 ms (paper values end at 240 ms)
    tk=np.array(K['t_ms'])/1e3; w=sm(x,-.13,-.03); g=lambda k:gf(np.interp(np.arange(-.3,.6,.0025),tk,K[k][cond]),1.2); gx=np.arange(-.3,.6,.0025); e=1-sm(x,.235,.40)
    f=lambda k,r,z:(1-w)*r+w*(np.interp(x,gx,g(k))*e+(1-e)*z)
    return f('plantarflexion',-np.degrees(run('ankle_angle_r',x)),-4),f('internal_rotation',0*x,18),f('inversion',np.degrees(run('subtalar_angle_r',x)),10)
def split(pf,ir,inv):
    tot=Q('z',-pf)*Q('y',ir)*Q('x',inv); ta=Q('z',-pf)*Q('y',TALUS['ir']*ir)*Q('x',TALUS['inv']*inv); return tot,ta,ta.inv()*tot
hip=lambda Rp,Rf:(Rp.inv()*Rf).as_euler('ZXY')
def base(x):                                                                            # runner over ground at time x
    d={c:run(c,x) for c in RC}; d['pelvis_tx']=d['pelvis_tx']+V0*x; return d
def footlow(Rf,p): return (Rf.apply(P)+p)[:,1].min()
def build(cond):
    B=base(t); pf,ir,inv=rel(cond,t); tot,ta,ca=split(pf,ir,inv); q={c:v.copy() for c,v in B.items() if c not in('ankle_angle_r','subtalar_angle_r')}
    if cond=='control':                                                                 # uninjured: the measured run, only the ankle's inversion replaced
        tot,ta,ca=split(-np.degrees(B['ankle_angle_r']),0*t,inv*(1-sm(t,.25,.4))*sm(t,-.13,-.03)); low=np.zeros(n)
        for f in range(n):
            Rp=R.from_euler('ZXY',[q['pelvis_tilt'][f],q['pelvis_list'][f],q['pelvis_rotation'][f]]); Rf=Rp*R.from_euler('ZXY',[q['hip_flexion_r'][f],q['hip_adduction_r'][f],q['hip_rotation_r'][f]]); r,o=ftr(q['knee_angle_r'][f]/D2)
            Rs=Rf*r; ps=np.array([q[c][f] for c in ('pelvis_tx','pelvis_ty','pelvis_tz')])+Rp.apply(HIPR)+Rf.apply(o); low[f]=footlow(Rs*tot[f],foot_c(Rs,ps,ta[f],ca[f]))
        st=(t>.03)&(t<.18); build.gy=float(np.median(low[st]))-PAD; q['pelvis_ty']=q['pelvis_ty']-gf((low-build.gy-PAD)*sm(t,-.13,0)*(1-sm(t,.17,.27)),2)   # smoothed markers land late: the foot is set on the floor
    else:
        warp=np.where(t<.08,t,.08+(1-np.exp(-(t-.08)/.17))*.17)                          # upper body and left leg slow down after 80 ms
        for c in q:
            if c not in('pelvis_tx','pelvis_ty','pelvis_tz'): q[c]=run(c,warp)
        g=sm(t,.10,.30); late=sm(t,.13,.33)
        q['pelvis_list']=q['pelvis_list']+7*D2*g; q['pelvis_tilt']=q['pelvis_tilt']-9*D2*g
        q['lumbar_bending']=q['lumbar_bending']+9*D2*g; q['lumbar_extension']=q['lumbar_extension']-10*D2*g
        for sd,a in (('r',-34),('l',-46)): q['arm_add_'+sd]=q['arm_add_'+sd]+a*D2*late; q['elbow_flex_'+sd]=q['elbow_flex_'+sd]*(1-.45*late)
        q['arm_flex_l']=q['arm_flex_l']+30*D2*late; q['arm_flex_r']=q['arm_flex_r']+18*D2*late
        q['pelvis_ty']=q['pelvis_ty']+.055*(1-sm(t,-.12,0))                                # the sprained step lands with a straighter, lower body
        # right leg: foot pinned, pelvis carried on
        Rp=lambda f:R.from_euler('ZXY',[q['pelvis_tilt'][f],q['pelvis_list'][f],q['pelvis_rotation'][f]])
        pel=np.stack([q['pelvis_tx'],q['pelvis_ty'],q['pelvis_tz']],1); p0=pel[i0]; tp=t.clip(0); vx=V0*np.where(tp<.03,1,np.exp(-(tp-.03)/.095)); des=pel.copy(); fut=t>=0
        des[fut,0]=p0[0]+np.concatenate([[0],np.cumsum((vx[i0+1:]+vx[i0:-1])/2*.005)]); des[fut,1]=np.minimum(run('pelvis_ty',np.minimum(tp[fut],.09)),9)-.15*sm(tp[fut],.09,.40); des[fut,2]=p0[2]-.02*sm(tp[fut],.05,.30)
        def shank(f): Rf=Rp(f)*R.from_euler('ZXY',[q['hip_flexion_r'][f],q['hip_adduction_r'][f],q['hip_rotation_r'][f]]); r,o=ftr(q['knee_angle_r'][f]/D2); h=pel[f]+Rp(f).apply(HIPR); return Rf*r,h+Rf.apply(o)
        Rs,ps=shank(i0); RF0=Rs*tot[i0]; c0=foot_c(Rs,ps,ta[i0],ca[i0]); y0,z0,x0=[a*1 for a in RF0.as_euler('YZX',degrees=True)]; GY=footlow(RF0,c0)-PAD
        print('floor',round(GY,3),'foot at contact yaw/pitch/roll',round(y0),round(z0),round(x0))
        # foot turn, foot tilt, heel height and knee are found together for the whole fall: near the assumed targets, with a pelvis that moves smoothly
        e=RF0.apply(EDGE)+c0; pin=np.array([e[0],e[2]]); iE=int(np.argmin(abs(t-.235))); N=np.arange(i0,iE+1); tq=t[N]; df=-pf[N]; lean=(df[0]-z0)+13*sm(tq,0,.09)
        pit=(df-lean)*(1-sm(tq,.05,.10))-4*sm(tq,.05,.10)-5*sm(tq,.17,.25)-20*sm(tq,.24,.44); kref=(q['knee_angle_r'][i0]/D2)+22*sm(tq,-.01,.07)+12*sm(tq,.09,.20)+30*sm(tq,.17,.38)
        tg=np.stack([kref,y0*(1-.4*sm(tq,0,.05))+.45*np.where(tq<.17,ir[N],ir[N].max())*sm(tq,0,.05),x0*(1-sm(tq,0,.05))+.8*inv[N]*sm(tq,0,.05),pit],1); FTi=lambda a:np.stack([np.interp(a,kn,FT[:,k]) for k in range(6)],1); toti=tot[N].inv(); taN=ta[N]
        def pose(x):
            RF=R.from_euler('YZX',x[:,[1,3,2]],degrees=True); M_=RF.as_matrix(); e=M_@EDGE; c=np.stack([pin[0]-e[:,0],GY+PAD-(M_[:,1,:]@P.T).min(1),pin[1]-e[:,2]],1)
            Rs=RF*toti; ps=c-(Rs*taN).apply(SUB)-Rs.apply(ANK); r=FTi(x[:,0]); Rf=Rs*R.from_rotvec(r[:,:3]).inv(); return RF,c,Rf,ps-Rf.apply(r[:,3:])-RpN.apply(HIPR)
        RpN=R.from_euler('ZXY',np.stack([q['pelvis_tilt'],q['pelvis_list'],q['pelvis_rotation']],1)[N]); kt=np.r_[0,.02,.04,.06,.08,.105,.13,.155,.18,.205,.235]
        from scipy.interpolate import CubicSpline
        def full(v): v=np.vstack([np.zeros(4),v.reshape(-1,4)]); return tg+CubicSpline(kt,v,axis=0)(tq)
        def cost(v):
            x=full(v); h=pose(x)[3]; hh=np.vstack([pel[i0-3:i0],h]); ac=np.diff(hh,2,axis=0)/.005**2; dv=v.reshape(-1,4)
            return np.r_[((x-tg)/np.array([5,4,4,5])).ravel()*.35,(np.diff(x[:,1:3],axis=0)/.005/np.array([420,420])).ravel()*.6,(np.diff(x,2,axis=0)/.005**2/np.array([9e3,9e3,9e3,9e3])).ravel()*.4,(ac/np.array([22,22,22])).ravel()*.5,((h-des[N])/np.array([.06,.06,.07])).ravel()*.6,np.clip(4-x[:,0],0,None)]
        r=least_squares(cost,np.zeros(4*(len(kt)-1)),max_nfev=60); sol=np.zeros((n,4)); sol[N]=full(r.x); H_=np.zeros((n,3)); RF,c,RfN,hN=pose(sol[N]); H_[N]=hN; print('solver cost',round(r.cost,1),'departure from targets, max deg (knee, turn, tilt, heel)',np.abs(sol[N]-tg).max(0).round(0))
        q['knee_angle_r'][N]=sol[N,0]*D2; e=np.unwrap((RpN.inv()*RfN).as_euler('ZXY'),axis=0)
        for k,c in enumerate(('hip_flexion_r','hip_adduction_r','hip_rotation_r')): q[c][N]=e[:,k]
        off=pel[i0]-H_[i0]; print('pelvis step at contact cm',np.round(100*off,1))
        for k,c in enumerate(('pelvis_tx','pelvis_ty','pelvis_tz')): q[c][N]=H_[N,k]+off[k]*np.exp(-tp[N]/.03)
        # from 235 ms the measured force is gone: the hurt foot leaves the floor and the body falls on to the left foot
        F=np.arange(iE,n); tf_=t[F]
        def go(v,end,te,ve=0.,damp=.7):
            v0=float(np.clip((v[iE]-v[iE-3])/.015,-12,12))*damp; x=CH([t[iE],te],[v[iE],end],[v0,ve])(np.minimum(tf_,te)); v[F]=x+ve*np.clip(tf_-te,0,None)*np.exp(-np.clip(tf_-te,0,None)/.08)
        go(q['knee_angle_r'],88*D2,.36); go(q['hip_flexion_r'],52*D2,.37); go(q['hip_adduction_r'],-9*D2,.40); go(q['hip_rotation_r'],-6*D2,.40)
        go(q['pelvis_tx'],q['pelvis_tx'][iE]+.20,.36,.9); go(q['pelvis_ty'],GY+.925,.345,-.5); go(q['pelvis_tz'],q['pelvis_tz'][iE]-.05,.36,-.1)
        # left leg: comes down early beside and ahead of the right foot
        L=['hip_flexion_l','hip_adduction_l','hip_rotation_l','knee_angle_l','ankle_angle_l','subtalar_angle_l']; tl=.345; fl_=int(np.argmin(abs(t-tl))); land=np.array([q['pelvis_tx'][fl_]+.24,GY+PAD+.004,q['pelvis_tz'][fl_]-.12]); nat=np.stack([q[c] for c in L],1); x=None; fa=int(np.argmin(abs(t-tl)))
        def left(f,x):
            setq({**{c:q[c][f] for c in ('pelvis_tilt','pelvis_list','pelvis_rotation','pelvis_tx','pelvis_ty','pelvis_tz')},**dict(zip(L,x))}); return tf('calcn_l')
        x=nat[fa].copy(); x[0]=.45; x[3]=.6
        for f in range(fa,n):
            ref=np.array([.5,-.12,0,.65+.35*sm(t[f],tl,.45),.2,0])
            def res(x,f=f):
                Rl,pl=left(f,x); Z=Rl.as_matrix(); return np.r_[(pl-land-[-.09,0,0])/.008,Z[1,0]/.05,Z[1,2]/.05,(Z[2,0]+.05)/.1,(x-ref)/np.array([1.5,.6,.5,1.2,.8,.5])]
            x=least_squares(res,x,diff_step=1e-4).x; nat[f]=x
        a=int(np.argmin(abs(t-.10))); h=t[a:fa+1]; v0=(nat[a]-nat[a-1])/.005                                           # quintic-like bridge from the swing to the landing
        nat[a:fa+1]=CH([t[a],t[fa]],np.stack([nat[a],nat[fa]]),np.stack([v0*.6,(nat[fa+1]-nat[fa])/.005*.3]))(h); nat=np.stack([np.r_[nat[:i0,k],gf(nat[i0:,k],1.5,mode='nearest')] for k in range(6)],1)
        for k,c in enumerate(L): q[c]=nat[:,k]
        bump=lambda c,w,a:np.exp(-((t-c)/w)**2)*a*D2                                       # keep both feet clear of the floor while they swing
        q['hip_flexion_l']+=bump(.255,.045,13); q['knee_angle_l']+=bump(.255,.045,24); q['ankle_angle_l']+=bump(.27,.05,8); q['hip_flexion_r']+=bump(.29,.035,9); q['knee_angle_r']+=bump(.29,.035,20)
        build.pin=pin; build.gy=GY
    for nm,r in (('ankle_r',ta),('subtalar_r',ca)):
        e=np.unwrap(r.as_euler('XYZ'),axis=0)
        for k,a in enumerate('xyz'): q[f'{nm}_{a}']=e[:,k]
    if cond=='sprain': build.dbg=np.c_[t*1e3,sol,q['pelvis_tx']-pin[0],q['pelvis_ty']-GY,q['pelvis_tz']-pin[1],np.degrees(q['hip_flexion_r']),np.degrees(q['hip_adduction_r']),np.degrees(q['hip_rotation_r'])]
    q={c:v for c,v in q.items() if c in names}; return q,(pf,ir,inv)
def pack(cond):
    q,(pf,ir,inv)=build(cond); B,MU,MK=pose_export(m,t,q); gy=build.gy
    for d,st in ((B,None),(MK,None)):
        for k in d: d[k]=[[*p[:-2],round(p[-2]-gy,5),p[-1]] if st is None and len(p)>3 else [p[0],round(p[1]-gy,4),p[2]] for p in d[k]]
    for k in MU: MU[k]=[[round(v-gy,4) if j%3==1 else v for j,v in enumerate(f)] for f in MU[k]]
    tk=np.array(K['t_ms'])/1e3; F=np.interp(t,tk,np.clip(K['vertical_force'][cond],0,None),left=0,right=0)*(1-sm(t,.24,.25)); Pc=[]
    for f in range(n):                                                                  # force drawn under the lowest part of the foot
        c=np.array(B['calcn_r'][f]); X=R.from_quat(c[:4]).apply(P)+c[4:7]; w=np.exp(-(X[:,1]-X[:,1].min())/.004); w*=np.exp(-((P[:,0]-.10)/.06)**2)+1e-4; Pc.append((X*w[:,None]).sum(0)/w.sum())
    Pc=np.array(Pc); Pc[:,1]=0; Z=np.zeros((n,3)); mass=RUN['mass_kg']
    return dict(name='ankle_'+cond,rate_hz=200.,time=t.tolist(),mass_kg=mass,events={'RFS1':0.,'RFS2':.4},bodies=B,muscles=MU,model_markers=MK,exp_markers={},grf={'r':{'F':np.c_[0*F,F,0*F].round(1).tolist(),'P':Pc.round(4).tolist()},'l':{'F':Z.tolist(),'P':Z.tolist()}},
                activation={},emg=None,ankle={k:np.round(v,1).tolist() for k,v in (('inv',inv),('ir',ir),('pf',pf))})
if __name__=='__main__':
    for cond,fn in (('sprain','motion_run.json'),('control','motion_run_ok.json')):
        M=pack(cond); toe_bend(M,contact={'r':sm(t,-.01,.02)*(1-sm(t,.225,.27)),'l':0*t}); json.dump(M,open(f'{OUT}/{fn}','w'),separators=(',',':'))
        low=[min((R.from_quat(np.array(M['bodies']['calcn_r'][f])[:4]).apply(P)+np.array(M['bodies']['calcn_r'][f])[4:7])[:,1]) for f in range(n)]; lowl=[min((R.from_quat(np.array(M['bodies']['calcn_l'][f])[:4]).apply(P*[1,1,-1])+np.array(M['bodies']['calcn_l'][f])[4:7])[:,1]) for f in range(n)]; print(cond,'lowest foot point cm',np.round(100*np.array(low)[::10],1),'left',np.round(100*np.array(lowl)[::10],1),os.path.getsize(f'{OUT}/{fn}'))
        if cond=='sprain': print('  gy',build.gy,'ms knee yaw roll pitch | pelvis x y z | hip fl ad ro\n',np.round(build.dbg[i0::6],2))
