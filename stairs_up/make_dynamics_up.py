# -*- coding: utf-8 -*-
"""Generate RRA/CMC/ID setups for the stair-ASCENT trial (key stairsup) from the stair-descent setups of the same subject:
same model (Scale/subject_scaled_stairs_dyn.osim), same task/actuator/constraint files, new time window and external loads.
usage: python3 stairs_up/make_dynamics_up.py"""
import json, re, os, shutil
SIM='/home/user/gait-card/rajagopal_sim'; HOME='/home/user/gait-card'
EV=json.load(open(f'{HOME}/stairs_up/stairsup_events.json')); RFS1,RFS2=EV['RFS1'],EV['RFS2']
R0,R1=round(RFS1-0.06,3),round(RFS2+0.06,3); C0,C1=round(RFS1-0.04,3),round(RFS2+0.04,3)
for d in ('RRA/stairsup','CMC/stairsup','ID/results_stairsup'): os.makedirs(f'{SIM}/{d}',exist_ok=True)
def sub(s,tag,val):
    assert re.search(r'<%s>[^<]*</%s>'%(tag,tag),s), tag
    return re.sub(r'<%s>[^<]*</%s>'%(tag,tag),f'<{tag}>{val}</{tag}>',s)
# external loads
for dst,rel in ((f'{SIM}/RRA/stairsup/grf_stairsup.xml','../../ExpData/grf_stairsup.mot'),(f'{SIM}/CMC/stairsup/grf_stairsup.xml','../../ExpData/grf_stairsup.mot'),(f'{SIM}/ID/grf_stairsup.xml','../ExpData/grf_stairsup.mot')):
    s=open(f'{SIM}/RRA/stairs/grf_stairs.xml').read(); s=re.sub(r'<datafile>[^<]*</datafile>',f'<datafile>{rel}</datafile>',s).replace('name="grf_stairs"','name="grf_stairsup"'); open(dst,'w').write(s)
# tasks, actuators, constraints: identical to the descent trial (same model, same locked coordinates)
for k in (1,2,3): shutil.copy(f'{SIM}/RRA/stairs/rra_tasks_stairs_{k}.xml',f'{SIM}/RRA/stairsup/rra_tasks_stairsup_{k}.xml')
shutil.copy(f'{SIM}/RRA/stairs/rra_actuators_stairs.xml',f'{SIM}/RRA/stairsup/rra_actuators_stairsup.xml')
shutil.copy(f'{SIM}/CMC/stairs/cmc_tasks_stairs.xml',f'{SIM}/CMC/stairsup/cmc_tasks_stairsup.xml')
shutil.copy(f'{SIM}/CMC/stairs/cmc_actuators_stairs.xml',f'{SIM}/CMC/stairsup/cmc_actuators_stairsup.xml')
shutil.copy(f'{SIM}/CMC/stairs/cmc_control_constraints_stairs.xml',f'{SIM}/CMC/stairsup/cmc_control_constraints_stairsup.xml')
# RRA setups
for k in (1,2,3):
    s=open(f'{SIM}/RRA/stairs/rra_setup_stairs_{k}.xml').read(); s=s.replace(f'name="rra_stairs_{k}"',f'name="rra_stairsup_{k}"')
    s=sub(s,'model_file','../../Scale/subject_scaled_stairs_dyn.osim' if k==1 else f'subject_stairsup_rra{k-1}.osim')
    s=sub(s,'force_set_files','rra_actuators_stairsup.xml'); s=sub(s,'results_directory',f'./results_rra_{k}'); s=sub(s,'initial_time',R0); s=sub(s,'final_time',R1)
    s=sub(s,'external_loads_file','grf_stairsup.xml'); s=sub(s,'desired_kinematics_file','../../IK/results_stairsup/ik_output_stairsup.mot'); s=sub(s,'task_set_file',f'rra_tasks_stairsup_{k}.xml'); s=sub(s,'output_model_file',f'subject_stairsup_rra{k}.osim')
    open(f'{SIM}/RRA/stairsup/rra_setup_stairsup_{k}.xml','w').write(s)
# CMC setup
s=open(f'{SIM}/CMC/stairs/cmc_setup_stairs.xml').read()
s=sub(s,'model_file','subject_stairsup_adjusted.osim'); s=sub(s,'force_set_files','cmc_actuators_stairsup.xml'); s=sub(s,'initial_time',C0); s=sub(s,'final_time',C1)
s=sub(s,'external_loads_file','grf_stairsup.xml'); s=sub(s,'desired_kinematics_file','../../RRA/stairsup/results_rra_3/rra_stairsup_3_Kinematics_q.sto'); s=sub(s,'task_set_file','cmc_tasks_stairsup.xml'); s=sub(s,'constraints_file','cmc_control_constraints_stairsup.xml')
open(f'{SIM}/CMC/stairsup/cmc_setup_stairsup.xml','w').write(s)
# ID setup
s=open(f'{SIM}/ID/id_setup_stairs.xml').read(); s=s.replace('name="stairs"','name="stairsup"')
s=sub(s,'results_directory','./results_stairsup'); s=sub(s,'model_file','../CMC/stairsup/subject_stairsup_adjusted.osim'); s=sub(s,'time_range',f' {C0} {C1}'); s=sub(s,'external_loads_file','grf_stairsup.xml'); s=sub(s,'coordinates_file','../RRA/stairsup/results_rra_3/rra_stairsup_3_Kinematics_q.sto')
open(f'{SIM}/ID/id_setup_stairsup.xml','w').write(s)
print('RRA window',R0,R1,'CMC/ID window',C0,C1)
