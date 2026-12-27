"""Build card data JSON for a trial (walk|run) from the OpenSim pipeline results (IK, ID, CMC, GRF), the EMG-CMC
validation and, when present, the trunk static-optimization summary.  usage: python3 build_card_data.py walk|run|stairs|stairs2|stairsup|stairsup2|sts|sit  (sts: sit-to-stand, not cyclic -> no stitching, no stance phase; seat-off instead of toe-off; sit: stand-to-sit, the same with seat contact)"""
import numpy as np, json, re, sys, os
trial=sys.argv[1] if len(sys.argv)>1 else 'walk'
SIM='/home/user/gait-card/rajagopal_sim'; HOME='/home/user/gait-card'
def read(p):
    L=open(p).read().split('\n'); i=[k for k,l in enumerate(L) if l.strip()=='endheader'][0]+1
    while not L[i].strip(): i+=1
    h=[x.strip() for x in L[i].strip().split('\t')]; d=np.array([[float(x) for x in l.split()] for l in L[i+1:] if l.strip()]); return h,d
ikh,ik=read(f'{SIM}/IK/results_{trial}/ik_output_{trial}.mot')
idh,idd=read(f'{SIM}/ID/results_{trial}/inverse_dynamics.sto')
gh,grf=read(f'{SIM}/ExpData/grf_{trial}.mot')
sh,st=read(f'{SIM}/CMC/{trial}/results/cmc_states_fixed.sto')
mass=sum(float(m) for m in re.findall(r'<mass>([^<]+)</mass>',open(f'{SIM}/CMC/{trial}/subject_{trial}_adjusted.osim').read()))
V=json.load(open(f'{HOME}/emg/emg_cmc_validation.json' if trial=='walk' else f'{HOME}/emg/emg_cmc_validation_{trial}.json')); EVT=json.load(open(f'{HOME}/emg/emg_{trial}_envelopes.json'))['events']
HS1,HS2=V['RFS1'],V['RFS2']; cyc=HS2-HS1
ONESHOT=trial in ('sts','sit')
if trial=='sts': TO=None; stance=None; STS=json.load(open(f'{HOME}/sts/sts_events.json')); SO_S=STS['seat_off_s']; SOP=int(round(STS['seat_off_pct']))
elif trial=='sit': TO=None; stance=None; STS=json.load(open(f'{HOME}/sit/sit_events.json')); SC_S=STS['seat_contact_s']; SCP=int(round(STS['seat_contact_pct']))
else: TO=[x for x in EVT['r_TO'] if HS1<x<HS2][0]; stance=round((TO-HS1)/cyc*100,1)
lHS=[x for x in EVT['l_HS'] if HS1<x<HS2]; lTO=[x for x in EVT['l_TO'] if HS1<x<HS2]
pct=np.arange(0,101); tg=HS1+pct/100*cyc
def series(h,d,col,scale=1.0,stitch=True,clamp=0.025):
    if ONESHOT: stitch=False                                                  # one-shot movement: never borrow the other end of the record
    t=d[:,0]; v=d[:,h.index(col)]*scale; out=np.full(len(tg),np.nan); src=np.zeros(len(tg),int)
    for i,tt in enumerate(tg):
        if t[0]-1e-9<=tt<=t[-1]+1e-9: out[i]=np.interp(tt,t,v); src[i]=1
        elif stitch and t[0]-1e-9<=tt+cyc<=t[-1]+1e-9: out[i]=np.interp(tt+cyc,t,v); src[i]=2
        elif stitch and t[0]-1e-9<=tt-cyc<=t[-1]+1e-9: out[i]=np.interp(tt-cyc,t,v); src[i]=3
        elif tt>t[-1] and tt-t[-1]<clamp*cyc: out[i]=v[-1]; src[i]=1
        elif tt<t[0] and t[0]-tt<clamp*cyc: out[i]=v[0]; src[i]=1
    return out,src
def rnd(a,n): return [None if np.isnan(x) else round(float(x),n) for x in a]
ang=lambda c: rnd(series(ikh,ik,c,stitch=False)[0],2)
angles={'pelvis_tilt':ang('pelvis_tilt'),'hip_flexion':ang('hip_flexion_r'),'hip_adduction':ang('hip_adduction_r'),'knee_flexion':ang('knee_angle_r'),'ankle_dorsiflexion':ang('ankle_angle_r'),'subtalar':ang('subtalar_angle_r'),'lumbar_extension':ang('lumbar_extension'),'lumbar_bending':ang('lumbar_bending'),'lumbar_rotation':ang('lumbar_rotation')}
BW=mass*9.81
fy='ground_force_r_vy' if 'ground_force_r_vy' in gh else 'R_ground_force_vy'; fx=fy.replace('vy','vx')
grfn={'vertical':rnd(series(gh,grf,fy,1/BW,stitch=False)[0],3),'anteroposterior':rnd(series(gh,grf,fx,1/BW,stitch=False)[0],3)}
if ONESHOT:
    sv=lambda c: series(gh,grf,c,1/BW)[0]
    grfn.update({'left_vertical':rnd(sv('L_ground_force_vy'),3),'seat_vertical':rnd(sv('S_ground_force_vy'),3),'feet_vertical':rnd(sv('R_ground_force_vy')+sv('L_ground_force_vy'),3),'feet_anteroposterior':rnd(sv('R_ground_force_vx')+sv('L_ground_force_vx'),3)})
    angles.update({'hip_flexion_l':ang('hip_flexion_l'),'knee_flexion_l':ang('knee_angle_l'),'ankle_dorsiflexion_l':ang('ankle_angle_l')})
m_h,src_id=series(idh,idd,'hip_flexion_r_moment',1/mass); m_k,_=series(idh,idd,'knee_angle_r_moment',-1/mass); m_a,_=series(idh,idd,'ankle_angle_r_moment',1/mass)
mom={'hip_flexion_moment':rnd(m_h,3),'knee_extension_moment':rnd(m_k,3),'ankle_dorsiflexion_moment':rnd(m_a,3)}
if ONESHOT: mom.update({'hip_flexion_moment_l':rnd(series(idh,idd,'hip_flexion_l_moment',1/mass)[0],3),'knee_extension_moment_l':rnd(series(idh,idd,'knee_angle_l_moment',-1/mass)[0],3),'ankle_dorsiflexion_moment_l':rnd(series(idh,idd,'ankle_angle_l_moment',1/mass)[0],3)})
trunk_mom={k:rnd(series(idh,idd,c,1/mass)[0],3) for k,c in (('lumbar_extension_moment','lumbar_extension_moment'),('lumbar_bending_moment','lumbar_bending_moment'),('lumbar_rotation_moment','lumbar_rotation_moment'))}
musc={'glut_max':['glmax1','glmax2','glmax3'],'glut_med':['glmed1','glmed2','glmed3'],'iliopsoas':['iliacus','psoas'],'rect_fem':['recfem'],'vasti':['vasmed','vasint','vaslat'],
 'hamstrings':['semimem','semiten','bflh'],'bifemsh':['bfsh'],'gastroc':['gasmed','gaslat'],'soleus':['soleus'],'tib_ant':['tibant'],'tib_post':['tibpost'],'peroneals':['perlong','perbrev'],
 'add_mag':['addmagDist','addmagIsch','addmagMid','addmagProx'],'tfl':['tfl']}
