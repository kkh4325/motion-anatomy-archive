# -*- coding: utf-8 -*-
"""Pitching pipeline (OpenBiomechanics pitch, key pitch): RRA x2 with mass adjustment -> muscle force scaling (Handsfield 2014) -> muscle refinement for deep hip and
knee flexion (Lai 2017) -> CMC -> ID. Scale/IK: pitch/make_scale_ik_pitch.py; setups: pitch/make_dynamics_pitch.py. usage: run_pipeline_pitch.py [rra|cmc]"""
import os; K=os.environ.get('GC_PK','pitch')   # key of the pitching trial: pitch (Card 07), pitch2 (Card 08)
import opensim as osim, os, re, sys, time, json, shutil, subprocess
SIM=os.path.dirname(os.path.abspath(__file__)); STAGE=sys.argv[1] if len(sys.argv)>1 else 'all'; LOG=os.path.join(SIM,f'opensim_pipeline_{K}_dyn.log')
osim.Logger.removeFileSink(); osim.Logger.addFileSink(LOG); osim.ModelVisualizer.addDirToGeometrySearchPaths(os.path.join(SIM,'Geometry')); H=json.load(open('/home/user/gait-card/pitch/trials.json'))[K]['height_m']
def step(n): print(f'\n===== {n} @ {time.strftime("%H:%M:%S")} =====',flush=True)
def model_mass(m): return sum(m.getBodySet().get(i).getMass() for i in range(m.getBodySet().getSize()))
def mass_change_since(pos):
    with open(LOG,encoding='utf-8',errors='ignore') as f: f.seek(pos); txt=f.read()
    hits=re.findall(r'[Tt]otal mass change:\s*(-?[0-9.]+)',txt); com=re.findall(r'Mass Center \(COM\) adjustment:.*',txt)
    if com: print('  ',com[-1].strip(),flush=True)
    return float(hits[-1]) if hits else None
def apply_mass_change(path,dm):
    m=osim.Model(path); tot=model_mass(m); f=(tot+dm)/tot; bs=m.getBodySet()
    for i in range(bs.getSize()): bs.get(i).setMass(bs.get(i).getMass()*f)
    m.printToXML(path); print(f'  mass {tot:.3f} -> {tot+dm:.3f} (factor {f:.5f})',flush=True)
if STAGE in ('all','rra'):
    os.chdir(os.path.join(SIM,'RRA',K))
    for k in (1,2):
        step(f'RRA {k}'); pos=os.path.getsize(LOG) if os.path.exists(LOG) else 0; osim.RRATool(f'rra_setup_{K}_{k}.xml').run()
        dm=mass_change_since(pos); print(f'  RRA{k} suggested dMass =',dm,flush=True)
        if k==1:                                                             # RRA asks for the 10 cm cap sideways (its proxy for every moment error); limit the shift to 3 cm
            m0=osim.Model(f'../../Scale/subject_scaled_{K}_dyn.osim'); a=m0.getBodySet().get('torso').getMassCenter().to_numpy().copy(); m=osim.Model(f'subject_{K}_rra1.osim'); b=m.getBodySet().get('torso').getMassCenter().to_numpy().copy()
            d=[max(-0.03,min(0.03,float(v))) for v in b-a]; m.updBodySet().get('torso').setMassCenter(osim.Vec3(*[float(a[i]+d[i]) for i in range(3)])); m.printToXML(f'subject_{K}_rra1.osim'); print('  torso COM shift asked',(b-a).round(3),'used',d,flush=True)
        if not os.path.exists(f'subject_{K}_rra{k}.osim') or k>1: shutil.copy(f'subject_{K}_rra{k-1}.osim',f'subject_{K}_rra{k}.osim')
        if dm is not None: apply_mass_change(f'subject_{K}_rra{k}.osim',max(-1.0,min(1.0,dm)))
    step('Force scaling'); m=osim.Model(f'subject_{K}_rra2.osim'); mass=model_mass(m); fs=(47.05*mass*H+1289.6)/(47.05*75.337*1.70+1289.6); mus=m.getMuscles()
    for i in range(mus.getSize()): mu=mus.get(i); mu.setMaxIsometricForce(fs*mu.getMaxIsometricForce()); mu.setMaxContractionVelocity(15.0)
    out=os.path.join(SIM,'CMC',K,f'subject_{K}_adjusted.osim'); m.printToXML(out); json.dump({'mass_kg':mass,'height_m':H,'force_factor':fs,'vmax':15},open(os.path.join(SIM,'CMC',K,'force_scaling.json'),'w'),indent=1); print('  force factor',fs,flush=True)
    step('Muscle refinement (Lai 2017)'); base=out.replace('.osim','_rajagopal2016.osim'); shutil.copy(out,base)
    subprocess.run([sys.executable,'-I',os.path.join(SIM,'refine_muscles_lai.py'),os.path.join(SIM,'generic_unscaled.osim'),os.environ.get('LAI_MODEL','/home/user/ext/lai/RLU2023.osim'),f'/home/user/gait-card/pitch/scale_ik_summary_{K}.json',base,out],check=True)
    step('ID'); os.chdir(os.path.join(SIM,'ID')); osim.InverseDynamicsTool(f'id_setup_{K}.xml').run()
if STAGE in ('all','cmc'): step('CMC'); os.chdir(os.path.join(SIM,'CMC',K)); osim.CMCTool(f'cmc_setup_{K}.xml').run()
step('DONE')
