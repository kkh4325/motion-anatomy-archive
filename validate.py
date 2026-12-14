import numpy as np,sys
sys.path.insert(0,'/tmp/claude-0/s/229636618750/scratchpad/work')
from osim_fk import *
base='/tmp/claude-0/s/229636618750/scratchpad/dl/opensim-models/'
mp=base+'Models/Gait2392_Simbody/subject01_simbody_adjusted.osim'
hdr,ik,indeg=read_sto(base+'Pipelines/Gait2392_Simbody/subject01_walk1_ik.mot')
tt,trc=read_trc(base+'Pipelines/Gait2392_Simbody/subject01_walk1.trc')
for mode in ['body','space']:
    m=Model(mp,rot_mode=mode)
    errs={}
    for fi in range(0,121,5):
        t=ik[fi,0]; q={}
        for ci,cn in enumerate(hdr[1:]):
            v=ik[fi,ci+1]
            if cn in m.coords and m.coords[cn]['motion']=='rot' and indeg: v=np.radians(v)
            q[cn]=v
        for cn in m.coords:
            if cn not in q: q[cn]=m.coords[cn]['default']
        X=m.fk(q); mk=m.marker_positions(X)
        ti=int(np.argmin(np.abs(tt-t)))
        for n,p in mk.items():
            if n in trc and not np.isnan(trc[n][ti]).any():
                errs.setdefault(n,[]).append(np.linalg.norm(p-trc[n][ti]))
    allv=np.concatenate([np.array(v) for v in errs.values()])
    print(mode,'RMS all markers (cm): %.2f  max %.2f'%(np.sqrt(np.mean(allv**2))*100,allv.max()*100))
    worst=sorted(((np.sqrt(np.mean(np.array(v)**2))*100,n) for n,v in errs.items()),reverse=True)[:6]
    print('  worst:',[(n,round(e,2)) for e,n in worst])
print('coords:',[(c,m.coords[c]['motion']) for c in m.coord_names])
print('muscles',len(m.muscles),'with wrap:',sum(mm['has_wrap'] for mm in m.muscles),'markers',len(m.markers))
print('meshes:',[(b,[(x['file'],x['scale'].round(3).tolist()) for x in m.bodies[b]['meshes']]) for b in m.body_order])
