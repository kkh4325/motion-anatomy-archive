"""The ankle sprain during a side-step cut: viewer_ankle/motion.json (sprained step) and motion_cut_ok.json (uninjured step).
Measured: the whole uninjured step (Nitschke et al. 2022, one person turning left off the right foot; ankle/cut_source.json) and, for the sprained step, the ankle angles and
 the vertical force (Kristianslund 2011, another person, also a side-step cut).
Assumed: everything that joins them. From foot contact the foot stays on its outer edge and carries about half of the inversion, the shank the rest; knee, foot and pelvis move smoothly and
 stay near the uninjured step; the body sinks, the arms open and the left foot catches it, set down 24 cm wider than in the uninjured step while the injured leg stays behind. Nothing after 240 ms was measured.
usage: python3 ankle/make_motion_cut.py [out dir]      (after ankle/read_cut.py)"""
from make_motion import *
from scipy.interpolate import CubicSpline
S=json.load(open(f'{H}/ankle/cut_source.json')); ts=np.array(S['t']); s0={k:np.interp(t,ts,np.array(v)) for k,v in S['q'].items()}
setq(zero); LEG=np.linalg.norm(tf('tibia_r')[1]-tf('femur_r')[1])+np.linalg.norm(tf('calcn_r')[1]-tf('tibia_r')[1]); SC=LEG/S['leg_m']; print('scale from the measured person',round(SC,3))
PXYZ=('pelvis_tx','pelvis_ty','pelvis_tz'); ANG=[c for c in s0 if c in names and c not in PXYZ]; GY=0.
rot=lambda q,f:R.from_euler('ZXY',np.stack([q['pelvis_tilt'],q['pelvis_list'],q['pelvis_rotation']],1)[f])
PL=P*[1,1,-1]
WIDE,KNE,HFL,HAD=[float(x) for x in os.environ.get('CUT','.24,82,12,-20').split(',')]
def fk(q,f): setq({**{c:q[c][f] for c in q if c in names},**{f'{a}_{x}':q[f'{a}_{x}'][f] for a in ('ankle_r','subtalar_r') for x in 'xyz'}}); return tf('calcn_r'),tf('calcn_l')
def gimb(q,ta,ca):
    for nm,r in (('ankle_r',ta),('subtalar_r',ca)):
        e=np.unwrap(r.as_euler('XYZ'),axis=0)
        for k,a in enumerate('xyz'): q[f'{nm}_{a}']=e[:,k]
def measured():
    """The uninjured cut on the viewer's body: angles as measured, pelvis placed so that the standing foot stays where the measured foot stood."""
    q={c:s0[c].copy() for c in ANG}; q['hip_adduction_r']+=-4.5*D2*(1-sm(t,-.17,-.12)+sm(t,.36,.44))   # a few degrees so that the legs of this thicker body do not touch in swing
    ang=[np.degrees(s0[k]) for k in ('pf','ir','inv')]; tot,ta,ca=split(*ang); gimb(q,ta,ca)
    for c in PXYZ: q[c]=s0[c]*SC
    cor=np.zeros((2,n,3)); low=np.zeros((2,n)); foot=[np.stack([s0[f'foot_{sd}_{c}']*SC for c in ('tx','ty','tz')],1) for sd in 'rl']
    for f in range(n):
        for k,((Rf,p),PP) in enumerate(zip(fk(q,f),(P,PL))): cor[k,f]=foot[k][f]-p; low[k,f]=(Rf.apply(PP)+p)[:,1].min()
    wr=sm(t,-.05,.0)*(1-sm(t,.24,.31)); wl=sm(t,.31,.37)+1-sm(t,-.09,-.03)
    # planted feet do not slide: hold the mean measured place while loaded
    for k,a,b_ in ((0,.03,.22),(1,.38,.45)):
        w=(t>=a)&(t<=b_); mid=foot[k][w].mean(0); L=(sm(t,a-.03,a)*(1-sm(t,b_,b_+.05)))[:,None]; cor[k]+=(mid-foot[k])*L
    d=wr[:,None]*cor[0]+wl[:,None]*cor[1]; d[:,1]=wr*(PAD-low[0])+wl*(PAD-low[1]); d=gf(d,2.5,axis=0); d[:,1]+=gf(np.maximum(0,PAD+.004-low.min(0)-d[:,1])*(1-wr*(t>.02))*(1-sm(t,.36,.38)),4)*1.25
    for k,c in enumerate(PXYZ): q[c]=q[c]+d[:,k]
    return q,ang
