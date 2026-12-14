"""Build gait-card data from the Rajagopal 2016 walking pipeline run (OpenSim 4.6): IK, ID, CMC, GRF + EMG comparison."""
import numpy as np, json, re
SIM='/home/user/gait-card/rajagopal_sim'
def read(p):
    L=open(p).read().split('\n'); i=L.index('endheader')+1
    while not L[i].strip(): i+=1
    h=L[i].strip().split('\t'); d=np.array([[float(x) for x in l.split()] for l in L[i+1:] if l.strip()]); return h,d
ikh,ik=read(f'{SIM}/IK/results_walk/ik_output_walk.mot')
idh,idd=read(f'{SIM}/ID/results_walk/inverse_dynamics.sto')
gh,grf=read(f'{SIM}/ExpData/grf_walk.mot')
sh,st=read(f'{SIM}/CMC/walk/results/cmc_states_fixed.sto')
mass=sum(float(m) for m in re.findall(r'<mass>([^<]+)</mass>',open(f'{SIM}/CMC/walk/subject_walk_adjusted.osim').read()))
HS1,TO,HS2=0.248,1.024,1.3925; cyc=HS2-HS1; stance=round((TO-HS1)/cyc*100,1)
pct=np.arange(0,101); tg=HS1+pct/100*cyc
def series(h,d,col,scale=1.0,stitch=True):
    t=d[:,0]; v=d[:,h.index(col)]*scale; out=np.full(len(tg),np.nan); src=np.zeros(len(tg),int)
    for i,tt in enumerate(tg):
        if t[0]-1e-9<=tt<=t[-1]+1e-9: out[i]=np.interp(tt,t,v); src[i]=1
        elif stitch and t[0]-1e-9<=tt+cyc<=t[-1]+1e-9: out[i]=np.interp(tt+cyc,t,v); src[i]=2
    return out,src
def rnd(a,n): return [None if np.isnan(x) else round(float(x),n) for x in a]
ang=lambda c: rnd(series(ikh,ik,c)[0],2)
angles={'pelvis_tilt':ang('pelvis_tilt'),'hip_flexion':ang('hip_flexion_r'),'hip_adduction':ang('hip_adduction_r'),'knee_flexion':ang('knee_angle_r'),'ankle_dorsiflexion':ang('ankle_angle_r'),'subtalar':ang('subtalar_angle_r')}
BW=mass*9.81
grfn={'vertical':rnd(series(gh,grf,'ground_force_r_vy',1/BW)[0],3),'anteroposterior':rnd(series(gh,grf,'ground_force_r_vx',1/BW)[0],3)}
m_h,src_id=series(idh,idd,'hip_flexion_r_moment',1/mass); m_k,_=series(idh,idd,'knee_angle_r_moment',-1/mass); m_a,_=series(idh,idd,'ankle_angle_r_moment',1/mass)
mom={'hip_flexion_moment':rnd(m_h,3),'knee_extension_moment':rnd(m_k,3),'ankle_dorsiflexion_moment':rnd(m_a,3)}
musc={'glut_max':['glmax1','glmax2','glmax3'],'glut_med':['glmed1','glmed2','glmed3'],'iliopsoas':['iliacus','psoas'],'rect_fem':['recfem'],'vasti':['vasmed','vasint','vaslat'],
 'hamstrings':['semimem','semiten','bflh'],'bifemsh':['bfsh'],'gastroc':['gasmed','gaslat'],'soleus':['soleus'],'tib_ant':['tibant'],'tib_post':['tibpost'],'peroneals':['perlong','perbrev'],
 'add_mag':['addmagDist','addmagIsch','addmagMid','addmagProx'],'tfl':['tfl']}
act={}; src_cmc=None
for k,ms in musc.items():
    arrs=[]
    for m in ms:
        a,s=series(sh,st,f'/forceset/{m}_r/activation'); arrs.append(a); src_cmc=s
    act[k]=rnd(np.mean(arrs,axis=0),3)