act={}; src_cmc=None
for k,ms in musc.items():
    arrs=[]
    for m in ms:
        a,s=series(sh,st,f'/forceset/{m}_r/activation'); arrs.append(a); src_cmc=s
    act[k]=rnd(np.mean(arrs,axis=0),3)
# ---- phases
if trial=='walk':
    phases=[('IC','Initial contact','초기 접지',0,2),('LR','Loading response','하중 반응',2,12),('MSt','Mid stance','중간 입각',12,31),('TSt','Terminal stance','말기 입각',31,50),('PSw','Pre-swing','전 유각',50,62),('ISw','Initial swing','초기 유각',62,75),('MSw','Mid swing','중간 유각',75,87),('TSw','Terminal swing','말기 유각',87,100)]
    phase_note='Perry & Burnfield 8단계 (교과서 비율)'
elif trial=='sts':
    # Schenkman 1990 sit-to-stand phases, boundaries from this subject's own events (both legs averaged)
    from scipy.signal import butter, filtfilt
    tik=ik[:,0]; fs_ik=1/np.median(np.diff(tik)); b,a=butter(4,6/(fs_ik/2)); f6=lambda c: filtfilt(b,a,ik[:,ikh.index(c)])
    hipv=np.interp(tg,tik,np.gradient(0.5*(f6('hip_flexion_r')+f6('hip_flexion_l')),tik)); ankm=np.interp(tg,tik,0.5*(f6('ankle_angle_r')+f6('ankle_angle_l')))
    p_vy=np.interp(tg,tik,np.gradient(f6('pelvis_ty'),tik)); trk=np.interp(tg,tik,f6('pelvis_tilt')+f6('lumbar_extension'))   # trunk pitch in the lab (deg, negative = leaning forward)
    dfp=SOP+int(np.argmax(ankm[SOP:]))                                                    # momentum transfer ends at maximum ankle dorsiflexion
    pkv=dfp+int(np.argmin(hipv[dfp:])); hep=next((i for i in range(pkv,101) if hipv[i]>-10),None)   # extension ends when the hips stop extending (hip extension velocity < 10 deg/s)
    phases=[('FM','Flexion momentum','몸통 숙이기',0,SOP),('MT','Momentum transfer','엉덩이 떼기',SOP,dfp),('EX','Extension','펴서 일어서기',dfp,hep if hep and hep<=97 else 100)]+([('ST','Stabilization','선 자세 잡기',hep,100)] if hep and hep<=97 else [])   # this segment ends while the hips are still extending: no stabilization phase recorded
    phase_note=f'일어서기 4단계(Schenkman 1990)를 이 피험자의 사건으로 나눔: 몸통 숙이기는 엉덩이가 좌면에서 떨어질 때({SOP}%)까지, 엉덩이 떼기는 발목이 가장 많이 굽혀질 때({dfp}%, 양쪽 평균)까지, '+(f'펴서 일어서기는 고관절 펴기가 거의 멈출 때({hep}%, 각속도 10°/s 미만)까지, 그 뒤 선 자세 잡기' if hep and hep<=97 else f'펴서 일어서기는 그 뒤 끝까지. 데이터 제공자가 자른 구간이 고관절이 아직 {-hipv[-1]:.0f}°/s로 펴지는 때에 끝나므로 4단계(선 자세 잡기)는 이 자료에 없음')
    pelvis_vy_min=round(float(p_vy.min()),2); pelvis_vy_max=round(float(p_vy.max()),2)
    sts_kin={'trunk_pitch_deg':rnd(-trk,1),'pelvis_vy_m_s':rnd(p_vy,3),'pelvis_vy_max_m_s':pelvis_vy_max,'pelvis_vy_max_pct':int(np.argmax(p_vy)),'trunk_lean_max_deg':round(float(-trk.min()),1),'trunk_lean_max_pct':int(np.argmin(trk)),'ankle_df_max_pct':dfp,'hip_ext_end_pct':hep,'hip_ext_vel_peak_pct':pkv,'hip_ext_vel_peak_deg_s':round(float(-hipv.min()),0)}
elif trial=='sit':
    # Stand-to-sit phases of this card, cut at this subject's own events (both legs averaged): pelvis starts to descend, seat contact (force event, as in Kralj 1990), trunk at its deepest lean
    from scipy.signal import butter, filtfilt
    tik=ik[:,0]; fs_ik=1/np.median(np.diff(tik)); b,a=butter(4,6/(fs_ik/2)); f6=lambda c: filtfilt(b,a,ik[:,ikh.index(c)])
    p_vy=np.interp(tg,tik,np.gradient(f6('pelvis_ty'),tik)); trk=np.interp(tg,tik,f6('pelvis_tilt')+f6('lumbar_extension'))   # trunk pitch in the lab (deg, negative = leaning forward)
    kv=np.interp(tg,tik,np.gradient(0.5*(f6('knee_angle_r')+f6('knee_angle_l')),tik)); hav=np.interp(tg,tik,0.5*(f6('hip_flexion_r')+f6('hip_flexion_l'))); ankm=np.interp(tg,tik,0.5*(f6('ankle_angle_r')+f6('ankle_angle_l')))
    dsc=next(i for i in range(101) if p_vy[i]<-0.10); lean=int(np.argmin(trk)); seatv=np.array([x if x is not None else 0 for x in grfn['seat_vertical']]); load=next(i for i in range(SCP,101) if seatv[i]>0.9*seatv[-1])
    bk=max(load,lean)                                                                    # seat has taken over (90 % of the final seat force) and the trunk has passed its deepest lean
    phases=[('ST','Start / forward lean','시작 · 몸통 숙이기',0,dsc),('LO','Lowering','천천히 내려가기',dsc,SCP),('SL','Seat loading','의자에 체중 싣기',SCP,bk),('TU','Trunk upright','몸통 세우기',bk,100)]
    phase_note=f'앉기 4단계는 이 카드에서 정한 구분이며, 의자에 닿는 때처럼 힘이 바뀌는 사건으로 나누는 방식은 Kralj 1990을 따랐다: 시작은 골반이 0.1 m/s보다 빠르게 내려가기 시작할 때({dsc}%)까지, 천천히 내려가기는 엉덩이가 의자에 닿을 때({SCP}%)까지, 의자에 체중 싣기는 의자 반력이 마지막 값의 90 %에 이르고({load}%) 몸통이 가장 깊게 숙인 때({lean}%)도 지날 때({bk}%)까지, 그 뒤 몸통 세우기'
    pelvis_vy_min=round(float(p_vy.min()),2); pelvis_vy_max=round(float(p_vy.max()),2)
    sit_kin={'trunk_pitch_deg':rnd(-trk,1),'pelvis_vy_m_s':rnd(p_vy,3),'pelvis_vy_min_m_s':pelvis_vy_min,'pelvis_vy_min_pct':int(np.argmin(p_vy)),'pelvis_vy_at_contact_m_s':round(float(p_vy[SCP]),2),'descent_start_pct':dsc,'trunk_lean_max_deg':round(float(-trk.min()),1),'trunk_lean_max_pct':lean,'trunk_lean_start_deg':round(float(-trk[0]),1),'trunk_lean_end_deg':round(float(-trk[-1]),1),'hip_flex_max_pct':int(np.argmax(hav)),'ankle_df_max_pct':int(np.argmax(ankm)),'knee_flex_vel_peak_deg_s':round(float(kv.max()),0),'knee_flex_vel_peak_pct':int(np.argmax(kv)),'seat_90pct_loaded_pct':load}
