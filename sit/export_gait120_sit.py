# -*- coding: utf-8 -*-
"""Export one Gait120 stand-to-sit trial (Boo, Seo, Kim & Koo 2025, Sci Data, CC BY 4.0; key sit) for the archive pipeline.
Raw files stay outside the repository. World frame: x forward (facing), y up, z to the subject's right; origin on the floor midway between the ankles.
Writes rajagopal_sim/ExpData/{motion_capture_sit.trc, plate_sit.mot} and sit/sit_events.json. Time 0 = first frame of the authors'
stand-to-sit segment. Both feet stand on ONE force plate, so plate_sit.mot holds the total foot force; reconstruct_seat_sit.py splits it and adds the seat.
usage: python3 -I sit/export_gait120.py <dir with S0xx folders> [S013 4]"""
import sys, json, numpy as np, opensim as osim
from scipy.signal import butter, filtfilt
D=sys.argv[1]; SUBJ=sys.argv[2] if len(sys.argv)>2 else 'S013'; K=int(sys.argv[3]) if len(sys.argv)>3 else 4
HOME='/home/user/gait-card'; OUT=f'{HOME}/rajagopal_sim/ExpData'; SEAT_H=0.49
ANTH={'S013':dict(height_m=1.78,mass_kg=80.6,age=26,leg_length_m=0.945,knee_width_m=0.113,ankle_width_m=0.0662,shoulder_offset_m=0.06025,elbow_width_m=0.0851,wrist_width_m=0.0398)}[SUBJ]
def trc(p):
    L=open(p,encoding='latin1').read().splitlines(); n=[x for x in L[3].split('\t')[2:] if x.strip()]
    rows=[l.split('\t') for l in L[5:] if l.strip() and l.split('\t')[0].strip().isdigit()]
    A=np.array([[float(v) if v.strip() else np.nan for v in r[:2+3*len(n)]] for r in rows]); return A[:,1],n,A[:,2:].reshape(len(A),len(n),3)/1000
def mot(p):
    L=open(p).read().splitlines(); i=[k for k,l in enumerate(L) if l.strip()=='endheader'][0]; h=L[i+1].split(); return h,np.array([[float(v) for v in l.split()] for l in L[i+2:] if l.strip()])
B=f'{D}/{SUBJ}/MotionCapture'
t,N,M=trc(f'{B}/StandToSit/TRC/Trial{K:02d}/Step01.trc'); h,G=mot(f'{B}/StandToSit/MOT/Trial{K:02d}/Step01.mot')
assert not np.isnan(M).any()
ix=N.index; T0=t[0]; rot=lambda v: np.stack([-v[...,2],v[...,1],v[...,0]],-1)             # lab (subject faces -z, right = +x) -> world
Mw=rot(M); O=(Mw[:,ix('LANK')]+Mw[:,ix('RANK')]).mean(0)/2; O[1]=0; Mw=Mw-O; tk=t-T0
fwd=(Mw[:,ix('RTOE')]-Mw[:,ix('RHEE')]+Mw[:,ix('LTOE')]-Mw[:,ix('LHEE')]).mean(0); print('mean foot axis',fwd.round(3)); assert fwd[0]>0.3
F=rot(G[:,[h.index(f'ground_force1_v{c}') for c in 'xyz']]); P=rot(G[:,[h.index(f'ground_force1_p{c}') for c in 'xyz']])-O; Q=rot(G[:,[h.index(f'ground_torque1_{c}') for c in 'xyz']]); tg=G[:,0]-T0
fg=1/np.median(np.diff(tg)); b,a=butter(4,15/(fg/2)); print('plate rows',len(tg),'rate',round(fg),'t',tg[0].round(4),tg[-1].round(4),'COP y',P[:,1].min().round(4),P[:,1].max().round(4),'torque x/z max',np.abs(Q[:,[0,2]]).max().round(3))
F,Q=filtfilt(b,a,F,axis=0),filtfilt(b,a,Q,axis=0); P=filtfilt(b,a,P,axis=0); P[:,1]=0; Q[:,0]=Q[:,2]=0
def write_trc(path,t,X,names):
    tb=osim.TimeSeriesTableVec3(); tb.setColumnLabels(names)
    for i in range(len(t)):
        row=osim.RowVectorVec3(len(names))
        for j in range(len(names)): row[j]=osim.Vec3(*(X[i,j]*1000).tolist())
        tb.appendRow(float(t[i]),row)
    tb.addTableMetaDataString('DataRate','100'); tb.addTableMetaDataString('Units','mm'); osim.TRCFileAdapter.write(tb,path)
write_trc(f'{OUT}/motion_capture_sit.trc',tk,Mw,N)
g200=np.arange(0,tk[-1]+1e-9,1/500.); at=lambda V: np.array([np.interp(g200,tg,V[:,k]) for k in range(3)]).T
tab=osim.TimeSeriesTable(); tab.setColumnLabels([f'plate_{q}{c}' for q in ('v','p','m') for c in 'xyz']); Z=np.c_[at(F),at(P),at(Q)]
for i,x in enumerate(g200): tab.appendRow(float(x),osim.RowVector(Z[i].tolist()))
tab.addTableMetaDataString('inDegrees','no'); osim.STOFileAdapter.write(tab,f'{OUT}/plate_sit.mot')
hl={k:(float(np.ptp(Mw[:,ix(k),1])),float(np.ptp(Mw[:,ix(k),0]))) for k in ('LHEE','RHEE','LTOE','RTOE')}; print('foot marker vertical/forward travel (m)',{k:(round(a_,3),round(b_,3)) for k,(a_,b_) in hl.items()})
def spd(k): return np.linalg.norm(np.gradient(Mw[:,ix(k)],tk,axis=0),axis=1)
print('speed first/last frame m/s:',{k:(spd(k)[0].round(3),spd(k)[-1].round(3)) for k in ('C7','LASI','RKNE','RSHO','RFIN')})
json.dump({'trial':f'{SUBJ}_StandToSit_Trial{K:02d}','dataset':'Boo, Seo, Kim & Koo 2025, Sci Data, doi 10.1038/s41597-025-05391-0 (Gait120; figshare 10.6084/m9.figshare.27677016, CC BY 4.0)','subject':{'id':SUBJ,'sex':'M',**ANTH},
 'rates':{'kin_hz':100,'grf_hz':round(float(fg)),'emg_hz':2000},'t_source_start_s':float(T0),'RFS1':0.0,'RFS2':round(float(tk[-1]),3),'cycle_s':round(float(tk[-1]),3),'window':[0.0,round(float(tk[-1]),3)],'data_end':round(float(tk[-1]),3),
 'height_m':ANTH['height_m'],'mass':{'kg':ANTH['mass_kg'],'method':'reported body mass'},'model':'scaled model of the same subject from the sit-to-stand trial (rajagopal_sim/Scale/subject_scaled_sts.osim)','foot_marker_travel_m':{k:[round(x,4) for x in v] for k,v in hl.items()},
 'transform':'x_w = -z_lab - Ox, y_w = y_lab, z_w = x_lab - Oz (subject faces -z in the lab)','stool':{'height_m':SEAT_H,'note':'backless stool, 490 mm (paper); plan position not reported'}},open(f'{HOME}/sit/sit_events.json','w'),indent=1)
