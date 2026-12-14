"""Compare measured EMG envelopes with CMC activations (Rajagopal 2016 walking trial, right leg).
Writes emg_cmc_validation.json for the gait card."""
import sys, json, numpy as np
sys.path.insert(0,'/home/user/gait-card')
import numpy as np
def read_sto(p):
    lines=open(p).readlines(); i=[k for k,l in enumerate(lines) if l.strip()=='endheader'][0]+1
    while not lines[i].strip(): i+=1
    hdr=lines[i].strip().split('\t'); data=np.array([[float(x) for x in l.split()] for l in lines[i+1:] if l.strip()])
    return hdr,data,None
SIM='/home/user/gait-card/rajagopal_sim'
E=json.load(open('/home/user/gait-card/emg/emg_walk_envelopes.json'))
cols,D,_=read_sto(f'{SIM}/CMC/walk/results/cmc_states_fixed.sto'); ts=D[:,0]
MAP={'GMAX':['glmax1_r','glmax2_r','glmax3_r'],'GMED':['glmed1_r','glmed2_r','glmed3_r'],'RF':['recfem_r'],'VL':['vaslat_r'],'VM':['vasmed_r'],
     'BF':['bflh_r'],'MH':['semimem_r','semiten_r'],'GAS':['gasmed_r','gaslat_r'],'SOL':['soleus_r'],'TA':['tibant_r']}
KOR={'GMAX':'대둔근','GMED':'중둔근','RF':'대퇴직근','VL':'외측광근','VM':'내측광근','BF':'대퇴이두근(장두)','MH':'내측 슬괵근','GAS':'비복근','SOL':'가자미근','TA':'전경골근'}
RFS1,RFS2=E['events']['RFS1'],E['events']['RFS2']; period=RFS2-RFS1
t0,t1=max(0.48,ts[0]),min(1.78,ts[-1])
tg=np.arange(t0,t1+1e-9,0.01)            # 100 Hz common grid
te=np.array(E['time'])
def act_of(ms):
    a=np.mean([np.interp(tg,ts,D[:,cols.index(f'/forceset/{m}/activation')]) for m in ms],axis=0); return a
res={'window':[float(t0),float(t1)],'period':period,'RFS1':RFS1,'RFS2':RFS2,'rate_hz':100,'time':tg.round(3).tolist(),'channels':{}}
pcts=np.arange(0,101)
for ch,ms in MAP.items():
    e=np.interp(tg,te,np.array(E['channels'][ch]['env'])); c=act_of(ms)
    r=float(np.corrcoef(e,c)[0,1])
    # cross-correlation lag within +-150 ms (positive = CMC lags EMG)
    en=(e-e.mean())/e.std(); cn=(c-c.mean())/c.std(); best=(-2,0)
    for lag in range(-15,16):
        if lag>=0: v=np.mean(en[:len(en)-lag]*cn[lag:]) if lag>0 else np.mean(en*cn)
        else: v=np.mean(en[-lag:]*cn[:len(cn)+lag])
        if v>best[0]: best=(v,lag)
    lag_ms=best[1]*10
    # on/off agreement at 20% of each signal's window peak
    on_e=e>0.2*e.max(); on_c=c>0.2*c.max(); agree=float(np.mean(on_e==on_c))
    # gait-cycle stitched series 0..100% (cycle 1 from 17.6%, cycle 2 before that)
    cyc_e=[];cyc_c=[];src=[]
    for p in pcts:
        t=RFS1+p/100*period
        if t<t0-1e-6: t+=period; src.append(2)
        else: src.append(1)
        if t>t1+1e-6: cyc_e.append(None); cyc_c.append(None); continue
        cyc_e.append(round(float(np.interp(t,tg,e)),4)); cyc_c.append(round(float(np.interp(t,tg,c)),4))
    res['channels'][ch]={'kor':KOR[ch],'muscles':ms,'emg':e.round(4).tolist(),'cmc':c.round(4).tolist(),'r':round(r,3),'lag_ms':lag_ms,'onoff_agree':round(agree,3),
        'emg_peak_in_window':round(float(e.max()),3),'cmc_peak':round(float(c.max()),3),'cycle_pct':pcts.tolist(),'cycle_emg':cyc_e,'cycle_cmc':cyc_c,'cycle_src':src}
    print(f'{ch:5s} r={r:5.2f}  lag={lag_ms:+4d} ms  on/off agree={agree:.2f}  EMGpeak={e.max():.2f}  CMCpeak={c.max():.2f}')
rs=[v['r'] for v in res['channels'].values()]
res['summary']={'r_mean':round(float(np.mean(rs)),3),'r_median':round(float(np.median(rs)),3),'n_r_ge_0_5':int(sum(r>=0.5 for r in rs)),'onoff_mean':round(float(np.mean([v['onoff_agree'] for v in res['channels'].values()])),3)}
print(res['summary'])
json.dump(res,open('/home/user/gait-card/emg/emg_cmc_validation.json','w'))