elif trial in ('stairs','stairs2'):
    # McFadyen & Winter 1988 descent phases, boundaries from this subject's events and marker kinematics
    from scipy.signal import butter, filtfilt
    toP=int(round(stance)); wa=int(round((lTO[0]-HS1)/cyc*100)) if lTO else 10          # weight acceptance: until contralateral toe-off
    tik=ik[:,0]; fs_ik=1/np.median(np.diff(tik)); b,a=butter(4,6/(fs_ik/2))
    vy=np.gradient(filtfilt(b,a,ik[:,ikh.index('pelvis_ty')]),tik)                       # pelvis vertical velocity (m/s)
    p_vy=np.interp(tg,tik,vy); imax=wa+int(np.argmax(p_vy[wa:toP])); low=next(i for i in range(imax,toP) if p_vy[i]<-0.15)   # controlled lowering: after the pelvis has levelled off (vy max in stance), it starts to descend again (< -0.15 m/s)
    def trc(path):
        L=open(path).read().split('\n'); names=[x for x in L[3].split('\t') if x.strip()]; names=names[2:]
        rows=[l.split('\t') for l in L[6:] if l.strip()]; T=np.array([float(r[1]) for r in rows]); X=np.array([[float(x) if x.strip() else np.nan for x in r[2:2+3*len(names)]] for r in rows])/1000.0
        return names,T,X
    mk_names,mk_t,mk=trc(f'{SIM}/ExpData/motion_capture_{trial}.trc')
    def mkx(name,col): i=mk_names.index(name); return np.interp(tg,mk_t,mk[:,3*i+col])
    TOE={'stairs':('R_Toe_Tip','L_Toe_Tip'),'stairs2':('R_Toe1','L_Toe1')}[trial]; rtoe_x=mkx(TOE[0],0); ltoe_x=mkx(TOE[1],0)
    lp=next(i for i in range(toP,100) if rtoe_x[i]>ltoe_x[i])                             # foot placement: swing toe has passed the stance toe
    lhs=int(round((lHS[0]-HS1)/cyc*100)) if lHS else None
    phases=[('WA','Weight acceptance','체중 받기',0,wa),('FCN','Forward continuance','앞으로 옮기기',wa,low),('CL','Controlled lowering','천천히 내리기',low,toP),('LP','Leg pull-through','다리 당겨 넘기기',toP,lp),('FP','Foot placement','발 놓기',lp,100)]
    phase_note=f'계단 내려가기 위상(McFadyen & Winter 1988의 5단계)을 이 피험자의 사건으로 나눔: 체중 받기는 반대발 toe-off({wa}%)까지, 앞으로 옮기기는 골반이 수평으로 머문 뒤 다시 내려가기 시작하는 지점({low}%, 골반 수직 속도 −0.15 m/s)까지, 천천히 내리기는 toe-off({stance}%)까지(반대발은 {lhs}%에 아래 단에 닿아 {lhs}–{stance}%가 양발 지지), 다리 당겨 넘기기는 유각 발끝이 반대발 발끝을 앞질러 지나가는 지점({lp}%)까지, 그 뒤 발 놓기'
    pelvis_vy_min=round(float(p_vy.min()),2)
