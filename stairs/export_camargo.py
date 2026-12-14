# -*- coding: utf-8 -*-
"""Export one stair-descent trial of the Camargo 2021 dataset (subject AB25, Stair_4 = 7-inch risers, CC BY 4.0) to OpenSim
inputs for the Rajagopal 2016 pipeline:
  ExpData/motion_capture_stairs.trc  markers (28, mm) in the archive world frame (x = descent direction, y up, z = subject's right)
  ExpData/static_stairs.trc          quiet-standing frames at the end of the trial (+ Harrington 2007 hip-joint-centre virtual markers)
  ExpData/grf_stairs.mot             per-foot ground reaction forces: right foot measured (plates in steps 3 and 1); left foot on the
                                     un-instrumented steps 4 and 2 reconstructed from the same subject's measured left-foot stance on an
                                     instrumented step (donor stance, time-normalised, COP re-expressed in the foot frame)
  stairs/stairs_events.json          gait events, cycle, window, stair geometry, transform, donor info, self-check, mass estimate
usage (data are untrusted downloads -> run with -I):  python3 -I stairs/export_camargo.py <stair_dir> [trial]"""
import sys, os, glob, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mcos_table as M
from scipy.signal import butter, filtfilt
import opensim as osim
DATA=sys.argv[1]; TRIAL=sys.argv[2] if len(sys.argv)>2 else 'Stair_4_R_01_05'
HOME='/home/user/gait-card'; OUT=f'{HOME}/rajagopal_sim/ExpData'; os.makedirs(OUT,exist_ok=True)
# ---------------- lab -> world transform (rotation -90 deg about y, then translation) ----------------
X0,Y0,Z0=-5.245,0.008,-0.680          # lab x of the stair centre line, lab y of the floor plate surface, lab z of the platform nosing
RISER,TREAD,NSTEP=0.1827,0.262,5        # measured: COP heights 0.008/0.190/0.553/0.918/1.104 -> (1.104-0.008)/6 ; plate spacing 0.524/2
def w_pts(P): P=np.asarray(P,float); return np.stack([Z0-P[...,2], P[...,1]-Y0, P[...,0]-X0],-1)
def w_vec(V): V=np.asarray(V,float); return np.stack([-V[...,2], V[...,1], V[...,0]],-1)
LEVEL=lambda k: RISER*k                 # k=0 floor ... 5 top step, 6 platform (world y)
NOSING=lambda k: TREAD*(6-k)            # world x of the front edge of level k (platform edge = 0)
def level_of_y(y_lab): return int(round((y_lab-Y0)/RISER))
# ---------------- readers ----------------
def tables(tr):
    d={k:M.read_table(f'{DATA}/{k}/{tr}.mat') for k in ('markers','fp','conditions')}
    return d
def marker_xyz(mk,name): return np.c_[mk[f'{name}_x'],mk[f'{name}_y'],mk[f'{name}_z']]/1000.0   # m, lab
NAMES=['R_ASIS','L_ASIS','R_PSIS','L_PSIS']+[f'{s}_{n}' for s in 'RL' for n in ('Thigh_Upper','Thigh_Front','Thigh_Rear','Knee_Lat','Shank_Upper','Shank_Front','Shank_Rear','Ankle_Lat','Heel','Toe_Lat','Toe_Med','Toe_Tip')]
# ---------------- force plates ----------------
def lp(x,fs,fc=20.0):
    b,a=butter(4,fc/(fs/2),'low'); return filtfilt(b,a,x,axis=0)
