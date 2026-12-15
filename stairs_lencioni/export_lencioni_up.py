# -*- coding: utf-8 -*-
"""Export one StepUp (step ASCENT) trial of the Lencioni 2019 dataset (Sci Data 6:309, figshare CC BY 4.0) to OpenSim inputs for the
Rajagopal 2016 pipeline (trial key 'stairsup2'); ascent counterpart of export_lencioni.py (same staircase, same subject, opposite direction):
  ExpData/motion_capture_stairsup2.trc  29 LAMB markers in the archive world frame (x = progression = ascent direction, y up from the floor,
                                        z = subject's right), mm. The step-2 (upper block) nosing is x = 0, the steps rise toward +x (viewer dir = -1).
  ExpData/static_stairsup2.trc          the subject's standing trial (dataset StandingData) + Harrington 2007 hip-joint-centre markers
  ExpData/grf_stairsup2.mot             right foot measured on the instrumented first step (COP moved from the plate plane up to the 18 cm step
                                        surface); left foot columns provisional (zero) -> filled by reconstruct_left_grf_up.py after IK
  stairs_lencioni/stairsup2_events.json events (right foot strike on the plate -> right foot landing on the upper block), window, geometry, ...
usage (untrusted download -> run with -I): python3 -I stairs_lencioni/export_lencioni_up.py <dir with SubjectX.mat> <subject> <trial index>"""
import sys, os, json, numpy as np, scipy.io as sio
from scipy.signal import butter, filtfilt
import opensim as osim
D,SUBJ,K=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
HOME='/home/user/gait-card'; OUT=f'{HOME}/rajagopal_sim/ExpData'; os.makedirs(OUT,exist_ok=True)
RISER=0.18; TREAD1=0.38          # custom two-step staircase (paper Fig. 1b): steps 18 and 36 cm high, first step 38 cm deep
s=sio.loadmat(os.path.join(D,f'Subject{SUBJ}.mat'),squeeze_me=True,struct_as_record=False)['s']
raw=[str(x).strip()[1:] for x in np.asarray(s.MarkerVarName).ravel()][::3]
NAME={'RxCheec':'R_Cheek','LxCheec':'L_Cheek','C7':'C7','maxkif':'T_Kyph','RxShould':'R_Shoulder','LxShould':'L_Shoulder','RxElbow':'R_Elbow','LxElbow':'L_Elbow','RxWrist':'R_Wrist','LxWrist':'L_Wrist',
      'Psis':'PSIS_MX','RxAsis':'R_ASIS','LxAsis':'L_ASIS','RxThigh':'R_Thigh','LxThigh':'L_Thigh','RxLatCon':'R_Knee_Lat','LxLatCon':'L_Knee_Lat','RxFH':'R_FH','LxFH':'L_FH','RxShank':'R_Shank','LxShank':'L_Shank',
      'RxLatMal':'R_Ankle_Lat','LxLatMal':'L_Ankle_Lat','RxHeel':'R_Heel','LxHeel':'L_Heel','RxToe1':'R_Toe1','LxToe1':'L_Toe1','RxMeta5':'R_Meta5','LxMeta5':'L_Meta5'}
