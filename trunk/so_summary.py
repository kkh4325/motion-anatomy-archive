"""Summarize Static Optimization results of the trunk-augmented model for a trial.
Writes trunk/so_<trial>.json: trunk group activations (Fmax-weighted mean of fascicles) per side over the right-foot
cycle (0-100 %) and as time series, SO activations of the original leg muscles (to compare with CMC), and a
comparison table SO vs CMC vs EMG for the right leg. usage: python3 so_summary.py walk|run"""
import sys, json, numpy as np, collections
trial=sys.argv[1] if len(sys.argv)>1 else 'walk'
SIM='/home/user/gait-card/rajagopal_sim'
def read_sto(p):
    lines=open(p).readlines(); i=[k for k,l in enumerate(lines) if l.strip()=='endheader'][0]+1
    while not lines[i].strip(): i+=1
    hdr=lines[i].strip().split('\t'); data=np.array([[float(x) for x in l.split()] for l in lines[i+1:] if l.strip()]); return hdr,data
h,A=read_sto(f'{SIM}/CMC/{trial}/results_so/so_{trial}_StaticOptimization_activation.sto'); t=A[:,0]
hf,F=read_sto(f'{SIM}/CMC/{trial}/results_so/so_{trial}_StaticOptimization_force.sto')
TP=json.load(open(f'{SIM}/CMC/{trial}/trunk_transplant.json')); added=TP['added']
EV=json.load(open(f'/home/user/gait-card/emg/emg_{trial}_envelopes.json'))['events'] if not trial.startswith('pitch') and trial not in ('stoop','squat') else (lambda v:{'RFS1':v[0],'RFS2':v[1]})(json.load(open(f'/home/user/gait-card/pitch/{trial}_events.json'))['view_window'] if trial.startswith('pitch') else [0.0,json.load(open('/home/user/gait-card/lift/lift_events.json'))['trials'][trial]['duration_s']]); RFS1,RFS2=EV['RFS1'],EV['RFS2']; period=RFS2-RFS1
pct=np.arange(0,101); tc=RFS1+pct/100*period
def cyc(v):
    out=[]
    for tt in tc:
        if trial in ('sts','sit','pitch','pitch2','stoop','squat'): out.append(round(float(np.interp(np.clip(tt,t[0],t[-1]),t,v)),3)); continue   # not cyclic: hold the first/last value, never wrap
        if tt<t[0]-1e-9 and tt+period<=t[-1]+1e-9: tt+=period
        if tt>t[-1]+1e-9 and tt-period>=t[0]-1e-9: tt-=period
        if tt<t[0]-0.03*period or tt>t[-1]+0.03*period: out.append(None); continue
        out.append(round(float(np.interp(np.clip(tt,t[0],t[-1]),t,v)),3))
    return out
# residual/reserve usage in SO
res={c:{'rms':round(float(np.sqrt(np.mean(F[:,hf.index(c)]**2))),2),'max':round(float(np.abs(F[:,hf.index(c)]).max()),2)} for c in ['FX','FY','FZ','MX','MY','MZ'] if c in hf}
lum={c:{'rms':round(float(np.sqrt(np.mean(F[:,hf.index(c)]**2))),2),'max':round(float(np.abs(F[:,hf.index(c)]).max()),2)} for c in ['lumbar_ext','lumbar_bend','lumbar_rot'] if c in hf}
print('SO residuals',res); print('lumbar reserve torque use (N·m)',lum)
# trunk groups
G=collections.defaultdict(list)
for a in added: G[(a['group'],a['side'])].append(a)
trunk={}
for (g,s),v in sorted(G.items()):
    w=np.array([a['fmax'] for a in v]); w=w/w.sum()
    act=np.sum([wi*A[:,h.index(a['name'])] for wi,a in zip(w,v)],axis=0)
    fmaxw=np.array([a['fmax'] for a in v]); mx=np.max([A[:,h.index(a['name'])].max() for a in v])
    trunk.setdefault(g,{})[s]={'act_t':act.round(3).tolist(),'cycle':cyc(act),'peak':round(float(act.max()),3),'peak_pct':int(pct[int(np.nanargmax([x if x is not None else -1 for x in cyc(act)]))]),'n_fascicles':len(v),'sum_fmax':round(float(fmaxw.sum()),0),'max_single':round(float(mx),3)}
    print(f'{g:13s} {s}: peak {act.max():.3f} at {trunk[g][s]["peak_pct"]:3d}%  mean {act.mean():.3f}')
# leg muscles: SO vs CMC
hc,C=read_sto(f'{SIM}/CMC/{trial}/results/cmc_states_fixed.sto') if not trial.startswith('pitch') and trial not in ('stoop','squat') else ([],np.zeros((1,1))); tcmc=C[:,0]   # pitch, lifts: no CMC solution
legs={}; comp=[]
for name in h[1:]:
    if name in [a['name'] for a in added] or name in ('FX','FY','FZ','MX','MY','MZ') or name.endswith('_reserve') or name.startswith(('lumbar_','shoulder_','elbow_','pro_sup','wrist_','girdle_')): continue
    v=A[:,h.index(name)]; legs[name]={'act_t':v.round(3).tolist(),'cycle':cyc(v)}
    col=f'/forceset/{name}/activation'
    if col in hc:
        tt=t[(t>=tcmc[0])&(t<=tcmc[-1])]; so=np.interp(tt,t,v); cm=np.interp(tt,tcmc,C[:,hc.index(col)])
        r=float(np.corrcoef(so,cm)[0,1]) if so.std()>1e-6 and cm.std()>1e-6 else None
        comp.append((name,r,float(so.max()),float(cm.max())))
rs=[r for _,r,_,_ in comp if r is not None]
if rs: print(f'leg muscles SO vs CMC: n={len(rs)} r mean {np.mean(rs):.2f} median {np.median(rs):.2f}; low (<0.3):',[(n,round(r,2)) for n,r,_,_ in comp if r is not None and r<0.3][:12])
out={'trial':trial,'time':t.round(4).tolist(),'RFS1':RFS1,'RFS2':RFS2,'period':period,'window':[float(t[0]),float(t[-1])],'residuals':res,'lumbar_reserve_Nm':lum,'trunk':trunk,'legs':legs,
     'leg_so_vs_cmc':[{'name':n,'r':None if r is None else round(r,3),'so_peak':round(a,3),'cmc_peak':round(b,3)} for n,r,a,b in comp],
     'groups_ko':{'erector_il':'장늑근(요부)','erector_lt':'최장근','multifidus':'다열근','quad_lumb':'요방형근','rect_abd':'복직근','ext_obl':'외복사근','int_obl':'내복사근','trans_abd':'복횡근','psoas_lumbar':'대요근(요추부)'},
     'method':'Static Optimization (OpenSim 4.6 AnalyzeTool, activation^2, muscle physiology on) on '+('the 5 Hz low-passed IK' if trial in ('stoop','squat') else 'the RRA-adjusted')+' kinematics and measured GRF, with 166 lumbar/abdominal fascicles transplanted from the Bruno 2015 / Allaire 2020 thoracolumbar model (single lumbar joint, neutral-pose path points)'}
json.dump(out,open(f'/home/user/gait-card/trunk/so_{trial}.json','w'))
print('saved trunk/so_%s.json'%trial)
