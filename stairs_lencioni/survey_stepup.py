"""Survey StepUp trials (adult subjects, or the subjects given as extra args): Foot vs EMG side, marker completeness, GRF peak, stride, frequencies. run with python3 -I"""
import sys, os, numpy as np, scipy.io as sio
D=sys.argv[1]
rows=[]
SUBJ=[int(x) for x in sys.argv[2:]] or list(range(1,51))
for n in SUBJ:
    try: s=sio.loadmat(os.path.join(D,f'Subject{n}.mat'),squeeze_me=True,struct_as_record=False)['s']
    except Exception as e: print(n,'fail',e); continue
    age=int(s.Age); 
    if age<18: continue
    data=s.Data if isinstance(s.Data,np.ndarray) else [s.Data]
    emg=str(s.EMGSide).strip(); names=[str(x).strip() for x in np.asarray(s.MarkerVarName).ravel()]
    for i,d in enumerate(data):
        if str(d.Task).strip()!='StepUp': continue
        M=np.asarray(d.Marker,float); G=np.asarray(d.Grf,float); E=np.asarray(d.EMG,float)
        nan_by_marker={names[3*j][1:]:float(np.isnan(M[3*j:3*j+3]).mean()*100) for j in range(len(names)//3)}
        worst=sorted(nan_by_marker.items(),key=lambda kv:-kv[1])[:3]
        rows.append((n,age,str(s.Gender).strip(),float(s.BH),float(s.BM),i,str(d.Foot).strip(),emg,int(s.KinFreq),int(s.GrfFreq),int(s.EMGFreq),M.shape[1],float(np.isnan(M).mean()*100),
                     float(np.nanmax(G[1]) if G.shape[0]>=2 else np.nan),float(M.shape[1]/float(s.KinFreq)),worst,float(np.isnan(E).mean()*100)))
print('subj age sex BH BM | trial foot emgside | kin grf emg Hz | Nkin nan% | peakGRFy N | dur s | worst markers | EMG nan%')
for r in rows:
    flag='*' if r[6]==r[7] else ' '
    print(f'{flag}S{r[0]:<3}{r[1]:>3} {r[2]} {r[3]:.0f} {r[4]:.0f} | {r[5]:>2} {r[6]} {r[7]} | {r[8]} {r[9]} {r[10]} | {r[11]:>4} {r[12]:4.1f} | {r[13]:6.0f} | {r[14]:.2f} | {[(k,round(v,1)) for k,v in r[15]]} | {r[16]:.1f}')
