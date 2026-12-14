"""Explore geometry/timing of a Lencioni StepDown trial (python3 -I). usage: explore_trial.py <dir> <subject> <trial index>"""
import sys, os, numpy as np, scipy.io as sio
D,n,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
s=sio.loadmat(os.path.join(D,f'Subject{n}.mat'),squeeze_me=True,struct_as_record=False)['s']
names=[str(x).strip()[1:] for x in np.asarray(s.MarkerVarName).ravel()][::3]
d=(s.Data if isinstance(s.Data,np.ndarray) else [s.Data])[k]
M=np.asarray(d.Marker,float).reshape(len(names),3,-1).transpose(2,0,1)   # (N,29,3) m (Table 1: unit m)
G=np.asarray(d.Grf,float); E=np.asarray(d.EMG,float)
fk,fg,fe=float(s.KinFreq),float(s.GrfFreq),float(s.EMGFreq)
tk=float(d.TimeStampKin)+np.arange(M.shape[0])/fk; tg=float(d.TimeStampGrf)+np.arange(G.shape[1])/fg; te=float(d.TimeStampEmg)+np.arange(E.shape[1])/fe
print(f'trial {k} task {str(d.Task).strip()} foot {str(d.Foot).strip()}  N kin {M.shape[0]} ({tk[0]:.3f}-{tk[-1]:.3f}) grf {G.shape[1]} ({tg[0]:.3f}-{tg[-1]:.3f}) emg {E.shape[1]} ({te[0]:.3f}-{te[-1]:.3f}); speed {float(d.speed):.3f} stride {float(d.strideLength):.3f} width {float(d.stepWidth):.3f} cadence {float(d.cadence):.1f}')
F=G[0:3]; P=G[3:6]/1000.0; T=G[6:9]
print('GRF mean per axis',F.mean(1).round(1),' max',F.max(1).round(1),' min',F.min(1).round(1))
up=int(np.argmax(np.abs(F.mean(1)))); print('vertical axis index',up,'sign',np.sign(F[up].mean()))
Fv=F[up]*np.sign(F[up].mean())
on=np.where(Fv>20)[0]; print(f'Fv>20N from sample {on[0]} ({tg[on[0]]:.3f}s) to {on[-1]} ({tg[on[-1]]:.3f}s); peak {Fv.max():.0f} N at {tg[np.argmax(Fv)]:.3f}; BW {float(s.BM)*9.81:.0f} N; Fv at first sample {Fv[0]:.1f}, last {Fv[-1]:.1f}')
print('COP range (m) while loaded:',P[:,on].min(1).round(3),P[:,on].max(1).round(3),' torque max abs',np.abs(T).max(1).round(1))
# progression axis: largest displacement of the pelvis (Psis) over the stride
i=names.index('Psis'); disp=M[-1,i]-M[0,i]; print('Psis displacement over stride (m)',disp.round(3)); ax=int(np.argmax(np.abs(np.delete(disp,up)))); prog=[j for j in range(3) if j!=up][ax]; print('progression axis',prog,'sign',np.sign(disp[prog]))
lat=[j for j in range(3) if j not in (up,prog)][0]; print('lateral axis',lat)
def mk(nm): return M[:,names.index(nm)]
for nm in ['RxHeel','RxToe1','RxMeta5','LxHeel','LxToe1','LxMeta5','Psis','RxAsis','C7','RxShould','RxElbow','RxWrist','RxCheec','maxkif']:
    X=mk(nm); print(f'  {nm:8s} start {X[0].round(3)}  end {X[-1].round(3)}  min up {X[:,up].min():.3f} max up {X[:,up].max():.3f}')
# foot heights over time: find plateaus (contacts) for each foot
def plateau(nm):
    X=mk(nm); v=np.linalg.norm(np.gradient(X,tk,axis=0),axis=1); return X[:,up],v
for side in ('Rx','Lx'):
    h,v=plateau(side+'Heel'); ht,vt=plateau(side+'Toe1')
    still=(v<0.25)&(vt<0.25)
    idx=np.where(still)[0]
    segs=np.split(idx,np.where(np.diff(idx)>3)[0]+1) if len(idx) else []
    for sg in segs:
        if len(sg)<5: continue
        print(f'  {side} foot still {tk[sg[0]]-tk[0]:.3f}-{tk[sg[-1]]-tk[0]:.3f}s ({100*(tk[sg[0]]-tk[0])/(tk[-1]-tk[0]):.0f}-{100*(tk[sg[-1]]-tk[0])/(tk[-1]-tk[0]):.0f}%)  heel up {np.median(h[sg]):.3f} toe up {np.median(ht[sg]):.3f}  toe prog {np.median(mk(side+"Toe1")[sg,prog]):.3f} heel prog {np.median(mk(side+"Heel")[sg,prog]):.3f}')
# EMG sanity
print('EMG abs mean per channel (mV?)',np.abs(E).mean(1).round(4),' max',np.abs(E).max(1).round(3))
# standing data
SD=np.asarray(s.StandingData.Marker,float).reshape(len(names),3)
print('standing: C7 up %.3f, Psis up %.3f, RxHeel up %.3f, RxAsis-LxAsis %.3f m, RxShould-LxShould %.3f, RxShould-RxElbow %.3f, RxElbow-RxWrist %.3f, RxLatCon-RxLatMal %.3f, RxAsis-RxLatCon %.3f, RxHeel-RxToe1 %.3f, C7-Psis %.3f'%(
    SD[names.index('C7'),up],SD[names.index('Psis'),up],SD[names.index('RxHeel'),up],np.linalg.norm(SD[names.index('RxAsis')]-SD[names.index('LxAsis')]),np.linalg.norm(SD[names.index('RxShould')]-SD[names.index('LxShould')]),
    np.linalg.norm(SD[names.index('RxShould')]-SD[names.index('RxElbow')]),np.linalg.norm(SD[names.index('RxElbow')]-SD[names.index('RxWrist')]),np.linalg.norm(SD[names.index('RxLatCon')]-SD[names.index('RxLatMal')]),
    np.linalg.norm(SD[names.index('RxAsis')]-SD[names.index('RxLatCon')]),np.linalg.norm(SD[names.index('RxHeel')]-SD[names.index('RxToe1')]),np.linalg.norm(SD[names.index('C7')]-SD[names.index('Psis')])))
print('standing Ang',np.asarray(s.StandingData.Ang,float).round(1))