phases=[('IC','Initial contact',0,2),('LR','Loading response',2,12),('MSt','Mid stance',12,31),('TSt','Terminal stance',31,50),('PSw','Pre-swing',50,62),('ISw','Initial swing',62,75),('MSw','Mid swing',75,87),('TSw','Terminal swing',87,100)]
phase_act={ab:{k:round(float(np.nanmean([x for x in v[a:b+1] if x is not None])),3) for k,v in act.items()} for ab,_,a,b in phases}
old=json.load(open('/home/user/gait-card/gait_card_data.json'))
V=json.load(open('/home/user/gait-card/emg/emg_cmc_validation.json')); Q=json.load(open(f'{SIM}/quality_summary.json'))
# IK marker RMS from log (IK frames only)
rms=[float(x) for x in re.findall(r'Frame \d+ \(t = [\d.]+\):\s+total squared error = [\d.e+-]+, marker error: RMS = ([\d.e+-]+)',open(f'{SIM}/opensim_pipeline.log').read())]
ik_rms_cm=round(100*float(np.mean(rms)),2) if rms else None
# walking speed from pelvis_tx over the cycle
tx=ik[:,ikh.index('pelvis_tx')]; speed=(np.interp(HS2,ik[:,0],tx)-np.interp(HS1,ik[:,0],tx))/cyc
emg={'channels':{ch:{k:d[k] for k in ('kor','muscles','r','lag_ms','onoff_agree','emg_peak_in_window','cmc_peak','cycle_emg','cycle_cmc','cycle_src')} for ch,d in V['channels'].items()},
     'summary':V['summary'],'window_s':V['window'],'processing':'band-pass 30–500 Hz(4차 Butterworth, 영위상) → 전파 정류 → low-pass 6 Hz → 시행 최대값으로 정규화 (.anc 원시 신호 1000 Hz)'}
sim={'tool':'OpenSim 4.6 (Python API, 2026-12-09)','pipeline':'Scale → IK → RRA ×2 (질량 보정) → 근력 1.07배 보정 → CMC → ID','subject':'Rajagopal 2016 예제 피험자 (subject11, 자유 속도 보행 trial03)',
     'mass_kg':round(mass,1),'speed_m_s':round(float(speed),2),'ik_marker_rms_cm':ik_rms_cm,'rra2_residuals':Q['rra2'],'cmc_residuals':Q['cmc'],'cmc_reserve_max_Nm':Q['cmc_reserves_max'],
     'cmc_tracking_max_rms_deg':round(max(v['rms'] for k,v in Q['cmc_track'].items() if v['unit']=='deg'),2),
     'id_stitch_pct':int(np.argmax(src_id==1)),'cmc_stitch_pct':int(np.argmax(src_cmc==1))}
out={'source':{'model_anatomy':'Rajagopal2016.osim (opensim-models repo, OpenSim 4.5 format)','gait_trial':'Rajagopal 2016 example subject (subject11 free-speed walking trial03), right leg cycle; OpenSim 4.6 Scale/IK/RRA/CMC/ID run 2026-12-09',
  'subject_mass_kg':round(mass,1),'cycle':{'HS':HS1,'TO':TO,'HS_next':HS2,'duration_s':round(cyc,4),'stance_pct':stance},'id_coverage_pct':100},
 'pct':pct.tolist(),'angles':angles,'grf_BW':grfn,'moments_Nm_per_kg':mom,'activation':act,'phase_activation':phase_act,
 'phases':[{'abbr':a,'name':n,'start':s,'end':e} for a,n,s,e in phases],'rajagopal_muscles':old['rajagopal_muscles'],'emg':emg,'simulation':sim}
json.dump(out,open('/home/user/gait-card/gait_card_data_rajagopal.json','w'),ensure_ascii=False)
# ---- numbers for the memo
print('mass',round(mass,1),'cycle',round(cyc,4),'stance%',stance,'speed',round(float(speed),2),'IK rms cm',ik_rms_cm,'stitch id/cmc',sim['id_stitch_pct'],sim['cmc_stitch_pct'])
A=angles; M=mom
def pk(v,fn=max): vv=[(x,i) for i,x in enumerate(v) if x is not None]; return fn(vv)
print('knee flex max',pk(A['knee_flexion']),' LR knee max(0-12)',max(x for x in A['knee_flexion'][:13]),' knee min',pk(A['knee_flexion'],min))
print('hip flex max/min',pk(A['hip_flexion']),pk(A['hip_flexion'],min),' ankle DF max',pk(A['ankle_dorsiflexion']),' ankle PF min',pk(A['ankle_dorsiflexion'],min))
print('knee ext moment max',pk(M['knee_extension_moment']),' knee flex moment min',pk(M['knee_extension_moment'],min))
print('ankle PF moment peak',pk(M['ankle_dorsiflexion_moment'],min),' hip flex moment max/min',pk(M['hip_flexion_moment']),pk(M['hip_flexion_moment'],min))
g=grfn['vertical']; print('GRF peaks',max(g[:30]),g.index(max(g[:30])),max(g[30:68]),30+g[30:68].index(max(g[30:68])),' AP at 10%:',grfn['anteroposterior'][10],' AP at 55%:',grfn['anteroposterior'][55])
for k in ['soleus','gastroc','tib_ant','iliopsoas','vasti','glut_med','glut_max','hamstrings']: print(k,'peak',pk(act[k]))
for ab in phase_act: print(ab,sorted(phase_act[ab].items(),key=lambda x:-x[1])[:3])
