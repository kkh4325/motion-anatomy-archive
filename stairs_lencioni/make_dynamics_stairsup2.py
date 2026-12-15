# -*- coding: utf-8 -*-
"""Generate RRA/CMC/ID setups for the Lencioni 2019 step-ASCENT trial (stairsup2; same subject and model as stairs2) from the running setups: same settings, trunk and arm
coordinates kept (measured upper body), only the hand coordinates (pro_sup, wrist) locked and their actuators removed.
usage: python3 stairs_lencioni/make_dynamics_stairsup2.py"""
import opensim as osim, json, re, os, numpy as np
SIM='/home/user/gait-card/rajagopal_sim'; EV=json.load(open('/home/user/gait-card/stairs_lencioni/stairsup2_events.json')); SK=json.load(open('/home/user/gait-card/stairs_lencioni/scale_ik_summary_stairsup2.json'))
RFS1,RFS2=EV['RFS1'],EV['RFS2']
DE=EV['data_end']; R0,R1=round(RFS1+0.005,3),round(min(RFS2+0.075,DE-0.011),3); C0,C1=EV['cmc_window']   # the dataset trial starts at the foot strike: no lead-in available
LOCKED=list(SK['locked']); OFF=SK['actuators_disabled']
for d in ('RRA/stairsup2','CMC/stairsup2','ID/results_stairsup2'): os.makedirs(f'{SIM}/{d}',exist_ok=True)
# model for dynamics: remove the disabled actuators
m=osim.Model(f'{SIM}/Scale/subject_scaled_stairsup2.osim'); fs=m.updForceSet()
for n in OFF: fs.remove(fs.getIndex(n))
m.finalizeConnections(); st=m.initSystem(); m.printToXML(f'{SIM}/Scale/subject_scaled_stairsup2_dyn.osim')
com=m.getBodySet().get('pelvis').getMassCenter().to_numpy(); print('dyn model forces',fs.getSize(),'pelvis com',com.round(4))
# external loads
for dst,rel in ((f'{SIM}/RRA/stairsup2/grf_stairsup2.xml','../../ExpData/grf_stairsup2.mot'),(f'{SIM}/CMC/stairsup2/grf_stairsup2.xml','../../ExpData/grf_stairsup2.mot'),(f'{SIM}/ID/grf_stairsup2.xml','../ExpData/grf_stairsup2.mot')):
    s=open(f'{SIM}/RRA/run/grf_run.xml').read(); s=re.sub(r'<datafile>[^<]*</datafile>',f'<datafile>{rel}</datafile>',s).replace('name="grf_run"','name="grf_stairsup2"'); open(dst,'w').write(s)
# tasks: drop locked coordinates
def filter_tasks(src,dst):
    s=open(src).read()
    for n in LOCKED: s=re.sub(r'<CMC_Joint name="%s">.*?</CMC_Joint>\s*'%n,'',s,flags=re.S)
    open(dst,'w').write(s); print(os.path.basename(dst),'tasks',len(re.findall('<CMC_Joint name=',s)))
