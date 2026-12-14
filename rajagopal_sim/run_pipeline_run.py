"""Replicates scripts/makeSimulation.m ('run') from the OpenSim Rajagopal pipeline using the Python API.
Scale -> IK -> RRA x3 (mass adjustments) -> force scaling (height 1.70 -> 1.78, vmax 15) -> CMC -> ID."""
import opensim as osim, os, re, sys, time
SIM=os.path.dirname(os.path.abspath(__file__))
LOG=os.path.join(SIM,'opensim_pipeline_run.log')
osim.Logger.removeFileSink()
osim.Logger.addFileSink(LOG)
osim.ModelVisualizer.addDirToGeometrySearchPaths(os.path.join(SIM,'Geometry'))
def step(name):
    print(f'\n===== {name} @ {time.strftime("%H:%M:%S")} =====',flush=True)
def model_mass(m):
    return sum(m.getBodySet().get(i).getMass() for i in range(m.getBodySet().getSize()))
def log_len():
    return os.path.getsize(LOG) if os.path.exists(LOG) else 0
def mass_change_since(pos):
    with open(LOG,encoding='utf-8',errors='ignore') as f:
        f.seek(pos); txt=f.read()
    hits=re.findall(r'[Tt]otal mass change:\s*(-?[0-9.]+)',txt)
    com=re.findall(r'Mass Center \(COM\) adjustment:.*',txt)
    if com: print('  ',com[-1].strip(),flush=True)
    return float(hits[-1]) if hits else None
def apply_mass_change(path,dm):
    m=osim.Model(path); tot=model_mass(m); f=(tot+dm)/tot
    bs=m.getBodySet()
    for i in range(bs.getSize()): bs.get(i).setMass(bs.get(i).getMass()*f)
    m.printToXML(path); print(f'  mass {tot:.3f} -> {tot+dm:.3f} (factor {f:.5f})',flush=True)
t0=time.time()
step('Scale'); os.chdir(os.path.join(SIM,'Scale'))
osim.ScaleTool('scale_setup_run.xml').run()
step('IK'); os.chdir(os.path.join(SIM,'IK')); os.makedirs('results_run',exist_ok=True)
osim.InverseKinematicsTool('ik_setup_run.xml').run()
os.chdir(os.path.join(SIM,'RRA','run'))
for k in (1,2,3):
    step(f'RRA {k}'); pos=log_len()
    osim.RRATool(f'rra_setup_run_{k}.xml').run()
    dm=mass_change_since(pos); print(f'  RRA{k} suggested dMass =',dm,flush=True)
    if dm is not None: apply_mass_change(f'subject_run_rra{k}.osim',dm)
step('Force scaling')
m=osim.Model('subject_run_rra3.osim'); mass=model_mass(m)
Vg=47.05*mass*1.70+1289.6; Vs=47.05*mass*1.78+1289.6; fs=Vs/Vg
mus=m.getMuscles()
for i in range(mus.getSize()):
    mu=mus.get(i); mu.setMaxIsometricForce(fs*mu.getMaxIsometricForce()); mu.setMaxContractionVelocity(15.0)
out=os.path.join(SIM,'CMC','run','subject_run_adjusted.osim'); m.printToXML(out); print(f'  mass {mass:.2f} force factor {fs:.4f}, model -> {out}',flush=True)
step('CMC'); os.chdir(os.path.join(SIM,'CMC','run'))
osim.CMCTool('cmc_setup_run.xml').run()
step('ID'); os.chdir(os.path.join(SIM,'ID')); os.makedirs('results_run',exist_ok=True)
osim.InverseDynamicsTool('id_setup_run.xml').run()
print(f'\nALL DONE in {(time.time()-t0)/60:.1f} min',flush=True)
