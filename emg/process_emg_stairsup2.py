# -*- coding: utf-8 -*-
"""EMG envelopes of the Lencioni 2019 step-ASCENT trial (StepUp) (8 right-side channels, raw mV band-passed 10-400 Hz by the authors; 800 Hz here).
20-350 Hz band-pass (4th-order Butterworth, zero-phase) -> full-wave rectification -> low-pass 6 Hz -> normalised to the maximum inside the
available recording (one step-up stride + padding; no other trial of the same session is used). usage: python3 -I emg/process_emg_stairsup2.py <dir> <subject> <trial>"""
import sys, os, json, numpy as np, scipy.io as sio
from scipy.signal import butter, filtfilt
D,SUBJ,K=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); EV=json.load(open('/home/user/gait-card/stairs_lencioni/stairsup2_events.json'))
s=sio.loadmat(os.path.join(D,f'Subject{SUBJ}.mat'),squeeze_me=True,struct_as_record=False)['s']; d=(s.Data if isinstance(s.Data,np.ndarray) else [s.Data])[K]
E=np.asarray(d.EMG,float); rate=float(s.EMGFreq); t=float(d.TimeStampEmg)+np.arange(E.shape[1])/rate
raw=[str(x).strip() for x in np.asarray(s.EmgVarName).ravel()]
MAP={'Tibialis Anterior':'TA','Soleus':'SOL','Gastrocnemius Medialis':'GASMED','Peroneus Longus':'PL','Rectus Femoris':'RF','Vastus Medialis':'VM','Biceps Femoris':'BF','Gluteus Maximus':'GMAX'}
RFS1,RFS2=EV['RFS1'],EV['RFS2']; period=RFS2-RFS1
b_bp,a_bp=butter(4,[20/(rate/2),350/(rate/2)],'bandpass'); b_lp,a_lp=butter(4,6/(rate/2),'low')
t100=np.arange(t[0],t[-1],0.01); pct=np.arange(0,101); tc=RFS1+pct/100*period
out={'rate_hz':100,'time':t100.round(3).tolist(),'events':{'RFS1':RFS1,'RFS2':RFS2,'r_TO':EV['r_TO'],'r_HS':EV['r_HS'],'l_HS':EV['l_HS'],'l_TO':EV['l_TO']},
     'norm':'maximum of the 6 Hz envelope inside the recorded stride (the dataset holds one stride per trial)','segment':[float(t[0]),float(t[-1])],
     'source':f'Lencioni 2019 Subject{SUBJ} StepUp trial {K}, {rate:.0f} Hz, right (dominant) side, band-pass 20-350 Hz, rectified, low-pass 6 Hz','channels':{}}
for i,rn in enumerate(raw):
    n=MAP[rn]; x=E[i]-np.nanmean(E[i]); x=np.nan_to_num(x); x=filtfilt(b_bp,a_bp,x); env=np.clip(filtfilt(b_lp,a_lp,np.abs(x)),0,None)
    mx=env.max(); en=env/mx; e100=np.interp(t100,t,en); cyc=np.interp(tc,t,en)
    out['channels'][n]={'env':e100.round(4).tolist(),'cycle':cyc.round(4).tolist(),'peak_mV':round(float(mx),4),'raw_name':rn}
    print(f'{n:6s} ({rn:22s}) peak {mx:.3f} mV  cycle mean {cyc.mean():.2f}  max at {int(np.argmax(cyc))}%')
json.dump(out,open('/home/user/gait-card/emg/emg_stairsup2_envelopes.json','w')); print('saved emg_stairsup2_envelopes.json; rate',rate,'samples',E.shape)