def plate_data(fp,p):
    """filtered force, moment about plate origin, origin, COP and free moment (lab frame)"""
    t=fp['Header']; fs=1/np.median(np.diff(t))
    F=np.c_[fp[f'FP{p}_vx'],fp[f'FP{p}_vy'],fp[f'FP{p}_vz']]; Mo=np.c_[fp[f'FP{p}_moment_x'],fp[f'FP{p}_moment_y'],fp[f'FP{p}_moment_z']]
    unl=fp[f'FP{p}_vy']<1; O=np.array([np.nanmedian(fp[f'FP{p}_p{c}'][unl]) for c in 'xyz'])   # plate origin (surface centre) = COP reported when unloaded
    F=lp(F,fs); Mo=lp(Mo,fs)
    Fy=np.where(F[:,1]>10,F[:,1],np.nan)
    P=np.c_[O[0]+Mo[:,2]/Fy, np.full(len(t),O[1]), O[2]-Mo[:,0]/Fy]      # COP on the plate surface
    Tf=Mo-np.cross(np.nan_to_num(P-O),F); Tf[:,0]=0; Tf[:,2]=0            # free moment: vertical component only
    on=F[:,1]>10
    F[~on]=0; Tf[~on]=0; P[~on]=O
    return t,F,P,Tf,O
def intervals(mask,t,min_dur=0.08,gap=0.05):
    idx=np.where(mask)[0]
    if len(idx)==0: return []
    brk=np.where(np.diff(idx)>gap*len(t)/(t[-1]-t[0]))[0]; out=[]
    for sgm in np.split(idx,brk+1):
        if t[sgm[-1]]-t[sgm[0]]>=min_dur: out.append((t[sgm[0]],t[sgm[-1]]))
    return out
def plate_stances(tr):
    T=tables(tr); fp=T['fp']['columns']; mk=T['markers']['columns']; tm=mk['Header']; out=[]
    for p in range(1,6):
        t,F,P,Tf,O=plate_data(fp,p)
        for a,b in intervals(F[:,1]>20,t):
            mid=(a+b)/2; i=np.searchsorted(tm,mid); cop=P[np.searchsorted(t,mid)]
            side=min('RL',key=lambda s: np.linalg.norm((marker_xyz(mk,f'{s}_Heel')[i]+marker_xyz(mk,f'{s}_Toe_Tip')[i])/2-cop))
            out.append({'plate':p,'side':side,'on':float(a),'off':float(b),'level':level_of_y(O[1]),'peak_Fy':float(F[:,1][(t>=a)&(t<=b)].max())})
    return out
# ---------------- marker-based foot contacts (calibrated on the instrumented stances: onset Toe_Lat speed<0.3 m/s (+0.001±0.006 s), offset Toe_Tip speed<0.5 m/s (-0.012±0.021 s)) ----------------
def speed(P,t): return np.linalg.norm(np.gradient(P,t,axis=0),axis=1)
def marker_contacts(mk,side,t0,t1):
    t=mk['Header']; toe=marker_xyz(mk,f'{side}_Toe_Tip'); tl=marker_xyz(mk,f'{side}_Toe_Lat'); heel=marker_xyz(mk,f'{side}_Heel')
    vt=speed(toe,t); vl=speed(tl,t); out=[]
    for a,b in intervals((vt<0.5)&(t>=t0)&(t<=t1),t,min_dur=0.25,gap=0.06):
        w=(t>=a-0.1)&(t<=a+0.15)&(vl<0.3); on=t[w][0] if w.any() else a
        off=b+0.012
        i=np.searchsorted(t,(on+off)/2); y=np.nanmedian(np.r_[heel[(t>=on)&(t<=off),1],toe[(t>=on)&(t<=off),1]])
        out.append({'side':side,'on':float(on),'off':float(off),'level':int(round((y-0.035-Y0)/RISER)),'src':'markers'})
    return out
# ---------------- donor GRF ----------------
def foot_frame(heel,toe):
    """per-frame foot axis (horizontal unit heel->toe) and lateral unit"""
    ax=toe-heel; ax[:,1]=0; L=np.linalg.norm(ax,axis=1,keepdims=True); ax=ax/L; lat=np.cross([0,1,0],ax); return ax,L[:,0],lat
