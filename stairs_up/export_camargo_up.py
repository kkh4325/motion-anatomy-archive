# -*- coding: utf-8 -*-
"""Export the stair-ASCENT segment of a Camargo 2021 trial (subject AB25, Stair_4 = 7-inch risers, CC BY 4.0) to OpenSim inputs
for the Rajagopal 2016 pipeline (same subject, staircase, world frame and scaled model as the stair-descent card):
  ExpData/motion_capture_stairsup.trc  markers (28, mm) in the archive world frame (x = descent direction -> the subject climbs towards -x, y up)
  ExpData/grf_stairsup.mot             per-foot ground reaction forces: right foot measured on steps 1 and 3 (plates FP4, FP3); left foot
                                       measured on the floor (FP5) and reconstructed on the un-instrumented step 2 from the same subject's
                                       measured left-foot ascent stances on an instrumented step (donor stance, time-normalised, COP in the foot frame)
  stairs_up/stairsup_events.json       gait events, cycle (right foot step 1 -> step 3), window, geometry, donor info, self-check
usage (data are untrusted downloads -> run with -I):  python3 -I stairs_up/export_camargo_up.py <stair_dir> [trial]"""
import sys, os, glob, json, numpy as np
sys.path.insert(0, '/home/user/gait-card/stairs'); import mcos_table as M
from scipy.signal import butter, filtfilt
import opensim as osim
DATA=sys.argv[1]; TRIAL=sys.argv[2] if len(sys.argv)>2 else 'Stair_4_R_01_05'
HOME='/home/user/gait-card'; OUT=f'{HOME}/rajagopal_sim/ExpData'; os.makedirs(OUT,exist_ok=True)
DESC=json.load(open(f'{HOME}/stairs/stairs_events.json'))          # descent export of the same trial: transform, geometry, mass
X0,Y0,Z0=DESC['transform']['X0'],DESC['transform']['Y0'],DESC['transform']['Z0']
SG=DESC['stairs']; RISER,TREAD,NSTEP=SG['riser_m'],SG['tread_m'],SG['n_steps']
# world frame = descent world frame rotated 180 deg about y (x -> -x, z -> -z), so that the ascent also progresses toward +x like
# every other card (the Rajagopal pelvis_rotation coordinate is limited to +-90 deg, so IK cannot face the model toward -x)
def w_pts(P): P=np.asarray(P,float); return np.stack([P[...,2]-Z0, P[...,1]-Y0, X0-P[...,0]],-1)
def w_vec(V): V=np.asarray(V,float); return np.stack([V[...,2], V[...,1], -V[...,0]],-1)
def mirror_geom(G):
    G=dict(G); G['nosing_x']=[round(-x,3) for x in G['nosing_x']]; G['platform_x']=sorted(round(-x,3) for x in G['platform_x']); G['floor_x_to']=round(-G.pop('floor_x_from'),3)
    G['width_z']=sorted(round(-z,3) for z in G['width_z']); G['note']=G['note']+'; x mirrored for the ascent world frame (stairs rise toward +x)'; return G