assert set(raw)==set(NAME), set(raw)^set(NAME)
NAMES=[NAME[r] for r in raw]
d=(s.Data if isinstance(s.Data,np.ndarray) else [s.Data])[K]; assert str(d.Task).strip()=='StepUp' and str(d.Foot).strip()=='RX'
fk,fg,fe=float(s.KinFreq),float(s.GrfFreq),float(s.EMGFreq); mass=float(s.BM); height=float(s.BH)/100
M=np.asarray(d.Marker,float).reshape(len(raw),3,-1).transpose(2,0,1)       # (N,29,3) m, lab frame (x: +progression for the ascent, y up, z: +right)
G=np.asarray(d.Grf,float); tk=float(d.TimeStampKin)+np.arange(M.shape[0])/fk; tg0=float(d.TimeStampGrf)+np.arange(G.shape[1])/fg
assert not np.isnan(M).any(), 'marker gaps'
F=G[0:3].T; Pp=G[3:6].T/1000.0; Tq=G[6:9].T                                   # N, m (COP in the plate plane), N m
assert abs(F[:,1]).mean()>abs(F[:,0]).mean() and abs(F[:,1]).mean()>abs(F[:,2]).mean(), 'vertical axis is not y'
def mk(n): return M[:,NAMES.index(n)]
assert (mk('PSIS_MX')[-1,0]-mk('PSIS_MX')[0,0])>0.3, 'progression is not +x'
# ---------------- lab -> world ----------------
Y0=float(np.median(Pp[:,1]))                                                   # plate plane = floor level
on=F[:,1]>150; Pc=Pp+RISER*np.c_[F[:,0]/np.where(F[:,1]>20,F[:,1],np.nan),np.zeros(len(F)),F[:,2]/np.where(F[:,1]>20,F[:,1],np.nan)]; Pc[:,1]=Y0+RISER   # COP on the step surface
nose1_lab=float(np.nanmin(Pc[on,0]))-0.01                                      # front edge of the first step (faces the floor, -x_lab): rearmost loaded COP
toe_l0=float(np.median(mk('L_Toe1')[:3,0])); nose2_lab=nose1_lab+TREAD1
try:   # same staircase as the descent export: compare the step-1 nosing found here with the descent's (lab x) and keep the descent value when they agree
    _D=json.load(open(f'{HOME}/stairs_lencioni/stairs2_events.json')); _n1d=_D['transform']['X0']-_D['stairs']['nosing_x'][1]
    print(f'  step-1 nosing x_lab: this trial {nose1_lab:.3f} vs descent export {_n1d:.3f} (diff {100*(nose1_lab-_n1d):.1f} cm)')
    nose1_cop=nose1_lab
    if abs(nose1_lab-_n1d)<0.10: nose1_lab=_n1d; nose2_lab=nose1_lab+TREAD1; print('  -> using the descent value (same session, same staircase; the ascent COP never reaches the rear of the tread, so its own estimate is only an upper bound)')
