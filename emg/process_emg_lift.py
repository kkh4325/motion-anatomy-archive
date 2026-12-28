# -*- coding: utf-8 -*-
"""EMG envelopes of the two MMH lifts (keys stoop, squat; participant S04; 6 muscles per leg, raw volts, 1200 Hz).
20-450 Hz band-pass (4th-order Butterworth, zero-phase) -> full-wave rectification -> low-pass 6 Hz. The dataset has no maximal voluntary contractions, so each channel is divided by its
largest envelope in ALL 72 lifts and lowerings of this participant (files L1-L9): the two lifts can be compared for one muscle, but not one muscle with another, and 1.0 is not a maximal effort.
usage: python3 -I emg/process_emg_lift.py <dataset dir with S01..S10>"""
import sys, json, numpy as np, ezc3d
from scipy.signal import butter, filtfilt
HOME='/home/user/gait-card'; EV=json.load(open(f'{HOME}/lift/lift_events.json')); S=EV['subject']['id']; FS=1200.
MAP={'TA':'TA','GC-M':'GASMED','GC-L':'GASLAT','RF':'RF','MH':'ST','VL':'VL'}
b,a=butter(4,[20/(FS/2),450/(FS/2)],'bandpass'); bl,al=butter(4,6/(FS/2)); envf=lambda x: np.clip(filtfilt(bl,al,np.abs(filtfilt(b,a,x-x.mean()))),0,None)
E={}; mx={}; where={}
for f in range(1,10):
    c=ezc3d.c3d(f'{sys.argv[1]}/{S}/C3Ds/L{f}.c3d'); L=c['parameters']['ANALOG']['LABELS']['value']; A=c['data']['analogs'][0]
    for i,l in enumerate(L):
        if not l.startswith('Voltage.'): continue
        sd,m=l[8].lower(),l[9:]
        if m not in MAP: continue
        k=f'{MAP[m]}_{sd}'; e=envf(np.nan_to_num(A[i])); v=e[600:-600]
        if v.max()>mx.get(k,0): mx[k]=float(v.max()); where[k]=(f,round((v.argmax()+600)/FS,2))
        if f==1: E[k]=e
print('largest envelope of 72 tasks (file, s):',where)
for K,T in EV['trials'].items():
    w0,w1=T['window_source_s']; per=T['duration_s']; t=np.arange(len(E['TA_r']))/FS-w0; t100=np.arange(0,per,0.01); tc=np.arange(101)/100*per
    out={'rate_hz':100,'time':t100.round(3).tolist(),'events':{'RFS1':0.0,'RFS2':per,'r_TO':[],'r_HS':[0.0,per],'l_HS':[],'l_TO':[],'liftoff':T['liftoff_s']},'norm':'largest 6 Hz envelope of each channel in all 72 lifts and lowerings of this participant (no maximal contractions in the dataset)',
         'source':f'MMH dataset {S} L1, 1200 Hz, both legs, band-pass 20-450 Hz, rectified, low-pass 6 Hz','channels':{},'left':{}}
    for sd,dst in (('r',out['channels']),('l',out['left'])):
        for n in MAP.values():
            v=E[f'{n}_{sd}']/mx[f'{n}_{sd}']; cyc=np.interp(tc,t,v); seg=(t>=0)&(t<=per); lift=(t>=T['liftoff_s']-0.2)&(t<=per)
            dst[n]={'env':np.interp(t100,t,v).round(4).tolist(),'cycle':cyc.round(4).tolist(),'peak':round(float(v[seg].max()),3),'peak_pct':int(np.argmax(cyc)),'mean':round(float(v[seg].mean()),3),'peak_raising':round(float(v[lift].max()),3),'mean_raising':round(float(v[lift].mean()),3)}
    json.dump(out,open(f'{HOME}/emg/emg_{K}_envelopes.json','w')); print(K,{n:(out['channels'][n]['peak'],out['channels'][n]['peak_pct'],out['left'][n]['peak'],out['left'][n]['peak_pct']) for n in MAP.values()})
