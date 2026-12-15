# -*- coding: utf-8 -*-
"""IK for the Camargo stair-ASCENT trial on the scaled model of the stair-descent card (same subject AB25: Scale is reused,
trunk/arm coordinates stay locked because the dataset has no torso markers). usage: python3 stairs_up/make_ik_up.py"""
import opensim as osim, numpy as np, json, os, re
SIM='/home/user/gait-card/rajagopal_sim'; HOME='/home/user/gait-card'
EV=json.load(open(f'{HOME}/stairs_up/stairsup_events.json')); SK=json.load(open(f'{HOME}/stairs/scale_ik_summary.json'))
T0,T1=EV['window']
osim.Logger.setLevelString('info'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry')
W={'ASIS':10,'PSIS':5,'Knee_Lat':10,'Ankle_Lat':10,'Heel':10,'Toe_Tip':10,'Toe_Lat':5,'Toe_Med':5,'Thigh':1,'Shank':1,'HJC':0}
def weight(n): return [w for k,w in W.items() if k in n][0]
NAMES=['R_ASIS','L_ASIS','R_PSIS','L_PSIS']+[f'{s}_{n}' for s in 'RL' for n in ('Thigh_Upper','Thigh_Front','Thigh_Rear','Knee_Lat','Shank_Upper','Shank_Front','Shank_Rear','Ankle_Lat','Heel','Toe_Lat','Toe_Med','Toe_Tip')]
LOG=f'{SIM}/opensim_pipeline_stairsup.log'
if os.path.exists(LOG): os.remove(LOG)
osim.Logger.removeFileSink(); osim.Logger.addFileSink(LOG)
os.makedirs(f'{SIM}/IK/results_stairsup',exist_ok=True); os.chdir(f'{SIM}/IK')
ik=osim.InverseKinematicsTool(); ik.setName('stairsup'); ik.set_model_file('../Scale/subject_scaled_stairs.osim'); ik.set_marker_file('../ExpData/motion_capture_stairsup.trc')
ik.set_time_range(0,T0); ik.set_time_range(1,T1); ik.set_output_motion_file('results_stairsup/ik_output_stairsup.mot'); ik.set_report_errors(True); ik.set_results_directory('results_stairsup'); ik.set_accuracy(1e-5)
ts=ik.upd_IKTaskSet()
for n in NAMES:
    if weight(n)>0: t=osim.IKMarkerTask(); t.setName(n); t.setWeight(weight(n)); t.setApply(True); ts.cloneAndAppend(t)
ik.printToXML('ik_setup_stairsup.xml'); osim.InverseKinematicsTool('ik_setup_stairsup.xml').run()
err=open(LOG).read()
rms=[float(x) for x in re.findall(r'marker error: RMS = ([\d.e+-]+)',err)]; mx=re.findall(r'max = ([\d.e+-]+) \((\w+)\)',err)
import collections
print(f'IK frames {len(rms)} marker RMS mean {100*np.mean(rms):.2f} cm (max of RMS {100*max(rms):.2f}); worst markers',collections.Counter(m for _,m in mx).most_common(4),'max err',max(float(v) for v,_ in mx))
json.dump({'ratios':SK['ratios'],'mass_kg':SK['mass_kg'],'locked':SK['locked'],'actuators_disabled':SK['actuators_disabled'],'scale_reused_from':'stairs (same subject AB25, same static trial)',
           'ik_rms_cm_mean':float(100*np.mean(rms)),'ik_rms_cm_max':float(100*max(rms)),'window':[T0,T1]},open(f'{HOME}/stairs_up/scale_ik_summary_stairsup.json','w'),indent=1,default=float)
