# -*- coding: utf-8 -*-
"""Do the differences between the stoop and the squat lift hold for all ten participants of the MMH dataset? Same tasks as the card (file L1, two hands, object straight ahead), without a
full model: lumbar moment = lower-body equilibrium from both plates (measured force, segment weights and accelerations of feet, shanks, thighs and pelvis; mass shares and the place of the lumbar
joint taken from the card's scaled model), EMG = share of the largest envelope in the participant's 72 tasks.  Writes lift/survey_ten.json.   usage: python3 -I lift/survey_ten.py <dataset dir>"""
import sys,json,numpy as np,ezc3d,opensim as osim,glob,os
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import butter,filtfilt
HOME='/home/user/gait-card'; SIM=f'{HOME}/rajagopal_sim'; D=sys.argv[1]; osim.Logger.setLevelString('off'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry'); G=9.80665
m=osim.Model(f'{SIM}/CMC/stoop/subject_stoop_adjusted.osim'); st=m.initSystem(); B=m.getBodySet(); tot=sum(B.get(i).getMass() for i in range(B.getSize())); w=lambda *n: sum(B.get(x).getMass() for x in n)/tot
SH={'pelvis':w('pelvis'),'thigh':w('femur_r'),'shank':w('tibia_r'),'foot':w('talus_r','calcn_r','toes_r')}
mk=lambda n: np.array([m.getMarkerSet().get(n).get_location().get(i) for i in range(3)]); j=osim.PhysicalOffsetFrame.safeDownCast(m.getJointSet().get('back').getParentFrame()).get_translation(); J=np.array([j.get(i) for i in range(3)]); pc=B.get('pelvis').getMassCenter().to_numpy()
mA=(mk('RASI')+mk('LASI'))/2; mP=(mk('RPSI')+mk('LPSI'))/2; PD=np.linalg.norm(mA-mP)
def loc(p):   # pelvis point -> share of the pelvis depth along (forward, up) of the marker frame
    x=(mA-mP)/PD; y=np.cross([0,0,1.],x); return np.array([(p-mA)@x,(p-mA)@y])/PD
JL,PL_=loc(J),loc(pc); print('mass shares',{k:round(v,3) for k,v in SH.items()},'lumbar joint in pelvis depths',JL.round(2))
M=dict(zip([f'S{i:02d}' for i in range(1,11)],[63.5,75,65,64.5,66,62,80.5,64.8,82.6,71])); b,a=butter(4,5/60); be,ae=butter(4,[20/600,450/600],'bandpass'); bl,al=butter(4,6/600)
env=lambda x: np.clip(filtfilt(bl,al,np.abs(filtfilt(be,ae,np.nan_to_num(x)-np.nanmean(x)))),0,None)
def one(s):
    mx={}; E1={}; md={}
    for f in range(1,10):
        c=ezc3d.c3d(f'{D}/{s}/C3Ds/L{f}.c3d',extract_forceplat_data=(f==1)); N=c['parameters']['ANALOG']['LABELS']['value']; A=c['data']['analogs'][0]
        for i,n in enumerate(N):
            if n.startswith('Voltage.') and n[9:] in ('VL','RF','MH','GC-M','GC-L','TA'):
                e=env(A[i]); mx[n[8:]]=max(mx.get(n[8:],0),e[600:-600].max()); md.setdefault(n[8:],[]).append(np.median(e)); 
                if f==1: E1[n[8:]]=e
        if f==1: C=c
    P=C['parameters']['POINT']['LABELS']['value']; X={}
    for n in ('C7','LASI','RASI','LPSI','RPSI','LKNE','RKNE','LANK','RANK','LTOE','RTOE','LHEE','RHEE','LFIN','RFIN'):
        v=C['data']['points'][:3,P.index(n)].T/1000; v=v[:,[1,2,0]]; k=np.isnan(v[:,0]); i=np.arange(len(v)); v=np.stack([np.interp(i,i[~k],v[~k,q]) for q in range(3)],1); X[n]=filtfilt(b,a,v,axis=0)
    h=(X['LFIN'][:,1]+X['RFIN'][:,1])/2; T=len(h); t=np.arange(T)/120; hr=X['RFIN'][:,1]; low=hr<np.percentile(hr,2)+0.12; low&=True; d=np.diff(low.astype(int)); on=np.flatnonzero(d==1)+1; off=np.flatnonzero(d==-1)+1
    seg=[]
    for i in on:
        o=off[off>i]
        if len(o) and (o[0]-i)>30: seg.append((i,o[0]))
    mg=[]
    for x in seg:
        if mg and x[0]-mg[-1][1]<60: mg[-1]=(mg[-1][0],x[1])
        else: mg.append(x)
    if len(mg) not in (8,9): return s,{'error':f'{len(mg)} floor contacts instead of 8'}      # S03 repeated one semi-squat task (9); the full squat is always the last pair
    fwd=1 if (X['RTOE']-X['RHEE'])[:,0].mean()>0 else -1
    Fr=[];Cp=[]
    bf,af=butter(4,12/600)
    for q in C['data']['platform']:
        F=q['force'].T[:,[1,2,0]]/1.0; cop=np.nan_to_num(q['center_of_pressure'].T)[:,[1,2,0]]/1000; F=F*(1 if F[:,1].mean()>0 else -1); Fr.append(filtfilt(bf,af,F,axis=0)[::10][:T]); Cp.append(filtfilt(bf,af,cop,axis=0)[::10][:T])
    n=min(len(Fr[0]),T); mA_=(X['RASI']+X['LASI'])/2; mP_=(X['RPSI']+X['LPSI'])/2; pd=np.linalg.norm(mA_-mP_,axis=1)[:,None]; x=(mA_-mP_)/pd; z=X['RASI']-X['LASI']; z/=np.linalg.norm(z,axis=1)[:,None]; y=np.cross(z,x)*fwd
    at=lambda p: mA_+pd*(p[0]*x+p[1]*y); L=at(JL); q0=float(sum(F[60:180,1].mean() for F in Fr)); mass=q0/G; hip=mA_+pd*(-0.32*x-0.55*y); SG=[(SH['pelvis'],at(PL_))]
    for U in 'LR': SG+=[(SH['thigh'],hip*.57+X[f'{U}KNE']*.43),(SH['shank'],X[f'{U}KNE']*.57+X[f'{U}ANK']*.43),(SH['foot'],(X[f'{U}HEE']+X[f'{U}TOE'])/2)]
    mom=np.zeros(n)
    for F,c in zip(Fr,Cp): r=np.c_[c[:n,0]-L[:n,0],-L[:n,1]]; mom+=r[:,0]*F[:n,1]-r[:,1]*F[:n,0]
    for sh,p in SG: acc=np.gradient(np.gradient(p,1/120,axis=0),1/120,axis=0)[:n]; f=-sh*mass*(acc+[0,G,0]); r=(p-L)[:n]; mom+=r[:,0]*f[:,1]-r[:,1]*f[:,0]
    mom*=fwd; out={'mass_kg':round(mass,1),'emg_range':{k:round(float(mx[k]/np.median(md[k])),1) for k in mx}}
    ang=lambda p,q,r: 180-np.degrees(np.arccos(((X[p]-X[q])*(X[r]-X[q])).sum(1)/np.linalg.norm(X[p]-X[q],axis=1)/np.linalg.norm(X[r]-X[q],axis=1)))
    kn=(ang('RASI','RKNE','RANK')+ang('LASI','LKNE','LANK'))/2; tr=X['C7']-mP_; inc=np.degrees(np.arctan2(fwd*tr[:,0],tr[:,1]))
    for K,k in (('stoop',2),('squat',len(mg)-2)):
        i,o=mg[k]; i0=i-60; o1=min(n-1,o+90); w=slice(i0,o1); EM={}
        for mu in ('VL','RF','MH','GC-M','GC-L','TA'): ok_=[sd for sd in 'LR' if sd+mu in mx and mx[sd+mu]>4*np.median(md[sd+mu])]; EM[mu]=round(float(np.mean([E1[sd+mu][i0*10:o1*10].max()/mx[sd+mu] for sd in ok_])),2) if ok_ else None      # a channel counts only if its largest envelope is >4x its median (S03: noise in every channel)
        out[K]={'lumbar_peak_Nm':round(float(mom[w].max()),1),'lumbar_peak_Nm_per_kg':round(float(mom[w].max()/mass),2),'knee_flexion':round(float(kn[w].max())),'trunk_lean':round(float(inc[w].max())),'emg':EM}
    return s,out
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: R=dict(ex.map(one,M))
    ok=[r for r in R.values() if 'error' not in r]
    for s,r in R.items(): print(s,r if 'error' in r else (r['mass_kg'],*[(K,r[K]['lumbar_peak_Nm'],r[K]['knee_flexion'],r[K]['trunk_lean'],r[K]['emg']) for K in ('stoop','squat')]))
    SM={}
    for q,f in {'lumbar_Nm_per_kg':lambda r:r['lumbar_peak_Nm_per_kg'],'knee_flexion':lambda r:r['knee_flexion'],'trunk_lean':lambda r:r['trunk_lean'],**{f'emg_{m_}':(lambda r,m_=m_:r['emg'][m_]) for m_ in ('VL','RF','MH','GC-M','GC-L','TA')}}.items():
        x,y=[np.array([f(r[K]) for r in ok if f(r['stoop']) is not None]) for K in ('stoop','squat')]; SM[q]={'stoop_mean':round(float(x.mean()),2),'stoop_range':[round(float(x.min()),2),round(float(x.max()),2)],'squat_mean':round(float(y.mean()),2),'squat_range':[round(float(y.min()),2),round(float(y.max()),2)],'n_stoop_larger':int((x>y).sum()),'n':len(x)}
        print(q,SM[q])
    c={k:json.load(open(f'{HOME}/card_data_{k}.json'))['peaks']['lumbar']['peak'] for k in ('stoop','squat')}; SM['check_S04']={k:{'simple':R['S04'][k]['lumbar_peak_Nm'],'model':c[k]} for k in c}; print(SM['check_S04'])
    json.dump({'summary':SM,'participants':R,'method':__doc__},open(f'{HOME}/lift/survey_ten.json','w'),indent=1)
