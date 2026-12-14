import opensim as osim, numpy as np, json, os, sys
SIM='/home/user/gait-card/rajagopal_sim'
osim.Logger.setLevelString('error')
osim.ModelVisualizer.addDirToGeometrySearchPaths(os.path.join(SIM,'Geometry'))
MODEL=sys.argv[1] if len(sys.argv)>1 else os.path.join(SIM,'CMC/walk/subject_walk_adjusted.osim'); OUT=sys.argv[2] if len(sys.argv)>2 else os.path.join(SIM,'rest_pose.json')
model=osim.Model(MODEL)
st=model.initSystem(); model.realizePosition(st)
out={'bodies':{},'muscles':{},'coords':{}}
bs=model.getBodySet()
for i in range(bs.getSize()):
    b=bs.get(i); X=b.getTransformInGround(st); R=X.R(); p=X.p()
    out['bodies'][b.getName()]={'R':[[R.get(r,c) for c in range(3)] for r in range(3)],'p':[p.get(0),p.get(1),p.get(2)]}
cs=model.getCoordinateSet()
for i in range(cs.getSize()):
    c=cs.get(i); out['coords'][c.getName()]=c.getValue(st)
ms=model.getMuscles()
for i in range(ms.getSize()):
    m=ms.get(i); gp=m.getGeometryPath(); arr=gp.getCurrentPath(st); pts=[]; bodies=[]
    for k in range(arr.getSize()):
        pp=arr.get(k); wp=osim.PathWrapPoint.safeDownCast(pp); bn=pp.getParentFrame().findBaseFrame().getName()
        if wp is not None:
            wpath=wp.getWrapPath(st); fr=wp.getParentFrame()
            if wpath.getSize()>0:
                for w in range(wpath.getSize()):
                    g=fr.findStationLocationInGround(st,wpath.get(w)); pts.append([g.get(0),g.get(1),g.get(2)]); bodies.append(bn)
                continue
        loc=pp.getLocationInGround(st); pts.append([loc.get(0),loc.get(1),loc.get(2)]); bodies.append(bn)
    out['muscles'][m.getName()]={'pts':pts,'bodies':bodies,'origin_body':bodies[0],'insertion_body':bodies[-1]}
json.dump(out,open(OUT,'w'))
print('bodies',len(out['bodies']),'muscles',len(out['muscles']))
print('pelvis',out['bodies']['pelvis']['p'],'femur_r',out['bodies']['femur_r']['p'],'tibia_r',out['bodies']['tibia_r']['p'],'calcn_r',out['bodies']['calcn_r']['p'])
print({k:round(v,3) for k,v in out['coords'].items() if abs(v)>1e-6})
for n in ['glmax1_r','recfem_r','gasmed_r','soleus_r','tibant_r']: print(n,len(out['muscles'][n]['pts']),out['muscles'][n]['origin_body'],out['muscles'][n]['insertion_body'])
