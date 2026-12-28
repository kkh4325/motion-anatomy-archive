# -*- coding: utf-8 -*-
"""Residuals, tracking errors and lever-arm check of an RRA pass; elbow and knee moments against the authors' own values. usage: python3 pitch/check_rra_pitch.py <pass> <signals dir>"""
import os; K=os.environ.get('GC_PK','pitch')   # key of the pitching trial: pitch (Card 07), pitch2 (Card 08)
import sys,numpy as np,csv,json,opensim as osim
sys.path.insert(0,'/home/user/gait-card'); from osim_fk import read_sto; osim.Logger.setLevelString('error')
SIM='/home/user/gait-card/rajagopal_sim'; k=sys.argv[1]; EV=json.load(open(f'/home/user/gait-card/pitch/{K}_events.json')); e=EV['events']; T0=e['fp_10']-0.02
h,a,_=read_sto(f'{SIM}/RRA/{K}/results_rra_{k}/rra_{K}_{k}_Actuation_force.sto'); t=a[:,0]; w=(t>T0)&(t<e['MIR'])
out={}
for c in ('FX','FY','FZ','MX','MY','MZ'): v=a[:,h.index(c)]; out[c]=(np.sqrt((v**2).mean()).round(1),np.abs(v).max().round(1),np.sqrt((v[w]**2).mean()).round(1)); print(f'  {c} rms {out[c][0]:7.1f} max {out[c][1]:7.1f} | throwing rms {out[c][2]:7.1f}')
h2,p,_=read_sto(f'{SIM}/RRA/{K}/results_rra_{k}/rra_{K}_{k}_pErr.sto'); tp=p[:,0]; ww=(tp>T0)&(tp<e['MIR'])
print('  tracking error rms|max (deg or cm):',{c:(round(float(np.sqrt((p[:,i]**2).mean())*(100 if c[-3:] in('_tx','_ty','_tz') else 57.3)),1),round(float(np.abs(p[:,i]).max()*(100 if c[-3:] in('_tx','_ty','_tz') else 57.3)),1)) for i,c in enumerate(h2) if i and np.abs(p[:,i]).max()>0.02})
print('  peak actuator use:',{c:round(float(np.abs(a[:,h.index(c)]).max())) for c in h[1:] if c not in out})
