"""Stand-to-sit pipeline for the Gait120 trial (S013, key sit; Rajagopal 2016 model with measured trunk and arms): RRA x3 (mass adjustments) -> muscle force scaling
(Handsfield 2014 muscle-volume regression, generic 75.3 kg/1.70 m -> subject mass and measured height; vmax 15)
-> muscle refinement for deep hip/knee flexion (refine_muscles_lai.py, Lai 2017) -> seat load split
between pelvis and thighs (sit/split_seat_load_sit.py) -> CMC -> ID.
Scale/IK: sit/make_ik_sit.py; foot split and seat force: sit/reconstruct_seat_sit.py; setups: sit/make_dynamics_sit.py. usage: run_pipeline_sit.py"""
import opensim as osim, os, re, sys, time, json
SIM=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(SIM,'opensim_pipeline_sit_dyn.log')
osim.Logger.removeFileSink(); osim.Logger.addFileSink(LOG); osim.ModelVisualizer.addDirToGeometrySearchPaths(os.path.join(SIM,'Geometry'))
EV=json.load(open('/home/user/gait-card/sit/sit_events.json')); H=EV['height_m']   # measured stature
def step(name): print(f'\n===== {name} @ {time.strftime("%H:%M:%S")} =====',flush=True)
def model_mass(m): return sum(m.getBodySet().get(i).getMass() for i in range(m.getBodySet().getSize()))
def log_len(): return os.path.getsize(LOG) if os.path.exists(LOG) else 0
def mass_change_since(pos):
    with open(LOG,encoding='utf-8',errors='ignore') as f: f.seek(pos); txt=f.read()
    hits=re.findall(r'[Tt]otal mass change:\s*(-?[0-9.]+)',txt); com=re.findall(r'Mass Center \(COM\) adjustment:.*',txt)
    if com: print('  ',com[-1].strip(),flush=True)
    return float(hits[-1]) if hits else None
def apply_mass_change(path,dm):
    m=osim.Model(path); tot=model_mass(m); f=(tot+dm)/tot; bs=m.getBodySet()
    for i in range(bs.getSize()): bs.get(i).setMass(bs.get(i).getMass()*f)
    m.printToXML(path); print(f'  mass {tot:.3f} -> {tot+dm:.3f} (factor {f:.5f})',flush=True)
t0=time.time(); os.chdir(os.path.join(SIM,'RRA','sit'))
for k in (1,2,3):
    step(f'RRA {k}'); pos=log_len(); osim.RRATool(f'rra_setup_sit_{k}.xml').run()
    dm=mass_change_since(pos); print(f'  RRA{k} suggested dMass =',dm,flush=True)
    if dm is not None: apply_mass_change(f'subject_sit_rra{k}.osim',dm)
step('Force scaling')
m=osim.Model('subject_sit_rra3.osim'); mass=model_mass(m)
Vg=47.05*75.337*1.70+1289.6; Vs=47.05*mass*H+1289.6; fs=Vs/Vg
mus=m.getMuscles()
for i in range(mus.getSize()):
    mu=mus.get(i); mu.setMaxIsometricForce(fs*mu.getMaxIsometricForce()); mu.setMaxContractionVelocity(15.0)
out=os.path.join(SIM,'CMC','sit','subject_sit_adjusted.osim'); m.printToXML(out)
json.dump({'mass_kg':mass,'height_m':H,'force_factor':fs,'vmax':15},open(os.path.join(SIM,'CMC','sit','force_scaling.json'),'w'),indent=1)
print(f'  mass {mass:.2f} height est {H:.3f} force factor {fs:.4f}, model -> {out}',flush=True)
step('Muscle refinement (Lai 2017)')   # needs RajagopalLaiUhlrich2023.osim from github.com/opensim-org/opensim-models (Models/Rajagopal)
import shutil, subprocess
base=out.replace('.osim','_rajagopal2016.osim'); shutil.copy(out,base)
subprocess.run([sys.executable,'-I',os.path.join(SIM,'refine_muscles_lai.py'),os.path.join(SIM,'generic_unscaled.osim'),os.environ.get('LAI_MODEL','/home/user/ext/lai/RLU2023.osim'),'/home/user/gait-card/sts/scale_ik_summary_sts.json',base,out],check=True)
step('Seat load split (pelvis / thighs)'); subprocess.run([sys.executable,'/home/user/gait-card/sit/split_seat_load_sit.py'],check=True)
step('CMC'); os.chdir(os.path.join(SIM,'CMC','sit')); osim.CMCTool('cmc_setup_sit.xml').run()
step('ID'); os.chdir(os.path.join(SIM,'ID')); osim.InverseDynamicsTool('id_setup_sit.xml').run()
print(f'\nALL DONE in {(time.time()-t0)/60:.1f} min',flush=True)
