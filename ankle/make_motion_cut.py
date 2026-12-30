"""An uninjured side-step cut for the ankle viewer: viewer_ankle/motion_cut_ok.json. All of it measured (Nitschke et al. 2022, one person turning left off the right foot; ankle/cut_source.json), put on the
 viewer's body. The sprained step is make_motion_sprain.py, which takes the body model and the run-in of the arms from here.
usage: python3 ankle/make_motion_cut.py [out dir]      (after ankle/read_cut.py)"""
from make_motion import *
from scipy.interpolate import CubicSpline
S=json.load(open(f'{H}/ankle/cut_source.json')); ts=np.array(S['t']); s0={k:np.interp(t,ts,np.array(v)) for k,v in S['q'].items()}
setq(zero); LEG=np.linalg.norm(tf('tibia_r')[1]-tf('femur_r')[1])+np.linalg.norm(tf('calcn_r')[1]-tf('tibia_r')[1]); SC=LEG/S['leg_m']; print('scale from the measured person',round(SC,3))
PXYZ=('pelvis_tx','pelvis_ty','pelvis_tz'); ANG=[c for c in s0 if c in names and c not in PXYZ]; GY=0.
rot=lambda q,f:R.from_euler('ZXY',np.stack([q['pelvis_tilt'],q['pelvis_list'],q['pelvis_rotation']],1)[f])
PL=P*[1,1,-1]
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
def pack(q,ang,F,name):
    B,MU,MK=pose_export(m,t,{c:v for c,v in q.items() if c in names}); Pc=[]
    for f in range(n):
        c=np.array(B['calcn_r'][f]); X=R.from_quat(c[:4]).apply(P)+c[4:7]; w=np.exp(-(X[:,1]-X[:,1].min())/.004); w*=np.exp(-((P[:,0]-.10)/.06)**2)+1e-4; Pc.append((X*w[:,None]).sum(0)/w.sum())
    Pc=np.array(Pc); Pc[:,1]=0; Z=np.zeros((n,3))
    return dict(name=name,rate_hz=200.,time=t.tolist(),mass_kg=RUN['mass_kg'],events={'RFS1':0.,'RFS2':.4},bodies=B,muscles=MU,model_markers=MK,exp_markers={},grf={'r':{'F':F.round(1).tolist(),'P':Pc.round(4).tolist()},'l':{'F':Z.tolist(),'P':Z.tolist()}},activation={},emg=None,ankle={k:np.round(v,1).tolist() for k,v in zip(('pf','ir','inv'),ang)})
if __name__=='__main__':
    q,a=measured(); F=np.stack([np.interp(t,ts,np.array(S['grf'])[:,k]) for k in range(3)],1); F[F[:,1]<20]=0
    M=pack(q,a,F,'cut_ok'); toe_bend(M,contact={'r':sm(t,-.01,.02)*(1-sm(t,.225,.30)),'l':sm(t,.33,.36)}); json.dump(M,open(f'{OUT}/motion_cut_ok.json','w'),separators=(',',':'))
    lo=lambda b,PP:np.round(100*np.array([(R.from_quat(np.array(v[:4])).apply(PP)+v[4:7])[:,1].min() for v in M['bodies'][b]])[::10],1); print('lowest point cm right',lo('calcn_r',P),'left',lo('calcn_l',PL))
