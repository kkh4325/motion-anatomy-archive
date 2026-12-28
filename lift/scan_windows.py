# -*- coding: utf-8 -*-
"""Which trunk fascicles have no fibre equilibrium at which instants (static optimization windows must not start there). usage: python3 lift/scan_windows.py stoop|squat"""
import opensim as osim, numpy as np, sys, math, collections
K=sys.argv[1]; osim.Logger.setLevelString('off'); D=f'/home/user/gait-card/rajagopal_sim/CMC/{K}'; osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{D}/../../Geometry')
m=osim.Model(f'{D}/subject_{K}_trunk.osim'); st=m.initSystem(); T=osim.TimeSeriesTable(f'{D}/kinematics_{K}.sto'); L=list(T.getColumnLabels()); t=np.array(T.getIndependentColumn()); cs=m.getCoordinateSet(); fr=m.getMuscles(); bad=collections.OrderedDict(); TH={fr.get(j).getName():osim.Thelen2003Muscle.safeDownCast(m.getForceSet().get(fr.get(j).getName())) for j in range(fr.getSize())}; TH={k:v for k,v in TH.items() if v is not None}
for i in range(0,len(t),24):
    r=T.getRowAtIndex(i)
    for k,n in enumerate(L):
        c=cs.get(n)
        if not c.getDefaultLocked(): c.setValue(st,math.radians(r[k]) if c.getMotionType()==1 else r[k],False); c.setSpeedValue(st,0.0)
    m.assemble(st); m.realizeVelocity(st); f=[]
    for q in TH.values():
        q.setActivation(st,0.05)
        try: q.computeInitialFiberEquilibrium(st)
        except Exception as e:
            if len(f)==0 and i==0: print(str(e)[:300])
            f.append(q.getName())
    bad[round(t[i],3)]=f
for k,v in bad.items(): print(k,len(v),v[:6])
