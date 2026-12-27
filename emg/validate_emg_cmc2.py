"""Compare measured EMG envelopes with CMC activations for a trial (walk|run), right leg.
usage: python3 validate_emg_cmc2.py walk|run|stairs|stairs2|stairsup|stairsup2|sts|sit  -> emg/emg_cmc_validation_<trial>.json"""
import sys, json, numpy as np
trial=sys.argv[1] if len(sys.argv)>1 else 'walk'
def read_sto(p):
    lines=open(p).readlines(); i=[k for k,l in enumerate(lines) if l.strip()=='endheader'][0]+1
    while not lines[i].strip(): i+=1
    hdr=lines[i].strip().split('\t'); data=np.array([[float(x) for x in l.split()] for l in lines[i+1:] if l.strip()]); return hdr,data
SIM='/home/user/gait-card/rajagopal_sim'
E=json.load(open(f'/home/user/gait-card/emg/emg_{trial}_envelopes.json'))
cols,D=read_sto(f'{SIM}/CMC/{trial}/results/cmc_states_fixed.sto'); ts=D[:,0]
MAP={'GMAX':['glmax1_r','glmax2_r','glmax3_r'],'GMED':['glmed1_r','glmed2_r','glmed3_r'],'RF':['recfem_r'],'VL':['vaslat_r'],'VM':['vasmed_r'],'BF':['bflh_r'],'MH':['semimem_r','semiten_r'],
     'GAS':['gasmed_r','gaslat_r'],'GASLAT':['gaslat_r'],'GASMED':['gasmed_r'],'SOL':['soleus_r'],'TA':['tibant_r'],'ST':['semiten_r'],'GRAC':['grac_r'],'PL':['perlong_r'],'PB':['perbrev_r'],'SOLM':['soleus_r'],'SOLL':['soleus_r']}
NO_CMC={'EO':'외복사근은 Rajagopal 모델에 근육이 없어 CMC와 비교하지 않음 (체간 SO 절에서 비교)'}
KOR={'GMAX':'대둔근','GMED':'중둔근','RF':'대퇴직근','VL':'외측광근','VM':'내측광근','BF':'대퇴이두근(장두)','MH':'내측 슬괵근','GAS':'비복근','GASLAT':'외측 비복근','GASMED':'내측 비복근','SOL':'가자미근','TA':'전경골근','ST':'반건양근','GRAC':'박근','EO':'외복사근','PL':'장비골근','PB':'단비골근','SOLM':'가자미근(안쪽)','SOLL':'가자미근(바깥쪽)'}
RFS1,RFS2=E['events']['RFS1'],E['events']['RFS2']; period=RFS2-RFS1
win={'walk':(0.48,1.78),'run':(0.86,1.535),'stairs':(84.823,86.013),'stairs2':tuple(json.load(open('/home/user/gait-card/stairs_lencioni/stairs2_events.json'))['cmc_window']),'stairsup':tuple(json.load(open('/home/user/gait-card/stairs_up/stairsup_events.json'))['cmc_window']),'stairsup2':tuple(json.load(open('/home/user/gait-card/stairs_lencioni/stairsup2_events.json'))['cmc_window']),'sts':(lambda w:(w[0]+0.03,w[1]))(json.load(open('/home/user/gait-card/sts/sts_events.json'))['cmc_window']) if trial=='sts' else None,'sit':tuple(json.load(open('/home/user/gait-card/sit/sit_events.json'))['cmc_window']) if trial=='sit' else None}[trial]
t0,t1=max(win[0],ts[0]),min(win[1],ts[-1])
tg=np.arange(t0,t1+1e-9,0.01); te=np.array(E['time'])
def act_of(ms): return np.mean([np.interp(tg,ts,D[:,cols.index(f'/forceset/{m}/activation')]) for m in ms],axis=0)
res={'trial':trial,'window':[float(t0),float(t1)],'period':period,'RFS1':RFS1,'RFS2':RFS2,'rate_hz':100,'time':tg.round(3).tolist(),'channels':{},'not_compared':{c:NO_CMC[c] for c in E['channels'] if c in NO_CMC}}
pcts=np.arange(0,101)
for ch in E['channels']:
    if ch in NO_CMC: print(f'{ch:6s} skipped: {NO_CMC[ch]}'); continue
    ms=MAP[ch]; e=np.interp(tg,te,np.array(E['channels'][ch]['env'])); c=act_of(ms)
    r=float(np.corrcoef(e,c)[0,1]) if c.std()>1e-6 else 0.0; en=(e-e.mean())/e.std(); cn=(c-c.mean())/max(c.std(),1e-9);   # flat CMC channel (muscle stays at the minimum): r = 0
    best=(-2,0)
    for lag in range(-15,16):
        if lag>=0: v=np.mean(en[:len(en)-lag]*cn[lag:]) if lag>0 else np.mean(en*cn)
        else: v=np.mean(en[-lag:]*cn[:len(cn)+lag])
        if v>best[0]: best=(v,lag)
    lag_ms=best[1]*10; on_e=e>0.2*e.max(); on_c=c>0.2*c.max(); agree=float(np.mean(on_e==on_c))
    cyc_e=[];cyc_c=[];src=[]
    for p in pcts:
        t=RFS1+p/100*period
        if trial in ('sts','sit') and t<t0: t=t0; src.append(1)      # not a cyclic motion: hold the first CMC value instead of wrapping around
        elif t<t0-1e-6: t+=period; src.append(2)
        else: src.append(1)
        if t>t1+1e-6:
            if t-t1<0.025*period: t=t1   # clamp tiny gap at the window end
            else: cyc_e.append(None); cyc_c.append(None); continue
        cyc_e.append(round(float(np.interp(t,tg,e)),4)); cyc_c.append(round(float(np.interp(t,tg,c)),4))
    res['channels'][ch]={'kor':KOR[ch],'muscles':ms,'emg':e.round(4).tolist(),'cmc':c.round(4).tolist(),'r':round(r,3),'lag_ms':lag_ms,'onoff_agree':round(agree,3),
        'emg_peak_in_window':round(float(e.max()),3),'cmc_peak':round(float(c.max()),3),'cycle_pct':pcts.tolist(),'cycle_emg':cyc_e,'cycle_cmc':cyc_c,'cycle_src':src}
    print(f'{ch:6s} r={r:5.2f}  lag={lag_ms:+4d} ms  on/off agree={agree:.2f}  EMGpeak={e.max():.2f}  CMCpeak={c.max():.2f}')
rs=[v['r'] for v in res['channels'].values()]
res['summary']={'r_mean':round(float(np.mean(rs)),3),'r_median':round(float(np.median(rs)),3),'n_r_ge_0_5':int(sum(r>=0.5 for r in rs)),'n':len(rs),'onoff_mean':round(float(np.mean([v['onoff_agree'] for v in res['channels'].values()])),3)}
print(res['summary'])
json.dump(res,open(f'/home/user/gait-card/emg/emg_cmc_validation_{trial}.json','w'))
