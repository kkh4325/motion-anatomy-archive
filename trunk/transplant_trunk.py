"""Transplant lumbar/abdominal muscle fascicles (Bruno 2015 / Allaire 2020 thoracolumbar model, as redistributed in
ross-wilkinson/opensim-model-fullBodyMuscleActuated, MIT) onto the subject's scaled Rajagopal 2016 model, which has a single
lumbar joint (pelvis -> torso). Only fascicles that cross the pelvis/sacrum -> spine/rib boundary are kept; their path
points are frozen at the neutral pose, expressed in the pelvis / torso frames, scaled with the subject's Scale factors,
and fiber/tendon lengths are scaled with the path-length ratio (as the Scale tool does). Then Static Optimization is run.
usage: python3 transplant_trunk.py walk|run|stairs|stairs2|stairsup|stairsup2|sts|sit|pitch|pitch2|stoop|squat  (stoop, squat: MMH lifts, no RRA/CMC, static optimization on filtered IK angles run in parallel windows by lift/run_so_lift.py; pitch, pitch2: OpenBiomechanics pitch, no CMC solution, so legs and trunk both come from the static optimization, run in parallel windows by pitch/run_so_pitch.py; sit: Gait120 stand-to-sit, like sts; sts = Gait120 sit-to-stand, handled like stairs2, third external force = reconstructed seat force; stairsup = Camargo stair ascent, handled like stairs; stairsup2 = Lencioni step-up, handled like stairs2)
stairs2 (Lencioni 2019): trunk and arms measured, lumbar coordinates free with the model's own 10 N·m lumbar actuators as reserves (as walk/run).
stairs: the Camargo 2021 trial has no torso markers, so the lumbar coordinates were locked (0 deg) for RRA/CMC; for SO they are
unlocked (the RRA kinematics hold them at 0) and weak lumbar reserve actuators (optimal force 10 N·m, as in the generic model) are
re-added so the transplanted fascicles have to balance the lumbar moment of a torso that moves rigidly with the pelvis."""
import opensim as osim, numpy as np, re, sys, os, json, time
trial=sys.argv[1] if len(sys.argv)>1 else 'walk'
SIM='/home/user/gait-card/rajagopal_sim'
SRC=next(p for p in ['/home/user/gait-card/data_external/cyclistFullBodyMuscle.osim','/tmp/claude-0/s/229636618750/scratchpad/dl/rw/opensim-model-fullBodyMuscleActuated/cyclistFullBodyMuscle.osim'] if os.path.exists(p))   # ross-wilkinson/opensim-model-fullBodyMuscleActuated (MIT)
osim.Logger.setLevelString('warn'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry')
cm=osim.Model(SRC); cs=cm.initSystem()
rm=osim.Model(f'{SIM}/generic_unscaled.osim'); rs=rm.initSystem()
def xf(model,state,body):
    T=model.getBodySet().get(body).getTransformInGround(state)
    R=np.array([[T.R().get(i,j) for j in range(3)] for i in range(3)]); p=np.array([T.p().get(i) for i in range(3)]); return R,p
Rcp,pcp=xf(cm,cs,'pelvis'); Rrp,prp=xf(rm,rs,'pelvis'); Rrt,prt=xf(rm,rs,'torso')
R_pt=Rrp.T@Rrt; o_pt=Rrp.T@(prt-prp)           # generic torso frame in pelvis frame
def to_pelvis(v3): return Rcp.T@(np.array([v3.get(i) for i in range(3)])-pcp)
def to_torso(pp): return R_pt.T@(pp-o_pt)
sx=open(f'{SIM}/Scale/scaleSet_applied_{"sts" if trial=="sit" else trial}.xml').read()
def scales(seg):
    m=re.search(r'<Scale>\s*<scales>([^<]+)</scales>\s*<segment>%s</segment>'%seg,sx); return np.array([float(x) for x in m.group(1).split()])
SC={'pelvis':scales('pelvis'),'torso':scales('torso')}
tm=osim.Model(f'{SIM}/CMC/{trial}/subject_{trial}_adjusted.osim')
if trial in ('stairs','stairsup'):
    for cn,an in (('lumbar_extension','lumbar_ext'),('lumbar_bending','lumbar_bend'),('lumbar_rotation','lumbar_rot')):
        tm.updCoordinateSet().get(cn).set_locked(False)
        ca=osim.CoordinateActuator(cn); ca.setName(an); ca.setOptimalForce(10.0); ca.setMinControl(-1e9); ca.setMaxControl(1e9); tm.addForce(ca)
    print('[stairs] lumbar coordinates unlocked for SO; lumbar_ext/bend/rot reserve actuators (10 N·m) added')
mass=sum(tm.getBodySet().get(i).getMass() for i in range(tm.getBodySet().getSize()))
H={'walk':1.83,'run':1.78,'stairs':1.671,'stairs2':1.74,'stairsup':1.671,'stairsup2':1.74,'sts':1.78,'sit':1.78,'stoop':1.73,'squat':1.73,**{k:json.load(open('/home/user/gait-card/pitch/trials.json'))[k]['height_m'] for k in ('pitch','pitch2')}}[trial]; fs=(47.05*mass*H+1289.6)/(47.05*mass*1.70+1289.6)
GROUP=[('IL_','erector_il'),('LTpL_','erector_lt'),('LTpT_','erector_lt'),('MF_','multifidus'),('E0_','ext_obl'),('IO','int_obl'),('QL_','quad_lumb'),('Ps_','psoas_lumbar'),('rect_abd','rect_abd'),('TR','trans_abd')]
def group_of(n):
    if n.startswith('TRI'): return None
    for pre,g in GROUP:
        if n.startswith(pre): return g
    return None
SPINE=('lumbar','thoracic','rib','sternum','Abdomen','head_neck','Abd_')
def cls(b):
    if b in ('pelvis','sacrum'): return 'pelvis'
    if b.startswith(SPINE): return 'torso'
    return None
frames={'pelvis':tm.getBodySet().get('pelvis'),'torso':tm.getBodySet().get('torso')}
added=[]; skipped={}; keep=[]
ms=cm.getMuscles()
for i in range(ms.getSize()):
    mu=ms.get(i); n=mu.getName(); g=group_of(n)
    if g is None: continue
    P=mu.getGeometryPath().getCurrentPath(cs); pts=[]; ok=True
    for k in range(P.getSize()):
        p=P.get(k); b=p.getParentFrame().findBaseFrame().getName(); c=cls(b)
        if c is None: ok=False; break
        pp=to_pelvis(p.getLocationInGround(cs)); pts.append((c, pp if c=='pelvis' else to_torso(pp)))
    if not ok: skipped.setdefault('other_body',[]).append(n); continue
    if len(set(c for c,_ in pts))<2: skipped.setdefault('no_cross',[]).append(n); continue
    gen=[loc for _,loc in pts]; scl=[(c,loc*SC[c]) for c,loc in pts]
    L=lambda A: sum(np.linalg.norm(A[j+1]-A[j]) for j in range(len(A)-1))
    ratio=L([x for _,x in scl])/L(gen)
    side='r' if n.endswith('_r') else 'l' if n.endswith('_l') else '?'
    new=osim.Thelen2003Muscle(n, mu.getMaxIsometricForce()*fs, mu.getOptimalFiberLength()*ratio, max(1e-4,mu.getTendonSlackLength()*ratio), mu.getPennationAngleAtOptimalFiberLength())
    new.setMaxContractionVelocity(mu.getMaxContractionVelocity())
    for k,(c,loc) in enumerate(scl): new.addNewPathPoint(f'{n}-P{k+1}', frames[c], osim.Vec3(float(loc[0]),float(loc[1]),float(loc[2])))
    tm.addForce(new); keep.append(new)
    added.append({'name':n,'group':g,'side':side,'fmax':round(mu.getMaxIsometricForce()*fs,1),'ofl':round(mu.getOptimalFiberLength()*ratio,4),'tsl':round(mu.getTendonSlackLength()*ratio,4),'n_pts':len(scl),'len_ratio':round(ratio,3),'src_fmax':round(mu.getMaxIsometricForce(),1)})
tm.finalizeConnections(); st=tm.initSystem()
# moment arm sanity check (neutral pose) about the lumbar coordinates
cset=tm.getCoordinateSet(); ma={}
for a in added:
    m=osim.Muscle.safeDownCast(tm.getForceSet().get(a['name']))
    a['ma_ext']=round(m.computeMomentArm(st,cset.get('lumbar_extension')),4); a['ma_bend']=round(m.computeMomentArm(st,cset.get('lumbar_bending')),4); a['ma_rot']=round(m.computeMomentArm(st,cset.get('lumbar_rotation')),4)
import collections
G=collections.defaultdict(list)
for a in added: G[(a['group'],a['side'])].append(a)
print(f'[{trial}] mass {mass:.2f} kg, force factor {fs:.4f}, scales pelvis {SC["pelvis"].round(3)} torso {SC["torso"].round(3)}')
print('added',len(added),'skipped',{k:len(v) for k,v in skipped.items()})
for (g,s),v in sorted(G.items()):
    F=np.array([a['fmax'] for a in v]); w=F/F.sum()
    print(f'  {g:14s} {s} n={len(v):3d} sumFmax={F.sum():7.0f} N  moment arm (Fmax-weighted, m): ext {np.dot(w,[a["ma_ext"] for a in v]):+.4f} bend {np.dot(w,[a["ma_bend"] for a in v]):+.4f} rot {np.dot(w,[a["ma_rot"] for a in v]):+.4f}')
if trial in ('sts','sit','stoop','squat'):   # deep trunk flexion at the single lumbar joint: fascicles that stay beyond 2.2 optimal fibre lengths during the whole movement have no active force left (Gaussian f-l < 0.04) and their initial equilibrium cannot be solved -> leave them out (MF_m5s: no equilibrium only in the bent phase of the stoop lift, lift/scan_windows.py; left out of both lifts; transversus abdominis TR5 also left out of both: its straight neutral-pose path crosses behind the lumbar joint beyond ~50 deg flexion, moment arm -3 cm -> +2.4 cm, and the optimization then uses it as a back extensor at full activation)
    import math
    low={a['name']:0.0 for a in added}
    for KF in ([f'{SIM}/CMC/{k}/kinematics_{k}.sto' for k in ('stoop','squat')] if trial in ('stoop','squat') else [f'{SIM}/RRA/{trial}/results_rra_3/rra_{trial}_3_Kinematics_q.sto']):   # the two lifts are compared, so a fascicle left out in one is left out in both
        KQ=open(KF).read().split('\n'); kh=[k for k,l in enumerate(KQ) if l.startswith('time')][-1]; kn=[h.strip() for h in KQ[kh].split('\t')]; kd=np.array([[float(x) for x in l.split()] for l in KQ[kh+1:] if l.strip()])
        lw={a['name']:9.0 for a in added}
        for r in kd[::50]:
            for k,h in enumerate(kn[1:],1):
                if cset.contains(h) and not cset.get(h).getDefaultLocked(): cset.get(h).setValue(st,math.radians(r[k]) if cset.get(h).getMotionType()==1 else r[k],False)
            tm.assemble(st); tm.realizePosition(st)
            for a in added: mu_=tm.getMuscles().get(a['name']); lw[a['name']]=min(lw[a['name']],(mu_.getLength(st)-a['tsl'])/a['ofl'])
        for n_ in low: low[n_]=max(low[n_],lw[n_])
    drop=[n for n,v in low.items() if v>2.2 or (trial in ('stoop','squat') and n in ('MF_m5s_r','MF_m5s_l'))]; drop+=[x['name'] for x in added if x['group']=='trans_abd' and trial in ('stoop','squat')]; skipped['overstretched_no_active_force']=drop; added=[a for a in added if a['name'] not in drop]; fst=tm.updForceSet()
    for n in drop: fst.remove(fst.getIndex(n))
    tm.finalizeConnections(); tm.initSystem(); print(f'left out {len(drop)} overstretched fascicles:',drop)
out=f'{SIM}/CMC/{trial}/subject_{trial}_trunk.osim'; tm.printToXML(out)
json.dump({'trial':trial,'added':added,'skipped':skipped,'force_factor':fs,'scale':{k:v.tolist() for k,v in SC.items()},'mass_kg':mass,'source_model':'cyclistFullBodyMuscle.osim (ross-wilkinson, MIT; trunk from Bruno 2015 / Allaire 2020)'},open(f'{SIM}/CMC/{trial}/trunk_transplant.json','w'),indent=1)
print('model ->',out)
# ---------------- Static Optimization
kin={**{k:f'kinematics_{k}.sto' for k in ('stoop','squat')},**{k:f'../../RRA/{k}/results_rra_2/rra_{k}_2_Kinematics_q.sto' for k in ('pitch','pitch2')},'sts':'../../RRA/sts/results_rra_3/rra_sts_3_Kinematics_q.sto','sit':'../../RRA/sit/results_rra_3/rra_sit_3_Kinematics_q.sto','walk':'../../RRA/walk/results_rra_2/rra_walk_2_Kinematics_q.sto','run':'../../RRA/run/results_rra_3/rra_run_3_Kinematics_q.sto','stairs':'../../RRA/stairs/results_rra_3/rra_stairs_3_Kinematics_q.sto','stairs2':'../../RRA/stairs2/results_rra_3/rra_stairs2_3_Kinematics_q.sto','stairsup':'../../RRA/stairsup/results_rra_3/rra_stairsup_3_Kinematics_q.sto','stairsup2':'../../RRA/stairsup2/results_rra_3/rra_stairsup2_3_Kinematics_q.sto'}[trial]
cmcdir=f'{SIM}/CMC/{trial}'; os.chdir(cmcdir)
L=open(kin).read().split('\n'); i=[k for k,l in enumerate(L) if l.strip()=='endheader'][0]+1
while not L[i].strip(): i+=1
rows=[l.split() for l in L[i+1:] if l.strip()]; tk=np.array([float(r[0]) for r in rows]); dt=float(np.median(np.diff(tk)))
t0,t1={**{k:((0.0,json.load(open('/home/user/gait-card/lift/lift_events.json'))['trials'][k]['duration_s']-0.01) if trial==k else None) for k in ('stoop','squat')},**{k:(tuple(json.load(open(f'/home/user/gait-card/pitch/{k}_events.json'))['cmc_window']) if trial==k else None) for k in ('pitch','pitch2')},'sit':(tuple(json.load(open('/home/user/gait-card/sit/sit_events.json'))['cmc_window']) if trial=='sit' else None),'sts':(tuple(json.load(open('/home/user/gait-card/sts/sts_events.json'))['cmc_window']) if trial=='sts' else None),'walk':(0.45,1.80),'run':(0.83,1.546),'stairs':(84.823,86.013),'stairs2':tuple(json.load(open('/home/user/gait-card/stairs_lencioni/stairs2_events.json'))['cmc_window']),'stairsup':tuple(json.load(open('/home/user/gait-card/stairs_up/stairsup_events.json'))['cmc_window']),'stairsup2':tuple(json.load(open('/home/user/gait-card/stairs_lencioni/stairsup2_events.json'))['cmc_window'])}[trial]; t0=max(t0,tk[0]); t1=min(t1,tk[-1]); step=max(1,int(round(0.01/dt)))
print(f'SO window {t0:.3f}-{t1:.3f} s, kinematics dt {dt:.4f} s -> step_interval {step}')
setup=f'''<?xml version="1.0" encoding="UTF-8" ?>
<OpenSimDocument Version="40600">
<AnalyzeTool name="so_{trial}">
 <model_file>subject_{trial}_trunk.osim</model_file>
 <replace_force_set>false</replace_force_set>
 <force_set_files>{'cmc_actuators_stairs.xml' if trial=='stairs' else 'cmc_actuators_stairsup.xml' if trial=='stairsup' else 'cmc_actuators_stairs2.xml' if trial=='stairs2' else 'cmc_actuators_stairsup2.xml' if trial=='stairsup2' else f'cmc_actuators_{trial}.xml' if trial in ('sts','sit','pitch','pitch2','stoop','squat') else 'cmc_actuators.xml'}</force_set_files>
 <results_directory>results_so</results_directory>
 <output_precision>8</output_precision>
 <initial_time>{t0}</initial_time>
 <final_time>{t1}</final_time>
 <solve_for_equilibrium_for_auxiliary_states>false</solve_for_equilibrium_for_auxiliary_states>
 <maximum_number_of_integrator_steps>20000</maximum_number_of_integrator_steps>
 <maximum_integrator_step_size>1</maximum_integrator_step_size>
 <minimum_integrator_step_size>1e-08</minimum_integrator_step_size>
 <integrator_error_tolerance>1e-05</integrator_error_tolerance>
 <AnalysisSet name="Analyses"><objects>
  <StaticOptimization name="StaticOptimization">
   <on>true</on><start_time>{t0}</start_time><end_time>{t1}</end_time><step_interval>{step}</step_interval><in_degrees>true</in_degrees>
   <use_model_force_set>true</use_model_force_set><activation_exponent>2</activation_exponent><use_muscle_physiology>true</use_muscle_physiology>
   <optimizer_algorithm>ipopt</optimizer_algorithm><optimizer_convergence_criterion>0.0001</optimizer_convergence_criterion><optimizer_max_iterations>200</optimizer_max_iterations>
  </StaticOptimization>
 </objects><groups /></AnalysisSet>
 <ControllerSet name="Controllers"><objects /><groups /></ControllerSet>
 <external_loads_file>grf_{trial}{'_split' if trial in ('sts','sit') else ''}.xml</external_loads_file>
 <states_file />
 <coordinates_file>{kin}</coordinates_file>
 <speeds_file />
 <lowpass_cutoff_frequency_for_coordinates>-1</lowpass_cutoff_frequency_for_coordinates>
</AnalyzeTool>
</OpenSimDocument>'''
open(f'so_setup_{trial}.xml','w').write(setup)
if trial.startswith('pitch') or trial in ('stoop','squat'): print('setup written; run','lift/run_so_lift.py' if trial in ('stoop','squat') else 'pitch/run_so_pitch.py'); sys.exit(0)
osim.Logger.removeFileSink(); osim.Logger.addFileSink(f'{cmcdir}/so_{trial}.log')
tt=time.time(); osim.AnalyzeTool(f'so_setup_{trial}.xml').run(); print(f'SO done in {(time.time()-tt)/60:.1f} min ->',os.listdir('results_so'))
