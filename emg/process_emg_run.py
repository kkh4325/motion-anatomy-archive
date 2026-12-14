"""EMG envelopes from the Rajagopal 2016 running trial (run_emg_raw dataset inside ExpData/emg_raw.mat, extracted to
emg_raw_objects.npz), 1000 Hz, aligned to the trial clock (same as grf_run.mot). Same processing as the walking trial."""
import numpy as np, json
from scipy.signal import butter, filtfilt
z=np.load('/home/user/gait-card/emg/emg_raw_objects.npz'); names=list(z['names1']); d=z['data1']
t=d[:,0]; rate=1.0/np.median(np.diff(t))
# model-muscle-named columns -> EMG channel names (duplicated columns = one electrode)
MAP={'BF':'bflhr','GASLAT':'gaslatr','GASMED':'gasmedr','GMAX':'glmax1r','GMED':'glmed1r','RF':'recfemr','MH':'semimemr','SOL':'soleusr','TA':'tibantr','VL':'vaslatr','VM':'vasmedr'}
for a,b in (('glmax1r','glmax2r'),('glmax1r','glmax3r'),('glmed1r','glmed2r'),('semimemr','semitenr')):
    assert np.allclose(d[:,names.index(a)],d[:,names.index(b)]), (a,b)
ch={k:d[:,names.index(v)] for k,v in MAP.items()}
print('rate',rate,'n',len(t),'dur',t[-1],'channels',list(ch))
# GRF events (vertical force threshold 30 N)
g=open('/home/user/gait-card/rajagopal_sim/ExpData/grf_run.mot').read().splitlines(); gi=[i for i,l in enumerate(g) if l.strip()=='endheader'][0]
gh=g[gi+1].strip().split('\t'); gh=[h.strip() for h in gh]; gd=np.array([[float(x) for x in l.split()] for l in g[gi+2:] if l.strip()])
gt=gd[:,0]; Fr=gd[:,gh.index('R_ground_force_vy')]; Fl=gd[:,gh.index('L_ground_force_vy')]
thr=30; ev=lambda F,up:[round(float(gt[i]),4) for i in range(1,len(F)) if ((F[i-1]<=thr<F[i]) if up else (F[i-1]>thr>=F[i]))]
hs,to,hsl,tol=ev(Fr,True),ev(Fr,False),ev(Fl,True),ev(Fl,False)
print('GRF events R HS',hs,'TO',to,' L HS',hsl,'TO',tol)
RFS1,RFS2=0.863,1.546   # right foot strikes used by the Rajagopal pipeline's validation script (validationPlots_emg_run.m)
period=RFS2-RFS1
b_bp,a_bp=butter(4,[30/(rate/2),min(450,rate/2-1)/(rate/2)],'bandpass'); b_lp,a_lp=butter(4,6/(rate/2),'low')
env={}
for n,x in ch.items():
    x=x-np.mean(x); x=filtfilt(b_bp,a_bp,x); x=np.abs(x); e=filtfilt(b_lp,a_lp,x); env[n]=np.clip(e,0,None)
t100=np.arange(0,t[-1],0.01); pct=np.arange(0,101)
out={'rate_hz':100,'time':t100.round(3).tolist(),'events':{'RFS1':RFS1,'RFS2':RFS2,'r_TO':to,'r_HS':hs,'l_HS':hsl,'l_TO':tol},'norm':'trial peak of 6 Hz linear envelope','source':'run_emg_raw (emg_raw.mat), 1000 Hz, band-pass 30-450 Hz, rectified, low-pass 6 Hz','channels':{}}
for n in ch:
    e=env[n]/env[n].max(); e100=np.interp(t100,t,e); tc=RFS1+pct/100*period; cyc=np.interp(tc,t,e)
    out['channels'][n]={'env':e100.round(4).tolist(),'cycle':cyc.round(4).tolist(),'peak_mV':round(float(env[n].max()),4)}
    print('%-6s peak env %.3f  cycle mean %.2f  max at %d%%'%(n,env[n].max(),cyc.mean(),int(np.argmax(cyc))))
json.dump(out,open('/home/user/gait-card/emg/emg_run_envelopes.json','w')); print('saved emg_run_envelopes.json')
