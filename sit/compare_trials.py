# -*- coding: utf-8 -*-
"""Rising vs sitting down, same subject (Gait120 S013), all five trials each: peak of the 6 Hz EMG envelope inside the segment in %MVC (12 right-leg channels, processing of emg/process_emg_sit.py).
usage: python3 -I sit/compare_trials.py <dir with S0xx folders>  -> sit/rise_vs_sit_mvc.json"""
import sys, json, numpy as np
from matio import load_from_mat
from scipy.signal import butter, filtfilt
HOME='/home/user/gait-card'; S='S013'; fs=2000.
MAP={'Tibialis Anterior':'TA','Vastus Lateralis':'VL','Vastus Medialis':'VM','Rectus Femoris':'RF','Biceps Femoris':'BF','Semitendinosus':'ST','Gastrocnemuis Medialis':'GASMED','Gastrocnemius Lateralis':'GASLAT','Soleus Medialis':'SOLM','Soleus Lateralis':'SOLL','Peroneus Longus':'PL','Peroneus Brevis':'PB'}
def g(o,k):
    o=o[k]
    while isinstance(o,np.ndarray) and o.dtype==object and o.size==1: o=o.item()
    while isinstance(o,np.ndarray) and o.dtype.names and o.size==1: o=o.reshape(-1)[0]
    return o
b,a=butter(4,[20/(fs/2),450/(fs/2)],'bandpass'); bl,al=butter(4,6/(fs/2)); envf=lambda x: np.clip(filtfilt(bl,al,np.abs(filtfilt(b,a,np.nan_to_num(np.asarray(x,float)-np.nanmean(x))))),0,None)
M=load_from_mat(f'{sys.argv[1]}/{S}/EMG/RawData.mat'); out={'source':f'Gait120 {S}, five SitToStand and five StandToSit trials, peak of the 6 Hz envelope inside the segment, %MVC','rise':{},'sit':{}}
for key,task in (('rise','SitToStand'),('sit','StandToSit')):
    d=g(M,task); mvc={}
    for T in range(1,6):
        df=g(g(d,'MVC_raw'),f'Trial{T:02d}')
        for c in df.columns: mvc[c]=max(mvc.get(c,0),envf(df[c])[200:-200].max())
    for T in range(1,6):
        t_=g(d,f'Trial{T:02d}'); E=g(t_,'EMGs_raw'); TF=np.ravel(g(t_,'TotalFrame')); SF=np.ravel(g(g(t_,'Step01'),'TargetFrame')); i0=int((SF[0]-TF[0])*fs/100); i1=int((SF[1]-TF[0])*fs/100)
        for c in E.columns: v=envf(E[c])[i0:i1+1]/mvc[c]*100; out[key].setdefault(MAP[c],[]).append(round(float(v.max()),1))
for n in out['rise']: r,s=np.array(out['rise'][n]),np.array(out['sit'][n]); print(f"{n:7s} rise {r.mean():5.1f} ± {r.std(ddof=1):4.1f} {out['rise'][n]}   sit {s.mean():5.1f} ± {s.std(ddof=1):4.1f} {out['sit'][n]}")
json.dump(out,open(f'{HOME}/sit/rise_vs_sit_mvc.json','w'),indent=1)