elif trial=='stairsup':
    # McFadyen & Winter 1988 ascent phases (weight acceptance -> pull-up -> forward continuance -> foot clearance -> foot placement);
    # boundaries from this subject's events, knee angle and toe-tip marker
    from scipy.signal import butter, filtfilt
    STE_UP=json.load(open(f'{HOME}/stairs_up/stairsup_events.json')); SGU=STE_UP['stairs']; LVU=STE_UP.get('cycle_levels',{'r_from':1,'r_to':3}); LA,LB=LVU['r_from'],LVU['r_to']
    toP=int(round(stance)); wa=int(round((lTO[0]-HS1)/cyc*100)) if lTO else 12          # weight acceptance: until contralateral toe-off
    tik=ik[:,0]; fs_ik=1/np.median(np.diff(tik)); b,a=butter(4,6/(fs_ik/2))
    vy=np.gradient(filtfilt(b,a,ik[:,ikh.index('pelvis_ty')]),tik); p_vy=np.interp(tg,tik,vy)   # pelvis vertical velocity (m/s)
    kf=np.array([x if x is not None else np.nan for x in angles['knee_flexion']]); kmin_st=float(np.nanmin(kf[wa:toP+1]))
    pu=next(i for i in range(wa,toP) if kf[i]-kmin_st<5)                                 # pull-up ends when the knee is within 5 deg of its stance minimum (extension done)
    def trc(path):
        L=open(path).read().split('\n'); names=[x for x in L[3].split('\t') if x.strip()]; names=names[2:]
        rows=[l.split('\t') for l in L[6:] if l.strip()]; T=np.array([float(r[1]) for r in rows]); X=np.array([[float(x) if x.strip() else np.nan for x in r[2:2+3*len(names)]] for r in rows])/1000.0
        return names,T,X
    mk_names,mk_t,mk=trc(f'{SIM}/ExpData/motion_capture_{trial}.trc')
    def mkx(name,col): i=mk_names.index(name); return np.interp(tg,mk_t,mk[:,3*i+col])
    rtoe_x=mkx('R_Toe_Tip',0); rtoe_y=mkx('R_Toe_Tip',1)
    def cross(k):                                                                           # swing index where the toe tip passes the nosing of step k, and its height above that tread
        i=next(i for i in range(toP,100) if rtoe_x[i]>SGU['nosing_x'][k]); f=(SGU['nosing_x'][k]-rtoe_x[i-1])/(rtoe_x[i]-rtoe_x[i-1])
        return i,round(100*float(rtoe_y[i-1]+f*(rtoe_y[i]-rtoe_y[i-1])-SGU['levels_y'][k]),1)
    fcl,clr_mid=cross(LA+1); _,clr_land=cross(LB)
    toe_clearance_cm={'intermediate_step':LA+1,'intermediate_cm':clr_mid,'landing_step':LB,'landing_cm':clr_land,'note':'발끝 마커(신발 앞끝)의 높이에서 단 윗면 높이를 뺀 값; 신발 밑창 두께는 빼지 않음'}
    lhs=int(round((lHS[0]-HS1)/cyc*100)) if lHS else None
    phases=[('WA','Weight acceptance','체중 받기',0,wa),('PU','Pull-up','몸 끌어올리기',wa,pu),('FCN','Forward continuance','앞으로 옮기기',pu,toP),('FCL','Foot clearance','발 들어 넘기기',toP,fcl),('FP','Foot placement','발 놓기',fcl,100)]
    phase_note=f'계단 오르기 위상(McFadyen & Winter 1988의 5단계)을 이 피험자의 사건으로 나눔: 체중 받기는 반대발 toe-off({wa}%)까지, 몸 끌어올리기는 무릎이 거의 다 펴질 때({pu}%, 입각기 최소 굴곡 {kmin_st:.0f}°에서 5° 이내)까지, 앞으로 옮기기는 toe-off({toP}%)까지, 발 들어 넘기기는 발끝이 중간 단({LA+1}단) 모서리를 지날 때({fcl}%)까지, 발 놓기는 다음 접지(100%)까지'
    pelvis_vy_min=round(float(p_vy.min()),2); pelvis_vy_max=round(float(p_vy.max()),2)
elif trial=='stairsup2':
    # McFadyen & Winter 1988 ascent phases for the Lencioni step-up trial (right foot: instrumented step 1 -> upper block, one riser; the body rises two
    # risers during the cycle because the left foot starts on the floor): boundaries from this subject's events, knee angle and the toe-1 marker
    from scipy.signal import butter, filtfilt
    STE_UP=json.load(open(f'{HOME}/stairs_lencioni/stairsup2_events.json')); SGU=STE_UP['stairs']; LVU=STE_UP['cycle_levels']; LA,LB=LVU['r_from'],LVU['r_to']
    toP=int(round(stance)); wa=int(round((lTO[0]-HS1)/cyc*100)) if lTO else 12          # weight acceptance: until the left foot leaves the floor
    tik=ik[:,0]; fs_ik=1/np.median(np.diff(tik)); b,a=butter(4,6/(fs_ik/2))
    vy=np.gradient(filtfilt(b,a,ik[:,ikh.index('pelvis_ty')]),tik); p_vy=np.interp(tg,tik,vy)   # pelvis vertical velocity (m/s)
    kf=np.array([x if x is not None else np.nan for x in angles['knee_flexion']]); kmin_st=float(np.nanmin(kf[wa:toP+1]))
    pu=next(i for i in range(wa,toP) if kf[i]-kmin_st<5)                                 # pull-up ends when the knee is within 5 deg of its stance minimum
    def trc(path):
        L=open(path).read().split('\n'); names=[x for x in L[3].split('\t') if x.strip()]; names=names[2:]
        rows=[l.split('\t') for l in L[6:] if l.strip()]; T=np.array([float(r[1]) for r in rows]); X=np.array([[float(x) if x.strip() else np.nan for x in r[2:2+3*len(names)]] for r in rows])/1000.0
        return names,T,X
    mk_names,mk_t,mk=trc(f'{SIM}/ExpData/motion_capture_{trial}.trc')
    def mkx(name,col): i=mk_names.index(name); return np.interp(tg,mk_t,mk[:,3*i+col])
    rtoe_x=mkx('R_Toe1',0); rtoe_y=mkx('R_Toe1',1)
    def cross(k):                                                                           # swing index where the toe marker passes the nosing of level k, and its height above that surface
        i=next(i for i in range(toP,100) if rtoe_x[i]>SGU['nosing_x'][k]); f=(SGU['nosing_x'][k]-rtoe_x[i-1])/(rtoe_x[i]-rtoe_x[i-1])
        return i,round(100*float(rtoe_y[i-1]+f*(rtoe_y[i]-rtoe_y[i-1])-SGU['levels_y'][k]),1)
    fcl,clr_land=cross(LB)
    toe_clearance_cm={'intermediate_step':None,'intermediate_cm':None,'landing_step':LB,'landing_cm':clr_land,'note':'발끝 마커(엄지발가락 끝)의 높이에서 윗단 윗면 높이를 뺀 값(발끝이 윗단 모서리를 지날 때); 신발 밑창 두께는 빼지 않음. 오른발은 한 단만 올라가므로 중간 단은 없음'}
    lhs=int(round((lHS[0]-HS1)/cyc*100)) if lHS else None
    phases=[('WA','Weight acceptance','체중 받기',0,wa),('PU','Pull-up','몸 끌어올리기',wa,pu),('FCN','Forward continuance','앞으로 옮기기',pu,toP),('FCL','Foot clearance','발 들어 넘기기',toP,fcl),('FP','Foot placement','발 놓기',fcl,100)]
    phase_note=f'계단 오르기 위상(McFadyen & Winter 1988의 5단계)을 이 피험자의 사건으로 나눔: 체중 받기는 반대발(왼발)이 바닥에서 떠날 때({wa}%)까지, 몸 끌어올리기는 무릎이 거의 다 펴질 때({pu}%, 입각기 최소 굴곡 {kmin_st:.0f}°에서 5° 이내)까지, 앞으로 옮기기는 toe-off({toP}%)까지(반대발은 {lhs}%에 윗단에 닿아 {lhs}–{toP}%가 양발 지지), 발 들어 넘기기는 발끝이 윗단 모서리를 지날 때({fcl}%)까지, 발 놓기는 윗단 접지(100%)까지'
    pelvis_vy_min=round(float(p_vy.min()),2); pelvis_vy_max=round(float(p_vy.max()),2)
