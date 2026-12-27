# -*- coding: utf-8 -*-
"""Build the three external loads of the stand-to-sit trial: right foot, left foot and seat (the dataset measured only the TOTAL force under both feet).
 1. Foot split: the measured total force is divided by the lateral lever rule (centre of pressure between the two foot mid-lines); both feet get the same
    fore-aft centre of pressure and force direction. This split is an assumption.
 2. Seat: inverse dynamics of the scaled model along the IK solution (6 Hz) with the foot forces only leaves a pelvis wrench; after seat contact this wrench is
    what the stool must have supplied, so it gives the seat force and its centre of pressure on the seat surface. Before contact the seat force is set to zero.
 3. Self-check: before seat contact the same wrench must be ~0 (whole-body dynamics vs. measured foot force); its RMS is reported.
Writes rajagopal_sim/ExpData/grf_sit.mot and rajagopal_sim/ExpData/grf_sit.xml-ready columns (R_, L_, S_ground_force_*), updates sit/sit_events.json.
usage: python3 sit/reconstruct_seat_sit.py"""
import opensim as osim, numpy as np, json, os, re
from scipy.signal import butter, filtfilt
HOME='/home/user/gait-card'; SIM=f'{HOME}/rajagopal_sim'; EVP=f'{HOME}/sit/sit_events.json'; EV=json.load(open(EVP)); g=9.80665
osim.Logger.setLevelString('error'); osim.ModelVisualizer.addDirToGeometrySearchPaths(f'{SIM}/Geometry')
def tab(p): T=osim.TimeSeriesTable(p); return np.array(T.getIndependentColumn()),{c:T.getDependentColumn(c).to_numpy() for c in T.getColumnLabels()}
t,P=tab(f'{SIM}/ExpData/plate_sit.mot'); F=np.c_[[P[f'plate_v{c}'] for c in 'xyz']].T; C=np.c_[[P[f'plate_p{c}'] for c in 'xyz']].T; Q=np.c_[[P[f'plate_m{c}'] for c in 'xyz']].T
T=osim.TimeSeriesTableVec3(f'{SIM}/ExpData/motion_capture_sit.trc'); lab=list(T.getColumnLabels()); mk=lambda n: np.mean([T.getRowAtIndex(i)[lab.index(n)].to_numpy() for i in range(T.getNumRows())],axis=0)/1000
# foot mid-line at a given x (heel -> 2nd metatarsal head marker line); the feet do not move
def line(U,x): h,o=mk(f'{U}HEE'),mk(f'{U}TOE'); return h[2]+(o[2]-h[2])*(x-h[0])/(o[0]-h[0])
zR,zL=line('R',C[:,0]),line('L',C[:,0]); share=np.clip((C[:,2]-zL)/(zR-zL),0.3,0.7); mass=EV['mass']['kg']; BW=mass*g
PR,PL=C.copy(),C.copy(); PR[:,2]=C[:,2]+(1-share)*(zR-zL); PL[:,2]=C[:,2]-share*(zR-zL)
FR,FL=F*share[:,None],F*(1-share)[:,None]; QR,QL=Q*share[:,None],Q*(1-share)[:,None]
FS,PS_,QS=np.zeros_like(F),np.zeros_like(F),np.zeros_like(F)
cols=[f'{s}_ground_force_{c}' for s in 'RLS' for c in ('vx','vy','vz','px','py','pz')]+[f'{s}_ground_torque_{c}' for s in 'RLS' for c in 'xyz']
def write(path):
    tb=osim.TimeSeriesTable(); tb.setColumnLabels(cols); Z=np.c_[FR,PR,FL,PL,FS,PS_,QR,QL,QS]
    for i,x in enumerate(t): tb.appendRow(float(x),osim.RowVector(Z[i].tolist()))
    tb.addTableMetaDataString('inDegrees','no'); osim.STOFileAdapter.write(tb,path)
