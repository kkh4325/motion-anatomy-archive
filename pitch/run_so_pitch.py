# -*- coding: utf-8 -*-
"""Static optimization of the pitching trial (legs + trunk fascicles) in four time windows at once, then joined. CMC finds no solution when the lead hip is
folded at the top of the leg lift (0.87 s), so the leg muscles come from static optimization here, unlike the other cards.
usage: python3 pitch/run_so_pitch.py   (after trunk/transplant_trunk.py pitch)   env GC_STEP = kinematics rows per solution (default 4 = 2.8 ms)"""
import os; K=os.environ.get('GC_PK','pitch')   # key of the pitching trial: pitch (Card 07), pitch2 (Card 08)
import re,os,sys,subprocess,json,time,numpy as np
D=f'/home/user/gait-card/rajagopal_sim/CMC/{K}'; os.chdir(D); STEP=int(os.environ.get('GC_STEP','4')); s=open(f'so_setup_{K}.xml').read(); t0,t1=json.load(open(f'/home/user/gait-card/pitch/{K}_events.json'))['cmc_window']
SP=json.load(open('/home/user/gait-card/pitch/trials.json'))[K].get('so_splits'); E=np.array([t0,*SP,t1]) if SP else np.linspace(t0,t1,5)   # the tool needs a fibre equilibrium of every fascicle at the start of a window; so_splits avoids instants where one has none
P=[]; T=time.time()
for k in range(4):
    x=re.sub(r'<(initial_time|start_time)>[^<]*',lambda m:f'<{m.group(1)}>{E[k]:.5f}',s); x=re.sub(r'<(final_time|end_time)>[^<]*',lambda m:f'<{m.group(1)}>{E[k+1]:.5f}',x)
    x=re.sub(r'<step_interval>[^<]*',f'<step_interval>{STEP}',x).replace('<results_directory>results_so<',f'<results_directory>results_so_{k}<'); open(f'so_part_{k}.xml','w').write(x)
    P.append(subprocess.Popen([sys.executable,'-c',f"import opensim as o; o.Logger.setLevelString('warn'); o.ModelVisualizer.addDirToGeometrySearchPaths('../../Geometry'); o.AnalyzeTool('so_part_{k}.xml').run()"],stdout=open(f'so_part_{k}.log','w'),stderr=subprocess.STDOUT))
rc=[p.wait() for p in P]; print('exit',rc,round(time.time()-T),'s')
os.makedirs('results_so',exist_ok=True)
for q in ('activation','force'):
    rows=[]; head=None
    for k in range(4):
        L=open(f'results_so_{k}/so_{K}_StaticOptimization_{q}.sto').read().split('\n'); i=[n for n,l in enumerate(L) if l.startswith('time')][0]; head=L[:i+1]; rows+=[l for l in L[i+1:] if l.strip()]
    keep=[]; last=-1
    for l in rows:
        t=float(l.split()[0])
        if t>last+1e-6: keep.append(l); last=t
    head=[f'nRows={len(keep)}' if l.startswith('nRows') else l for l in head]; open(f'results_so/so_{K}_StaticOptimization_{q}.sto','w').write('\n'.join(head+keep)+'\n')
print('joined',len(keep),'rows',keep[0].split()[0],keep[-1].split()[0]); print('warnings',{k:open(f'so_part_{k}.log').read().count('Optimiz') for k in range(4)})