def donor_stance(tr,plate,side,on,off):
    T=tables(tr); fp=T['fp']['columns']; mk=T['markers']['columns']; tm=mk['Header']
    t,F,P,Tf,O=plate_data(fp,plate); w=(t>=on)&(t<=off); tau=(t[w]-on)/(off-on)
    heel=np.array([np.interp(t[w],tm,marker_xyz(mk,f'{side}_Heel')[:,c]) for c in range(3)]).T; toe=np.array([np.interp(t[w],tm,marker_xyz(mk,f'{side}_Toe_Tip')[:,c]) for c in range(3)]).T
    ax,L,lat=foot_frame(heel,toe); d=P[w]-heel; d[:,1]=0
    u=np.einsum('ij,ij->i',d,ax)/L; v=np.einsum('ij,ij->i',d,lat)
    return {'tau':tau,'F':F[w],'Tf':Tf[w],'u':u,'v':v,'dur':off-on,'trial':tr,'plate':plate,'on':on,'off':off}
def apply_donor(D,mk,side,on,off,level,t_out):
    """reconstruct GRF of a stance (on,off) of `side` on step `level` on the time base t_out (lab frame)"""
    tm=mk['Header']; w=(t_out>=on)&(t_out<=off); tau=(t_out[w]-on)/(off-on)
    F=np.array([np.interp(tau,D['tau'],D['F'][:,c]) for c in range(3)]).T; Tf=np.array([np.interp(tau,D['tau'],D['Tf'][:,c]) for c in range(3)]).T
    u=np.interp(tau,D['tau'],D['u']); v=np.interp(tau,D['tau'],D['v'])
    heel=np.array([np.interp(t_out[w],tm,marker_xyz(mk,f'{side}_Heel')[:,c]) for c in range(3)]).T; toe=np.array([np.interp(t_out[w],tm,marker_xyz(mk,f'{side}_Toe_Tip')[:,c]) for c in range(3)]).T
    ax,L,lat=foot_frame(heel,toe); P=heel+ax*(u*L)[:,None]+lat*v[:,None]; P[:,1]=Y0+RISER*level
    return w,F,P,Tf
# ================================================================== main ==================================================================
T=tables(TRIAL); mk=T['markers']['columns']; tm=mk['Header']; fp=T['fp']['columns']; tf=fp['Header']
lab=np.array(T['conditions']['columns']['Label']); tl=T['conditions']['columns']['Header']
def seg(name): idx=np.where(lab==name)[0]; return float(tl[idx[0]]),float(tl[idx[-1]])
d0=seg('walk-stairdescent')[0]; d1=seg('stairdescent-walk')[1]
print(f'{TRIAL}: descent segment {d0:.3f}-{d1:.3f} s')
PS=[s for s in plate_stances(TRIAL) if s['on']>=d0-0.5 and s['off']<=d1+0.5]
for s in PS: print('  plate stance',s)
R3=[s for s in PS if s['side']=='R' and s['plate']==3][0]; R4=[s for s in PS if s['side']=='R' and s['plate']==4][0]
RFS1,RTO,RFS2=R3['on'],R3['off'],R4['on']; cyc=RFS2-RFS1
MC={s:marker_contacts(mk,s,d0-0.3,d1+0.3) for s in 'RL'}
for s in 'RL':
    for c in MC[s]: print('  marker contact',c)
# merge: plate times where available
def merged(side):
    out=[]
    for c in MC[side]:
        hit=[s for s in PS if s['side']==side and abs(s['on']-c['on'])<0.15]
        out.append({'side':side,'on':hit[0]['on'],'off':hit[0]['off'],'level':hit[0]['level'],'src':f"FP{hit[0]['plate']}",'plate':hit[0]['plate']} if hit else c)
    return out
