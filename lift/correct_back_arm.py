# -*- coding: utf-8 -*-
"""Correct the back-muscle activation of the two lifts for the moment arm of the back extensors. usage: python3 lift/correct_back_arm.py stoop|squat   (after trunk/so_summary.py <key>)
The transplanted fascicles run in straight lines over one lumbar joint, so in deep flexion their extension moment arm falls to less than half (erector fascicles 4.6-8.3 cm upright -> 0.4-4.9 cm at 61 deg)
and the optimization needs far too much activation (plus a reserve torque) in the stoop. Measured with MRI, the moment arm of the erector mass falls by at most 9.7 % from neutral to 45 deg (Jorgensen 2003,
doi 10.1016/s1529-9430(03)00140-2). Here the moment that each group carries in the optimization (reserve torque shared out in proportion) is divided by the group's capacity with the realistic arm:
a = M_group / sum(Fmax_i * r_i(upright) * (1 - 0.097 * flexion/45)). Force-length and passive tissue (ligaments, fascia) are not included. The uncorrected series stay under *_raw."""
import opensim as o,numpy as np,json,math,sys
K=sys.argv[1]; H='/home/user/gait-card'; SIM=f'{H}/rajagopal_sim'; o.Logger.setLevelString('off'); o.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry'); GR=('erector_il','erector_lt','multifidus')
S=json.load(open(f'{H}/trunk/so_{K}.json')); m=o.Model(f'{SIM}/CMC/{K}/subject_{K}_trunk.osim'); st=m.initSystem(); cs=m.getCoordinateSet(); lx=cs.get('lumbar_extension'); ml=m.getMuscles()
A=[a for a in json.load(open(f'{SIM}/CMC/{K}/trunk_transplant.json'))['added'] if a['group'] in GR]; Q=o.TimeSeriesTable(f'{SIM}/CMC/{K}/kinematics_{K}.sto'); q=np.array(Q.getIndependentColumn()); L=[c for c in Q.getColumnLabels() if not cs.get(c).getDefaultLocked()]; D={c:Q.getDependentColumn(c).to_numpy() for c in L}
F=o.TimeSeriesTable(f'{SIM}/CMC/{K}/results_so/so_{K}_StaticOptimization_force.sto'); t=np.array(F.getIndependentColumn()); f={a['name']:F.getDependentColumn(a['name']).to_numpy() for a in A}; RS=F.getDependentColumn('lumbar_ext').to_numpy()
def pose(v):
    for c in L: x=cs.get(c); x.setValue(st,math.radians(v[c]) if x.getMotionType()==1 else v[c],False)
    m.assemble(st); m.realizePosition(st); return {a['name']:ml.get(a['name']).computeMomentArm(st,lx) for a in A}
r0=pose({c:(0. if c.startswith('lumbar') else D[c][0]) for c in L}); fx=ml.get(A[0]['name']).getMaxIsometricForce(); R=[pose({c:np.interp(x,q,D[c]) for c in L}) for x in t]; flex=np.clip(-np.interp(t,q,D['lumbar_extension']),0,None)
if abs(np.interp(0,q,D['lumbar_extension']))<1.6 and flex.max()<1.6: flex=np.degrees(flex)
M={(g,s):sum(f[a['name']]*np.array([r[a['name']] for r in R]) for a in A if (a['group'],a['side'])==(g,s)) for g in GR for s in 'rl'}; tot=sum(M.values()); pct=np.arange(101); tc=S['RFS1']+pct/100*S['period']
for (g,s),v in M.items():
    cap=sum(ml.get(a['name']).getMaxIsometricForce()*r0[a['name']] for a in A if (a['group'],a['side'])==(g,s)); a=np.clip(v*(1+np.maximum(RS,0)/np.maximum(tot,5))/(cap*(1-0.097*flex/45)),0.01,1); d=S['trunk'][g][s]
    for k in ('act_t','cycle','peak','peak_pct'): d.setdefault(k+'_raw',d[k])
    c=np.interp(tc,t,a); d.update(act_t=a.round(3).tolist(),cycle=c.round(3).tolist(),peak=round(float(a.max()),3),peak_pct=int(c.argmax())); print(K,g,s,'raw',d['peak_raw'],'->',d['peak'],'@',d['peak_pct'],'capacity upright',round(cap),'N·m')
i=int(np.argmax(tot)); mean=lambda r: np.mean([r[a['name']] for a in A])*100
S['back_arm_correction']={'why':'moment arm of the straight fascicles collapses in deep flexion; replaced by the MRI-based change (Jorgensen 2003: -9.7 % at 45 deg)','mean_arm_upright_cm':round(mean(r0),1),'mean_arm_model_min_cm':round(min(mean(r) for r in R),1),'reserve_shared_Nm_max':round(float(RS.max()),1),'max_flexion_deg':round(float(flex.max()),1)}
print(S['back_arm_correction'],'moment of the back muscles',round(float(tot.max()),1)); json.dump(S,open(f'{H}/trunk/so_{K}.json','w'))
