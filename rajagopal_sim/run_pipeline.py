"""Replicates scripts/makeSimulation.m ('walk') from the OpenSim Rajagopal pipeline using the Python API."""
import opensim as osim, os, re, sys, time
SIM=os.path.dirname(os.path.abspath(__file__))
LOG=os.path.join(SIM,'opensim_pipeline.log')
osim.Logger.removeFileSink()
osim.Logger.addFileSink(LOG)
osim.ModelVisualizer.addDirToGeometrySearchPaths(os.path.join(SIM,'Geometry'))
def step(name):
    print(f'\n===== {name} @ {time.strftime("%H:%M:%S")} =====',flush=True)
def model_mass(m):
    return sum(m.getBodySet().get(i).getMass() for i in range(m.getBodySet().getSize()))
def last_mass_change():
    txt=open(LOG,encoding='utf-8',errors='ignore').read()
    hits=re.findall(r'[Tt]otal mass change:\s*(-?[0-9.]+)',txt)
    return float(hits[-1]) if hits else None
def apply_mass_change(path,dm):
    m=osim.Model(path); tot=model_mass(m); f=(tot+dm)/tot
    bs=m.getBodySet()
    for i in range(bs.getSize()): bs.get(i).setMass(bs.get(i).getMass()*f)
    m.printToXML(path); print(f'  mass {tot:.3f} -> {tot+dm:.3f} (factor {f:.5f})',flush=True)
t0=time.time()
# ---- Scale
step('Scale'); os.chdir(os.path.join(SIM,'Scale'))
osim.ScaleTool('scale_setup_walk_scaleOnly.xml').run()
osim.ScaleTool('scale_setup_walk.xml').run()
# ---- IK
step('IK'); os.chdir(os.path.join(SIM,'IK')); os.makedirs('results_walk',exist_ok=True)
osim.InverseKinematicsTool('ik_setup_walk.xml').run()
# ---- RRA 1
step('RRA 1'); os.chdir(os.path.join(SIM,'RRA','walk'))
osim.RRATool('rra_setup_walk_1.xml').run()
dm=last_mass_change(); print('  RRA1 suggested dMass =',dm,flush=True)
if dm is not None: apply_mass_change('subject_walk_rra1.osim',dm)
# ---- RRA 2
step('RRA 2')
osim.RRATool('rra_setup_walk_2.xml').run()
dm=last_mass_change(); print('  RRA2 suggested dMass =',dm,flush=True)
if dm is not None: apply_mass_change('subject_walk_rra2.osim',dm)
# ---- muscle force scaling (as in MATLAB: generic==scaled model, heights 1.70 -> 1.83) and vmax
step('Force scaling')
m=osim.Model('subject_walk_rra2.osim'); mass=model_mass(m)
Vg=47.05*mass*1.70+1289.6; Vs=47.05*mass*1.83+1289.6; fs=Vs/Vg
mus=m.getMuscles()
for i in range(mus.getSize()):
    mu=mus.get(i); mu.setMaxIsometricForce(fs*mu.getMaxIsometricForce()); mu.setMaxContractionVelocity(15.0)
out=os.path.join(SIM,'CMC','walk','subject_walk_adjusted.osim'); m.printToXML(out); print(f'  force factor {fs:.4f}, model -> {out}',flush=True)
# ---- CMC
step('CMC'); os.chdir(os.path.join(SIM,'CMC','walk'))
osim.CMCTool('cmc_setup_walk.xml').run()
# ---- ID
step('ID'); os.chdir(os.path.join(SIM,'ID')); os.makedirs('results_walk',exist_ok=True)
osim.InverseDynamicsTool('id_setup_walk.xml').run()
print(f'\nALL DONE in {(time.time()-t0)/60:.1f} min',flush=True)
