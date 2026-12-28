# -*- coding: utf-8 -*-
"""Export two lifts of one participant of the MMH dataset (Mohseni, Hulleck, El Rich & Arjmand 2026, bioRxiv 10.64898/2026.04.22.718747, CC BY 4.0) for the archive pipeline:
key stoop = two-handed stoop lift, key squat = two-handed full-squat lift, both from file L1 (2 kg object straight ahead, floor level -> chest level). Raw files stay outside the repository.
World frame: x forward (facing), y up, z to the subject's right; origin on the floor midway between the ankles (mean over both windows, so both lifts share one frame).
Time 0 = start of each window. The mass of the object is taken from the paper (2 kg) and checked against the plates (standing with minus without it).
Hand load: not measured. The object's weight and inertia (hand-marker acceleration) are split equally between both hands from the instant the hands start to rise.
Writes rajagopal_sim/ExpData/{motion_capture_K.trc, static_lift.trc, grf_K.mot} and lift/lift_events.json.   usage: python3 -I lift/export_mmh.py <dataset dir with S01..S10>"""
import sys, json, numpy as np, ezc3d, opensim as osim
from scipy.signal import butter, filtfilt
D=sys.argv[1]; HOME='/home/user/gait-card'; OUT=f'{HOME}/rajagopal_sim/ExpData'; G=9.81; LOAD=2.0; SUBJ='S04'; FILE='L1'
ANTH=dict(height_m=1.730,mass_kg=64.5,age=25,leg_length_m=0.900,knee_width_m=0.0915,ankle_width_m=0.066,elbow_width_m=0.087,wrist_width_m=0.0555,shoulder_offset_m=0.072)   # dataset spreadsheet, mean of left and right
WIN={'stoop':(12.9,17.6),'squat':(33.9,38.3)}; STATIC=(32.6,33.4)          # s in file L1; static = quiet standing with hanging arms before the squat lift
c=ezc3d.c3d(f'{D}/{SUBJ}/C3Ds/{FILE}.c3d',extract_forceplat_data=True); P=c['parameters']; N=[n for n in P['POINT']['LABELS']['value'] if not n.startswith('*')]; FS=float(P['POINT']['RATE']['value'][0]); FA=float(P['ANALOG']['RATE']['value'][0])
L=P['POINT']['LABELS']['value']; X=np.stack([c['data']['points'][:3,L.index(n)].T for n in N],1)/1000; nf=len(X); t=np.arange(nf)/FS
for j in range(len(N)):
    b=np.isnan(X[:,j,0])
    if b.any():
        print('gap',N[j],int(b.sum()),'frames, longest at',t[b][:1])
        for k in range(3): X[b,j,k]=np.interp(t[b],t[~b],X[~b,j,k])
rot=lambda v: np.stack([v[...,1],v[...,2],v[...,0]],-1); X=rot(X); ix=N.index                # lab x right, y forward, z up -> world
b_,a_=butter(4,6/(FS/2)); XF=filtfilt(b_,a_,X,axis=0)
sel=np.zeros(nf,bool)
for w in WIN.values(): sel|=(t>=w[0])&(t<=w[1])
O=(X[sel][:,ix('LANK')]+X[sel][:,ix('RANK')]).mean(0)/2; O[1]=0; X-=O; XF-=O
# ---- plates: feet are on separate plates (left foot = plate 1, right foot = plate 2)
pf=c['data']['platform']; ta=np.arange(pf[0]['force'].shape[1])/FA; bf,af=butter(4,12/(FA/2)); PL=[]
for q in pf:
    F=rot(q['force'].T); C=rot(q['center_of_pressure'].T)/1000-O; T=rot(q['Tz'].T)/1000
    if F[:,1].mean()<0: F,T=-F,-T
    F=filtfilt(bf,af,F,axis=0); T=filtfilt(bf,af,np.nan_to_num(T),axis=0); C=filtfilt(bf,af,np.nan_to_num(C),axis=0); C[:,1]=0; T[:,0]=T[:,2]=0; PL.append((F,C,T))
mid=lambda a,b: (X[:,ix(a)]+X[:,ix(b)])/2
for k,(F,C,T) in enumerate(PL): s=(ta>33)&(ta<33.8); print('plate',k+1,'quiet Fy',F[s,1].mean().round(1),'COP',C[s].mean(0).round(3),'ankle L',X[int(33.4*FS),ix('LANK')].round(3),'R',X[int(33.4*FS),ix('RANK')].round(3))
# ---- body mass and object mass from the plates
Fy=PL[0][0][:,1]+PL[1][0][:,1]; q=lambda a,b: float(Fy[(ta>=a)&(ta<=b)].mean()); W0=(q(12.2,13.0)+q(32.6,33.8))/2; W1=(q(17.2,17.8)+q(38.0,38.6))/2; BM=W0/G
print('standing',round(BM,2),'kg; with object +',round((W1-W0)/G,2),'kg')
# ---- hands and lift-off
HAND=0.5*(XF[:,ix('LFIN')]+XF[:,ix('RFIN')]); acc=np.gradient(np.gradient(HAND,1/FS,axis=0),1/FS,axis=0)
def write_trc(path,t,X,names):
    tb=osim.TimeSeriesTableVec3(); tb.setColumnLabels(names)
    for i in range(len(t)):
        row=osim.RowVectorVec3(len(names))
        for j in range(len(names)): row[j]=osim.Vec3(*(X[i,j]*1000).tolist())
        tb.appendRow(float(t[i]),row)
    tb.addTableMetaDataString('DataRate',str(int(FS))); tb.addTableMetaDataString('Units','mm'); osim.TRCFileAdapter.write(tb,path)