for k in (1,2,3): filter_tasks(f'{SIM}/RRA/run/rra_tasks_run_{k}.xml',f'{SIM}/RRA/stairsup2/rra_tasks_stairsup2_{k}.xml')
filter_tasks(f'{SIM}/CMC/run/cmc_tasks.xml',f'{SIM}/CMC/stairsup2/cmc_tasks_stairsup2.xml')
# RRA actuators: drop locked coordinate actuators, residuals at the scaled pelvis COM
s=open(f'{SIM}/RRA/run/rra_actuators.xml').read()
for n in LOCKED: s=re.sub(r'<CoordinateActuator name="%s">.*?</CoordinateActuator>\s*'%n,'',s,flags=re.S)
s=re.sub(r'<point>-0\.0699009 0 0</point>',f'<point>{com[0]:.6f} {com[1]:.6f} {com[2]:.6f}</point>',s)
open(f'{SIM}/RRA/stairsup2/rra_actuators_stairsup2.xml','w').write(s); print('rra actuators',len(re.findall('<CoordinateActuator name=',s)),'coordinate +',len(re.findall('<PointActuator name=|<TorqueActuator name=',s)),'residual')
# CMC actuators (residuals + leg reserves) and control constraints without the removed actuators
s=open(f'{SIM}/CMC/run/cmc_actuators.xml').read(); s=re.sub(r'<point>-0\.0699009 0 0</point>',f'<point>{com[0]:.6f} {com[1]:.6f} {com[2]:.6f}</point>',s); open(f'{SIM}/CMC/stairsup2/cmc_actuators_stairsup2.xml','w').write(s)
s=open(f'{SIM}/CMC/run/cmc_control_constraints.xml').read()
for n in OFF: s=re.sub(r'<ControlLinear name="%s\.excitation">.*?</ControlLinear>\s*'%n,'',s,flags=re.S)
open(f'{SIM}/CMC/stairsup2/cmc_control_constraints_stairsup2.xml','w').write(s); print('control constraints',len(re.findall('<ControlLinear name=',s)))
# RRA setups
def sub(s,tag,val): 
    assert re.search(r'<%s>[^<]*</%s>'%(tag,tag),s), tag
    return re.sub(r'<%s>[^<]*</%s>'%(tag,tag),f'<{tag}>{val}</{tag}>',s)
for k in (1,2,3):
    s=open(f'{SIM}/RRA/run/rra_setup_run_{k}.xml').read(); s=s.replace(f'name="rra_run_{k}"',f'name="rra_stairsup2_{k}"')
    s=sub(s,'model_file','../../Scale/subject_scaled_stairsup2_dyn.osim' if k==1 else f'subject_stairsup2_rra{k-1}.osim')
    s=sub(s,'force_set_files','rra_actuators_stairsup2.xml'); s=sub(s,'results_directory',f'./results_rra_{k}'); s=sub(s,'initial_time',R0); s=sub(s,'final_time',R1)
    s=sub(s,'external_loads_file','grf_stairsup2.xml'); s=sub(s,'desired_kinematics_file','../../IK/results_stairsup2/ik_output_stairsup2.mot'); s=sub(s,'task_set_file',f'rra_tasks_stairsup2_{k}.xml'); s=sub(s,'output_model_file',f'subject_stairsup2_rra{k}.osim')
    open(f'{SIM}/RRA/stairsup2/rra_setup_stairsup2_{k}.xml','w').write(s)
# CMC setup
s=open(f'{SIM}/CMC/run/cmc_setup_run.xml').read()
s=sub(s,'model_file','subject_stairsup2_adjusted.osim'); s=sub(s,'force_set_files','cmc_actuators_stairsup2.xml'); s=sub(s,'initial_time',C0); s=sub(s,'final_time',C1)
s=sub(s,'external_loads_file','grf_stairsup2.xml'); s=sub(s,'desired_kinematics_file','../../RRA/stairsup2/results_rra_3/rra_stairsup2_3_Kinematics_q.sto'); s=sub(s,'task_set_file','cmc_tasks_stairsup2.xml'); s=sub(s,'constraints_file','cmc_control_constraints_stairsup2.xml')
open(f'{SIM}/CMC/stairsup2/cmc_setup_stairsup2.xml','w').write(s)
# ID setup
s=open(f'{SIM}/ID/id_setup_run.xml').read(); s=s.replace('name="run"','name="stairsup2"')
s=sub(s,'results_directory','./results_stairsup2'); s=sub(s,'model_file','../CMC/stairsup2/subject_stairsup2_adjusted.osim'); s=sub(s,'time_range',f' {C0} {C1}'); s=sub(s,'external_loads_file','grf_stairsup2.xml'); s=sub(s,'coordinates_file','../RRA/stairsup2/results_rra_3/rra_stairsup2_3_Kinematics_q.sto')
open(f'{SIM}/ID/id_setup_stairsup2.xml','w').write(s)
print('RRA window',R0,R1,'CMC/ID window',C0,C1)
