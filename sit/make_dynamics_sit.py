# -*- coding: utf-8 -*-
"""Generate RRA/CMC/ID setups for the Gait120 stand-to-sit trial (sit) from the running setups: same settings, trunk and arm coordinates kept
(measured upper body), only the wrist coordinates locked and their actuators removed. External loads (both feet + seat): sit/reconstruct_seat_sit.py.
usage: python3 sit/make_dynamics_sit.py"""
import opensim as osim, json, re, os, numpy as np
SIM='/home/user/gait-card/rajagopal_sim'; EV=json.load(open('/home/user/gait-card/sit/sit_events.json')); SK=json.load(open('/home/user/gait-card/sit/ik_summary_sit.json'))
RFS1,RFS2=EV['RFS1'],EV['RFS2']
DE=EV['data_end']; R0,R1=0.005,round(DE-0.005,3); C0,C1=0.01,round(DE-0.012,3); EV['cmc_window']=[C0,C1]; json.dump(EV,open('/home/user/gait-card/sit/sit_events.json','w'),indent=1)   # the authors' segment has no lead-in
LOCKED=list(SK['locked']); OFF=SK['actuators_disabled']
for d in ('RRA/sit','CMC/sit','ID/results_sit'): os.makedirs(f'{SIM}/{d}',exist_ok=True)
# model for dynamics: remove the disabled actuators
m=osim.Model(f'{SIM}/Scale/subject_scaled_sts.osim'); fs=m.updForceSet()
for n in OFF: fs.remove(fs.getIndex(n))
m.finalizeConnections(); st=m.initSystem(); m.printToXML(f'{SIM}/Scale/subject_scaled_sit_dyn.osim')
com=m.getBodySet().get('pelvis').getMassCenter().to_numpy(); print('dyn model forces',fs.getSize(),'pelvis com',com.round(4))
# tasks: drop locked coordinates
def filter_tasks(src,dst):
    s=open(src).read()
    for n in LOCKED: s=re.sub(r'<CMC_Joint name="%s">.*?</CMC_Joint>\s*'%n,'',s,flags=re.S)
    open(dst,'w').write(s); print(os.path.basename(dst),'tasks',len(re.findall('<CMC_Joint name=',s)))
for k in (1,2,3): filter_tasks(f'{SIM}/RRA/run/rra_tasks_run_{k}.xml',f'{SIM}/RRA/sit/rra_tasks_sit_{k}.xml')
filter_tasks(f'{SIM}/CMC/run/cmc_tasks.xml',f'{SIM}/CMC/sit/cmc_tasks_sit.xml')
# RRA actuators: drop locked coordinate actuators, residuals at the scaled pelvis COM
s=open(f'{SIM}/RRA/run/rra_actuators.xml').read()
for n in LOCKED: s=re.sub(r'<CoordinateActuator name="%s">.*?</CoordinateActuator>\s*'%n,'',s,flags=re.S)
s=re.sub(r'<point>-0\.0699009 0 0</point>',f'<point>{com[0]:.6f} {com[1]:.6f} {com[2]:.6f}</point>',s)
open(f'{SIM}/RRA/sit/rra_actuators_sit.xml','w').write(s); print('rra actuators',len(re.findall('<CoordinateActuator name=',s)),'coordinate +',len(re.findall('<PointActuator name=|<TorqueActuator name=',s)),'residual')
# CMC actuators (residuals + leg reserves) and control constraints without the removed actuators
s=open(f'{SIM}/CMC/run/cmc_actuators.xml').read(); s=re.sub(r'<point>-0\.0699009 0 0</point>',f'<point>{com[0]:.6f} {com[1]:.6f} {com[2]:.6f}</point>',s); open(f'{SIM}/CMC/sit/cmc_actuators_sit.xml','w').write(s)
s=open(f'{SIM}/CMC/run/cmc_control_constraints.xml').read()
for n in OFF: s=re.sub(r'<ControlLinear name="%s\.excitation">.*?</ControlLinear>\s*'%n,'',s,flags=re.S)
open(f'{SIM}/CMC/sit/cmc_control_constraints_sit.xml','w').write(s); print('control constraints',len(re.findall('<ControlLinear name=',s)))
# RRA setups
def sub(s,tag,val): 
    assert re.search(r'<%s>[^<]*</%s>'%(tag,tag),s), tag
    return re.sub(r'<%s>[^<]*</%s>'%(tag,tag),f'<{tag}>{val}</{tag}>',s)
for k in (1,2,3):
    s=open(f'{SIM}/RRA/run/rra_setup_run_{k}.xml').read(); s=s.replace(f'name="rra_run_{k}"',f'name="rra_sit_{k}"')
    s=sub(s,'model_file','../../Scale/subject_scaled_sit_dyn.osim' if k==1 else f'subject_sit_rra{k-1}.osim')
    s=sub(s,'force_set_files','rra_actuators_sit.xml'); s=sub(s,'results_directory',f'./results_rra_{k}'); s=sub(s,'initial_time',R0); s=sub(s,'final_time',R1)
    s=sub(s,'external_loads_file','grf_sit.xml'); s=sub(s,'desired_kinematics_file','../../IK/results_sit/ik_output_sit.mot'); s=sub(s,'task_set_file',f'rra_tasks_sit_{k}.xml'); s=sub(s,'output_model_file',f'subject_sit_rra{k}.osim')
    open(f'{SIM}/RRA/sit/rra_setup_sit_{k}.xml','w').write(s)
# CMC setup
s=open(f'{SIM}/CMC/run/cmc_setup_run.xml').read()
s=sub(s,'model_file','subject_sit_adjusted.osim'); s=sub(s,'force_set_files','cmc_actuators_sit.xml'); s=sub(s,'initial_time',C0); s=sub(s,'final_time',C1)
s=sub(s,'external_loads_file','grf_sit.xml'); s=sub(s,'desired_kinematics_file','../../RRA/sit/results_rra_3/rra_sit_3_Kinematics_q.sto'); s=sub(s,'task_set_file','cmc_tasks_sit.xml'); s=sub(s,'constraints_file','cmc_control_constraints_sit.xml')
open(f'{SIM}/CMC/sit/cmc_setup_sit.xml','w').write(s)
# ID setup
s=open(f'{SIM}/ID/id_setup_run.xml').read(); s=s.replace('name="run"','name="sit"')
s=sub(s,'results_directory','./results_sit'); s=sub(s,'model_file','../CMC/sit/subject_sit_adjusted.osim'); s=sub(s,'time_range',f' {C0} {C1}'); s=sub(s,'external_loads_file','grf_sit.xml'); s=sub(s,'coordinates_file','../RRA/sit/results_rra_3/rra_sit_3_Kinematics_q.sto')
open(f'{SIM}/ID/id_setup_sit.xml','w').write(s)
print('RRA window',R0,R1,'CMC/ID window',C0,C1)
