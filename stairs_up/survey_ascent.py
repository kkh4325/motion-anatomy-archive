# -*- coding: utf-8 -*-
"""Survey the stair-ASCENT segment of the Camargo 2021 Stair_4 trials of AB25: segment labels, plate stances (side/plate/level),
marker completeness, EMG channels. Data are untrusted downloads -> run with python3 -I.  usage: survey_ascent.py <stair_dir>"""
import sys, os, glob, numpy as np
sys.path.insert(0, '/home/user/gait-card/stairs'); import mcos_table as M
from scipy.signal import butter, filtfilt
DATA=sys.argv[1]
Y0=0.008; RISER=0.1827
def level_of_y(y): return int(round((y-Y0)/RISER))
def lp(x,fs,fc=20.0):
    b,a=butter(4,fc/(fs/2),'low'); return filtfilt(b,a,x,axis=0)
def plate_data(fp,p):
    t=fp['Header']; fs=1/np.median(np.diff(t))
    F=np.c_[fp[f'FP{p}_vx'],fp[f'FP{p}_vy'],fp[f'FP{p}_vz']]; Mo=np.c_[fp[f'FP{p}_moment_x'],fp[f'FP{p}_moment_y'],fp[f'FP{p}_moment_z']]
    unl=fp[f'FP{p}_vy']<1; O=np.array([np.nanmedian(fp[f'FP{p}_p{c}'][unl]) for c in 'xyz'])
    F=lp(F,fs); Mo=lp(Mo,fs); Fy=np.where(F[:,1]>10,F[:,1],np.nan)
    P=np.c_[O[0]+Mo[:,2]/Fy, np.full(len(t),O[1]), O[2]-Mo[:,0]/Fy]; on=F[:,1]>10; F[~on]=0; P[~on]=O
    return t,F,P,O
def intervals(mask,t,min_dur=0.08,gap=0.05):
    idx=np.where(mask)[0]
    if len(idx)==0: return []
    brk=np.where(np.diff(idx)>gap*len(t)/(t[-1]-t[0]))[0]; out=[]
    for sgm in np.split(idx,brk+1):
        if t[sgm[-1]]-t[sgm[0]]>=min_dur: out.append((t[sgm[0]],t[sgm[-1]]))
    return out
def marker_xyz(mk,name): return np.c_[mk[f'{name}_x'],mk[f'{name}_y'],mk[f'{name}_z']]/1000.0
NAMES=['R_ASIS','L_ASIS','R_PSIS','L_PSIS']+[f'{s}_{n}' for s in 'RL' for n in ('Thigh_Upper','Thigh_Front','Thigh_Rear','Knee_Lat','Shank_Upper','Shank_Front','Shank_Rear','Ankle_Lat','Heel','Toe_Lat','Toe_Med','Toe_Tip')]
for f in sorted(glob.glob(f'{DATA}/conditions/Stair_4_*_01_0?.mat')):
    tr=os.path.basename(f)[:-4]
    c=M.read_table(f)['columns']; lab=np.array(c['Label']); tl=c['Header']
    labs=[]; 
    for l in lab:
        if not labs or labs[-1]!=l: labs.append(l)
    def seg(name):
        idx=np.where(lab==name)[0]; return (float(tl[idx[0]]),float(tl[idx[-1]])) if len(idx) else None
    a=seg('walk-stairascent'); b=seg('stairascent-walk'); asc=seg('stairascent')
    print(f'\n{tr}: labels {labs}')
    if not asc: print('  no ascent'); continue
    a0=a[0] if a else asc[0]; a1=b[1] if b else asc[1]
    print(f'  ascent segment {a0:.3f}-{a1:.3f} s (pure stairascent {asc[0]:.3f}-{asc[1]:.3f})')
    fp=M.read_table(f'{DATA}/fp/{tr}.mat')['columns']; mk=M.read_table(f'{DATA}/markers/{tr}.mat')['columns']; tm=mk['Header']
    for p in range(1,6):
        t,F,P,O=plate_data(fp,p)
        for on,off in intervals(F[:,1]>20,t):
            if off<a0-0.5 or on>a1+0.5: continue
            mid=(on+off)/2; i=np.searchsorted(tm,mid); cop=P[np.searchsorted(t,mid)]
            side=min('RL',key=lambda s: np.linalg.norm((marker_xyz(mk,f'{s}_Heel')[i]+marker_xyz(mk,f'{s}_Toe_Tip')[i])/2-cop))
            print(f'  FP{p} level {level_of_y(O[1])} {side} {on:.3f}-{off:.3f} ({off-on:.3f} s) peakFy {F[:,1][(t>=on)&(t<=off)].max():.0f} N')
    w=(tm>=a0-0.3)&(tm<=a1+0.3)
    P=np.stack([marker_xyz(mk,n) for n in NAMES],1); nan=np.isnan(P[w]).any(axis=(1,2)).mean()*100
    print(f'  marker frames with any gap in ascent window: {nan:.1f}%  ({w.sum()} frames @ {1/np.median(np.diff(tm)):.0f} Hz)')
emg=M.read_table(f'{DATA}/emg/Stair_4_R_01_05.mat')['columns']; print('\nEMG columns:',[k for k in emg if k!='Header'], 'fs', round(1/np.median(np.diff(emg['Header']))))
