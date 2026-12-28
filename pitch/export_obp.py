# -*- coding: utf-8 -*-
"""OpenBiomechanics (Driveline, CC BY-NC-SA 4.0) pitch C3D -> OpenSim files for key `pitch`.
Laboratory frame (x to home plate, y to first base, z up) -> OpenSim frame (x to home plate, y up, z to third base = right of a pitcher facing home).
Markers: 4th-order zero-lag Butterworth 20 Hz (the authors' cut-off). Forces (40 Hz cut-off), rear foot = plate 1, lead foot = plates 0 + 2 (the foot lands across their seam; one plate alone misses up to 150 N sideways).
Axes: the plate corners are tilted with the mound. Rear plate: its raw channels are already level (standing still: 893 N vertical, 2 N horizontal; tilting them
adds 28 N and the momentum of the body drifts away from the markers), so they are used as laboratory axes. Lead plates: tilted by the corners, which is what the
authors' lead-foot forces show and what the momentum balance after landing supports. The centre of pressure is put on the turf surface (plate plane + 0.5 in)
and the remaining free moment is kept. usage: python3 -I pitch/export_obp.py <raw dir with the athlete's c3d files>"""
import os; K=os.environ.get('GC_PK','pitch')   # key of the pitching trial: pitch (Card 07), pitch2 (Card 08)
import ezc3d, numpy as np, json, sys, csv, os
from scipy.signal import butter, sosfiltfilt
HOME='/home/user/gait-card'; SIM=f'{HOME}/rajagopal_sim/ExpData'; RAW=sys.argv[1]; SIG=sys.argv[2]
TR=json.load(open(f'{HOME}/pitch/trials.json'))[K]; PITCH,STATIC,SP=TR['file'],TR['static'],TR['session_pitch']; TURF=0.5*0.0254
R=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
def filt(x,fc,fs):
    return sosfiltfilt(butter(4/2,fc/0.802/(fs/2),output='sos'),x,axis=0,padlen=min(60,len(x)-1))
def markers(f,fc=None):
    c=ezc3d.c3d(f); P=c['data']['points'][:3]; lab=c['parameters']['POINT']['LABELS']['value']; fs=c['parameters']['POINT']['RATE']['value'][0]
    X={l:(P[:,i].T@R.T) for i,l in enumerate(lab)}
    if fc: X={l:filt(v,fc,fs) for l,v in X.items()}
    return X,fs
def write_trc(path,X,fs):
    n=len(next(iter(X.values()))); L=list(X)
    with open(path,'w') as f:
        f.write(f'PathFileType\t4\t(X/Y/Z)\t{os.path.basename(path)}\nDataRate\tCameraRate\tNumFrames\tNumMarkers\tUnits\tOrigDataRate\tOrigDataStartFrame\tOrigNumFrames\n{fs}\t{fs}\t{n}\t{len(L)}\tmm\t{fs}\t1\t{n}\n')
        f.write('Frame#\tTime\t'+'\t\t\t'.join(L)+'\t\t\n\t\t'+'\t'.join(f'X{i+1}\tY{i+1}\tZ{i+1}' for i in range(len(L)))+'\n\n')
        for k in range(n): f.write(f'{k+1}\t{k/fs:.6f}\t'+'\t'.join('%.4f\t%.4f\t%.4f'%tuple(X[l][k]*1000) for l in L)+'\n')
X,fs=markers(f'{RAW}/{PITCH}',20); S,_=markers(f'{RAW}/{STATIC}')
Sm={k:np.repeat(v.mean(0)[None],11,0) for k,v in S.items()}
write_trc(f'{SIM}/motion_capture_{K}.trc',X,fs); write_trc(f'{SIM}/static_{K}.trc',Sm,fs)
c=ezc3d.c3d(f'{RAW}/{PITCH}',extract_forceplat_data=True); fa=c['parameters']['ANALOG']['RATE']['value'][0]; an=c['data']['analogs'][0]; FLIP=np.array([1,-1,-1.0]); out={}
def wrench(i,tilt):                                                       # force and moment about the plate centre, OpenSim axes; plate centre, normal
    p=c['data']['platform'][i]; C=p['corners'].T@R.T; cen=C.mean(0); n=np.cross(C[1]-C[0],C[2]-C[0]); n/=np.linalg.norm(n); n*=np.sign(n[1])
    if tilt: F,M=np.nan_to_num(p['force'].T)@R.T,np.nan_to_num(p['moment'].T)@R.T
    else: F,M=(an[6*i:6*i+3].T*FLIP)@R.T,(an[6*i+3:6*i+6].T*FLIP)@R.T
    return F,M,cen,n,C