else:
    kf=np.array([x if x is not None else -1 for x in angles['knee_flexion']]); rev=int(np.argmax(kf[:int(stance)]))   # stance reversal = max knee flexion in stance
    toP=int(round(stance)); lhs=int(round((lHS[0]-HS1)/cyc*100)) if lHS else toP+15; lto=int(round((lTO[0]-HS1)/cyc*100)) if lTO else 85
    phases=[('IC','Initial contact','초기 접지',0,2),('Abs','Absorption','흡수 (하중)',2,rev),('Prop','Propulsion','추진',rev,toP),('F1','Float 1 / initial swing','첫 공중기·초기 유각',toP,lhs),('MSw','Mid swing (contralateral stance)','중간 유각 (반대발 지지)',lhs,lto),('F2','Float 2 / terminal swing','둘째 공중기·말기 유각',lto,100)]
    phase_note=f'달리기 위상: 흡수→추진 전환은 입각기 무릎 굴곡 최대({rev}%), 추진 끝은 toe-off({stance}%), 첫 공중기는 반대발 접지({lhs}%)까지, 중간 유각은 반대발 지지기({lhs}–{lto}%), 둘째 공중기는 반대발 toe-off부터 접지까지 (Novacheck 1998 구분을 이 피험자 이벤트로 계산)'
phase_act={ab:{k:round(float(np.nanmean([x for x in v[a:b+1] if x is not None])),3) for k,v in act.items()} for ab,_,_,a,b in phases}
old=json.load(open(f'{HOME}/gait_card_data.json'))
# ---- quality
def q_of(h,d,cols): return {c:{'rms':round(float(np.sqrt(np.mean(d[:,h.index(c)]**2))),2),'max':round(float(np.abs(d[:,h.index(c)]).max()),2)} for c in cols if c in h}
ch,cd=read(f'{SIM}/CMC/{trial}/results/cmc_Actuation_force.sto'); rra_last={'sts':'results_rra_3/rra_sts_3','sit':'results_rra_3/rra_sit_3','walk':'results_rra_2/rra_walk_2','run':'results_rra_3/rra_run_3','stairs':'results_rra_3/rra_stairs_3','stairs2':'results_rra_3/rra_stairs2_3','stairsup':'results_rra_3/rra_stairsup_3','stairsup2':'results_rra_3/rra_stairsup2_3'}[trial]
rh,rd=read(f'{SIM}/RRA/{trial}/{rra_last}_Actuation_force.sto')
ph,pd_=read(f'{SIM}/CMC/{trial}/results/cmc_pErr.sto')
track={c:round(float(np.degrees(np.sqrt(np.mean(pd_[:,ph.index(c)]**2)))),2) for c in ph[1:] if not c.startswith('pelvis_t')}
reserves={c:round(float(np.abs(cd[:,ch.index(c)]).max()),2) for c in ch if c.endswith('_reserve')}
log={'sts':f'{SIM}/opensim_pipeline_sts.log','sit':f'{SIM}/opensim_pipeline_sit.log','walk':f'{SIM}/opensim_pipeline.log','run':f'{SIM}/opensim_pipeline_run.log','stairs':f'{SIM}/opensim_pipeline_stairs.log','stairs2':f'{SIM}/opensim_pipeline_stairs2.log','stairsup':f'{SIM}/opensim_pipeline_stairsup.log','stairsup2':f'{SIM}/opensim_pipeline_stairsup2.log'}[trial]
rms=[float(x) for x in re.findall(r'Frame \d+ \(t = [\d.]+\):\s+total squared error = [\d.e+-]+, marker error: RMS = ([\d.e+-]+)',open(log).read())]
ik_rms_cm=round(100*float(np.mean(rms)),2) if rms else None
if trial in ('stairs2','stairsup2'): ik_rms_cm=round(json.load(open(f'{HOME}/stairs_lencioni/scale_ik_summary_{trial}.json'))['ik_rms_cm_mean'],2)   # the log accumulates several Scale/IK runs; use the final run's summary
if trial=='sts': _I=json.load(open(f'{HOME}/sts/scale_ik_summary_sts.json')); ik_rms_cm=round(_I['ik_rms_cm_without_head'],2)   # head markers (weight 0.2) reported separately
if trial=='sit': _I=json.load(open(f'{HOME}/sit/ik_summary_sit.json')); ik_rms_cm=round(_I['ik_rms_cm_without_head'],2)
tx=ik[:,ikh.index('pelvis_tx')]; speed=(np.interp(HS2,ik[:,0],tx)-np.interp(HS1,ik[:,0],tx))/cyc
ty=ik[:,ikh.index('pelvis_ty')]; drop=float(np.interp(HS1,ik[:,0],ty)-np.interp(HS2,ik[:,0],ty)); adv=float(np.interp(HS2,ik[:,0],tx)-np.interp(HS1,ik[:,0],tx))
emg={'channels':{c:{k:d[k] for k in ('kor','muscles','r','lag_ms','onoff_agree','emg_peak_in_window','cmc_peak','cycle_emg','cycle_cmc','cycle_src')} for c,d in V['channels'].items()},
     'summary':V['summary'],'window_s':V['window'],'processing':{'sit':'band-pass 20–450 Hz(4차 Butterworth, 영위상) → 전파 정류 → low-pass 6 Hz → 앉기 구간의 최대값으로 정규화. 크기는 데이터셋의 최대 수의 수축(MVC) 값으로 나눈 %MVC로 따로 표시 (원시 신호 2000 Hz, 오른쪽 12채널: 전경골근·내외측광근·대퇴직근·대퇴이두근·반건양근·내외측 비복근·가자미근 내외측·장비골근·단비골근; 데이터셋에 대둔근·중둔근·체간 EMG는 없음)','sts':'band-pass 20–450 Hz(4차 Butterworth, 영위상) → 전파 정류 → low-pass 6 Hz → 일어서기 구간의 최대값으로 정규화. 크기는 데이터셋의 최대 수의 수축(MVC) 값으로 나눈 %MVC로 따로 표시 (원시 신호 2000 Hz, 오른쪽 12채널: 전경골근·내외측광근·대퇴직근·대퇴이두근·반건양근·내외측 비복근·가자미근 내외측·장비골근·단비골근; 데이터셋에 대둔근·중둔근·체간 EMG는 없음)','stairs2':'band-pass 20–350 Hz(4차 Butterworth, 영위상) → 전파 정류 → low-pass 6 Hz → 기록된 한 걸음(계단 내려가기) 구간의 최대값으로 정규화 (원시 신호 800 Hz, 오른쪽 8채널: 전경골근·가자미근·내측 비복근·장비골근·대퇴직근·내측광근·대퇴이두근·대둔근; 데이터셋에 체간 EMG는 없음)','stairsup2':'band-pass 20–350 Hz(4차 Butterworth, 영위상) → 전파 정류 → low-pass 6 Hz → 기록된 한 걸음(계단 오르기) 구간의 최대값으로 정규화 (원시 신호 800 Hz, 오른쪽 8채널: 전경골근·가자미근·내측 비복근·장비골근·대퇴직근·내측광근·대퇴이두근·대둔근; 데이터셋에 체간·중둔근 EMG는 없음)','stairs':'band-pass 20–400 Hz(4차 Butterworth, 영위상) → 전파 정류 → low-pass 6 Hz → 계단 내려가기 구간 최대값으로 정규화 (원시 신호 1000 Hz, 오른쪽 11채널 중 외복사근은 다리 모델에 없어 CMC와 비교하지 않음)','stairsup':'band-pass 20–400 Hz(4차 Butterworth, 영위상) → 전파 정류 → low-pass 6 Hz → 같은 시행의 계단 오르기 구간(걷기→오르기→걷기) 최대값으로 정규화 (원시 신호 1000 Hz, 오른쪽 11채널 중 외복사근은 다리 모델에 없어 CMC와 비교하지 않음)','walk':'band-pass 30–500 Hz(4차 Butterworth, 영위상) → 전파 정류 → low-pass 6 Hz → 시행 최대값으로 정규화 (.anc 원시 신호 2000 Hz)','run':'band-pass 30–450 Hz(4차 Butterworth, 영위상) → 전파 정류 → low-pass 6 Hz → 시행 최대값으로 정규화 (emg_raw.mat의 run_emg_raw, 1000 Hz)'}[trial]}
