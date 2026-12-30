"""The ankle sprain while stopping and turning: viewer_ankle/motion.json.
Measured (one player, one trial, Gehring 2013; ankle/gehring_body.json; left leg, mirrored to the right): the ankle angles, the foot and the pelvis in space, and the knee, -200 to 300 ms. The leg is stacked from the
 foot up (foot -> shank -> thigh -> pelvis). The hip flexion that follows from this is not put in; it is compared with the hip curve of the paper.
Assumed: where the body is (the foot rolls on the floor and slips a few cm so that the body moves without jerks; this gives the path of the pelvis), the sideways and turning angles of the hip as far as they follow from the stack, trunk, head, arms and left leg.
 The paper says that the other leg touched the force plate at about 175 ms; the left foot lands then. Nothing after 300 ms was measured: the player stands up on the left leg and keeps the injured foot off the floor.
usage: python3 ankle/make_motion_sprain.py [out dir]      (after read_sprain_body.py; the run-in of the arms comes from ankle/cut_source.json)"""
from make_motion_cut import *
G=json.load(open(f'{H}/ankle/gehring_body.json')); ms=np.array(G['ms'])/1e3; t0=t; Q0,_=measured()
t=np.round(np.arange(-.2,.7001,.005),4); n=len(t); i0=int(np.argmin(abs(t))); iE=int(np.argmin(abs(t-.3))); FLAT=6.                 # the foot markers slope 6 degrees down when the foot is flat (paper: uninjured cuts)
raw=lambda k:gf(np.interp(t,ms,np.array(G['curves'][k]['sprain'],float)),1.)
def ext(k,end,te=.62):                                                                                                         # after 300 ms: to an assumed end value
    v=raw(k); s_=(v[iE]-v[iE-6])/.03*.5; y=CH([.3,te],[v[iE],end],[s_,0])(np.clip(t,.3,te)); return np.where(t<=.3,v,y)
pf,ir,inv=ext('pf',18),ext('ir',5),ext('inv',14); tot,ta,ca=split(pf-FLAT,ir,inv); turn,toe,roll=raw('foot_turn'),raw('foot_toe_down')-FLAT,raw('foot_roll'); knee=raw('knee')
Rp=R.from_euler('YXZ',np.stack([ext('pelvis_turn',42),-ext('pelvis_drop',12),-ext('pelvis_tilt',4)],1),degrees=True)
q={c:np.interp(t,t0,Q0[c]) for c in Q0 if c in names and 'ankle_r_' not in c and 'subtalar_r_' not in c}
SLIDE=.05                                                                                                                   # the heel skids 5 cm on the turf while it lands
hf=lambda k:np.stack([np.interp(k,kn,FT[:,j]) for j in range(6)],1); W0=P.T
def stack(x,N):
    """foot rolling on the floor -> pelvis. x: knee, turn, toes down, roll (degrees) for the frames N"""
    RF=R.from_euler('YZX',np.stack([x[:,1],-x[:,2],x[:,3]],1),degrees=True); M=RF.as_matrix(); W=M@W0; h=W[:,1]-W[:,1].min(1)[:,None]; w=np.exp(-h/.004); c=np.zeros((len(N),3)); w=w[1:]+w[:-1]; w/=w.sum(1)[:,None]
    d=np.einsum('fki,fi->fk',np.diff(W,axis=0),w); c[1:]=-np.cumsum(d,0); c[:,1]=PAD-W[:,1].min(1); c[:,0]+=SLIDE*(1-np.exp(-(t[N]-t[N][0])/.025)); r=hf(x[:,0]); Rs=RF*tot[N].inv(); Rf=Rs*R.from_rotvec(r[:,:3]).inv()
    return RF,c,Rf,c-(Rs*ta[N]).apply(SUB)-Rs.apply(ANK)-Rf.apply(r[:,3:])-Rp[N].apply(HIPR)
