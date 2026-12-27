# -*- coding: utf-8 -*-
"""IK for the Gait120 stand-to-sit trial (key sit). Same subject as the sit-to-stand trial (S013), so the scaled model and the marker weights of that trial are reused
(sts/make_scale_ik_sts.py must have been run). usage: python3 sit/make_ik_sit.py"""
import opensim as osim, numpy as np, json, os, re, collections
HOME='/home/user/gait-card'; SIM=f'{HOME}/rajagopal_sim'; EV=json.load(open(f'{HOME}/sit/sit_events.json')); SK=json.load(open(f'{HOME}/sts/scale_ik_summary_sts.json'))
osim.Logger.setLevelString('info'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry'); T0,T1=EV['window']; W=SK['marker_weights']; wt=lambda n,W: next(v for k,v in W.items() if k in n)
MK=[x for x in osim.TimeSeriesTableVec3(f'{SIM}/ExpData/motion_capture_sit.trc').getColumnLabels() if any(k in x for k in W)]
LOG=f'{SIM}/opensim_pipeline_sit.log'; open(LOG,'w').close(); osim.Logger.removeFileSink(); osim.Logger.addFileSink(LOG)
os.makedirs(f'{SIM}/IK/results_sit',exist_ok=True); os.chdir(f'{SIM}/IK'); ik=osim.InverseKinematicsTool(); ik.setName('sit'); ik.set_model_file('../Scale/subject_scaled_sts.osim'); ik.set_marker_file('../ExpData/motion_capture_sit.trc')
ik.set_time_range(0,T0); ik.set_time_range(1,T1); ik.set_output_motion_file('results_sit/ik_output_sit.mot'); ik.set_report_errors(True); ik.set_results_directory('results_sit'); ik.set_accuracy(1e-6); q=ik.upd_IKTaskSet()
for n in MK:
    if wt(n,W)>0: k=osim.IKMarkerTask(); k.setName(n); k.setWeight(wt(n,W)); k.setApply(True); q.cloneAndAppend(k)
for n,w in (('arm_rot_r',.01),('arm_rot_l',.01),('mtp_angle_r',1),('mtp_angle_l',1)):
    k=osim.IKCoordinateTask(); k.setName(n); k.setWeight(w); k.setApply(True); k.setValueType(osim.IKCoordinateTask.ManualValue); k.setValue(0.0); q.cloneAndAppend(k)
ik.printToXML('ik_setup_sit.xml'); p0=os.path.getsize(LOG); osim.InverseKinematicsTool('ik_setup_sit.xml').run()
txt=open(LOG).read()[p0:]; rms=[float(x) for x in re.findall(r'marker error: RMS = ([\d.e+-]+)',txt)]; mx=re.findall(r'max = ([\d.e+-]+) \((\w+)\)',txt)
print('IK frames',len(rms),'RMS mean cm',round(100*np.mean(rms),2),'max of RMS',round(100*max(rms),2),'worst',collections.Counter(b for _,b in mx).most_common(5),'max err',max(float(v) for v,_ in mx))
A=osim.TimeSeriesTable('results_sit/ik_output_sit.mot'); rng={c:(round(float(A.getDependentColumn(c).to_numpy()[0]),1),round(float(A.getDependentColumn(c).to_numpy().max()),1),round(float(A.getDependentColumn(c).to_numpy()[-1]),1)) for c in A.getColumnLabels()}
for c,v in rng.items(): print(f'  {c:18s} start {v[0]:7.1f} max {v[1]:7.1f} end {v[2]:7.1f}')
json.dump({'model':'Scale/subject_scaled_sts.osim','mass_kg':SK['mass_kg'],'locked':SK['locked'],'actuators_disabled':SK['actuators_disabled'],'ik_rms_cm_mean':100*float(np.mean(rms)),'ik_rms_cm_max':100*max(rms),'marker_weights':W,'angles_start_max_end_deg':rng},open(f'{HOME}/sit/ik_summary_sit.json','w'),indent=1)
