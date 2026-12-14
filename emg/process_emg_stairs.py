# -*- coding: utf-8 -*-
"""EMG envelopes of the Camargo 2021 AB25 stair-descent trial (11 right-side channels, 1000 Hz, trial clock = marker/force clock).
band-pass 20-400 Hz (4th-order Butterworth, zero-phase) -> full-wave rectification -> low-pass 6 Hz -> normalised to the maximum
inside the descent segment (walk-stairdescent ... stairdescent-walk labels). usage: python3 -I emg/process_emg_stairs.py <stair_dir>"""
import sys, os, json, numpy as np
sys.path.insert(0,'/home/user/gait-card/stairs'); import mcos_table as M
from scipy.signal import butter, filtfilt
DATA=sys.argv[1]; EV=json.load(open('/home/user/gait-card/stairs/stairs_events.json')); TRIAL=EV['trial']
e=M.read_table(f'{DATA}/emg/{TRIAL}.mat')['columns']; t=e['Header']; rate=1/np.median(np.diff(t))
MAP={'gastrocmed':'GASMED','tibialisanterior':'TA','soleus':'SOL','vastusmedialis':'VM','vastuslateralis':'VL','rectusfemoris':'RF','bicepsfemoris':'BF','semitendinosus':'ST','gracilis':'GRAC','gluteusmedius':'GMED','rightexternaloblique':'EO'}
d0,d1=EV['descent_segment']; RFS1,RFS2=EV['RFS1'],EV['RFS2']; period=RFS2-RFS1
b_bp,a_bp=butter(4,[20/(rate/2),400/(rate/2)],'bandpass'); b_lp,a_lp=butter(4,6/(rate/2),'low')
t100=np.arange(d0-0.5,d1+0.5,0.01); pct=np.arange(0,101); tc=RFS1+pct/100*period
out={'rate_hz':100,'time':t100.round(3).tolist(),'events':{'RFS1':RFS1,'RFS2':RFS2,'r_TO':EV['r_TO'],'r_HS':EV['r_HS'],'l_HS':EV['l_HS'],'l_TO':EV['l_TO']},
     'norm':'maximum of the 6 Hz envelope inside the descent segment (walk-stairdescent .. stairdescent-walk)','segment':[d0,d1],
     'source':f'Camargo 2021 AB25 {TRIAL} emg table, 1000 Hz, right side, band-pass 20-400 Hz, rectified, low-pass 6 Hz','channels':{}}
seg=(t>=d0)&(t<=d1)
for raw,n in MAP.items():
    x=e[raw]; x=x-np.nanmean(x); x=np.nan_to_num(x); x=filtfilt(b_bp,a_bp,x); env=np.clip(filtfilt(b_lp,a_lp,np.abs(x)),0,None)
    mx=env[seg].max(); en=env/mx; e100=np.interp(t100,t,en); cyc=np.interp(tc,t,en)
    out['channels'][n]={'env':e100.round(4).tolist(),'cycle':cyc.round(4).tolist(),'peak_mV':round(float(mx),4),'raw_name':raw}
    print(f'{n:6s} ({raw:20s}) seg peak {mx:.3f}  cycle mean {cyc.mean():.2f}  max at {int(np.argmax(cyc))}%  (trial-wide max {env.max():.3f})')
json.dump(out,open('/home/user/gait-card/emg/emg_stairs_envelopes.json','w')); print('saved emg_stairs_envelopes.json; rate',rate)