ST={s:merged(s) for s in 'RL'}
T0,T1=RFS1-0.30,RFS2+0.25
print(f'cycle: RFS1 {RFS1:.3f} (FP3, step 3) -> RTO {RTO:.3f} -> RFS2 {RFS2:.3f} (FP4, step 1); duration {cyc:.3f} s, stance {100*(RTO-RFS1)/cyc:.1f} %; window {T0:.3f}-{T1:.3f}')
# ---------------- donor library: left stances on FP3 (step 3) in the left-leading trials; right stances on FP3 in the other right trials (self-check) ----------------
donors={'L':[],'R':[]}
for tr in sorted(glob.glob(f'{DATA}/fp/Stair_4_*_01_0?.mat')):
    tr=os.path.basename(tr)[:-4]
    if tr==TRIAL: continue
    c=M.read_table(f'{DATA}/conditions/{tr}.mat')['columns']; lb=np.array(c['Label']); tt=c['Header']; dd0=float(tt[np.where(lb=='walk-stairdescent')[0][0]])
    for s in plate_stances(tr):
        if s['plate']==3 and s['on']>dd0: donors[s['side']].append(donor_stance(tr,3,s['side'],s['on'],s['off']))
print('donor stances on step 3: L',[(d['trial'],round(d['dur'],3)) for d in donors['L']],' R',[(d['trial'],round(d['dur'],3)) for d in donors['R']])
def pick(side,dur): return min(donors[side],key=lambda d: abs(d['dur']-dur))
# ---------------- GRF file ----------------
tg=tf[(tf>=T0-0.05)&(tf<=T1+0.05)]
cols={}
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
            Fo[w]=F; Po[w]=P; To[w]=Tf; used.append({**s,'grf':'donor','donor':{'trial':D['trial'],'plate':D['plate'],'on':D['on'],'off':D['off'],'dur':round(D['dur'],3)}})
for u in used: print('  GRF',u)
# self-check of the donor method: rebuild the measured right stance on FP4 (step 1) from a right donor stance of another trial
chk={}
R4m=[s for s in ST['R'] if s.get('plate')==4][0]; mcR=[c for c in MC['R'] if abs(c['on']-R4m['on'])<0.15][0]
D=pick('R',mcR['off']-mcR['on']); t,F,P,Tf,O=plate_data(fp,4); tt=t[(t>=T0-0.05)&(t<=T1+0.05)]
w,Fd,Pd,Tfd=apply_donor(D,mk,'R',mcR['on'],mcR['off'],R4m['level'],tt)
wm=(t>=T0-0.05)&(t<=T1+0.05); Fm=F[wm]; Pm=P[wm]
both=(np.linalg.norm(Fm,axis=1)>20)
Fd_full=np.zeros_like(Fm); Fd_full[w]=Fd; Pd_full=np.array(Pm); Pd_full[w]=Pd
BW=55.44*9.81
chk={'donor':D['trial'],'target':'FP4 (step 1) right stance','marker_onset_minus_plate_onset_s':round(mcR['on']-R4m['on'],3),'marker_offset_minus_plate_offset_s':round(mcR['off']-R4m['off'],3),
     'rms_Fy_N':round(float(np.sqrt(np.mean((Fd_full[:,1]-Fm[:,1])**2))),1),'rms_Fy_pctBW':round(float(100*np.sqrt(np.mean((Fd_full[:,1]-Fm[:,1])**2))/BW),1),
     'rms_Fx_N':round(float(np.sqrt(np.mean((Fd_full[:,0]-Fm[:,0])**2))),1),'rms_Fz_N':round(float(np.sqrt(np.mean((Fd_full[:,2]-Fm[:,2])**2))),1),
     'peak_Fy_measured_N':round(float(Fm[:,1].max()),1),'peak_Fy_donor_N':round(float(Fd_full[:,1].max()),1),
     'cop_rms_cm_when_loaded':round(float(100*np.sqrt(np.mean(np.sum((Pd_full[both]-Pm[both])**2,axis=1)))),1),'impulse_ratio_donor_over_measured':round(float(Fd_full[:,1].sum()/Fm[:,1].sum()),3)}
