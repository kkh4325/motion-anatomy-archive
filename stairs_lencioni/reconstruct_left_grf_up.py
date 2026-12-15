# -*- coding: utf-8 -*-
"""Reconstruct the un-instrumented left-foot ground reaction of the Lencioni step-ASCENT trial (stairsup2) from whole-body dynamics and write the
final ExpData/grf_stairsup2.mot (right foot: measured on the first step; left foot: on the floor before its toe-off, on the upper block after landing).
  F_left = m (a_COM + g) - F_right_measured during the left contact periods (zero in swing); a_COM from the scaled model's centre of mass
  along the IK solution (6 Hz low-pass, 200 Hz). COP: forefoot (toe-1/meta-5 midpoint) on the floor (push-off); on the upper block the measured
  right-foot COP pattern of the step-1 ascent stance expressed in the foot frame (heel -> toe-1 axis) and replayed on the left foot. Free moment 0.
  Self-check: during right single support the same formula must reproduce the measured right GRF (RMS reported).
usage: python3 stairs_lencioni/reconstruct_left_grf_up.py"""
import opensim as osim, numpy as np, json, os
from scipy.signal import butter, filtfilt
HOME='/home/user/gait-card'; SIM=f'{HOME}/rajagopal_sim'; EVP=f'{HOME}/stairs_lencioni/stairsup2_events.json'; EV=json.load(open(EVP))
G=9.80665; m=osim.Model(f'{SIM}/Scale/subject_scaled_stairsup2.osim'); st=m.initSystem(); mass=sum(m.getBodySet().get(i).getMass() for i in range(m.getBodySet().getSize()))
ik=osim.Storage(f'{SIM}/IK/results_stairsup2/ik_output_stairsup2.mot'); labs=[ik.getColumnLabels().get(i) for i in range(ik.getColumnLabels().getSize())]
tk=np.array([ik.getStateVector(i).getTime() for i in range(ik.getSize())]); cs=m.getCoordinateSet()
cols={}
for c in labs[1:]:
    a=osim.ArrayDouble(); ik.getDataColumn(c,a); cols[c]=np.array([a.get(i) for i in range(a.getSize())])
com=np.zeros((len(tk),3))
for i in range(len(tk)):
    for c,v in cols.items():
        co=cs.get(c); co.setValue(st,np.radians(v[i]) if co.getMotionType()==osim.Coordinate.Rotational else v[i],False)
    m.assemble(st); m.realizePosition(st); com[i]=m.calcMassCenterPosition(st).to_numpy()
fk=1/np.median(np.diff(tk)); b,a=butter(4,6/(fk/2),'low'); comf=filtfilt(b,a,com,axis=0)
acc=np.gradient(np.gradient(comf,tk,axis=0),tk,axis=0); Ftot=mass*(acc+np.array([0,G,0]))
# measured right GRF (world) from the provisional file
sto=osim.Storage(f'{SIM}/ExpData/grf_stairsup2.mot'); gl=[sto.getColumnLabels().get(i) for i in range(sto.getColumnLabels().getSize())]
tg=np.array([sto.getStateVector(i).getTime() for i in range(sto.getSize())])
def col(n): a=osim.ArrayDouble(); sto.getDataColumn(n,a); return np.array([a.get(i) for i in range(a.getSize())])
FR=np.c_[col('R_ground_force_vx'),col('R_ground_force_vy'),col('R_ground_force_vz')]; PR=np.c_[col('R_ground_force_px'),col('R_ground_force_py'),col('R_ground_force_pz')]; TR=np.c_[col('R_ground_torque_x'),col('R_ground_torque_y'),col('R_ground_torque_z')]
FRk=np.array([np.interp(tk,tg,FR[:,c]) for c in range(3)]).T
RFS1,RFS2,RTO,LTO,LHS=EV['RFS1'],EV['RFS2'],EV['r_TO'][0],EV['l_TO'][0],EV['l_HS'][0]
# self-check in right single support
ss=(tk>LTO+0.03)&(tk<LHS-0.03); err=Ftot[ss]-FRk[ss]
chk={'window_s':[round(LTO+0.03,3),round(LHS-0.03,3)],'rms_N':[round(float(np.sqrt(np.mean(err[:,c]**2))),1) for c in range(3)],'rms_pctBW':[round(float(100*np.sqrt(np.mean(err[:,c]**2))/(mass*G)),1) for c in range(3)],
     'measured_mean_N':[round(float(FRk[ss,c].mean()),1) for c in range(3)],'bias_N':[round(float(err[:,c].mean()),1) for c in range(3)]}
