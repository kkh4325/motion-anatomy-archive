"""Re-run only the CMC step of the ascent-II (Lencioni StepUp, key stairsup2) pipeline with modified optimizer settings.
The first attempt with the stairs2 settings (fast target, tolerance 1e-4) stopped at 2.595 s: 'Ipopt: Search direction becomes too small'.
RRA x3, force scaling and ID of run_pipeline_stairsup2.py are kept; only cmc_setup_stairsup2_retry.xml is generated and run.
usage: python3 rerun_cmc_stairsup2.py [--tol 1e-3] [--step 1e-4] [--slow] [--maxiter 2000]"""
import opensim as osim, os, re, time, argparse, shutil
ap=argparse.ArgumentParser(); ap.add_argument('--tol',type=float,default=1e-3); ap.add_argument('--step',type=float,default=1e-4); ap.add_argument('--slow',action='store_true'); ap.add_argument('--maxiter',type=int,default=2000)
a=ap.parse_args()
SIM=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(SIM,'CMC','stairsup2'); os.chdir(D)
s=open('cmc_setup_stairsup2.xml').read()
s=re.sub(r'<optimization_convergence_tolerance>[^<]+',f'<optimization_convergence_tolerance>{a.tol:g}',s)
s=re.sub(r'<numerical_derivative_step_size>[^<]+',f'<numerical_derivative_step_size>{a.step:g}',s)
s=re.sub(r'<use_fast_optimization_target>[^<]+',f'<use_fast_optimization_target>{"false" if a.slow else "true"}',s)
s=re.sub(r'<optimizer_max_iterations>[^<]+',f'<optimizer_max_iterations>{a.maxiter}',s)
open('cmc_setup_stairsup2_retry.xml','w').write(s)
if os.path.isdir('results'): shutil.rmtree('results')
t=time.time(); print('CMC retry',vars(a),flush=True); ok=osim.CMCTool('cmc_setup_stairsup2_retry.xml').run(); print('CMC returned',ok,'in %.1f min'%((time.time()-t)/60),flush=True)
print('results:',sorted(os.listdir('results')) if os.path.isdir('results') else 'none')
