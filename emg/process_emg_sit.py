# -*- coding: utf-8 -*-
"""EMG envelopes of the Gait120 stand-to-sit trial (12 right-leg channels, raw volts, 2000 Hz; key sit).
20-450 Hz band-pass (4th-order Butterworth, zero-phase) -> full-wave rectification -> low-pass 6 Hz. `env` is normalised to the maximum inside the stand-to-sit
segment (colour scale, as for the other motions); because the dataset holds maximal voluntary contractions, `mvc_pct` also gives the amplitude in %MVC
(MVC = highest 6 Hz envelope in the session's five MVC recordings). Needs `pip install mat-io`. usage: python3 -I emg/process_emg_sit.py <dir with S0xx folders>"""
import sys, json, numpy as np
from matio import load_from_mat
from scipy.signal import butter, filtfilt
HOME='/home/user/gait-card'; EV=json.load(open(f'{HOME}/sit/sit_events.json')); S=EV['subject']['id']; K='Trial'+EV['trial'][-2:]; fs=2000.
MAP={'Tibialis Anterior':'TA','Vastus Lateralis':'VL','Vastus Medialis':'VM','Rectus Femoris':'RF','Biceps Femoris':'BF','Semitendinosus':'ST','Gastrocnemuis Medialis':'GASMED','Gastrocnemius Lateralis':'GASLAT','Soleus Medialis':'SOLM','Soleus Lateralis':'SOLL','Peroneus Longus':'PL','Peroneus Brevis':'PB'}
def g(o,k):
    o=o[k]
    while isinstance(o,np.ndarray) and o.dtype==object and o.size==1: o=o.item()
    while isinstance(o,np.ndarray) and o.dtype.names and o.size==1: o=o.reshape(-1)[0]
    return o
b,a=butter(4,[20/(fs/2),450/(fs/2)],'bandpass'); bl,al=butter(4,6/(fs/2)); envf=lambda x: np.clip(filtfilt(bl,al,np.abs(filtfilt(b,a,np.nan_to_num(np.asarray(x,float)-np.nanmean(x))))),0,None)
d=g(load_from_mat(f'{sys.argv[1]}/{S}/EMG/RawData.mat'),'StandToSit'); mvc={}
for T in range(1,6):
    df=g(g(d,'MVC_raw'),f'Trial{T:02d}')
    for c in df.columns: mvc[c]=max(mvc.get(c,0),envf(df[c])[200:-200].max())
t_=g(d,K); E=g(t_,'EMGs_raw'); TF=np.ravel(g(t_,'TotalFrame')); SF=np.ravel(g(g(t_,'Step01'),'TargetFrame')); t0=-(SF[0]-TF[0])/100.0      # time 0 = first marker frame of the segment
RFS1,RFS2=EV['RFS1'],EV['RFS2']; per=RFS2-RFS1; t=t0+np.arange(len(E))/fs; t100=np.arange(round(t[0],2),t[-1],0.01); tc=RFS1+np.arange(101)/100*per
out={'rate_hz':100,'time':t100.round(3).tolist(),'events':{'RFS1':RFS1,'RFS2':RFS2,'r_TO':[],'r_HS':[RFS1,RFS2],'l_HS':[],'l_TO':[],'seat_contact':EV['seat_contact_s']},'norm':'maximum of the 6 Hz envelope inside the stand-to-sit segment; %MVC given separately','segment':[float(t[0]),float(t[-1])],
     'source':f'Gait120 {S} StandToSit {K}, 2000 Hz, right side, band-pass 20-450 Hz, rectified, low-pass 6 Hz','channels':{}}
for c in E.columns:
    n=MAP[c]; v=envf(E[c]); seg=(t>=RFS1)&(t<=RFS2); mx=v[seg].max(); q=v/mvc[c]*100; cyc=np.interp(tc,t,v/mx); on=np.where(cyc>0.2)[0]
    out['channels'][n]={'env':np.clip(np.interp(t100,t,v/mx),0,None).round(4).tolist(),'cycle':cyc.round(4).tolist(),'cycle_mvc_pct':np.interp(tc,t,q).round(2).tolist(),'peak_mV':round(float(mx*1e3),4),'mvc_mV':round(float(mvc[c]*1e3),4),'peak_mvc_pct':round(float(q[seg].max()),1),'peak_pct':int(np.argmax(cyc)),'rest_mvc_pct':round(float(np.percentile(q,5)),1),'raw_name':c}
    print(f'{n:7s} peak {q[seg].max():5.1f} %MVC at {int(np.argmax(cyc)):3d}%  rest {np.percentile(q,5):.1f}  >20% of peak from {on[0]}% to {on[-1]}%')
json.dump(out,open(f'{HOME}/emg/emg_sit_envelopes.json','w')); print('saved')