force_factor={'walk':1.0643,'run':1.0386}.get(trial) or round(json.load(open(f'{SIM}/CMC/{trial}/force_scaling.json'))['force_factor'],4)
STE=json.load(open(f'{HOME}/stairs/stairs_events.json')) if trial=='stairs' else json.load(open(f'{HOME}/stairs_up/stairsup_events.json')) if trial=='stairsup' else None
CYCLE_STEPS_KO={'stairs':'오른발 3단 접지 → 1단 접지 (왼발은 4단·2단)','stairsup':(lambda L: f"오른발 {L['r_from']}단 접지 → {L['r_to']}단 접지 (왼발은 {'·'.join(str(x)+'단' if x>0 else '바닥' for x in L['l'])})")(STE['cycle_levels']) if trial=='stairsup' else None}.get(trial)
STE2=json.load(open(f'{HOME}/stairs_lencioni/{trial}_events.json')) if trial in ('stairs2','stairsup2') else None
L2TXT={'stairs2':('오른발 1단(반력판) 접지 → 바닥 접지 (왼발은 2단 → 바닥)','오른발: 1단 아래 반력판 측정값(압력중심을 단 윗면으로 보정, 20 Hz 저역통과); 왼발: 측정 없음 → 전신 질량중심 가속도에서 재구성'),
       'stairsup2':('오른발 1단(반력판) 접지 → 윗단(2단) 접지 (왼발은 바닥 → 윗단)','오른발: 1단 아래 반력판 측정값(압력중심을 단 윗면으로 보정, 20 Hz 저역통과); 왼발: 측정 없음 → 전신 질량중심 가속도에서 재구성(바닥에서 밀어내는 구간과 윗단에 닿은 뒤)')}.get(trial)
