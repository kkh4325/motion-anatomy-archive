# -*- coding: utf-8 -*-
"""Functional knee joint centres for the MMH participant. The lateral knee markers sit 4-5 cm above the joint (marker distances alone give a 36 cm thigh and a 44 cm shank),
so the centre is found from the squat lift: the point, fixed to the thigh (hip centre, knee marker, pelvis side axis), whose distance to the ankle centre stays constant
while the knee bends from 15 to 120 deg. Used by make_scale_ik_lift.py."""
import opensim as osim, numpy as np
from scipy.optimize import least_squares
E='/home/user/gait-card/rajagopal_sim/ExpData/'; r=0.007
def rd(f): T=osim.TimeSeriesTableVec3(f); return {k:np.array([v.to_numpy() for v in (T.getDependentColumn(k)[i] for i in range(T.getNumRows()))])/1000 for k in T.getColumnLabels()}
def pelvis(m,i):
    ma=(m['RASI'][i]+m['LASI'][i])/2; z=m['RASI'][i]-m['LASI'][i]; z=z/np.linalg.norm(z); x=ma-(m['RPSI'][i]+m['LPSI'][i])/2; x=x-x@z*z; x/=np.linalg.norm(x); return ma,np.array([x,np.cross(z,x),z])
u=lambda v: v/np.linalg.norm(v,axis=-1,keepdims=True)
def knee_centres(KW,AW):
    """-> {side: knee centre in the static trial (m)}, info"""
    m=rd(E+'motion_capture_squat.trc'); st=rd(E+'static_lift.trc'); out={}; info={}; idx=range(0,len(m['RASI']),6)
    for U,s in (('R',1),('L',-1)):
        o0,R0=pelvis(st,0); h=R0@(st[f'{U}_HJC'][0]-o0); H=[];Z=[]
        for i in idx: o_,R=pelvis(m,i); H.append(o_+R.T@h); Z.append(R[2]*s)
        H,Z=np.array(H),np.array(Z); K,A=m[f'{U}KNE'][list(idx)],m[f'{U}ANK'][list(idx)]
        def frame(H,K,Z): y=u(H-K); z=u(Z-(Z*y).sum(-1,keepdims=True)*y); return np.cross(y,z*s),y,z
        x,y,z=frame(H,K,Z); A2=A-z*(AW/2+r); cen=lambda p: K-z*(KW/2+r)+x*p[0]+y*p[1]
        q=least_squares(lambda p: np.r_[(lambda d:d-d.mean())(np.linalg.norm(cen(p)-A2,axis=1)),np.array(p)*.02],[0,0]).x; d=np.linalg.norm(cen(q)-A2,axis=1)
        x,y,z=frame(st[f'{U}_HJC'][0],st[f'{U}KNE'][0],R0[2]*s); out[U]=st[f'{U}KNE'][0]-z*(KW/2+r)+x*q[0]+y*q[1]
        info[U]={'marker_to_centre_forward_m':round(float(q[0]),4),'marker_to_centre_down_m':round(float(-q[1]),4),'residual_sd_mm':round(float(d.std()*1000),2),'thigh_m':round(float(np.linalg.norm(st[f'{U}_HJC'][0]-out[U])),4),'shank_m':round(float(d.mean()),4)}
    return out,info