XML=re.sub(r'<datafile>[^<]*</datafile>','<datafile>@@</datafile>',open(f'{SIM}/RRA/run/grf_run.xml').read()).replace('name="grf_run"','name="grf_sit"')
SEAT='''<ExternalForce name="Seat_ExternalForce"><isDisabled>false</isDisabled><applied_to_body>pelvis</applied_to_body><force_expressed_in_body>ground</force_expressed_in_body><point_expressed_in_body>ground</point_expressed_in_body>
<force_identifier>S_ground_force_v</force_identifier><point_identifier>S_ground_force_p</point_identifier><torque_identifier>S_ground_torque_</torque_identifier><data_source_name>Unassigned</data_source_name></ExternalForce>'''
XML=re.sub(r'(</ExternalForce>)(\s*</objects>)',lambda q:q.group(1)+'\n'+SEAT+q.group(2),XML); assert SEAT in XML
for d in ('RRA/sit','CMC/sit'): os.makedirs(f'{SIM}/{d}',exist_ok=True); open(f'{SIM}/{d}/grf_sit.xml','w').write(XML.replace('@@','../../ExpData/grf_sit.mot'))
open(f'{SIM}/ID/grf_sit.xml','w').write(XML.replace('@@','../ExpData/grf_sit.mot'))
model=osim.Model(f'{SIM}/Scale/subject_scaled_sts.osim'); model.initSystem(); mm=sum(model.getBodySet().get(i).getMass() for i in range(22))
def pelvis_wrench(tag):
    """ID along the IK with the loads currently in grf_sit.mot -> force and moment (world axes, about the pelvis origin) missing at the pelvis"""
    write(f'{SIM}/ExpData/grf_sit.mot'); os.chdir(f'{SIM}/ID'); os.makedirs('results_sit',exist_ok=True)
    I=osim.InverseDynamicsTool(); I.setName(tag); I.setModelFileName(f'{SIM}/Scale/subject_scaled_sts.osim'); I.setCoordinatesFileName(f'{SIM}/IK/results_sit/ik_output_sit.mot'); I.setExternalLoadsFileName(f'{SIM}/ID/grf_sit.xml')
    I.setStartTime(EV['window'][0]); I.setEndTime(EV['window'][1]); I.setLowpassCutoffFrequency(6); I.setResultsDir(f'{SIM}/ID/results_sit'); I.setOutputGenForceFileName(f'{tag}.sto'); I.run()
    ti,D=tab(f'{SIM}/ID/results_sit/{tag}.sto'); tk,A=tab(f'{SIM}/IK/results_sit/ik_output_sit.mot'); b,a=butter(4,6/50)
    q={c:np.interp(ti,tk,filtfilt(b,a,A[f'pelvis_{c}'])) for c in ('tilt','list','rotation','tx','ty','tz')}; W=np.c_[D['pelvis_tx_force'],D['pelvis_ty_force'],D['pelvis_tz_force']]; M=np.zeros_like(W)
    for i in range(len(ti)):
        a1,a2=np.radians(q['tilt'][i]),np.radians(q['list'][i]); Rz=np.array([[np.cos(a1),-np.sin(a1),0],[np.sin(a1),np.cos(a1),0],[0,0,1]]); Rx=np.array([[1,0,0],[0,np.cos(a2),-np.sin(a2)],[0,np.sin(a2),np.cos(a2)]])
        M[i]=np.linalg.solve(np.array([[0,0,1],Rz@[1,0,0],Rz@Rx@[0,1,0]]),[D['pelvis_tilt_moment'][i],D['pelvis_list_moment'][i],D['pelvis_rotation_moment'][i]])
    return ti,W,M,np.c_[q['tx'],q['ty'],q['tz']]