def relcut(ang):
    tk=np.array(K['t_ms'])/1e3; w=sm(t,-.13,-.03); gx=np.arange(-.3,.6,.0025); e=1-sm(t,.235,.40); g=lambda k:np.interp(t,gx,gf(np.interp(gx,tk,K[k]['sprain']),1.2))
    return [(1-w)*a+w*(g(k)*e+(1-e)*z) for k,a,z in zip(('plantarflexion','internal_rotation','inversion'),ang,(-4,18,10))]
def sprained(Q0,ang):
    pf,ir,inv=relcut(ang); tot,ta,ca=split(pf,ir,inv); q={c:v.copy() for c,v in Q0.items()}; D=np.degrees; g=sm(t,.10,.30); late=sm(t,.13,.34)
    q['pelvis_list']+=4*D2*g; q['pelvis_tilt']+=-9*D2*g; q['lumbar_bending']+=8*D2*g; q['lumbar_extension']+=-12*D2*g
    for sd,a in (('r',-38),('l',-34)): q['arm_add_'+sd]=q['arm_add_'+sd]+a*D2*late; q['elbow_flex_'+sd]=q['elbow_flex_'+sd]*(1-.45*late)
    q['arm_flex_l']+=45*D2*late; q['arm_flex_r']+=25*D2*late
    pel=np.stack([q[c] for c in PXYZ],1); tp=t.clip(0); Rp=rot(q,slice(None)); des=pel.copy()
    s_=np.where(tp<.09,tp,.09+(1-np.exp(-(tp-.09)/.16))*.16)                              # the pelvis goes the measured way but slower, and sinks instead of rising
    for k in (0,2): des[:,k]=np.interp(s_,t,pel[:,k])*(t>=0)+pel[:,k]*(t<0)
    des[:,1]=np.where(t<.075,pel[:,1],np.interp(.075,t,pel[:,1])-.09*sm(t,.075,.30))
    Rf=Rp*R.from_euler('ZXY',np.stack([q[c] for c in ('hip_flexion_r','hip_adduction_r','hip_rotation_r')],1)); r=np.stack([np.interp(D(q['knee_angle_r']),kn,FT[:,k]) for k in range(6)],1); Rs=Rf*R.from_rotvec(r[:,:3]); RF=Rs*tot; c0=pel+Rp.apply(HIPR)+Rf.apply(r[:,3:])+Rs.apply(ANK)+(Rs*ta).apply(SUB)
    y0,z0,x0=RF[i0].as_euler('YZX',degrees=True); print('foot at contact yaw/pitch/roll',round(y0),round(z0),round(x0)); e0=RF[i0].apply(EDGE)+c0[i0]; pin=np.array([e0[0],e0[2]]); iE=int(np.argmin(abs(t-.235))); N=np.arange(i0,iE+1); tq=t[N]
    yM=np.unwrap(Q0_foot[:,0],period=360)[N]; tg=np.stack([D(q['knee_angle_r'][N])+8*sm(tq,.03,.09)+26*sm(tq,.10,.235),y0+(yM-yM[0])*0+.45*np.where(tq<.17,ir[N],ir[N].max())*sm(tq,0,.05),x0*(1-sm(tq,0,.05))+.7*inv[N]*sm(tq,0,.05),z0*(1-sm(tq,.0,.05))-4*sm(tq,.03,.08)-6*sm(tq,.17,.25)],1)
    toti=tot[N].inv(); taN=ta[N]; RpN=Rp[N]; hm=np.stack([D(q[c][N]) for c in ('hip_flexion_r','hip_adduction_r','hip_rotation_r')],1)
    def pose(x):
        RF=R.from_euler('YZX',x[:,[1,3,2]],degrees=True); M_=RF.as_matrix(); e=M_@EDGE; c=np.stack([pin[0]-e[:,0],GY+PAD-(M_[:,1,:]@P.T).min(1),pin[1]-e[:,2]],1); c[:,1]=c[:,1]+(c0[i0,1]-c[0,1])*np.exp(-tq/.015)
        Rs=RF*toti; ps=c-(Rs*taN).apply(SUB)-Rs.apply(ANK); r=np.stack([np.interp(x[:,0],kn,FT[:,k]) for k in range(6)],1); Rf=Rs*R.from_rotvec(r[:,:3]).inv(); return RF,c,Rf,ps-Rf.apply(r[:,3:])-RpN.apply(HIPR)
    kt=np.r_[0,.02,.04,.06,.08,.105,.13,.155,.18,.205,.235]
    full=lambda v:tg+(tg0-tg[0])*np.exp(-tq/.02)[:,None]+CubicSpline(kt,np.vstack([np.zeros(4),v.reshape(-1,4)]),axis=0)(tq); tg0=np.array([D(q['knee_angle_r'][i0]),y0,x0,z0])
    def cost(v):
        x=full(v); _,_,Rf,h=pose(x); hh=np.vstack([pel[i0-3:i0],h]); ac=np.diff(hh,2,axis=0)/.005**2; he=np.degrees((RpN.inv()*Rf).as_euler('ZXY'))
        return np.r_[((x-tg)/np.array([6,6,5,6])).ravel()*.35,((he-hm)/np.array([16,7,10])).ravel()*.35,(np.diff(x[:,1:3],axis=0)/.005/np.array([420,420])).ravel()*.6,(np.diff(x,2,axis=0)/.005**2/9e3).ravel()*.4,(ac/22).ravel()*.5,((h-des[N])/np.array([.05,.025,.05])).ravel()*.6,np.clip(4-x[:,0],0,None)]
    r=least_squares(cost,np.zeros(4*(len(kt)-1)),max_nfev=60); x=full(r.x); _,_,RfN,h=pose(x); print('solver cost',round(r.cost,1),'departure from targets',abs(x-tg).max(0).round(0),'pelvis from planned path cm',(100*abs(h-des[N])).max(0).round(1))
    he=np.unwrap((RpN.inv()*RfN).as_euler('ZXY'),axis=0); q['knee_angle_r'][N]=x[:,0]*D2
    for k,c in enumerate(('hip_flexion_r','hip_adduction_r','hip_rotation_r')): q[c][N]=he[:,k]
    off=pel[i0]-h[0]; print('pelvis step at contact cm',np.round(100*off,1))
    for k,c in enumerate(PXYZ): q[c][N]=h[:,k]+off[k]*np.exp(-tq/.03)
    dbg=np.c_[t[N]*1e3,x,np.stack([q[c][N] for c in PXYZ],1),np.degrees(he)]
    F=np.arange(iE,n); tf_=t[F]                                                           # from 235 ms the measured force is gone: weight goes on to the left foot
    def go(v,end,te,ve=0.,damp=.7):
        v0=float(np.clip((v[iE]-v[iE-3])/.015,-12,12))*damp; y=CH([t[iE],te],[v[iE],end],[v0,ve])(np.minimum(tf_,te)); v[F]=y+ve*np.clip(tf_-te,0,None)*np.exp(-np.clip(tf_-te,0,None)/.08)
    go(q['knee_angle_r'],KNE*D2,.38); go(q['hip_flexion_r'],HFL*D2,.38); go(q['hip_adduction_r'],HAD*D2,.42); go(q['hip_rotation_r'],-6*D2,.40)   # the injured leg stays behind and to its own side
    vx,vz=[(np.interp(.33,t,pel[:,k])-np.interp(.27,t,pel[:,k]))/.06 for k in (0,2)]; go(q['pelvis_tx'],q['pelvis_tx'][iE]+.9*vx*.125,.36,.6*vx); go(q['pelvis_tz'],q['pelvis_tz'][iE]+.9*vz*.125,.36,.6*vz); go(q['pelvis_ty'],q['pelvis_ty'][iE]-.03,.35,-.35)
    # left leg: the measured swing, bent to a landing on the floor WIDE m wider than the measured step landed relative to the pelvis, to brace
    L=['hip_flexion_l','hip_adduction_l','hip_rotation_l','knee_angle_l','ankle_angle_l','subtalar_angle_l']; tl=.35; fa=int(np.argmin(abs(t-tl))); nat=np.stack([q[c] for c in L],1); mfa=int(np.argmin(abs(t-.40))); pL=fkL[mfa]-pel[mfa]
    land=np.array([q['pelvis_tx'][fa],0,q['pelvis_tz'][fa]])+[pL[0],0,pL[2]]+Rp[fa].apply([0,0,-WIDE])*[1,0,1]; base_l=nat.copy(); out=nat.copy(); xx=nat[mfa].copy(); gimb(q,ta,ca)
    for f in range(fa,n):
        ref=nat[min(mfa,n-1)].copy(); ref[3]+=.35*sm(t[f],tl,.45)
        def res(x,f=f):
            setq({**{c:q[c][f] for c in ('pelvis_tilt','pelvis_list','pelvis_rotation')+PXYZ},**dict(zip(L,x))}); Rl,p=tf('calcn_l'); Z=Rl.as_matrix(); lo=(Rl.apply(PL)+p)[:,1].min(); return np.r_[(p[[0,2]]-land[[0,2]])/.01,(lo-PAD)/.004,Z[1,0]/.05,Z[1,2]/.05,(x-ref)/np.array([.9,.35,.4,.9,.8,.4])]
        xx=least_squares(res,xx,diff_step=1e-4).x; out[f]=xx
    d0=out[fa]-nat[fa]; w=sm(t,.04,tl)[:,None]; out[:fa]=nat[:fa]+d0*w[:fa]; out=np.stack([np.r_[nat[:i0,k],gf(out[i0:,k],2,mode='nearest')] for k in range(6)],1)
    for k,c in enumerate(L): q[c]=out[:,k]
    return q,(pf,ir,inv),dbg