# ---- 0 to 300 ms: small changes to the measured angles so that the pelvis moves without jerks
N=np.arange(i0,iE+1); tq=t[N]; tg=np.stack([knee,turn,toe,roll],1)[N]; kt=np.linspace(0,.3,13); full=lambda v:tg+CubicSpline(kt,v.reshape(-1,4),axis=0)(tq); _,_,_,p0=stack(tg,N); ps=gf(p0,4,axis=0,mode='nearest'); V0c=np.array([2.2,-.4,1.9])
def cost(v):
    x=full(v); _,_,_,p=stack(x,N); a=np.diff(p,2,axis=0)/.005**2; return np.r_[((x-tg)/np.array([4,4,2.5,3])).ravel(),(a/np.array([40,30,40])).ravel()*.5,((p-ps)/.05).ravel()*.3,np.clip(3-x[:,0],0,None),((p[3]-p[0])/.015-V0c)/.12]
r=least_squares(cost,np.zeros(4*len(kt)),max_nfev=40); x=full(r.x); RFN,cN,RfN,pN=stack(x,N); print('largest change of knee, turn, toe, roll (deg)',abs(x-tg).max(0).round(1),'RMS',np.sqrt(((x-tg)**2).mean(0)).round(1))
pel=np.zeros((n,3)); pel[N]=pN; v0=(pN[3]-pN[0])/.015; print('pelvis velocity at contact m/s',v0.round(2),'height',pN[0,1].round(2),'lowest',pN[:,1].min().round(2))
# ---- run-in: the body slows from the approach; the pelvis sinks into the planted step
B=t[:i0+1]; yb=CH([-.2,0],[[pN[0,0]-.64,.80,pN[0,2]-.27],pN[0]],[[4.0,-.45,.7],v0])(B); pel[:i0+1]=yb
L6=np.arange(i0-6,i0+7); 
# ---- after 300 ms: up on the left leg
e=pN[-1]; ve=(pN[-1]-pN[-7])/.03; U=np.arange(iE,n); pel[U]=CH([.3,.62],[e,[e[0]-.10,.86,e[2]-.10]],[np.clip(ve,-.6,.6),[0,0,0]])(np.minimum(t[U],.62))
old=pel.copy(); pad=lambda v,sg:(lambda e:gf(np.r_[2*v[:1]-v[e:0:-1],v,2*v[-1:]-v[-2:-e-2:-1]],sg,axis=0)[e:-e])(30)                    # the body keeps its momentum: what is left of the jerks goes into a small slip of the foot
pel[:,[0,2]]=pad(pel[:,[0,2]],6); pel[:,1]=pad(pel[:,1:2],3.5)[:,0]; w_=(t>=0)&(t<=.3); print('slip of the foot against rolling, cm: max',(100*np.linalg.norm((pel-old)[w_][:,[0,2]],axis=1)).max().round(1),'height change max',(100*abs((pel-old)[w_][:,1])).max().round(1))
Rth=R.from_quat(np.zeros((n,4))+[0,0,0,1]); RFall=R.from_euler('YZX',np.stack([turn,-toe,roll],1),degrees=True); Rs=RFall*tot.inv(); Rf=Rs*R.from_rotvec(hf(knee)[:,:3]).inv(); he=(Rp.inv()*Rf).as_euler('ZXY'); he=np.unwrap(he,axis=0); heN=np.unwrap((Rp[N].inv()*RfN).as_euler('ZXY'),axis=0)
print('hip flexion from the stack minus the measured curve, 0-300 ms: mean',(np.degrees(heN[:,0])-raw('hip')[N]).mean().round(1),'SD',(np.degrees(heN[:,0])-raw('hip')[N]).std().round(1),'r',np.corrcoef(np.degrees(heN[:,0]),raw('hip')[N])[0,1].round(3))
kk=knee.copy(); kk[N]=x[:,0]; he[N]=heN; k_=np.arange(0,i0); w=np.exp((t[k_])/.03)[:,None]; kk[k_]+=(x[0,0]-knee[i0])*w[:,0]
end=np.array([64,-10,-8.])*D2                                                                                               # the injured leg held up in front
for j in range(3): s_=(he[iE,j]-he[iE-6,j])/.03*.4; he[U,j]=CH([.3,.60],[he[iE,j],end[j]],[s_,0])(np.minimum(t[U],.60))
kk[U]=CH([.3,.60],[kk[iE],92],[0,0])(np.minimum(t[U],.60))
for j,c in enumerate(('hip_flexion_r','hip_adduction_r','hip_rotation_r')): q[c]=he[:,j]
q['knee_angle_r']=kk*D2; e_=Rp.as_euler('ZXY')
for j,c in enumerate(('pelvis_tilt','pelvis_list','pelvis_rotation')): q[c]=e_[:,j]
for j,c in enumerate(PXYZ): q[c]=pel[:,j]
gimb(q,ta,ca)
# ---- the swinging foot stays above the floor before contact
def low(f): setq({c:q[c][f] for c in q}); a,b=tf('calcn_r'); return (a.apply(P)+b)[:,1].min()
lo=np.array([low(f) for f in range(i0+1)]); print('foot above floor before contact cm',(100*lo[::5]).round(1))
up=np.maximum(0,PAD+.012*(1-np.exp(t[:i0+1]/.02))-lo); up=gf(np.r_[up,np.zeros(20)],4)[:i0+1]; q['pelvis_ty'][:i0+1]+=up*(1-np.exp(t[:i0+1]/.01)); pel[:,1]=q['pelvis_ty']
# ---- trunk: leans forward and into the turn, turns with the pelvis
at=lambda *kv:Pch([a for a,_ in kv],[b for _,b in kv])(np.clip(t,kv[0][0],kv[-1][0]))
Rt=R.from_euler('YZX',np.stack([at((-.2,0),(0,14),(.1,20),(.3,20),(.62,34)),-at((-.2,10),(0,12),(.12,26),(.25,30),(.62,14)),-at((-.2,6),(0,14),(.12,10),(.25,14),(.62,4))],1),degrees=True)
lu=(Rp.inv()*Rt).as_euler('ZXY'); [q.__setitem__(c,gf(lu[:,j],2)) for j,c in enumerate(('lumbar_extension','lumbar_bending','lumbar_rotation'))]
late=sm(t,.03,.20); back=sm(t,.32,.66)
for c,a in dict(arm_flex_r=38,arm_add_r=-52,arm_rot_r=0,elbow_flex_r=48,arm_flex_l=22,arm_add_l=-58,arm_rot_l=0,elbow_flex_l=42).items():
    v=q[c]*(1-late)+a*D2*late; rest=dict(arm_flex=22,arm_add=-24,arm_rot=0,elbow_flex=52)[c[:-2]]*D2; q[c]=v*(1-back)+rest*back