print('COM-dynamics self-check (right single support): RMS N',chk['rms_N'],'= %BW',chk['rms_pctBW'],'bias',chk['bias_N'])
assert max(chk['rms_pctBW'])<10, 'COM-dynamics self-check failed: left GRF reconstruction not trustworthy'
# left force
FL=np.zeros_like(Ftot); contact=(tk<=LTO)|(tk>=LHS)
FL[contact]=Ftot[contact]-FRk[contact]
fade=lambda t0,t1,x: np.clip((x-t0)/(t1-t0),0,1)
w=np.ones(len(tk)); w[tk<=LTO]*=0.5-0.5*np.cos(np.pi*(1-fade(LTO-0.06,LTO,tk[tk<=LTO])))      # fade out before toe-off
w[tk>=LHS]*=0.5-0.5*np.cos(np.pi*fade(LHS,LHS+0.05,tk[tk>=LHS]))                              # fade in after landing
FL*=w[:,None]; FL[:,1]=np.clip(FL[:,1],0,None); FL[~contact]=0
# COP
trc=osim.TimeSeriesTableVec3(f'{SIM}/ExpData/motion_capture_stairsup2.trc'); tl=list(trc.getColumnLabels()); tt=np.array(trc.getIndependentColumn())
def mk(n): X=np.array([trc.getRowAtIndex(i)[tl.index(n)].to_numpy() for i in range(trc.getNumRows())])/1000; return np.array([np.interp(tk,tt,X[:,c]) for c in range(3)]).T   # on the IK time base (the IK window starts at the plate strike, 15 ms after the recording)
LH,LT,LM,RH,RT=mk('L_Heel'),mk('L_Toe1'),mk('L_Meta5'),mk('R_Heel'),mk('R_Toe1')
def foot_frame(heel,toe):
    ax=toe-heel; ax[:,1]=0; L=np.linalg.norm(ax,axis=1,keepdims=True); ax=ax/L; lat=np.cross([0,1,0],ax); return ax,L[:,0],lat
# right template (foot frame) over the right stance
wr=(tg>=RFS1)&(tg<=RTO)&(FR[:,1]>20); tau_r=(tg[wr]-RFS1)/(RTO-RFS1)
RHg=np.array([np.interp(tg[wr],tk,RH[:,c]) for c in range(3)]).T; RTg=np.array([np.interp(tg[wr],tk,RT[:,c]) for c in range(3)]).T   # markers are already on the IK time base tk
axr,Lr,latr=foot_frame(RHg,RTg); dr=PR[wr]-RHg; dr[:,1]=0; u_r=np.einsum('ij,ij->i',dr,axr)/Lr; v_r=np.einsum('ij,ij->i',dr,latr)
PL=np.zeros((len(tk),3)); fl=(tk<=LTO); up=(tk>=LHS)
PL[fl]=0.5*(LT[fl]+LM[fl]); PL[fl,1]=0.0                                   # floor, push-off: forefoot
axl,Ll,latl=foot_frame(LH,LT); tau_l=np.clip((tk-LHS)/(RTO-RFS1),0,1)
u_l=np.interp(tau_l,tau_r,u_r); v_l=np.interp(tau_l,tau_r,v_r)
PL[up]=(LH+axl*(u_l*Ll)[:,None]+latl*v_l[:,None])[up]; PL[up,1]=EV['stairs']['levels_y'][2]   # upper block: right-foot (ascent stance) COP template
PL[~contact]=np.array([LH[:,0].mean(),0,LH[:,2].mean()])
# resample to the GRF base and write
FLg=np.array([np.interp(tg,tk,FL[:,c]) for c in range(3)]).T; PLg=np.array([np.interp(tg,tk,PL[:,c]) for c in range(3)]).T; TLg=np.zeros_like(FLg)
tab=osim.TimeSeriesTable(); tab.setColumnLabels([g for g in gl if g!='time'])
for i,t in enumerate(tg): tab.appendRow(float(t),osim.RowVector(np.r_[FR[i],PR[i],FLg[i],PLg[i],TR[i],TLg[i]].tolist()))
tab.addTableMetaDataString('inDegrees','no'); osim.STOFileAdapter.write(tab,f'{SIM}/ExpData/grf_stairsup2.mot')
# summary
tot=FR+FLg; both=(tg>=RFS1)&(tg<=RFS2)
summ={'method':'F_left = m(a_COM+g) - F_right in the left contact periods (model COM along IK, 6 Hz low-pass); cosine fades 60 ms before toe-off / 50 ms after landing; COP forefoot on the floor (push-off), right-foot ascent-stance COP template (foot frame) on the upper block; free moment 0',
      'mass_kg':round(mass,2),'selfcheck_right_single_support':chk,'left_peak_Fy_N':round(float(FLg[:,1].max()),1),'left_peak_Fy_BW':round(float(FLg[:,1].max()/(mass*G)),2),
      'left_Fy_at_cycle_start_N':round(float(FLg[np.searchsorted(tg,RFS1),1]),1),'left_Fy_at_cycle_end_N':round(float(FLg[np.searchsorted(tg,RFS2)-1,1]),1),
      'total_Fy_mean_over_cycle_BW':round(float(tot[both,1].mean()/(mass*G)),3),'total_Fy_min_BW':round(float(tot[both,1].min()/(mass*G)),2),'total_Fy_max_BW':round(float(tot[both,1].max()/(mass*G)),2)}
print('left GRF:',summ)
EV['left_grf_reconstruction']=summ; json.dump(EV,open(EVP,'w'),indent=1,default=float); print('grf_stairsup2.mot rewritten; events updated')