print('donor self-check:',chk)
# write .mot (world frame)
tab=osim.TimeSeriesTable()
labels=[f'{s}_ground_force_{c}' for s in 'RL' for c in ('vx','vy','vz','px','py','pz')]+[f'{s}_ground_torque_{c}' for s in 'RL' for c in 'xyz']
tab.setColumnLabels(labels)
FRw,PRw,TRw,FLw,PLw,TLw=w_vec(Fr),w_pts(Pr),w_vec(Tr),w_vec(Fl),w_pts(Pl),w_vec(Tl)
for i,t in enumerate(tg):
    row=np.r_[FRw[i],PRw[i],FLw[i],PLw[i],TRw[i],TLw[i]]; tab.appendRow(float(t),osim.RowVector(row.tolist()))
tab.addTableMetaDataString('inDegrees','no'); osim.STOFileAdapter.write(tab,f'{OUT}/grf_stairs.mot'); print('grf_stairs.mot rows',tab.getNumRows())
# ---------------- TRC files ----------------
def write_trc(path,t,P,names):   # P: (n,m,3) world metres
    tb=osim.TimeSeriesTableVec3(); tb.setColumnLabels(names)
    for i in range(len(t)):
        row=osim.RowVectorVec3(len(names))
        for j in range(len(names)): row[j]=osim.Vec3(*(P[i,j]*1000).tolist())
        tb.appendRow(float(t[i]),row)
    rate=1/np.median(np.diff(t)); tb.addTableMetaDataString('DataRate',f'{rate:.0f}'); tb.addTableMetaDataString('Units','mm')
    osim.TRCFileAdapter.write(tb,path); print(os.path.basename(path),'frames',len(t),'markers',len(names))
Pall=np.stack([w_pts(marker_xyz(mk,n)) for n in NAMES],1)   # (n,28,3)
w=(tm>=T0)&(tm<=T1); assert not np.isnan(Pall[w]).any(), 'marker gaps in window'
write_trc(f'{OUT}/motion_capture_stairs.trc',tm[w],Pall[w],NAMES)
# static: last 0.1 s (idle after the descent) + Harrington 2007 hip joint centres
ws=tm>=tm[-1]-0.1; Ps=Pall[ws]
RA,LA,RP,LP=[Ps[:,NAMES.index(n)] for n in ('R_ASIS','L_ASIS','R_PSIS','L_PSIS')]
midA=(RA+LA)/2; midP=(RP+LP)/2; PW=np.linalg.norm(RA-LA,axis=1)*1000; PD=np.linalg.norm(midA-midP,axis=1)*1000
z=(RA-LA)/np.linalg.norm(RA-LA,axis=1,keepdims=True); xa=midA-midP; xa-= (xa*z).sum(1,keepdims=True)*z; xa/=np.linalg.norm(xa,axis=1,keepdims=True); ya=np.cross(z,xa)
hx=(-0.24*PD-9.9)/1000; hy=(-0.30*PW-10.9)/1000; hz=(0.33*PW+7.3)/1000
RH=midA+hx[:,None]*xa+hy[:,None]*ya+hz[:,None]*z; LH=midA+hx[:,None]*xa+hy[:,None]*ya-hz[:,None]*z
write_trc(f'{OUT}/static_stairs.trc',tm[ws],np.concatenate([Ps,RH[:,None],LH[:,None]],1),NAMES+['R_HJC','L_HJC'])
stat={'PW_mm':round(float(PW.mean()),1),'PD_mm':round(float(PD.mean()),1),'marker_std_mm_max':round(float(np.nanmax(Ps.std(0))*1000),1),'t':[float(tm[ws][0]),float(tm[ws][-1])],
      'heel_y_mm':round(float(Ps[:,NAMES.index('R_Heel'),1].mean()*1000),1),'asis_y_mm':round(float(midA[:,1].mean()*1000),1)}