except FileNotFoundError: pass
X0=nose2_lab; Z0=float(np.mean(mk('PSIS_MX')[:,2]))
def w_pts(P): P=np.asarray(P,float); return np.stack([P[...,0]-X0,P[...,1]-Y0,P[...,2]-Z0],-1)
def w_vec(V): V=np.asarray(V,float); return np.stack([V[...,0],V[...,1],V[...,2]],-1)
print(f'Subject{SUBJ} trial {K}: {M.shape[0]} frames @ {fk:.0f} Hz ({tk[0]:.3f}-{tk[-1]:.3f} s), GRF {G.shape[1]} @ {fg:.0f} Hz, mass {mass} kg, height {height} m')
print(f'  floor y_lab {Y0:.3f}; step-1 nosing x_lab {nose1_lab:.3f} (right heel marker on step 1 at {np.median(mk("R_Heel")[20:60,0]):.3f}, toe-1 {np.median(mk("R_Toe1")[20:60,0]):.3f}); step-2 nosing {nose2_lab:.3f} (left heel marker at the end {np.median(mk("L_Heel")[-20:,0]):.3f}, left toe-1 at start {toe_l0:.3f}); Z0 {Z0:.3f}')
# ---------------- events from plate and markers ----------------
Fv=F[:,1]; loaded=np.where(Fv>20)[0]; RFS1=float(max(tk[0],tg0[loaded[0]])) if loaded[0]>0 else float(tk[0]); RTO=float(tg0[loaded[-1]]+1/fg)
def speed(P): return np.linalg.norm(np.gradient(P,tk,axis=0),axis=1)
def landing(side):   # landing on the upper block: the first of heel / toe-1 marker to settle within 12 mm of its final plateau while slow
    out=[]
    for nm in ('Heel','Toe1'):
        h=mk(f'{side}_{nm}')[:,1]; v=speed(mk(f'{side}_{nm}')); plat=np.median(h[-20:]); ok=(np.abs(h-plat)<0.012)&(v<0.6)
        i=np.where(ok)[0]; i=i[i>len(h)//3]; out.append(float(tk[i[0]]))
    return min(out)
def liftoff(side,ref):   # toe-1 marker moves > 20 mm away from its resting position on the step (ref = frame slice of the rest)
    P=mk(f'{side}_Toe1'); plat=np.median(P[ref],axis=0); dd=np.linalg.norm(P-plat,axis=1); i=np.where((dd>0.02)&(np.arange(len(dd))>ref.stop))[0]; return float(tk[i[0]])
LTO=liftoff('L',slice(0,3)); LHS=landing('L'); RFS2=landing('R'); RTO_mk=liftoff('R',slice(20,60))
assert LTO<LHS<RFS2 and RTO<RFS2, (LTO,LHS,RTO,RFS2)
cyc=RFS2-RFS1
print(f'  events: RFS1 {RFS1:.3f} (plate, data start {tk[0]:.3f}) | L_TO floor {LTO:.3f} ({100*(LTO-RFS1)/cyc:.1f}%) | L_HS upper block {LHS:.3f} ({100*(LHS-RFS1)/cyc:.1f}%) | R_TO {RTO:.3f} ({100*(RTO-RFS1)/cyc:.1f}%, marker {RTO_mk:.3f}) | RFS2 upper block (markers) {RFS2:.3f} ({100*(RFS2-RFS1)/(tk[-1]-RFS1):.1f}% of the data) ; cycle {cyc:.3f} s, data end {tk[-1]:.3f} (+{tk[-1]-RFS2:.3f} s padding)')
# ---------------- GRF file (right measured, left provisional zero) ----------------
tg=np.arange(tk[0],tk[-1]+1e-9,1/fg)
b,a=butter(4,20/(fg/2),'low')
def onbase(x,t_src): return np.array([np.interp(tg,t_src,x[:,c],left=0,right=0) for c in range(x.shape[1])]).T
Fr=onbase(F,tg0); Fr=filtfilt(b,a,Fr,axis=0); Fr[(tg<tg0[0])|(tg>RTO)]=0; Fr[Fr[:,1]<0]=0
Pr=onbase(np.nan_to_num(Pc,nan=np.nan),tg0); Pr[:,1]=Y0+RISER
bad=~(Fr[:,1]>20); 
for c in (0,2): Pr[bad,c]=np.nanmedian(Pc[on,c])
Pr[:,0]=np.where(bad,Pr[:,0],np.interp(tg,tg0[F[:,1]>20],Pc[F[:,1]>20,0])); Pr[:,2]=np.where(bad,Pr[:,2],np.interp(tg,tg0[F[:,1]>20],Pc[F[:,1]>20,2]))
Tr=onbase(Tq,tg0); Tr[:,0]=0; Tr[:,2]=0; Tr[bad]=0
Fl=np.zeros_like(Fr); Pl=np.zeros_like(Pr)+np.array([nose1_lab-0.3,Y0,Z0]); Tl=np.zeros_like(Tr)
def write_mot(path,Fr,Pr,Tr,Fl,Pl,Tl):
    tab=osim.TimeSeriesTable(); tab.setColumnLabels([f'{s_}_ground_force_{c}' for s_ in 'RL' for c in ('vx','vy','vz','px','py','pz')]+[f'{s_}_ground_torque_{c}' for s_ in 'RL' for c in 'xyz'])
    FRw,PRw,TRw,FLw,PLw,TLw=w_vec(Fr),w_pts(Pr),w_vec(Tr),w_vec(Fl),w_pts(Pl),w_vec(Tl)
    for i,t in enumerate(tg): tab.appendRow(float(t),osim.RowVector(np.r_[FRw[i],PRw[i],FLw[i],PLw[i],TRw[i],TLw[i]].tolist()))
    tab.addTableMetaDataString('inDegrees','no'); osim.STOFileAdapter.write(tab,path); print(os.path.basename(path),'rows',tab.getNumRows())
write_mot(f'{OUT}/grf_stairsup2.mot',Fr,Pr,Tr,Fl,Pl,Tl)
print(f'  right GRF: peak Fy {Fr[:,1].max():.0f} N = {Fr[:,1].max()/(mass*9.81):.2f} BW at {100*(tg[np.argmax(Fr[:,1])]-RFS1)/cyc:.0f}%; COP x_lab range (loaded) {np.nanmin(Pc[on,0]):.3f}..{np.nanmax(Pc[on,0]):.3f}, plate-plane {Pp[on,0].min():.3f}..{Pp[on,0].max():.3f}; free moment max {np.abs(Tr[:,1]).max():.1f} N m')
# ---------------- TRC files ----------------
def write_trc(path,t,P,names):
    tb=osim.TimeSeriesTableVec3(); tb.setColumnLabels(names)
    for i in range(len(t)):
        row=osim.RowVectorVec3(len(names))
        for j in range(len(names)): row[j]=osim.Vec3(*(P[i,j]*1000).tolist())
        tb.appendRow(float(t[i]),row)
    tb.addTableMetaDataString('DataRate',f'{1/np.median(np.diff(t)):.0f}'); tb.addTableMetaDataString('Units','mm'); osim.TRCFileAdapter.write(tb,path); print(os.path.basename(path),'frames',len(t),'markers',len(names))
Pw=w_pts(M); write_trc(f'{OUT}/motion_capture_stairsup2.trc',tk,Pw,NAMES)
SD=w_pts(np.asarray(s.StandingData.Marker,float).reshape(len(raw),3))
# yaw the standing trial about the pelvis centre so that it faces +x like the ascent (and the model's default pose)
_ma=(SD[NAMES.index('R_ASIS')]+SD[NAMES.index('L_ASIS')])/2; _f=_ma-SD[NAMES.index('PSIS_MX')]; _th=np.arctan2(_f[2],_f[0]); _c,_s=np.cos(-_th),np.sin(-_th)
_R=np.array([[_c,0,_s],[0,1,0],[-_s,0,_c]]); SD=(SD-_ma)@_R.T+np.array([0,_ma[1],0]); print(f'  standing trial yawed by {np.degrees(-_th):.0f} deg to face +x')
RA,LA,PS=SD[NAMES.index('R_ASIS')],SD[NAMES.index('L_ASIS')],SD[NAMES.index('PSIS_MX')]
midA=(RA+LA)/2; PW=np.linalg.norm(RA-LA)*1000; PD=np.linalg.norm(midA-PS)*1000
z=(RA-LA)/np.linalg.norm(RA-LA); xa=midA-PS; xa-=np.dot(xa,z)*z; xa/=np.linalg.norm(xa); ya=np.cross(z,xa)
hx=(-0.24*PD-9.9)/1000; hy=(-0.30*PW-10.9)/1000; hz=(0.33*PW+7.3)/1000
RH=midA+hx*xa+hy*ya+hz*z; LH=midA+hx*xa+hy*ya-hz*z
ts=np.arange(0,0.1,1/fk); Ps=np.repeat(np.concatenate([SD,RH[None],LH[None]],0)[None],len(ts),0)
write_trc(f'{OUT}/static_stairsup2.trc',ts,Ps,NAMES+['R_HJC','L_HJC'])
def dist(a,b_): return float(np.linalg.norm(SD[NAMES.index(a)]-SD[NAMES.index(b_)]))
anth={'PW_mm':round(PW,1),'PD_mm':round(PD,1),'shoulder_width_m':round(dist('R_Shoulder','L_Shoulder'),3),'upper_arm_r_m':round(dist('R_Shoulder','R_Elbow'),3),'forearm_r_m':round(dist('R_Elbow','R_Wrist'),3),
      'thigh_r_m_asis_knee':round(dist('R_ASIS','R_Knee_Lat'),3),'shank_r_m':round(dist('R_Knee_Lat','R_Ankle_Lat'),3),'foot_r_m_heel_toe1':round(dist('R_Heel','R_Toe1'),3),'trunk_m_c7_psis':round(dist('C7','PSIS_MX'),3),
      'c7_height_m':round(float(SD[NAMES.index('C7'),1]),3),'heel_marker_height_m':round(float(SD[NAMES.index('R_Heel'),1]),3)}
print('  standing anthropometrics',anth)
# ---------------- events json ----------------
ang=np.asarray(d.Ang,float); angn=[str(x).strip() for x in np.asarray(s.AngVarName).ravel()]
ev={'trial':f'Subject{SUBJ}_StepUp_{K}','dataset':'Lencioni et al. 2019, Sci Data 6:309 (figshare collection 10.6084/m9.figshare.c.4494755, CC BY 4.0 / CC0 files)','subject':{'id':SUBJ,'age':int(s.Age),'sex':str(s.Gender).strip(),'height_m':height,'mass_kg':mass,'emg_side':str(s.EMGSide).strip(),'plate_foot':str(d.Foot).strip()},
    'rates':{'kin_hz':fk,'grf_hz':fg,'emg_hz':fe},'authors_spatiotemporal':{'speed_m_s':float(d.speed),'stride_m':float(d.strideLength),'step_width_m':float(d.stepWidth),'cadence':float(d.cadence),'t_end_authors':float(tk[-1]+1/fk)},
    'RFS1':RFS1,'RFS2':RFS2,'r_TO':[RTO],'r_HS':[RFS1,RFS2],'l_TO':[LTO],'l_HS':[LHS],'cycle_s':cyc,'stance_pct':round(100*(RTO-RFS1)/cyc,1),
    'r_stances':[{'side':'R','on':RFS1,'off':RTO,'level':1,'src':'plate','grf':'measured'},{'side':'R','on':RFS2,'off':None,'level':2,'src':'markers','grf':'none (after cycle end)'}],
    'l_stances':[{'side':'L','on':None,'off':LTO,'level':0,'src':'markers','grf':'reconstructed'},{'side':'L','on':LHS,'off':None,'level':2,'src':'markers','grf':'reconstructed'}],
    'cycle_levels':{'r_from':1,'r_to':2,'l':[0,2]},'direction':'ascent','pelvis_rise_m':round(float(mk('PSIS_MX')[np.searchsorted(tk,RFS2)-1,1]-mk('PSIS_MX')[np.searchsorted(tk,RFS1),1]),3),
    'window':[RFS1,float(tk[-1])],'cmc_window':[round(RFS1+0.005,3),round(min(RFS2+0.05,tk[-1]-0.011),3)],'data_end':float(tk[-1]),'marker_toe_off_vs_plate_s':round(RTO_mk-RTO,3),
    'static':anth,'mass':{'kg':mass,'method':'reported body mass (dataset Demo_Anthro.xlsx)'},'height_m':height,
    'transform':{'desc':'world = lab + offset (no yaw): x_w = x_lab - X0, y_w = y_lab - Y0, z_w = z_lab - Z0','X0':X0,'Y0':Y0,'Z0':Z0},
    'stairs':{'riser_m':RISER,'tread_m':TREAD1,'n_steps':1,'levels_y':[0.0,RISER,2*RISER],'nosing_x':[round(nose1_lab-X0-1.0,3),round(nose1_lab-X0,3),0.0],'platform_x':[0.0,0.64],'floor_x_to':round(nose1_lab-X0,3),'width_z':[-0.32,0.32],'dir':-1,
              'instrumented_levels':{'plate':1},'nosing1_x_lab':{'used':nose1_lab,'descent_export':_n1d,'this_trial_cop_bound':nose1_cop},'note':'two wooden steps (18/36 cm) from the paper (Fig. 1b); first-step depth 38 cm from the figure; step-1 nosing taken from the descent export of the same staircase (this trial: rearmost loaded COP lies 9 cm further forward, i.e. the heel region of the tread bore no load); upper block drawn 64 cm deep; dir=-1: steps rise toward +x'},
    'cop_correction':'plate-plane COP moved to the step surface: P_true = P_plate + h*(Fx,0,Fz)/Fy with h = 0.18 m (free moment unchanged)',
    'contact_detection':'plate: Fy>20 N (right foot strike on the first step). Markers: landing on the upper block = heel or toe-1 marker (whichever first) within 12 mm of its final plateau and speed < 0.6 m/s; lift-off = toe-1 marker moves > 20 mm from its resting position',
    'authors_angles':{'names':angn,'pct':list(range(101)),'values':ang.round(2).tolist(),'note':'dataset .Ang (LAMB, Grood & Suntay), time-normalised to the authors stride t_start..t_end'}}
json.dump(ev,open(f'{HOME}/stairs_lencioni/stairsup2_events.json','w'),indent=1,default=float)
print('events ->',f'{HOME}/stairs_lencioni/stairsup2_events.json')