for side,pl in (('r',[(1,False)]),('l',[(2,True),(0,True)])):
    F,M,cen,n,C=wrench(*pl[0])
    for q_ in pl[1:]: F2,M2_,c2,_,_=wrench(*q_); M=M+M2_+np.cross(c2-cen,F2); F=F+F2
    F,M=filt(F,40,fa),filt(M,40,fa)
    Fn=F@n; on=Fn>25; k=np.zeros_like(F); surf=cen+n*TURF
    if side=='l': on&=np.arange(len(on))/fa>TR['lead_force_from_s']
    M2=M-np.cross(np.broadcast_to(n*TURF,F.shape),F)                      # moment about the point on the turf above the plate centre
    k[on]=np.cross(n,M2[on])/Fn[on,None]; cop=surf+k; T=M2-np.cross(k,F)
    F[~on]=0; T[~on]=0
    a=np.degrees(np.arccos(n[1])); print(side,'plate tilt deg',round(a,2),'peak F',np.abs(F).max(0).round(0),'on samples',on.sum(),'t',round(np.argmax(on)/fa,3),round((len(on)-1-np.argmax(on[::-1]))/fa,3),'corners y',C[:,1].round(3))
    idx=np.where(on)[0]
    for d in range(3): cop[:,d]=np.interp(np.arange(len(cop)),idx,cop[idx,d])
    out[side]=(F,cop,T,on)
N=len(out['r'][0]); cols=['time']; D=[np.arange(N)/fa]
for s in 'rl':
    for nm,a in (('v',out[s][0]),('p',out[s][1])):
        for d,x in enumerate('xyz'): cols.append(f'ground_force_{s}_{nm}{x}'); D.append(a[:,d])
for s in 'rl':
    for d,x in enumerate('xyz'): cols.append(f'ground_torque_{s}_{x}'); D.append(out[s][2][:,d])
D=np.array(D).T
with open(f'{SIM}/grf_{K}.mot','w') as f: f.write(f'grf_{K}.mot\nversion=1\nnRows={N}\nnColumns={len(cols)}\ninDegrees=yes\nendheader\n'+'\t'.join(cols)+'\n'); np.savetxt(f,D,fmt='%.6f',delimiter='\t')
# published event times of the same pitch (joined into every OBP signal table) and check of our force against the authors' force
FP=[r for r in csv.DictReader(open(f'{SIG}/force_plate.csv')) if r['session_pitch']==SP]; ev={k[:-5]:float(FP[0][k]) for k in FP[0] if k.endswith('_time')}
t=np.array([float(r['time']) for r in FP]); q=lambda k:np.array([float(r[k] or 'nan') for r in FP])
for s,k in (('r','rear'),('l','lead')):
    a=np.interp(t,D[:,0],out[s][0][:,1]); b=q(f'{k}_force_z'); print(k,'Fz vs OBP: rms',round(float(np.sqrt(np.nanmean((a-b)**2))),1),'peak',round(a.max()),round(np.nanmax(b)))
print(ev,'frames',len(X['C7']),'dur',round(len(X['C7'])/fs,3)); print('static',{k:v.mean(0).round(3).tolist() for k,v in S.items() if k in('RSHO','RELB','RMELB','RWRA','RWRB','LSHO','LELB','RASI','LASI','RPSI','C7','RKNE','RANK','RHEE','RTOE','RFIN')})
json.dump({'source':'OpenBiomechanics Project (Driveline Baseball), CC BY-NC-SA 4.0','file':PITCH,'static':STATIC,'session_pitch':SP,'events':ev,'rate':fs,'frames':len(X['C7']),'data_end':(len(X['C7'])-1)/fs,'turf_m':TURF,'marker_lowpass_hz':20,'force_lowpass_hz':40},open(f'{HOME}/pitch/{K}_events.json','w'),indent=1)