print('static',stat)
# ---------------- mass from level-ground strides (mean total vertical GRF over full strides with both feet on plates) ----------------
mass=None
try:
    vals=[]
    for f in sorted(glob.glob(f'{DATA}/../levelground/fp/*.mat'))[:12]:
        tr=os.path.basename(f)[:-4]; fpl=M.read_table(f)['columns']; t=fpl['Header']; names=sorted({k.rsplit('_',1)[0] for k in fpl if k.endswith('_vy')})
        tot=sum(fpl[f'{n}_vy'] for n in names); g=M.read_table(f'{DATA}/../levelground/gcRight/{tr}.mat')['columns']; tg_=g['Header']; hs=g['HeelStrike']
        ev=[tg_[i] for i in range(1,len(hs)) if np.isfinite(hs[i]) and np.isfinite(hs[i-1]) and hs[i]<hs[i-1]-50]
        for a,b in zip(ev[:-1],ev[1:]):
            ww=(t>=a)&(t<b)
            if ww.sum()<100 or (tot[ww]<20).mean()>0.02: continue
            vals.append(float(tot[ww].mean()))
    mass={'kg':round(float(np.median(vals))/9.81,2),'n_strides':len(vals),'method':'median over level-ground strides of the stride-mean total vertical GRF / g','authors_model_kg':53.69}
except Exception as e: mass={'error':str(e)}
print('mass',mass)
# ---------------- events json ----------------
ev={'trial':TRIAL,'dataset':'Camargo et al. 2021 (Mendeley Data, CC BY 4.0), subject AB25, Stair_4 (7-inch risers), date folder 01_20_2019','descent_segment':[d0,d1],
    'RFS1':RFS1,'RFS2':RFS2,'r_TO':[RTO],'r_HS':[RFS1,RFS2],'cycle_s':cyc,'stance_pct':round(100*(RTO-RFS1)/cyc,1),
    'r_stances':ST['R'],'l_stances':ST['L'],'l_HS':[s['on'] for s in ST['L'] if T0-0.2<s['on']<T1+0.2],'l_TO':[s['off'] for s in ST['L'] if T0-0.2<s['off']<T1+0.2],
    'window':[T0,T1],'cmc_window':[round(RFS1-0.03,3),round(RFS2+0.05,3)],'grf_used':used,'donor_selfcheck':chk,'static':stat,'mass':mass,
    'transform':{'desc':'world = R_y(-90deg)·lab + offset: x_w = Z0 - z_lab, y_w = y_lab - Y0, z_w = x_lab - X0','X0':X0,'Y0':Y0,'Z0':Z0},
    'stairs':{'riser_m':RISER,'tread_m':TREAD,'n_steps':NSTEP,'levels_y':[round(LEVEL(k),4) for k in range(7)],'nosing_x':[round(NOSING(k),4) for k in range(7)],
              'platform_x':[-1.6,0.0],'floor_x_from':round(NOSING(1),4),'width_z':[-0.6,0.6],'instrumented_levels':{'FP1':6,'FP2':5,'FP3':3,'FP4':1,'FP5':0},
              'note':'levels from force-plate COP heights (0.008,0.190,0.553,0.918,1.104 m lab) -> riser 0.1827 m (nominal 7 in = 0.178); tread from plate spacing 0.524 m / 2; nosing of the top step from descent toe-tip positions'},
    'contact_detection':'instrumented stances: plate Fy>20 N; others: Toe_Tip speed<0.5 m/s (offset +0.012 s), onset refined with Toe_Lat speed<0.3 m/s (calibrated on 10 instrumented stances: onset +0.001±0.006 s, offset -0.012±0.021 s)'}
json.dump(ev,open(f'{HOME}/stairs/stairs_events.json','w'),indent=1,default=float)
print('events ->',f'{HOME}/stairs/stairs_events.json')