for c in ('pro_sup_r','pro_sup_l'): q[c]=q[c]*(1-.35*late)
# ---- left leg: planted until just before the right foot lands, swings through and lands at 175 ms, wide and under the body
Lc=['hip_flexion_l','hip_adduction_l','hip_rotation_l','knee_angle_l','ankle_angle_l','subtalar_angle_l']; TO,TL=-.035,.175; at0=lambda k:np.array([np.interp(k,t,pel[:,j]) for j in range(3)])
side=lambda k,a,b:Rp[int(np.argmin(abs(t-k)))].apply([a,0,b])*[1,0,1]
PA=at0(-.15)*[1,0,1]+[.02,0,-.15]; PB=at0(.26)*[1,0,1]+side(.26,.02,-.27); s_=np.clip((t-TO)/(TL-TO),0,1); s5=s_**3*(10-15*s_+6*s_**2); foot=PA+(PB-PA)*s5[:,None]
clear=.20*np.sin(np.pi*np.clip(s_,0,1))**1.3; yaw=at((-.2,0),(TO,4),(TL,30),(.7,30)); pit=at((-.2,-2),(-.12,-6),(TO,-52),(.03,-66),(.10,-30),(TL,-8),(.22,0),(.7,0)); rl=at((-.2,0),(TO,-8),(TL,6),(.25,0),(.7,0)); FL=R.from_euler('YZX',np.stack([yaw,pit,rl],1),degrees=True)
MT=np.array([.17,0,-.02]); W=(FL.as_matrix()@PL.T)[:,1].min(1); y=PAD-W+clear; heel=-FL.apply(MT)+R.from_euler('Y',yaw[:,None],degrees=True).apply(MT); tgt=foot+heel*[1,0,1]; tgt[:,1]=y; ref_=np.stack([gf(q[c],3) for c in Lc],1); ref_[:,3]=np.radians(at((-.2,45),(-.1,50),(0,60),(.09,95),(TL,62),(.3,70),(.62,28))); ref_[:,0]=np.radians(at((-.2,25),(-.1,8),(0,2),(.09,35),(TL,48),(.3,55),(.62,24))); ref_[:,1]=np.radians(-6); ref_[:,2]=0
xx=ref_[0].copy(); out=np.zeros((n,6)); ho=np.zeros(n)
for f in range(n):
    setq({**{c:q[c][f] for c in ('pelvis_tilt','pelvis_list','pelvis_rotation')+PXYZ}}); Fi=FL[f].inv()
    def res(v):
        setq(dict(zip(Lc,v))); a,b=tf('calcn_l'); return np.r_[(b-tgt[f])/.01,(Fi*a).as_rotvec()/np.array([.12,.20,.08]),(v-ref_[f])/np.array([1.2,.35,.4,1.2,.9,.4]),(v-xx)/.6,np.clip(.05-v[3],0,None)/.02]
    xx=least_squares(res,xx,diff_step=1e-4,max_nfev=25).x; out[f]=xx; setq(dict(zip(Lc,xx))); ho[f]=np.linalg.norm(tf('calcn_l')[1]-tgt[f])