EV={}
for K,(w0,w1) in WIN.items():
    m=(t>=w0-1e-9)&(t<=w1+1e-9); tk=t[m]-t[m][0]; w0=t[m][0]; h=HAND[m][:,1]; i0=int(np.argmin(h)); lo=i0+int(np.argmax(h[i0:]>h[i0]+0.01)); tl=float(tk[lo])
    write_trc(f'{OUT}/motion_capture_{K}.trc',tk,X[m],N)
    g=np.arange(0,tk[-1]+1e-9,1/600.); at=lambda V,ts: np.array([np.interp(g+w0,ts,V[:,k]) for k in range(3)]).T
    on=np.clip((g-(tl-0.10))/0.15,0,1); on=on*on*(3-2*on)                    # the hands take the weight over 0.15 s around the first centimetre of rise
    Fh=-LOAD*(at(acc,t)+np.array([0,G,0]))*on[:,None]/2                      # force of the object on EACH hand
    lab=[];col=[]
    for (F,C,T),n in zip(PL,('l','r')):
        lab+=[f'{n}_ground_force_{q}{x}' for q in ('v','p') for x in 'xyz']+[f'{n}_ground_torque_{x}' for x in 'xyz']; col+=[at(F,ta),at(C,ta),at(T,ta)]
    for n,mk in (('l','LFIN'),('r','RFIN')):
        lab+=[f'{n}_hand_force_{q}{x}' for q in ('v','p') for x in 'xyz']+[f'{n}_hand_torque_{x}' for x in 'xyz']; col+=[Fh,at(XF[:,ix(mk)],t),np.zeros_like(Fh)]
    tb=osim.TimeSeriesTable(); tb.setColumnLabels(lab); Z=np.concatenate(col,1)
    for i,x in enumerate(g): tb.appendRow(float(x),osim.RowVector(Z[i].tolist()))
    tb.addTableMetaDataString('inDegrees','no'); osim.STOFileAdapter.write(tb,f'{OUT}/grf_{K}.mot')
    EV[K]={'window_source_s':[round(float(w0),4),round(float(w0+tk[-1]),4)],'duration_s':round(float(tk[-1]),4),'liftoff_s':round(tl,4),'liftoff_pct':round(100*tl/float(tk[-1]),1),'hand_height_min_m':round(float(h.min()),3),'hand_height_end_m':round(float(h[-1]),3),'hand_start_m':HAND[m][0].round(3).tolist(),'hand_low_m':HAND[m][i0].round(3).tolist(),'hand_end_m':HAND[m][-1].round(3).tolist(),'heel_rise_max_m':round(float(max(np.ptp(X[m][:,ix(k),1]) for k in ('LHEE','RHEE'))),3)}
    print(K,EV[K])
s=(t>=STATIC[0])&(t<=STATIC[1]); S=X[s].mean(0); print('static marker sd max mm',(X[s].std(0).max()*1000).round(1))
def hjc(X):
    """hip joint centres from the pelvis markers: mean of Harrington 2007 and Davis 1991 regressions (marker radius 7 mm)"""
    RA,LA,PS=X[ix('RASI')],X[ix('LASI')],(X[ix('RPSI')]+X[ix('LPSI')])/2; m=(RA+LA)/2; z=RA-LA; PW=np.linalg.norm(z); z=z/PW; x=m-PS; x=x-x@z*z; PD=np.linalg.norm(m-PS); x/=np.linalg.norm(x); y=np.cross(z,x)
    H=np.array([-0.24*PD-0.0099,-0.30*PW-0.0109,0.33*PW+0.0073]); C=0.115*ANTH['leg_length_m']-0.0153; be,te=0.314,0.5; xd=0.1288*ANTH['leg_length_m']-0.04856; r=0.007
    V=np.array([(-xd-r)*np.cos(be)+C*np.cos(te)*np.sin(be),(-xd-r)*np.sin(be)-C*np.cos(te)*np.cos(be),-(C*np.sin(te)-PW/2)]); h_=(H+V)/2
    return m+h_[0]*x+h_[1]*y+h_[2]*z, m+h_[0]*x+h_[1]*y-h_[2]*z, dict(PW_mm=round(PW*1e3,1),PD_mm=round(PD*1e3,1),harrington=H.round(4).tolist(),davis=V.round(4).tolist())
RH,LH,info=hjc(S); print('HJC',info,RH.round(3),LH.round(3))
write_trc(f'{OUT}/static_lift.trc',np.arange(12)/FS,np.repeat(np.r_[S,RH[None],LH[None]][None],12,0),N+['R_HJC','L_HJC'])
json.dump({'dataset':'MMH dataset: Mohseni M, Hulleck AA, El Rich M, Arjmand N. bioRxiv 2026, doi 10.64898/2026.04.22.718747 (CC BY 4.0)','file':f'{SUBJ}/{FILE}.c3d','subject':{'id':SUBJ,'sex':'M',**ANTH},'height_m':ANTH['height_m'],
 'mass':{'kg':round(BM,3),'method':'mean plate force while standing still before both lifts','reported_kg':ANTH['mass_kg']},'object':{'mass_kg':LOAD,'plates_kg':round((W1-W0)/G,2),'hand_load':'not measured: weight + inertia from hand-marker acceleration, half to each hand'},
 'rates':{'kin_hz':FS,'grf_hz':FA},'static_source_s':STATIC,'hjc_regression':info,'transform':'x_w = y_lab - Ox, y_w = z_lab, z_w = x_lab - Oz','origin_lab_m':O.round(4).tolist(),'trials':EV},open(f'{HOME}/lift/lift_events.json','w'),indent=1)
