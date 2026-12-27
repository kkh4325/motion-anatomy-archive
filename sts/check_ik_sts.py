# -*- coding: utf-8 -*-
"""Check the sts IK: per-marker errors, and joint angles against the dataset authors' own OpenSim angles (JointAngle/SitToStand). usage: python3 sts/check_ik_sts.py <dir with S0xx>"""
import opensim as osim, numpy as np, json, sys
HOME='/home/user/gait-card'; SIM=f'{HOME}/rajagopal_sim'; osim.Logger.setLevelString('error'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry')
EV=json.load(open(f'{HOME}/sts/sts_events.json')); S=EV['subject']['id']; K=EV['trial'][-2:]
m=osim.Model(f'{SIM}/Scale/subject_scaled_sts.osim'); st=m.initSystem(); cs=m.getCoordinateSet()
A=osim.TimeSeriesTable(f'{SIM}/IK/results_sts/ik_output_sts.mot'); t=np.array(A.getIndependentColumn()); C={c:A.getDependentColumn(c).to_numpy() for c in A.getColumnLabels()}
T=osim.TimeSeriesTableVec3(f'{SIM}/ExpData/motion_capture_sts.trc'); lab=list(T.getColumnLabels()); X=np.array([[v for v in (T.getRowAtIndex(i)[j].to_numpy() for j in range(len(lab)))] for i in range(T.getNumRows())])/1000
ms=m.getMarkerSet(); have={ms.get(i).getName() for i in range(ms.getSize())}; keep=[j for j,n in enumerate(lab) if n in have]; lab=[lab[j] for j in keep]; X=X[:,keep]; E={n:[] for n in lab}
for i in range(0,len(t),6):
    for c,v in C.items():
        q=cs.get(c); q.setValue(st,float(np.radians(v[i]) if q.getMotionType()==1 else v[i]),False)
    m.assemble(st); m.realizePosition(st)
    for j,n in enumerate(lab): E[n].append(np.linalg.norm(ms.get(n).getLocationInGround(st).to_numpy()-X[i,j])*100)
print('marker error cm mean/max:',{n:(round(np.mean(e),1),round(max(e),1)) for n,e in E.items()})
body=[n for n in lab if 'HD' not in n]; rb=float(np.sqrt(np.mean([np.array(E[n])**2 for n in body]))); print('RMS without the 4 head markers',round(rb,2),'cm; legs+pelvis',round(float(np.sqrt(np.mean([np.array(E[n])**2 for n in lab if n[1:] in ('ASI','PSI','KNE','ANK','HEE','TOE')]))),2))
L=open(f'{sys.argv[1]}/{S}/JointAngle/SitToStand/Trial{K}/step01.mot').read().splitlines(); i=[k for k,l in enumerate(L) if l.strip()=='endheader'][0]+1
while not L[i].strip(): i+=1
h=L[i].split(); D=np.array([[float(x) for x in l.split()] for l in L[i+1:] if l.strip()]); td=D[:,0]-D[0,0]; cmp={}
for c,sg in (('hip_flexion_r',1),('hip_adduction_r',1),('knee_angle_r',-1),('ankle_angle_r',1),('hip_flexion_l',1),('knee_angle_l',-1),('ankle_angle_l',1),('lumbar_extension',1),('elbow_flex_r',1),('arm_flex_r',1)):
    a,b=C[c],np.interp(t,td,sg*D[:,h.index(c)]); cmp[c]={'r':round(float(np.corrcoef(a,b)[0,1]),3),'rms_deg':round(float(np.sqrt(np.mean((a-b)**2))),1),'bias_deg':round(float(np.mean(a-b)),1)}
    print(f"{c:17s} ours {a[0]:6.1f} {a[len(a)//4]:6.1f} {a[len(a)//2]:6.1f} {a[3*len(a)//4]:6.1f} {a[-1]:6.1f} | dataset {b[0]:6.1f} {b[len(a)//4]:6.1f} {b[len(a)//2]:6.1f} {b[3*len(a)//4]:6.1f} {b[-1]:6.1f} | r {cmp[c]['r']} rms {cmp[c]['rms_deg']}")
s=json.load(open(f'{HOME}/sts/scale_ik_summary_sts.json')); s['ik_rms_cm_without_head']=rb; s['vs_dataset_angles']=cmp; s['marker_error_cm_mean']={n:round(float(np.mean(e)),2) for n,e in E.items()}; json.dump(s,open(f'{HOME}/sts/scale_ik_summary_sts.json','w'),indent=1)
for n in ('RWRA','LWRA','RKNE','RELB','C7'): print(n,X[::26,lab.index(n)].round(2).tolist())