sim={'tool':{'sit':'OpenSim 4.6 (Python API, 2026-12-27)','sts':'OpenSim 4.6 (Python API, 2026-12-27)','walk':'OpenSim 4.6 (Python API, 2026-12-09)','run':'OpenSim 4.6 (Python API, 2026-12-11)','stairs':'OpenSim 4.6 (Python API, 2026-12-12)','stairs2':'OpenSim 4.6 (Python API, 2026-12-13)','stairsup':'OpenSim 4.6 (Python API, 2026-12-14)','stairsup2':'OpenSim 4.6 (Python API, 2026-12-15)'}[trial],
     'pipeline':{'sit':f'Scale된 모델은 같은 사람의 일어서기 카드 것을 그대로 사용 → IK(요추·어깨·팔꿈치 자유, 손목만 고정) → 반력판 1개의 반력을 좌우 발로 분배 + 좌면 반력 재구성(역동역학) → RRA ×3 (질량 보정) → 근력 {force_factor}배 보정(Handsfield 2014, 실측 키 1.78 m) → 근육 값 개정(Lai 2017: 깊은 굽힘의 수동 장력 감소) → 좌면 반력을 골반·두 허벅지로 분배 → CMC → ID','sts':f'Scale(데이터셋 정적 시행 마커 39개, 분절 길이는 관절 중심 회귀식) → IK(요추·어깨·팔꿈치 자유, 손목만 고정) → 반력판 1개의 반력을 좌우 발로 분배 + 좌면 반력 재구성(역동역학) → RRA ×3 (질량 보정) → 근력 {force_factor}배 보정(Handsfield 2014, 실측 키 1.78 m) → 근육 값 개정(Lai 2017: 깊은 굽힘의 수동 장력 감소) → 좌면 반력을 골반·두 허벅지로 분배 → CMC → ID','walk':'Scale → IK → RRA ×2 (질량 보정) → 근력 1.06배 보정 → CMC → ID','run':'Scale → IK → RRA ×3 (질량 보정) → 근력 1.04배 보정 → CMC → ID','stairs':f'Scale(정적 시행 마커) → IK → RRA ×3 (질량 보정) → 근력 {force_factor}배 보정(Handsfield 2014, 추정 키 1.67 m) → CMC → ID','stairs2':f'Scale(데이터셋 기립 시행 마커 29개, 몸통·팔 포함) → IK(요추·어깨·팔꿈치 자유, 손목만 고정) → 왼발 반력 재구성(질량중심 가속도) → RRA ×3 (질량 보정) → 근력 {force_factor}배 보정(Handsfield 2014, 실측 키 1.74 m) → CMC → ID','stairsup':f'Scale(계단 내려가기 I과 같은 정적 시행, 재사용) → IK → RRA ×3 (질량 보정) → 근력 {force_factor}배 보정(Handsfield 2014, 추정 키 1.67 m) → CMC → ID','stairsup2':f'Scale(계단 내려가기 II와 같은 기립 시행 마커 29개, 재사용) → IK(요추·어깨·팔꿈치 자유, 손목만 고정) → 왼발 반력 재구성(질량중심 가속도) → RRA ×3 (질량 보정) → 근력 {force_factor}배 보정(Handsfield 2014, 실측 키 1.74 m) → CMC → ID'}[trial],
     'subject':{'sit':'Gait120 공개 데이터셋(Boo 등 2025, Sci Data) 피험자 S013 (남, 26세, 키 178 cm, 체중 80.6 kg; 일어서기 카드와 같은 사람) · 등받이 없는 49 cm 의자에 스스로 정한 속도로 앉기 시행 StandToSit Trial 04 (맨발, 두 발이 반력판 하나 위)','sts':'Gait120 공개 데이터셋(Boo 등 2025, Sci Data) 피험자 S013 (남, 26세, 키 178 cm, 체중 80.6 kg; 다른 카드들과 다른 사람) · 등받이 없는 49 cm 의자에서 스스로 정한 속도로 일어서기 시행 SitToStand Trial 04 (맨발, 두 발이 반력판 하나 위)','walk':'Rajagopal 2016 예제 피험자 (subject11, 자유 속도 보행 trial03)','run':'Rajagopal 2016 예제 달리기 피험자 (보행 카드와 다른 사람: 체중 73.4 kg·키 1.78 m, 트레드밀 달리기 약 3.8 m/s)','stairs':'Camargo 2021 공개 데이터셋 피험자 AB25 (걷기·달리기 카드와 다른 사람; 체중은 평지 보행 수직 반력에서 55.4 kg로 추정, 키는 정적 마커로 약 1.67 m 추정) · 계단 4번 (단 높이 18.3 cm, 디딤판 26.2 cm, 5단+상단 플랫폼) 내려가기 시행 Stair_4_R_01_05','stairs2':'Lencioni 2019 공개 데이터셋(Sci Data) 피험자 Subject22 (남, 32세, 키 174 cm, 체중 71 kg; 걷기·달리기·Camargo 계단 카드와 다른 사람) · 두 단 나무 계단(단 높이 18 cm, 첫 단 디딤판 38 cm, 반력판은 첫 단 아래 하나) 내려가기 시행 StepDown 49: 오른발이 첫 단(반력판)을 딛는 한 걸음','stairsup':'Camargo 2021 공개 데이터셋 피험자 AB25 (계단 내려가기 I 카드와 같은 사람, 걷기·달리기 카드와는 다른 사람; 체중은 평지 보행 수직 반력에서 55.4 kg로 추정, 키는 정적 마커로 약 1.67 m 추정) · 계단 4번 (단 높이 18.3 cm, 디딤판 26.2 cm, 5단+상단 플랫폼) 오르기 — 내려가기 I과 같은 시행 Stair_4_R_01_05의 앞부분(오르기 구간)','stairsup2':'Lencioni 2019 공개 데이터셋(Sci Data) 피험자 Subject22 (남, 32세, 키 174 cm, 체중 71 kg; 계단 내려가기 II 카드와 같은 사람, 걷기·달리기·Camargo 계단 카드와는 다른 사람) · 두 단 나무 계단(단 높이 18 cm, 첫 단 디딤판 38 cm, 반력판은 첫 단 아래 하나) 오르기 시행 StepUp 52: 오른발이 첫 단(반력판)을 딛고 윗단으로 올라서는 한 걸음'}[trial],
     'mass_kg':round(mass,1),'speed_m_s':round(float(speed),2),'cycle_advance_m':round(adv,3),'cycle_descent_m':round(drop,3),'pelvis_vy_min_m_s':(pelvis_vy_min if trial in ('sts','sit','stairs','stairs2','stairsup','stairsup2') else None),'pelvis_vy_max_m_s':(pelvis_vy_max if trial in ('sts','sit','stairsup','stairsup2') else None),'cycle_rise_m':(round(-drop,3) if trial in ('sts','stairsup','stairsup2') else None),'ik_marker_rms_cm':ik_rms_cm,'rra_residuals':q_of(rh,rd,['FX','FY','FZ','MX','MY','MZ']),'cmc_residuals':q_of(ch,cd,['FX','FY','FZ','MX','MY','MZ']),
     'cmc_reserve_max_Nm':dict(sorted(reserves.items(),key=lambda x:-x[1])[:6]),'cmc_tracking_max_rms_deg':round(max(track.values()),2),'cmc_window_s':[float(st[0,0]),float(st[-1,0])],
     'id_stitch_pct':int(np.argmax(src_id==1)),'cmc_stitch_pct':int(np.argmax(src_cmc==1))}
