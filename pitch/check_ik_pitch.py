# -*- coding: utf-8 -*-
"""Marker errors per marker (rms, max; whole window and throwing phase) and joint angles against the authors' own angles. usage: python3 pitch/check_ik_pitch.py <signals dir>"""
import os; K=os.environ.get('GC_PK','pitch')   # key of the pitching trial: pitch (Card 07), pitch2 (Card 08)
import opensim as osim, numpy as np, csv, sys, json
osim.Logger.setLevelString('error'); SIM='/home/user/gait-card/rajagopal_sim'; EV=json.load(open(f'/home/user/gait-card/pitch/{K}_events.json')); e=EV['events']; SP=EV['session_pitch']
sys.path.insert(0,'/home/user/gait-card'); from osim_fk import read_trc; T,X=read_trc(f'{SIM}/ExpData/motion_capture_{K}.trc')
m=osim.Model(f'{SIM}/Scale/subject_scaled_{K}.osim'); s=m.initSystem(); q=osim.TimeSeriesTable(f'{SIM}/IK/results_{K}/ik_output_{K}.mot'); t=np.array(q.getIndependentColumn()); cs=m.getCoordinateSet()
Q={c:q.getDependentColumn(c).to_numpy() for c in q.getColumnLabels()}; ms=m.getMarkerSet(); names=[ms.get(i).getName() for i in range(ms.getSize())]; idx=np.arange(0,len(t),4); E={n:[] for n in names}; el=[]
for i in idx:
    for c,v in Q.items():
        co=cs.get(c); co.setValue(s,float(np.radians(v[i])) if co.getMotionType()==1 else float(v[i]),False)
    m.assemble(s); m.realizePosition(s); k=int(np.argmin(abs(T-t[i])))
    for n in names: E[n].append(np.linalg.norm(ms.get(n).getLocationInGround(s).to_numpy()-X[n][k]))
tt=t[idx]; w=(tt>e['fp_10']-.02)&(tt<e['MIR'])
print('marker: rms cm all | throwing | max'); 
for n in names: a=np.array(E[n])*100; print(f'  {n:6s}{np.sqrt((a**2).mean()):6.1f}{np.sqrt((a[w]**2).mean()):6.1f}{a.max():6.1f}',end='\n' if names.index(n)%4==3 else '')
print()
A=[r for r in csv.DictReader(open(f'{sys.argv[1]}/joint_angles.csv')) if r['session_pitch']==SP]; ta=np.array([float(r['time']) for r in A]); g=lambda k:np.array([float(r[k] or 'nan') for r in A])
if len(sys.argv)>2: print(list(A[0]))
at=lambda y,tx,tm: float(np.interp(tm,tx,y))
P=[('arm_flex_r','shoulder_angle_x'),('arm_add_r','shoulder_angle_y'),('arm_rot_r','shoulder_angle_z'),('elbow_flex_r','elbow_angle_x'),('pro_sup_r','elbow_angle_z'),('knee_angle_l','lead_knee_angle_x'),('hip_flexion_l','lead_hip_angle_x'),('knee_angle_r','rear_knee_angle_x'),('lumbar_extension','torso_pelvis_angle_x'),('lumbar_bending','torso_pelvis_angle_y'),('lumbar_rotation','torso_pelvis_angle_z')]
evs=['pkh','fp_100','MER','BR','MIR']; print('angle  (ours / authors) at',evs)
for a,b in P:
    if a in Q and b in A[0]: print(f'  {a:18s}',' '.join(f'{at(Q[a],t,e[k]):8.1f}/{at(g(b),ta,e[k]):7.1f}' for k in evs),'  range',Q[a].min().round(),Q[a].max().round())
