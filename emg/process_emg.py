"""EMG envelopes from the Rajagopal 2016 walking trial (emg_walk_raw.anc), aligned to grf_walk.mot and the right gait cycle."""
import numpy as np, json, sys
from scipy.signal import butter, filtfilt
SRC='/tmp/claude-0/s/229636618750/scratchpad/dl/opensim-models/Pipelines/Rajagopal/ExpData/'
lines=open(SRC+'emg_walk_raw.anc',encoding='utf-8',errors='ignore').read().splitlines()
hdr_i=[i for i,l in enumerate(lines) if l.startswith('Name')][0]
names=lines[hdr_i].split('\t')[1:]; names=[n for n in names if n]
rate=float(lines[hdr_i+1].split('\t')[1]); ranges=[float(x) for x in lines[hdr_i+2].split('\t')[1:] if x]
data=np.array([[float(x) for x in l.split('\t') if x!=''] for l in lines[hdr_i+3:] if l.strip()])
t=data[:,0]; sig=data[:,1:]
print('channels',names,'rate',rate,'n',len(t),'dur',t[-1])
# raw counts -> mV using Range (mV full scale for 16 bit): value*range/32768 (Motion Analysis ANC convention)
ch={n:sig[:,i]*ranges[i]/32768.0 for i,n in enumerate(names)}
# --- alignment check vs grf_walk.mot (vertical force of each plate)
g=open(SRC+'grf_walk.mot').read().splitlines(); gi=[i for i,l in enumerate(g) if l.strip()=='endheader'][0]
gh=g[gi+1].split('\t'); gd=np.array([[float(x) for x in l.split()] for l in g[gi+2:] if l.strip()])
gt=gd[:,0]; Fr=gd[:,gh.index('ground_force_r_vy')]; Fl=gd[:,gh.index('ground_force_l_vy')]
def xcorr_lag(a,b,fs):
    a=(a-a.mean())/(a.std()+1e-9); b=(b-b.mean())/(b.std()+1e-9); c=np.correlate(a,b,'full'); lag=np.argmax(c)-(len(b)-1); return lag/fs
# resample plate channels to grf time base
for pn in ['F1Y','F2Y','F3Y','F1Z','F2Z','F3Z']:
    v=np.interp(gt,t,ch[pn]); 
    print(pn,'corr with R:%.2f L:%.2f'%(np.corrcoef(v,Fr)[0,1],np.corrcoef(v,Fl)[0,1]),'lag vs R %.3f s'%xcorr_lag(v,Fr,2000))
# --- EMG processing
emg_names=['SOL','GAS','TA','MH','BF','VL','VM','RF','GMAX','GMED']
b_bp,a_bp=butter(4,[30/(rate/2),min(500,rate/2-1)/(rate/2)],'bandpass'); b_lp,a_lp=butter(4,6/(rate/2),'low')
env={}
for n in emg_names:
    x=ch[n]-np.mean(ch[n]); x=filtfilt(b_bp,a_bp,x); x=np.abs(x); e=filtfilt(b_lp,a_lp,x); e=np.clip(e,0,None); env[n]=e
RFS1,RFS2=0.248,1.3925; period=RFS2-RFS1
# toe-off from GRF right
thr=20; to=[gt[i] for i in range(1,len(Fr)) if Fr[i-1]>thr and Fr[i]<=thr]; hs=[gt[i] for i in range(1,len(Fr)) if Fr[i-1]<=thr and Fr[i]>thr]
hsl=[gt[i] for i in range(1,len(Fl)) if Fl[i-1]<=thr and Fl[i]>thr]; tol=[gt[i] for i in range(1,len(Fl)) if Fl[i-1]>thr and Fl[i]<=thr]
print('GRF events R HS',np.round(hs,3),'TO',np.round(to,3),' L HS',np.round(hsl,3),'TO',np.round(tol,3))
# normalize to trial peak, output at 100 Hz full trial + per % gait cycle (stitched 25-100 from cycle1, 0-25 from cycle2 like the paper, and full cycle1 where available)
t100=np.arange(0,t[-1],0.01)
out={'rate_hz':100,'time':t100.round(3).tolist(),'events':{'RFS1':RFS1,'RFS2':RFS2,'r_TO':to,'r_HS':hs,'l_HS':hsl,'l_TO':tol},'norm':'trial peak of 6 Hz linear envelope','channels':{}}
pct=np.arange(0,101)
for n in emg_names:
    e=env[n]/env[n].max(); e100=np.interp(t100,t,e)
    tc=RFS1+pct/100*period; cyc=np.interp(tc,t,e)
    out['channels'][n]={'env':e100.round(4).tolist(),'cycle':cyc.round(4).tolist(),'peak_mV':round(float(env[n].max()),4)}
    print('%-5s peak env %.3f mV  cycle mean %.2f  max at %d%%'%(n,env[n].max(),cyc.mean(),int(np.argmax(cyc))))
json.dump(out,open('emg_walk_envelopes.json','w'))
print('saved emg_walk_envelopes.json')
