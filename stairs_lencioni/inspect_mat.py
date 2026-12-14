"""Inspect Lencioni 2019 SubjectX.mat files (untrusted downloads; run with python3 -I). usage: inspect_mat.py <dir> [subject numbers...]"""
import sys, os, numpy as np
import scipy.io as sio
D=sys.argv[1]; subs=[int(x) for x in sys.argv[2:]] or [22]
def S(x):
    x=np.asarray(x).ravel(); return [str(v).strip() for v in x]
def load(n):
    m=sio.loadmat(os.path.join(D,f'Subject{n}.mat'),squeeze_me=True,struct_as_record=False); return m['s']
for n in subs:
    s=load(n)
    names=[k for k in dir(s) if not k.startswith('_')]
    print(f'=== Subject{n}: fields {names}')
    for k in ('name','Age','Gender','BH','BM','KinFreq','GrfFreq','EMGFreq','EMGSide'):
        if hasattr(s,k): print('  ',k,'=',getattr(s,k))
    for k in ('EmgVarName','GrfVarName'):
        if hasattr(s,k): v=S(getattr(s,k)); print('  ',k,len(v),v)
    data=s.Data if isinstance(s.Data,np.ndarray) else [s.Data]
    print('   trials',len(data))
    from collections import Counter
    C=Counter((str(d.Task).strip(),str(d.Foot).strip()) for d in data); print('   task/foot counts',dict(C))
    for i,d in enumerate(data):
        if str(d.Task).strip() in ('StepDown',):
            M=np.asarray(d.Marker); G=np.asarray(d.Grf); E=np.asarray(d.EMG)
            print(f'   [{i}] {str(d.Task).strip()} foot {str(d.Foot).strip()} Marker{M.shape} Grf{G.shape} EMG{E.shape} tKin {float(d.TimeStampKin):.3f} tGrf {float(d.TimeStampGrf):.3f} tEMG {float(d.TimeStampEmg):.3f} speed {float(d.speed):.2f} stride {float(d.strideLength):.3f} nanMarker {np.isnan(M).mean()*100:.1f}%')
    sd=s.StandingData
    print('   StandingData fields',[k for k in dir(sd) if not k.startswith('_')], 'Marker',np.asarray(sd.Marker).shape, 'names?', S(sd.MarkerVarName) if hasattr(sd,'MarkerVarName') else '(uses s.MarkerVarName?)')
