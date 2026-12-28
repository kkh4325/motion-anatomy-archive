# -*- coding: utf-8 -*-
"""Dynamics of the two MMH lifts (keys stoop, squat). Both lifts use the SAME model so that their joint moments can be compared: strength scaling (Handsfield 2014) ->
muscle refinement for deep hip/knee flexion (Lai 2017) -> one shift of the torso mass centre fitted to both lifts together (smallest pelvis residual moments) ->
inverse dynamics on 5 Hz low-passed IK angles with the measured force under each foot and the estimated load on both hands. No RRA/CMC: the movement is slow and RRA would
change the trunk differently in each lift. Muscle forces: trunk/transplant_trunk.py + lift/run_so_lift.py.   usage: python3 lift/run_dynamics_lift.py"""
import opensim as osim, numpy as np, json, os, sys, shutil, subprocess
from scipy.signal import butter, filtfilt
HOME='/home/user/gait-card'; SIM=f'{HOME}/rajagopal_sim'; EV=json.load(open(f'{HOME}/lift/lift_events.json')); H=EV['height_m']; BM=EV['mass']['kg']; FC=5.0; G=9.80665
osim.Logger.setLevelString('error'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry'); KEYS=('stoop','squat')
for K in KEYS:
    for d in (f'CMC/{K}',f'ID/results_{K}'): os.makedirs(f'{SIM}/{d}',exist_ok=True)
# ---- strength + muscle refinement
W=f'{SIM}/CMC/stoop'; m=osim.Model(f'{SIM}/Scale/subject_scaled_lift.osim'); fs=m.updForceSet()
for n in json.load(open(f'{HOME}/lift/scale_ik_summary_lift.json'))['actuators_disabled']: fs.remove(fs.getIndex(n))
mass=sum(m.getBodySet().get(i).getMass() for i in range(m.getBodySet().getSize())); ff=(47.05*mass*H+1289.6)/(47.05*75.337*1.70+1289.6); mu=m.getMuscles()
for i in range(mu.getSize()): q=mu.get(i); q.setMaxIsometricForce(ff*q.getMaxIsometricForce()); q.setMaxContractionVelocity(15.0)
m.finalizeConnections(); m.initSystem(); m.printToXML(f'{W}/base2016.osim')
subprocess.run([sys.executable,'-I',f'{SIM}/refine_muscles_lai.py',f'{SIM}/generic_unscaled.osim',os.environ.get('LAI_MODEL','/home/user/ext/lai/RLU2023.osim'),f'{HOME}/lift/scale_ik_summary_lift.json',f'{W}/base2016.osim',f'{W}/refined.osim'],check=True,stdout=subprocess.DEVNULL)
print('mass',round(mass,2),'force factor',round(ff,4))
# ---- kinematics: 5 Hz low-pass (4th order, zero lag), 120 Hz -> 240 Hz grid; external loads
def table(path): T=osim.TimeSeriesTable(path); L=list(T.getColumnLabels()); return np.array(T.getIndependentColumn()),L,np.stack([T.getDependentColumn(c).to_numpy() for c in L],1)
for K in KEYS:
    t,L,Q=table(f'{SIM}/IK/results_{K}/ik_output_{K}.mot'); b,a=butter(4,FC/60); Q=filtfilt(b,a,Q,axis=0,padlen=60); g=np.arange(0,t[-1]+1e-9,1/240.)
    from scipy.interpolate import CubicSpline
    Z=CubicSpline(t,Q)(g); tb=osim.TimeSeriesTable(); tb.setColumnLabels(L)
    for i,x in enumerate(g): tb.appendRow(float(x),osim.RowVector(Z[i].tolist()))
    tb.addTableMetaDataString('inDegrees','yes'); osim.STOFileAdapter.write(tb,f'{SIM}/CMC/{K}/kinematics_{K}.sto')
    F=''.join(f'<ExternalForce name="{nm}"><applied_to_body>{bd}</applied_to_body><force_expressed_in_body>ground</force_expressed_in_body><point_expressed_in_body>ground</point_expressed_in_body><force_identifier>{p}_v</force_identifier><point_identifier>{p}_p</point_identifier><torque_identifier>{q}_</torque_identifier><data_source_name>Unassigned</data_source_name></ExternalForce>\n'
        for nm,bd,p,q in (('left_foot','calcn_l','l_ground_force','l_ground_torque'),('right_foot','calcn_r','r_ground_force','r_ground_torque'),('left_hand','hand_l','l_hand_force','l_hand_torque'),('right_hand','hand_r','r_hand_force','r_hand_torque')))
    open(f'{SIM}/CMC/{K}/grf_{K}.xml','w').write(f'<?xml version="1.0" encoding="UTF-8" ?>\n<OpenSimDocument Version="40000"><ExternalLoads name="externalloads"><objects>\n{F}</objects><groups/><datafile>../../ExpData/grf_{K}.mot</datafile></ExternalLoads></OpenSimDocument>')
def run_id(K,model,out):
    T=json.load(open(f'{HOME}/lift/lift_events.json'))['trials'][K]['duration_s']; i=osim.InverseDynamicsTool(); i.setName(K); i.setModelFileName(model); i.setCoordinatesFileName(f'{SIM}/CMC/{K}/kinematics_{K}.sto'); i.setLowpassCutoffFrequency(-1); i.setStartTime(0.0); i.setEndTime(T-0.005)
    ex=osim.ArrayStr(); ex.append('Muscles'); i.setExcludedForces(ex); i.setExternalLoadsFileName(f'{SIM}/CMC/{K}/grf_{K}.xml'); i.setResultsDir(f'{SIM}/ID/results_{K}'); i.setOutputGenForceFileName(out); i.run(); return table(f'{SIM}/ID/results_{K}/{out}')
# ---- torso mass centre: one shift (forward, up) for both lifts
def with_com(dx,dy,path):
    m=osim.Model(f'{W}/refined.osim'); b=m.updBodySet().get('torso'); c=b.getMassCenter().to_numpy(); b.setMassCenter(osim.Vec3(float(c[0]+dx),float(c[1]+dy),float(c[2]))); m.finalizeConnections(); m.printToXML(path); return c
R={}
for nm,(dx,dy) in {'0':(0,0),'x':(.02,0),'y':(0,.02)}.items():
    c0=with_com(dx,dy,f'{W}/com.osim'); R[nm]={K:run_id(K,f'{W}/com.osim',f'com_{nm}.sto') for K in KEYS}
col=lambda r,n: r[2][:,r[1].index(n)]
y0=np.concatenate([col(R['0'][K],'pelvis_tilt_moment') for K in KEYS]); J=np.stack([(np.concatenate([col(R[a][K],'pelvis_tilt_moment') for K in KEYS])-y0)/.02 for a in 'xy'],1)
sol=np.linalg.lstsq(np.r_[J,np.eye(2)*np.sqrt(len(y0))*100],np.r_[-y0,0,0],rcond=None)[0]; d=np.clip(sol,-.03,.03); print('torso mass centre shift asked (m)',sol.round(4),'used',d.round(4),'generic',c0.round(4))
with_com(float(d[0]),float(d[1]),f'{W}/final.osim'); OUT={'mass_kg':mass,'force_factor':ff,'lowpass_hz':FC,'torso_com_shift_m':d.round(4).tolist(),'residuals':{}}
for K in KEYS:
    dst=f'{SIM}/CMC/{K}/subject_{K}_adjusted.osim'; shutil.copy(f'{W}/final.osim',dst); shutil.copy(f'{SIM}/Scale/scaleSet_applied_lift.xml',f'{SIM}/Scale/scaleSet_applied_{K}.xml')
    r=run_id(K,dst,f'inverse_dynamics_{K}.sto'); t=r[0]; res={}
    for n in ('pelvis_tx_force','pelvis_ty_force','pelvis_tz_force','pelvis_tilt_moment','pelvis_list_moment','pelvis_rotation_moment'): v=col(r,n); w=col(R['0'][K],n); res[n]={'rms':round(float(np.sqrt((v**2).mean())),1),'max':round(float(np.abs(v).max()),1),'rms_before':round(float(np.sqrt((w**2).mean())),1)}
    OUT['residuals'][K]=res; print(K,res)
    for n in ('lumbar_extension_moment','hip_flexion_r_moment','hip_flexion_l_moment','knee_angle_r_moment','knee_angle_l_moment','ankle_angle_r_moment','ankle_angle_l_moment','arm_flex_r_moment','elbow_flex_r_moment'):
        v=col(r,n); print(f'   {n:26s} start {v[5]:7.1f} min {v.min():7.1f} @{t[v.argmin()]:.2f}  max {v.max():7.1f} @{t[v.argmax()]:.2f} end {v[-5]:7.1f}')
m=osim.Model(f'{W}/final.osim'); m.initSystem(); com=m.getBodySet().get('pelvis').getMassCenter().to_numpy()
s=open(f'{SIM}/CMC/pitch2/cmc_actuators_pitch2.xml').read()
import re; old=re.search(r'<point>\s*([^<]+)</point>',s).group(1); s=s.replace(old,' '.join(f'{x:.6f}' for x in com))
for K in KEYS: open(f'{SIM}/CMC/{K}/cmc_actuators_{K}.xml','w').write(s)
json.dump(OUT,open(f'{HOME}/lift/dynamics_lift.json','w'),indent=1)