ti,W,M,O=pelvis_wrench('id_feet_only')
Fy=np.interp(ti,t,F[:,1]); H=EV['stool']['height_m']
# seat contact: the vertical seat force stays above 3 % of body weight from here on
hi=W[:,1]>0.03*BW; so=ti[next(i for i in range(len(ti)) if hi[i:].all())]
print('seat contact',so.round(3),'s =',round(100*so/ti[-1],1),'%   foot force at contact',round(float(np.interp(so,t,F[:,1]))/BW,2),'BW')
for f in range(0,len(ti),10): print(f'  t {ti[f]:.2f}  foot Fy {Fy[f]/BW:5.2f}  missing F/BW {np.round(W[f]/BW,3)}  M {np.round(M[f],0)}')
post=ti<so-0.03; chk={'window_s':[round(float(ti[0]),3),round(float(so-0.03),3)],'force_rms_pctBW':[round(float(100*np.sqrt(np.mean(W[post,k]**2))/BW),1) for k in range(3)],'force_bias_pctBW':[round(float(100*W[post,k].mean()/BW),1) for k in range(3)],'moment_rms_Nm':[round(float(np.sqrt(np.mean(M[post,k]**2))),1) for k in range(3)]}
print('self-check before seat contact (should be ~0):',chk)
# ---- seat force and centre of pressure on the seat surface y = H
rr=np.array([0,H,0])-O; ry=rr[:,1]; on=ti>so; Fv=np.where(W[:,1]>1,W[:,1],1)
rx=(M[:,2]+ry*W[:,0])/Fv; rz=(ry*W[:,2]-M[:,0])/Fv; cx,cz=O[:,0]+rx,O[:,2]+rz
good=on&(W[:,1]>0.15*BW); print('seat COP x (rel. pelvis origin) mean',np.round([rx[good].min(),np.median(rx[good]),rx[good].max()],3),'world x',np.round([cx[good].min(),cx[good].max()],3),'z',np.round([cz[good].min(),cz[good].max()],3))
i0,i1=np.where(good)[0][[0,-1]]; cx2=np.interp(ti,ti[good],cx[good]); cz2=np.interp(ti,ti[good],cz[good]); b,a=butter(2,6/50); cx2,cz2=filtfilt(b,a,cx2),filtfilt(b,a,cz2)
fade=np.where(ti>so+0.05,1,np.where(ti>so,0.5-0.5*np.cos(np.pi*(ti-so)/0.05),0)); Fs=W*fade[:,None]; Fs[:,1]=np.clip(Fs[:,1],0,None)
Ts=(M[:,1]-((cz2-O[:,2])*Fs[:,0]-(cx2-O[:,0])*Fs[:,2]))*fade; Ts=np.clip(Ts,-15,15)
up=lambda v: np.interp(t,ti,v)
FS=np.c_[up(Fs[:,0]),up(Fs[:,1]),up(Fs[:,2])]; PS_=np.c_[up(cx2),np.full(len(t),H),up(cz2)]; QS=np.c_[0*t,up(Ts),0*t]
ti,W2,M2,O=pelvis_wrench('id_all_loads'); pre=ti>so+0.05
print('with the seat: remaining F rms %BW',[round(float(100*np.sqrt(np.mean(W2[:,k]**2))/BW),2) for k in range(3)],'M rms',[round(float(np.sqrt(np.mean(M2[:,k]**2))),1) for k in range(3)],'after contact M max',np.abs(M2[pre]).max(0).round(1))
ip=int(np.argmax(F[:,1])); S={'method':'pelvis wrench left by inverse dynamics (IK 6 Hz, measured foot forces) after seat contact; 50 ms cosine fade-in at contact','seat_contact_s':round(float(so),3),'seat_contact_pct':round(float(100*so/ti[-1]),1),'seat_Fy_end_BW':round(float(FS[-1,1]/BW),2),'seat_Fy_peak_BW':round(float(FS[:,1].max()/BW),2),'seat_Fy_peak_pct':round(float(100*t[int(np.argmax(FS[:,1]))]/t[-1]),1),'foot_Fy_start_BW':round(float(F[0,1]/BW),2),'foot_Fy_peak_BW':round(float(F[ip,1]/BW),2),'foot_Fy_peak_pct':round(float(100*t[ip]/t[-1]),1),'foot_Fy_end_BW':round(float(F[-1,1]/BW),2),
 'seat_cop_x_from_pelvis_origin_m':[round(float(v),3) for v in (rx[good].min(),np.median(rx[good]),rx[good].max())],'selfcheck_before_seat_contact':chk,'foot_split':{'method':'lateral lever rule of the single-plate centre of pressure between the two foot mid-lines (assumed equal fore-aft centre of pressure)','right_share_start_median_end':[round(float(share[0]),2),round(float(np.median(share)),2),round(float(share[-1]),2)],'right_share_range_before_seat_contact':[round(float(share[t<so].min()),2),round(float(share[t<so].max()),2)]}}
print(S); EV['seat_reconstruction']=S; EV['seat_contact_s']=S['seat_contact_s']; EV['seat_contact_pct']=S['seat_contact_pct']; EV['r_TO']=[]; EV['l_TO']=[]; EV['l_HS']=[]; EV['r_HS']=[0.0,EV['RFS2']]
EV['stool'].update({'center_x':round(float(np.median(cx[good])),3),'center_z':round(float(np.median(cz[good])),3)}); json.dump(EV,open(EVP,'w'),indent=1)