out=gf(out,1.5,axis=0,mode='nearest'); print('left foot off its planned place, cm: max',(100*ho).max().round(1),'planted',(100*ho[(t<TO)|(t>TL)]).max().round(1)); print('left knee',np.degrees(out[::12,3]).round())
for j,c in enumerate(Lc): q[c]=out[:,j]
if __name__=='__main__':
    B,MU,MK=pose_export(m,t,{c:v for c,v in q.items() if c in names}); Z=np.zeros((n,3)).tolist(); mom=lambda k:[None if a>.166 or a<0 else round(float(np.interp(a,ms,[0 if u is None else u for u in G['curves'][k]['sprain']])),1) for a in t]
    M=dict(name='turn_sprain',rate_hz=200.,time=t.tolist(),mass_kg=RUN['mass_kg'],events={'RFS1':0.,'RFS2':.4},bodies=B,muscles=MU,model_markers=MK,exp_markers={},grf={k:{'F':Z,'P':Z} for k in 'rl'},activation={},emg=None,ankle={k:np.round(v,1).tolist() for k,v in zip(('pf','ir','inv','knee'),(pf,ir,inv,knee+(kk-knee)*sm(t,.3,.36)))},ankle_band={'until':.3,**{k:[np.round(np.interp(t,ms,G['curves'][k][e]),1).tolist() for e in ('low','high')] for k in ('pf','ir','inv','knee')}},moment={'inv':mom('m_inv'),'ir':mom('m_ir')})
    toe_bend(M,contact={'r':sm(t,.0,.04)*(1-sm(t,.30,.36)),'l':np.maximum(1-sm(t,TO,TO+.05),sm(t,TL-.01,TL+.02))}); json.dump(M,open(f'{OUT}/motion.json','w'),separators=(',',':'))
    lo=lambda b,PP:np.round(100*np.array([(R.from_quat(np.array(v[:4])).apply(PP)+v[4:7])[:,1].min() for v in M['bodies'][b]])[::10],1); print('lowest cm right',lo('calcn_r',P)); print('left',lo('calcn_l',PL)); print('pelvis',pel[::10].round(2).tolist())