out={'trial':trial,'source':{'model_anatomy':'Rajagopal2016.osim (opensim-models repo, OpenSim 4.5 format)',
  'gait_trial':{'sit':'Boo et al. 2025 open dataset (Gait120, Sci Data, figshare 10.6084/m9.figshare.27677016, CC BY 4.0), subject S013, StandToSit Trial04 (same subject and scaled model as the sit-to-stand card); seat force and left/right foot split reconstructed; OpenSim 4.6 IK/RRA/CMC/ID run 2026-12-27','sts':'Boo et al. 2025 open dataset (Gait120, Sci Data, figshare 10.6084/m9.figshare.27677016, CC BY 4.0), subject S013, SitToStand Trial04; seat force and left/right foot split reconstructed; OpenSim 4.6 Scale/IK/RRA/CMC/ID run 2026-12-27','walk':'Rajagopal 2016 example subject (subject11 free-speed walking trial03), right leg cycle; OpenSim 4.6 Scale/IK/RRA/CMC/ID run 2026-12-09','stairs':'Camargo et al. 2021 open dataset (Mendeley Data, CC BY 4.0), subject AB25, Stair_4 (7-inch risers) trial Stair_4_R_01_05, right leg cycle step 3 -> step 1; OpenSim 4.6 Scale/IK/RRA/CMC/ID run 2026-12-12','run':'Rajagopal 2016 example running subject (different person from the walking card; treadmill running ~3.8 m/s), right leg cycle; OpenSim 4.6 Scale/IK/RRA/CMC/ID run 2026-12-11','stairs2':'Lencioni et al. 2019 open dataset (Sci Data 6:309; figshare collection 10.6084/m9.figshare.c.4494755, CC BY 4.0), Subject22, StepDown trial 49 (right foot on the instrumented first step), right leg cycle step 1 -> floor with measured trunk/arm markers (LAMB); left foot GRF reconstructed from whole-body COM acceleration; OpenSim 4.6 Scale/IK/RRA/CMC/ID run 2026-12-13','stairsup':'Camargo et al. 2021 open dataset (Mendeley Data, CC BY 4.0), subject AB25, Stair_4 (7-inch risers) trial Stair_4_R_01_05 ascent segment, right leg cycle step 3 -> step 5 (same subject, staircase and trial as the descent card); OpenSim 4.6 IK/RRA/CMC/ID run 2026-12-14, Scale reused from the descent card','stairsup2':'Lencioni et al. 2019 open dataset (Sci Data 6:309; figshare collection 10.6084/m9.figshare.c.4494755, CC BY 4.0), Subject22, StepUp trial 52 (right foot on the instrumented first step), right leg cycle step 1 -> upper block (one step up onto a two-step staircase; same subject and staircase as the descent II card) with measured trunk/arm markers (LAMB); left foot GRF reconstructed from whole-body COM acceleration; OpenSim 4.6 IK/RRA/CMC/ID run 2026-12-15, Scale reused from the descent II card'}[trial],
  'subject_mass_kg':round(mass,1),'cycle':{'HS':HS1,'TO':(None if TO is None else round(TO,4)),'HS_next':HS2,'duration_s':round(cyc,4),'stance_pct':stance,'contralateral_HS':[round(x,4) for x in lHS],'contralateral_TO':[round(x,4) for x in lTO]},'id_coverage_pct':100},
 'pct':pct.tolist(),'angles':angles,'grf_BW':grfn,'moments_Nm_per_kg':mom,'trunk_moments_Nm_per_kg':trunk_mom,'activation':act,'phase_activation':phase_act,
 'phases':[{'abbr':a,'name':n,'ko':k,'start':s,'end':e} for a,n,k,s,e in phases],'phase_note':phase_note,'stairs':(None if STE is None else {'geometry':STE['stairs'],'cycle_steps':CYCLE_STEPS_KO,'grf_used':STE['grf_used'],'donor_selfcheck':STE['donor_selfcheck'],'mass':STE['mass'],'contact_detection':STE['contact_detection'],'dataset':STE['dataset'],
'license':'CC BY 4.0',**({'direction':'ascent','pelvis_rise_m':STE['pelvis_rise_m'],'toe_clearance_cm':toe_clearance_cm,'marker_contact_calibration':STE['marker_contact_calibration'],'transform':STE['transform'],'marker_despike':STE.get('marker_despike')} if trial=='stairsup' else {})}) if trial not in ('stairs2','stairsup2') else {'geometry':STE2['stairs'],'cycle_steps':L2TXT[0],'grf_used':L2TXT[1],**({'direction':'ascent','pelvis_rise_m':STE2['pelvis_rise_m'],'toe_clearance_cm':toe_clearance_cm,'transform':STE2['transform']} if trial=='stairsup2' else {}),'left_grf_reconstruction':STE2['left_grf_reconstruction'],'cop_correction':STE2['cop_correction'],'mass':STE2['mass'],'height_m':STE2['height_m'],'subject':STE2['subject'],'contact_detection':STE2['contact_detection'],'authors_spatiotemporal':STE2['authors_spatiotemporal'],'static':STE2['static'],'dataset':'Lencioni T, Carpinella I, Rabuffetti M, Marzegan A, Ferrarin M. Sci Data 2019;6:309 (figshare collection 10.6084/m9.figshare.c.4494755)','license':'CC BY 4.0 (논문·데이터 기술), figshare 파일은 CC0 표기'},'rajagopal_muscles':old['rajagopal_muscles'],'emg':emg,'simulation':sim}
if ONESHOT:
    E0=json.load(open(f'{HOME}/emg/emg_{trial}_envelopes.json'))['channels']
    for c,d in out['emg']['channels'].items():
        if c in E0: d.update({k:E0[c][k] for k in ('peak_mvc_pct','rest_mvc_pct','cycle_mvc_pct','peak_pct') if k in E0[c]})
    out['emg']['mvc']={c:{'peak_mvc_pct':d['peak_mvc_pct'],'peak_pct':d['peak_pct'],'rest_mvc_pct':d['rest_mvc_pct'],'cycle_mvc_pct':d['cycle_mvc_pct']} for c,d in E0.items()}
    if trial=='sit': out['sit']={'seat_contact_s':SC_S,'seat_contact_pct':STS['seat_contact_pct'],'stool':STS['stool'],'subject':STS['subject'],'seat_reconstruction':STS['seat_reconstruction'],'mass':STS['mass'],'transform':STS['transform'],'t_source_start_s':STS['t_source_start_s'],'kinematics':sit_kin,'ik':_I,'dataset':STS['dataset'],'license':'CC BY 4.0'}
    else: out['sts']={'seat_off_s':SO_S,'seat_off_pct':STS['seat_off_pct'],'stool':STS['stool'],'subject':STS['subject'],'seat_reconstruction':STS['seat_reconstruction'],'mass':STS['mass'],'transform':STS['transform'],'t_source_start_s':STS['t_source_start_s'],'kinematics':sts_kin,'ik':_I,'dataset':STS['dataset'],'license':'CC BY 4.0'}
sop=f'{HOME}/trunk/so_{trial}.json'
if os.path.exists(sop):
    S=json.load(open(sop)); T=S['trunk']
    out['trunk_so']={'method':S['method'],'residuals':S['residuals'],'lumbar_reserve_Nm':S['lumbar_reserve_Nm'],'groups_ko':S['groups_ko'],
      'groups':{g:{side:{'cycle':v['cycle'],'peak':v['peak'],'peak_pct':v['peak_pct'],'n_fascicles':v['n_fascicles'],'sum_fmax':v['sum_fmax']} for side,v in sides.items()} for g,sides in T.items()},
      'leg_so_vs_cmc':S['leg_so_vs_cmc']}
json.dump(out,open(f'{HOME}/card_data_{trial}.json','w'),ensure_ascii=False)
print('mass',round(mass,1),'cycle',round(cyc,4),'stance%',stance,'TO',TO,'lHS',lHS,'lTO',lTO,'speed',round(float(speed),2),'IK rms cm',ik_rms_cm,'stitch id/cmc',sim['id_stitch_pct'],sim['cmc_stitch_pct'])
print('phases',[(a,s,e) for a,_,_,s,e in phases]); print('cmc residuals',sim['cmc_residuals']); print('reserves',sim['cmc_reserve_max_Nm'],'track max',sim['cmc_tracking_max_rms_deg'])
A=angles; M=mom
def pk(v,fn=max): vv=[(x,i) for i,x in enumerate(v) if x is not None]; return fn(vv)
print('knee flex max',pk(A['knee_flexion']),'hip flex max',pk(A['hip_flexion']),'ankle DF max',pk(A['ankle_dorsiflexion']),'PF max',pk(A['ankle_dorsiflexion'],min))
print('vGRF max',pk(grfn['vertical']),'PF moment max',pk(M['ankle_dorsiflexion_moment'],min),'knee ext moment max',pk(M['knee_extension_moment']),'hip flex mom max/min',pk(M['hip_flexion_moment']),pk(M['hip_flexion_moment'],min))
print('lumbar ext moment max/min',pk(trunk_mom['lumbar_extension_moment']),pk(trunk_mom['lumbar_extension_moment'],min))
print('act peaks',{k:pk(v) for k,v in act.items()})