def level_of_y(y_lab): return int(round((y_lab-Y0)/RISER))
DESPIKE={}
def despike_markers(mk,tr,thr_mm=20.0,k=7):
    """The raw marker tables contain one-to-three-frame spikes (e.g. both ASIS markers jump ~5 cm at 77.270/77.280/77.295 s and L_Thigh_Front ~6 cm at 77.600 s in
    Stair_4_R_01_05); left in, IK follows them and the pelvis residual moments explode (MZ up to 366 N·m before this fix). Frames whose residual from a k-frame
    running median exceeds thr_mm, plus one neighbour on each side, are replaced by linear interpolation of the good frames (two passes). Logged in DESPIKE[tr]."""
    from numpy.lib.stride_tricks import sliding_window_view as swv
    t=np.asarray(mk['Header'],float); names=sorted({c[:-2] for c in mk if c!='Header' and c[-2:] in ('_x','_y','_z')}); log={}
    for n in names:
        X=np.c_[mk[f'{n}_x'],mk[f'{n}_y'],mk[f'{n}_z']].astype(float); ok=~np.isnan(X).any(1)
        if ok.sum()<k+2: continue
        bad=np.zeros(len(t),bool)
        for _ in range(2):
            Xf=X.copy()
            for c in range(3): Xf[~ok,c]=np.interp(t[~ok],t[ok],X[ok,c])
            pad=np.pad(Xf,((k//2,k//2),(0,0)),mode='edge'); med=np.median(swv(pad,(k,),axis=0),axis=-1)
            b=(np.linalg.norm(Xf-med,axis=1)>thr_mm)&ok
            if not b.any(): break
            g=b.copy(); g[1:]|=b[:-1]; g[:-1]|=b[1:]; g&=ok; bad|=g; good=ok&~bad
            for c in range(3): X[bad,c]=np.interp(t[bad],t[good],X[good,c])
        if bad.any(): mk[f'{n}_x'],mk[f'{n}_y'],mk[f'{n}_z']=X[:,0],X[:,1],X[:,2]; log[n]=int(bad.sum())
    if log: DESPIKE.setdefault(tr,{}).update({'n_frames':int(sum(log.values())),'markers':log,'rule':f'running-median({k} frames) residual > {thr_mm:g} mm, +-1 frame, linear interpolation, 2 passes'})
    return mk
CLUSTERS=[('pelvis',['R_ASIS','L_ASIS','R_PSIS','L_PSIS'],30.0)]+[(f'{s}_{seg}',[f'{s}_{m}' for m in ms],thr) for s in 'RL' for seg,ms,thr in
          (('thigh',('Thigh_Upper','Thigh_Front','Thigh_Rear','Knee_Lat'),30.0),('shank',('Shank_Upper','Shank_Front','Shank_Rear','Ankle_Lat'),30.0),('foot',('Heel','Toe_Lat','Toe_Med','Toe_Tip'),35.0))]
def _kabsch(A,B):
    """rigid transform R,t with B ~ A@R.T + t (A,B: n x 3)"""
    ca,cb=A.mean(0),B.mean(0); H=(A-ca).T@(B-cb); U,S,Vt=np.linalg.svd(H); d=np.sign(np.linalg.det(Vt.T@U.T)); D=np.diag([1,1,d]); R=Vt.T@D@U.T; return R,cb-ca@R.T
def fix_clusters(mk,tr,thr_res=25.0):
    """Single bad markers inside a rigid cluster (pelvis, thighs, shanks, feet; 4 markers each), e.g. R_Thigh_Upper sitting 12 cm off for 70 ms at
    78.17-78.24 s in Stair_4_R_01_05. The reference geometry (cleanest frame of the trial) is fitted rigidly (Kabsch); the marker with the largest residual is
    dropped greedily while any residual exceeds thr_res (at least three kept) and dropped markers are rebuilt from the rigid fit of the remaining ones.
    Label swaps are handled before this by fix_thigh_labels. Logged in DESPIKE[tr]['cluster']."""
    t=np.asarray(mk['Header'],float); log={}
    for cname,names,thr in CLUSTERS:
        if not all(f'{n}_x' in mk for n in names): continue
        P=np.stack([np.c_[mk[f'{n}_x'],mk[f'{n}_y'],mk[f'{n}_z']].astype(float) for n in names],1)   # frames x 4 x 3, mm
        ok=~np.isnan(P).any(2); nF,nM=ok.shape
        pairs=[(i,j) for i in range(nM) for j in range(i+1,nM)]
        D=np.stack([np.linalg.norm(P[:,i]-P[:,j],axis=1) for i,j in pairs],1); ref=np.nanmedian(D,0)
        full=np.where(ok.all(1))[0]
        if len(full)<5: continue
        r0=full[np.argmin(np.abs(D[full]-ref).max(1))]; Q=P[r0].copy()
        bad=np.zeros((nF,nM),bool); rebuilt=0; nan_left=0
        def fit(idx,Pf):
            R,tt=_kabsch(Q[idx],Pf[idx]); res=np.linalg.norm(Q[idx]@R.T+tt-Pf[idx],axis=1); return R,tt,res
        for f in range(nF):
            idx=list(np.where(ok[f])[0])
            if len(idx)<3: continue
            _,_,res0=fit(idx,P[f])
            if res0.max()<=thr_res: continue      # clean frame
            good=list(idx)
            while len(good)>=3:
                _,_,res=fit(good,P[f])
                if res.max()<=thr_res: break
                w=good[int(np.argmax(res))]; good.remove(w); bad[f,w]=True
            if bad[f].any():
                if len(good)>=3:
                    R,tt,_=fit(good,P[f])
                    for i in np.where(bad[f])[0]: P[f,i]=Q[i]@R.T+tt; rebuilt+=1
                else:
                    for i in np.where(bad[f])[0]: P[f,i]=np.nan; nan_left+=1
        for i,n in enumerate(names):
            X=P[:,i]; g=~np.isnan(X).any(1)
            if (~g).any() and g.sum()>2:
                for c in range(3): X[~g,c]=np.interp(t[~g],t[g],X[g,c])
            mk[f'{n}_x'],mk[f'{n}_y'],mk[f'{n}_z']=X[:,0],X[:,1],X[:,2]
            if bad[:,i].any(): log[n]=int(bad[:,i].sum())
        if bad.any(): log[f'_{cname}']={'frames':int(bad.any(1).sum()),'rebuilt':rebuilt,'interpolated':nan_left}
    if log:
        DESPIKE.setdefault(tr,{}); DESPIKE[tr]['cluster']={'markers':{k:v for k,v in log.items() if not k.startswith('_')},'segments':{k[1:]:v for k,v in log.items() if k.startswith('_')},
            'rule':f'4-marker clusters: rigid fit (Kabsch) of the cleanest frame; markers with residual > {thr_res:g} mm dropped greedily (>=3 kept) and rebuilt from the rigid fit'}
    return mk
def fix_thigh_labels(mk,tr,min_ankle_mm=60.0):
    """Thigh_Front / Thigh_Rear are swapped in the raw labels for stretches of Stair_4_R_01_05 (left thigh: 5 frames at 77.655-77.680 s, and on and off through
    the walking part). A swap looks like a 180-degree spin of the thigh about its long axis, which neither a distance test nor a rigid fit can see, so the
    labels are decided anatomically: about the Thigh_Upper -> Knee_Lat axis the posterior marker (Rear) must lie on the side of the ankle marker whenever the
    knee is flexed enough for the ankle to leave the axis (perpendicular distance > min_ankle_mm). Frames where Front is nearer the ankle side than Rear are
    relabelled. Logged in DESPIKE[tr]['thigh_labels']."""
    t=np.asarray(mk['Header'],float); log={}
    for s in 'RL':
        names=[f'{s}_Thigh_Upper',f'{s}_Thigh_Front',f'{s}_Thigh_Rear',f'{s}_Knee_Lat',f'{s}_Ankle_Lat']
        if not all(f'{n}_x' in mk for n in names): continue
        U,F,Rr,K,A=[np.c_[mk[f'{n}_x'],mk[f'{n}_y'],mk[f'{n}_z']].astype(float) for n in names]
        a=K-U; a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9)
        def perp(X): v=X-U; return v-np.sum(v*a,1,keepdims=True)*a
        fp,rp,ap=perp(F),perp(Rr),perp(A); an=np.linalg.norm(ap,axis=1)
        unit=lambda V: V/np.maximum(np.linalg.norm(V,axis=1,keepdims=True),1e-9)
        cf=np.sum(unit(fp)*unit(ap),1); cr=np.sum(unit(rp)*unit(ap),1)
        ok=~(np.isnan(cf)|np.isnan(cr)|np.isnan(an)); sw=ok&(an>min_ankle_mm)&(cf>cr)
        if sw.any():
            for c in 'xyz': mk[f'{s}_Thigh_Front_{c}'],mk[f'{s}_Thigh_Rear_{c}']=np.where(sw,mk[f'{s}_Thigh_Rear_{c}'],mk[f'{s}_Thigh_Front_{c}']),np.where(sw,mk[f'{s}_Thigh_Front_{c}'],mk[f'{s}_Thigh_Rear_{c}'])
            idx=np.where(sw)[0]; runs=np.split(idx,np.where(np.diff(idx)>1)[0]+1)
            log[f'{s}_thigh']={'frames':int(sw.sum()),'undecided_frames':int((ok&(an<=min_ankle_mm)).sum()),'runs':[[round(float(t[r[0]]),3),round(float(t[r[-1]]),3)] for r in runs][:40]}
    if log: DESPIKE.setdefault(tr,{}); DESPIKE[tr]['thigh_labels']={**log,'rule':f'Front/Rear relabelled when Front lies nearer the ankle side of the Thigh_Upper->Knee_Lat axis than Rear (ankle > {min_ankle_mm:g} mm off the axis)'}
    return mk
def tables(tr):
    T={k:M.read_table(f'{DATA}/{k}/{tr}.mat') for k in ('markers','fp','conditions')}
    fix_thigh_labels(T['markers']['columns'],tr); despike_markers(T['markers']['columns'],tr); fix_clusters(T['markers']['columns'],tr); return T
def marker_xyz(mk,name): return np.c_[mk[f'{name}_x'],mk[f'{name}_y'],mk[f'{name}_z']]/1000.0
NAMES=['R_ASIS','L_ASIS','R_PSIS','L_PSIS']+[f'{s}_{n}' for s in 'RL' for n in ('Thigh_Upper','Thigh_Front','Thigh_Rear','Knee_Lat','Shank_Upper','Shank_Front','Shank_Rear','Ankle_Lat','Heel','Toe_Lat','Toe_Med','Toe_Tip')]
def lp(x,fs,fc=20.0):
    b,a=butter(4,fc/(fs/2),'low'); return filtfilt(b,a,x,axis=0)
def plate_data(fp,p):
    t=fp['Header']; fs=1/np.median(np.diff(t))
    F=np.c_[fp[f'FP{p}_vx'],fp[f'FP{p}_vy'],fp[f'FP{p}_vz']]; Mo=np.c_[fp[f'FP{p}_moment_x'],fp[f'FP{p}_moment_y'],fp[f'FP{p}_moment_z']]
    unl=fp[f'FP{p}_vy']<1; O=np.array([np.nanmedian(fp[f'FP{p}_p{c}'][unl]) for c in 'xyz'])
    F=lp(F,fs); Mo=lp(Mo,fs); Fy=np.where(F[:,1]>10,F[:,1],np.nan)
    P=np.c_[O[0]+Mo[:,2]/Fy, np.full(len(t),O[1]), O[2]-Mo[:,0]/Fy]
    Tf=Mo-np.cross(np.nan_to_num(P-O),F); Tf[:,0]=0; Tf[:,2]=0
    on=F[:,1]>10; F[~on]=0; Tf[~on]=0; P[~on]=O
    return t,F,P,Tf,O
def intervals(mask,t,min_dur=0.08,gap=0.05):
    idx=np.where(mask)[0]
    if len(idx)==0: return []
    brk=np.where(np.diff(idx)>gap*len(t)/(t[-1]-t[0]))[0]; out=[]
    for sgm in np.split(idx,brk+1):
        if t[sgm[-1]]-t[sgm[0]]>=min_dur: out.append((t[sgm[0]],t[sgm[-1]]))
    return out
def ascent_segment(tr):
    c=M.read_table(f'{DATA}/conditions/{tr}.mat')['columns']; lab=np.array(c['Label']); tl=c['Header']
    def seg(name): idx=np.where(lab==name)[0]; return float(tl[idx[0]]),float(tl[idx[-1]])
    return seg('walk-stairascent')[0], seg('stairascent-walk')[1]
def plate_stances(tr,a0,a1):
    T=tables(tr); fp=T['fp']['columns']; mk=T['markers']['columns']; tm=mk['Header']; out=[]
    for p in range(1,6):
        t,F,P,Tf,O=plate_data(fp,p)
        for a,b in intervals(F[:,1]>20,t):
            if b<a0-0.5 or a>a1+0.5: continue
            mid=(a+b)/2; i=np.searchsorted(tm,mid); cop=P[np.searchsorted(t,mid)]
            side=min('RL',key=lambda s: np.linalg.norm((marker_xyz(mk,f'{s}_Heel')[i]+marker_xyz(mk,f'{s}_Toe_Tip')[i])/2-cop))
            out.append({'plate':p,'side':side,'on':float(a),'off':float(b),'level':level_of_y(O[1]),'peak_Fy':float(F[:,1][(t>=a)&(t<=b)].max())})
    return out
def speed(P,t): return np.linalg.norm(np.gradient(P,t,axis=0),axis=1)
ON_FIX,OFF_FIX=0.0,0.012   # refined below from the instrumented ascent stances
def marker_contacts(mk,side,t0,t1,on_fix=None,off_fix=None):
    on_fix=ON_FIX if on_fix is None else on_fix; off_fix=OFF_FIX if off_fix is None else off_fix
    t=mk['Header']; toe=marker_xyz(mk,f'{side}_Toe_Tip'); tl=marker_xyz(mk,f'{side}_Toe_Lat'); heel=marker_xyz(mk,f'{side}_Heel')
    vt=speed(toe,t); vl=speed(tl,t); out=[]
    for a,b in intervals((vt<0.5)&(t>=t0)&(t<=t1),t,min_dur=0.25,gap=0.06):
        w=(t>=a-0.1)&(t<=a+0.15)&(vl<0.3); on=(t[w][0] if w.any() else a)+on_fix
        off=b+off_fix
        y=np.nanmedian(np.r_[heel[(t>=on)&(t<=off),1],toe[(t>=on)&(t<=off),1]])
        out.append({'side':side,'on':float(on),'off':float(off),'level':int(round((y-0.035-Y0)/RISER)),'src':'markers'})
    return out
def foot_frame(heel,toe):
    ax=toe-heel; ax[:,1]=0; L=np.linalg.norm(ax,axis=1,keepdims=True); ax=ax/L; lat=np.cross([0,1,0],ax); return ax,L[:,0],lat
def donor_stance(tr,plate,side,on,off):
    T=tables(tr); fp=T['fp']['columns']; mk=T['markers']['columns']; tm=mk['Header']
    t,F,P,Tf,O=plate_data(fp,plate); w=(t>=on)&(t<=off); tau=(t[w]-on)/(off-on)
    heel=np.array([np.interp(t[w],tm,marker_xyz(mk,f'{side}_Heel')[:,c]) for c in range(3)]).T; toe=np.array([np.interp(t[w],tm,marker_xyz(mk,f'{side}_Toe_Tip')[:,c]) for c in range(3)]).T
    ax,L,lat=foot_frame(heel,toe); d=P[w]-heel; d[:,1]=0
    u=np.einsum('ij,ij->i',d,ax)/L; v=np.einsum('ij,ij->i',d,lat)
    return {'tau':tau,'F':F[w],'Tf':Tf[w],'u':u,'v':v,'dur':off-on,'trial':tr,'plate':plate,'level':level_of_y(O[1]),'on':on,'off':off}
def apply_donor(D,mk,side,on,off,level,t_out):
    tm=mk['Header']; w=(t_out>=on)&(t_out<=off); tau=(t_out[w]-on)/(off-on)
    F=np.array([np.interp(tau,D['tau'],D['F'][:,c]) for c in range(3)]).T; Tf=np.array([np.interp(tau,D['tau'],D['Tf'][:,c]) for c in range(3)]).T
    u=np.interp(tau,D['tau'],D['u']); v=np.interp(tau,D['tau'],D['v'])
    heel=np.array([np.interp(t_out[w],tm,marker_xyz(mk,f'{side}_Heel')[:,c]) for c in range(3)]).T; toe=np.array([np.interp(t_out[w],tm,marker_xyz(mk,f'{side}_Toe_Tip')[:,c]) for c in range(3)]).T
    ax,L,lat=foot_frame(heel,toe); P=heel+ax*(u*L)[:,None]+lat*v[:,None]; P[:,1]=Y0+RISER*level
    return w,F,P,Tf
# ================================================================== calibrate marker contact detection on all instrumented ascent stances ==================================================================
cal=[]
ALL=sorted(os.path.basename(f)[:-4] for f in glob.glob(f'{DATA}/fp/Stair_4_*_01_0?.mat'))
SEGS={tr:ascent_segment(tr) for tr in ALL}
for tr in ALL:
    a0,a1=SEGS[tr]; mk=tables(tr)['markers']['columns']
    for s in plate_stances(tr,a0,a1):
        if s['level'] in (0,6): continue   # floor / platform stances are walking steps
        mc=[c for c in marker_contacts(mk,s['side'],a0-0.5,a1+0.5,0.0,0.0) if abs(c['on']-s['on'])<0.2]
        if mc: cal.append((mc[0]['on']-s['on'],mc[0]['off']-s['off'],mc[0]['level']==s['level']))
cal=np.array(cal,float)
ON_FIX=-float(np.mean(cal[:,0])); OFF_FIX=-float(np.mean(cal[:,1]))
CAL={'n':int(len(cal)),'onset_bias_s':round(-ON_FIX,4),'onset_sd_s':round(float(cal[:,0].std()),4),'offset_bias_s':round(-OFF_FIX,4),'offset_sd_s':round(float(cal[:,1].std()),4),'level_correct':round(float(cal[:,2].mean()),3),
     'note':'marker onset = first Toe_Lat speed<0.3 m/s near the Toe_Tip speed<0.5 m/s interval, offset = end of that interval; biases (marker - plate) measured on the instrumented stair stances of the ascent segments of all 10 Stair_4 trials and subtracted'}
print('marker contact calibration (ascent, instrumented stair stances):',CAL)
# ================================================================== main trial ==================================================================
T=tables(TRIAL); mk=T['markers']['columns']; tm=mk['Header']; fp=T['fp']['columns']; tf=fp['Header']
a0,a1=SEGS[TRIAL]; print(f'{TRIAL}: ascent segment {a0:.3f}-{a1:.3f} s')
PS=plate_stances(TRIAL,a0,a1)
for s in PS: print('  plate stance',s)
# cycle: right foot from the instrumented step LV_A to step LV_B (default 3 -> 5: a steady-state cycle fully on the stairs; 1 -> 3 would include the floor-to-stair transition step)
LV_A,LV_B=[int(x) for x in os.environ.get('ASCENT_CYCLE','3,5').split(',')]
RA=[s for s in PS if s['side']=='R' and s['level']==LV_A][0]; RB=[s for s in PS if s['side']=='R' and s['level']==LV_B][0]; R3=[s for s in PS if s['side']=='R' and s['plate']==3][0]
RFS1,RTO,RFS2=RA['on'],RA['off'],RB['on']; cyc=RFS2-RFS1
MC={s:marker_contacts(mk,s,a0-0.3,a1+0.3) for s in 'RL'}
for s in 'RL':
    for c in MC[s]: print('  marker contact',c)
def merged(side):
    out=[]
    for c in MC[side]:
        hit=[s for s in PS if s['side']==side and abs(s['on']-c['on'])<0.15]
        out.append({'side':side,'on':hit[0]['on'],'off':hit[0]['off'],'level':hit[0]['level'],'src':f"FP{hit[0]['plate']}",'plate':hit[0]['plate']} if hit else c)
    return out
ST={s:merged(s) for s in 'RL'}
T0,T1=RFS1-0.30,RFS2+0.25
print(f'cycle: RFS1 {RFS1:.3f} (FP{RA["plate"]}, step {LV_A}) -> RTO {RTO:.3f} -> RFS2 {RFS2:.3f} (FP{RB["plate"]}, step {LV_B}); duration {cyc:.3f} s, stance {100*(RTO-RFS1)/cyc:.1f} %; window {T0:.3f}-{T1:.3f}')
# ---------------- donor library: ascent stances on the instrumented steps 1 and 3 (FP4, FP3) of the other trials; left donors come from the left-leading trials ----------------
donors={'L':[],'R':[]}
for tr in ALL:
    if tr==TRIAL: continue
    b0,b1=SEGS[tr]
    for s in plate_stances(tr,b0,b1):
        if s['plate'] in (3,4): donors[s['side']].append(donor_stance(tr,s['plate'],s['side'],s['on'],s['off']))
print('donor stances (ascent, steps 1/3): L',[(d['trial'],d['level'],round(d['dur'],3)) for d in donors['L']],' R',[(d['trial'],d['level'],round(d['dur'],3)) for d in donors['R']])
def pick(side,dur): return min(donors[side],key=lambda d: abs(d['dur']-dur))
# ---------------- GRF file ----------------
tg=tf[(tf>=T0-0.05)&(tf<=T1+0.05)]
def zeros(): return np.zeros((len(tg),3))
Fr,Pr,Tr=zeros(),zeros()+np.array([X0,Y0,Z0]),zeros(); Fl,Pl,Tl=zeros(),zeros()+np.array([X0,Y0,Z0]),zeros()
used=[]
for side,(Fo,Po,To) in (('R',(Fr,Pr,Tr)),('L',(Fl,Pl,Tl))):
    for s in ST[side]:
        if s['off']<T0-0.05 or s['on']>T1+0.05: continue
        if s['src'].startswith('FP'):
            t,F,P,Tf,O=plate_data(fp,s['plate']); w=(tg>=s['on'])&(tg<=s['off']); src=np.searchsorted(t,tg[w])
            Fo[w]=F[src]; Po[w]=P[src]; To[w]=Tf[src]; used.append({**s,'grf':'measured'})
        else:
            D=pick(side,s['off']-s['on']); w,F,P,Tf=apply_donor(D,mk,side,s['on'],s['off'],s['level'],tg)
            Fo[w]=F; Po[w]=P; To[w]=Tf; used.append({**s,'grf':'donor','donor':{'trial':D['trial'],'plate':D['plate'],'level':D['level'],'on':D['on'],'off':D['off'],'dur':round(D['dur'],3)}})
for u in used: print('  GRF',u)
# self-check of the donor method: rebuild the measured right stance on FP3 (step 3) from a right donor stance of another trial
mcR=[c for c in MC['R'] if abs(c['on']-R3['on'])<0.2][0]
D=pick('R',mcR['off']-mcR['on']); t,F,P,Tf,O=plate_data(fp,3); c0,c1=mcR['on']-0.05,mcR['off']+0.05; tt=t[(t>=c0)&(t<=c1)]   # whole stance, not only the part inside the cycle window
w,Fd,Pd,Tfd=apply_donor(D,mk,'R',mcR['on'],mcR['off'],R3['level'],tt)
wm=(t>=c0)&(t<=c1); Fm=F[wm]; Pm=P[wm]
both=(np.linalg.norm(Fm,axis=1)>20)
Fd_full=np.zeros_like(Fm); Fd_full[w]=Fd; Pd_full=np.array(Pm); Pd_full[w]=Pd
BW=DESC['mass']['kg']*9.81
chk={'donor':D['trial'],'donor_level':D['level'],'target':'FP3 (step 3) right stance, whole stance','marker_onset_minus_plate_onset_s':round(mcR['on']-R3['on'],3),'marker_offset_minus_plate_offset_s':round(mcR['off']-R3['off'],3),
     'rms_Fy_N':round(float(np.sqrt(np.mean((Fd_full[:,1]-Fm[:,1])**2))),1),'rms_Fy_pctBW':round(float(100*np.sqrt(np.mean((Fd_full[:,1]-Fm[:,1])**2))/BW),1),
     'rms_Fx_N':round(float(np.sqrt(np.mean((Fd_full[:,0]-Fm[:,0])**2))),1),'rms_Fz_N':round(float(np.sqrt(np.mean((Fd_full[:,2]-Fm[:,2])**2))),1),
     'peak_Fy_measured_N':round(float(Fm[:,1].max()),1),'peak_Fy_donor_N':round(float(Fd_full[:,1].max()),1),
     'cop_rms_cm_when_loaded':round(float(100*np.sqrt(np.mean(np.sum((Pd_full[both]-Pm[both])**2,axis=1)))),1),'impulse_ratio_donor_over_measured':round(float(Fd_full[:,1].sum()/Fm[:,1].sum()),3)}
print('donor self-check:',chk)
tab=osim.TimeSeriesTable()
labels=[f'{s}_ground_force_{c}' for s in 'RL' for c in ('vx','vy','vz','px','py','pz')]+[f'{s}_ground_torque_{c}' for s in 'RL' for c in 'xyz']
tab.setColumnLabels(labels)
FRw,PRw,TRw,FLw,PLw,TLw=w_vec(Fr),w_pts(Pr),w_vec(Tr),w_vec(Fl),w_pts(Pl),w_vec(Tl)
for i,t_ in enumerate(tg):
    row=np.r_[FRw[i],PRw[i],FLw[i],PLw[i],TRw[i],TLw[i]]; tab.appendRow(float(t_),osim.RowVector(row.tolist()))
tab.addTableMetaDataString('inDegrees','no'); osim.STOFileAdapter.write(tab,f'{OUT}/grf_stairsup.mot'); print('grf_stairsup.mot rows',tab.getNumRows())
# ---------------- TRC ----------------
def write_trc(path,t,P,names):
    tb=osim.TimeSeriesTableVec3(); tb.setColumnLabels(names)
    for i in range(len(t)):
        row=osim.RowVectorVec3(len(names))
        for j in range(len(names)): row[j]=osim.Vec3(*(P[i,j]*1000).tolist())
        tb.appendRow(float(t[i]),row)
    rate=1/np.median(np.diff(t)); tb.addTableMetaDataString('DataRate',f'{rate:.0f}'); tb.addTableMetaDataString('Units','mm')
    osim.TRCFileAdapter.write(tb,path); print(os.path.basename(path),'frames',len(t),'markers',len(names))
Pall=np.stack([w_pts(marker_xyz(mk,n)) for n in NAMES],1)
w=(tm>=T0)&(tm<=T1); assert not np.isnan(Pall[w]).any(), 'marker gaps in window'
write_trc(f'{OUT}/motion_capture_stairsup.trc',tm[w],Pall[w],NAMES)
# pelvis rise over the cycle (world y of the ASIS midpoint)
midA=(Pall[:,NAMES.index('R_ASIS')]+Pall[:,NAMES.index('L_ASIS')])/2
rise=float(np.interp(RFS2,tm,midA[:,1])-np.interp(RFS1,tm,midA[:,1]))
ev={'trial':TRIAL,'dataset':DESC['dataset'],'direction':'ascent','ascent_segment':[a0,a1],
    'RFS1':RFS1,'RFS2':RFS2,'r_TO':[s['off'] for s in ST['R'] if T0-0.2<s['off']<T1+0.2],'r_HS':[s['on'] for s in ST['R'] if T0-0.2<s['on']<T1+0.2],'cycle_s':cyc,
    'cycle_levels':{'r_from':LV_A,'r_to':LV_B,'l':[s['level'] for s in ST['L'] if RFS1<s['on']<RFS2 or RFS1<s['off']<RFS2]},'stance_pct':round(100*(RTO-RFS1)/cyc,1),
    'r_stances':ST['R'],'l_stances':ST['L'],'l_HS':[s['on'] for s in ST['L'] if T0-0.2<s['on']<T1+0.2],'l_TO':[s['off'] for s in ST['L'] if T0-0.2<s['off']<T1+0.2],
    'window':[T0,T1],'cmc_window':[round(RFS1-0.03,3),round(RFS2+0.05,3)],'grf_used':used,'donor_selfcheck':chk,'marker_contact_calibration':CAL,
    'static':DESC['static'],'mass':DESC['mass'],'pelvis_rise_m':round(rise,3),'marker_despike':(lambda d: ({**d,'markers':{k:v for k,v in d.get('markers',{}).items() if k in NAMES},'n_frames':int(sum(v for k,v in d.get('markers',{}).items() if k in NAMES))} if d else d))(DESPIKE.get(TRIAL)),'marker_despike_all_trials':{k:v.get('n_frames',0) for k,v in DESPIKE.items()},
    'transform':{'desc':'world = R_y(+90deg)·lab + offset (descent frame rotated 180 deg about y): x_w = z_lab - Z0, y_w = y_lab - Y0, z_w = X0 - x_lab','X0':X0,'Y0':Y0,'Z0':Z0,'rot180_vs_descent':True},
    'stairs':{**mirror_geom(SG),'cycle_steps':f'right foot step {LV_A} (FP{RA["plate"]}, measured) -> step {LV_B} (FP{RB["plate"]}, measured); left foot '+', '.join(f"step {u['level']} ({u['grf']})" for u in used if u['side']=='L')},
    'contact_detection':f"instrumented stances: plate Fy>20 N; others: Toe_Tip speed<0.5 m/s interval, onset refined with Toe_Lat speed<0.3 m/s, biases removed (calibrated on {CAL['n']} instrumented ascent stances: onset {CAL['onset_bias_s']:+.3f}±{CAL['onset_sd_s']:.3f} s, offset {CAL['offset_bias_s']:+.3f}±{CAL['offset_sd_s']:.3f} s)"}
json.dump(ev,open(f'{HOME}/stairs_up/stairsup_events.json','w'),indent=1,default=float)
print('marker despike (frames replaced per trial):',{k:v.get('n_frames',0) for k,v in DESPIKE.items()}, DESPIKE.get(TRIAL,{}).get('markers'), 'thigh labels:',DESPIKE.get(TRIAL,{}).get('thigh_labels'))
print('events ->',f'{HOME}/stairs_up/stairsup_events.json'); print('pelvis rise over the cycle',round(rise,3),'m (two risers =',round(2*RISER,3),')')
