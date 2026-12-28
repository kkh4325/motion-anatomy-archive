# -*- coding: utf-8 -*-
"""Static optimization (leg muscles + transplanted trunk fascicles) of one MMH lift in time windows that run at the same time, then joined.
usage: python3 lift/run_so_lift.py stoop|squat [n windows = 4]   (after trunk/transplant_trunk.py <key>)   env GC_STEP = kinematics rows per solution (default 6 = 25 ms)"""
import re,os,sys,subprocess,json,time,numpy as np
K=sys.argv[1]; NW=int(sys.argv[2]) if len(sys.argv)>2 else 4; D=f'/home/user/gait-card/rajagopal_sim/CMC/{K}'; os.chdir(D); STEP=int(os.environ.get('GC_STEP','6')); s=open(f'so_setup_{K}.xml').read()
g=lambda k: float(re.search(rf'<{k}>([^<]*)',s).group(1)); E=np.linspace(g('initial_time'),g('final_time'),NW+1); E=np.r_[np.round(E[:-1]*240)/240,E[-1]]; P=[]; T=time.time()
for k in range(NW):
    x=re.sub(r'<(initial_time|start_time)>[^<]*',lambda m:f'<{m.group(1)}>{E[k]:.6f}',s); x=re.sub(r'<(final_time|end_time)>[^<]*',lambda m:f'<{m.group(1)}>{E[k+1]:.6f}',x)
    x=re.sub(r'<step_interval>[^<]*',f'<step_interval>{STEP}',x).replace('<results_directory>results_so<',f'<results_directory>results_so_{k}<'); open(f'so_part_{k}.xml','w').write(x)
    P.append(subprocess.Popen([sys.executable,'-c',f"import opensim as o; o.Logger.setLevelString('warn'); o.ModelVisualizer.addDirToGeometrySearchPaths('../../Geometry'); o.AnalyzeTool('so_part_{k}.xml').run()"],stdout=open(f'so_part_{k}.log','w'),stderr=subprocess.STDOUT))
rc=[p.wait() for p in P]; print(K,'exit',rc,round(time.time()-T),'s'); os.makedirs('results_so',exist_ok=True)
for q in ('activation','force'):
    rows=[]
    for k in range(NW):
        L=open(f'results_so_{k}/so_{K}_StaticOptimization_{q}.sto').read().split('\n'); i=[n for n,l in enumerate(L) if l.startswith('time')][0]; head=L[:i+1]; rows+=[l for l in L[i+1:] if l.strip()]
    keep=[]; last=-1
    for l in rows:
        t=float(l.split()[0])
        if t>last+1e-6: keep.append(l); last=t
    head=[f'nRows={len(keep)}' if l.startswith('nRows') else l for l in head]; open(f'results_so/so_{K}_StaticOptimization_{q}.sto','w').write('\n'.join(head+keep)+'\n')
print(K,'joined',len(keep),'rows; failure messages',{k:len(re.findall('failed|infeasible|constraint',open(f'so_part_{k}.log').read(),re.I)) for k in range(NW)})