def pack(q,ang,F,name):
    B,MU,MK=pose_export(m,t,{c:v for c,v in q.items() if c in names}); Pc=[]
    for f in range(n):
        c=np.array(B['calcn_r'][f]); X=R.from_quat(c[:4]).apply(P)+c[4:7]; w=np.exp(-(X[:,1]-X[:,1].min())/.004); w*=np.exp(-((P[:,0]-.10)/.06)**2)+1e-4; Pc.append((X*w[:,None]).sum(0)/w.sum())
    Pc=np.array(Pc); Pc[:,1]=0; Z=np.zeros((n,3))
    return dict(name=name,rate_hz=200.,time=t.tolist(),mass_kg=RUN['mass_kg'],events={'RFS1':0.,'RFS2':.4},bodies=B,muscles=MU,model_markers=MK,exp_markers={},grf={'r':{'F':F.round(1).tolist(),'P':Pc.round(4).tolist()},'l':{'F':Z.tolist(),'P':Z.tolist()}},activation={},emg=None,ankle={k:np.round(v,1).tolist() for k,v in zip(('pf','ir','inv'),ang)})
if __name__=='__main__':
    Q0,ang=measured(); X=[fk(Q0,f) for f in range(n)]; fkL=np.array([x[1][1] for x in X]); Q0_foot=np.array([x[0][0].as_euler('YZX',degrees=True) for x in X]); tk=np.array(K['t_ms'])/1e3
    Fo=np.stack([np.interp(t,ts,np.array(S['grf'])[:,k]) for k in range(3)],1); Fo[Fo[:,1]<20]=0
    q1,a1,dbg=sprained(Q0,ang); Fs=np.interp(t,tk,np.clip(K['vertical_force']['sprain'],0,None),left=0,right=0)*(1-sm(t,.24,.25)); Fs=np.c_[0*Fs,Fs,0*Fs]
    for q,a,F,nm,fn in ((q1,a1,Fs,'cut_sprain','motion.json'),(Q0,ang,Fo,'cut_ok','motion_cut_ok.json')):
        M=pack(q,a,F,nm); toe_bend(M,contact={'r':sm(t,-.01,.02)*(1-sm(t,.225,.27 if q is q1 else .30)),'l':sm(t,.33,.36)}); json.dump(M,open(f'{OUT}/{fn}','w'),separators=(',',':'))
        lo=lambda b,PP:np.round(100*np.array([(R.from_quat(np.array(v[:4])).apply(PP)+v[4:7])[:,1].min() for v in M['bodies'][b]])[::10],1); print(nm,'lowest point cm right',lo('calcn_r',P),'left',lo('calcn_l',PL),os.path.getsize(f'{OUT}/{fn}'))
    np.set_printoptions(linewidth=200,suppress=True); print('ms knee yaw roll pitch | pelvis | hip fl ad ro\n',dbg[::6].round(2))
