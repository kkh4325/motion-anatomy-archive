"""Stair descent I (viewer_stairs): rebuild what the viewer SHOWS from the measured markers. Forces and activations are untouched.
Why: the viewer showed the RRA/CMC posture, which had drifted 3-4 cm from the foot markers, so the feet tipped down into the treads.
 1 legs and pelvis: inverse kinematics on the markers; the small gap left by the shoe sole is taken out
 2 trunk, arms, head: this data set has no markers there. Borrowed from the measured person of stair descent II, matched by % of the cycle,
   smoothed to two harmonics so that it repeats (replaces the drawn arm swing of synth_upper.py)
 3 toes bend while the heel rises (assumed) · 4 the end of the cycle is eased into its beginning, two steps lower
usage: python3 stairs/refit_display.py"""
import sys,json; sys.path.insert(0,'/home/user/motion-anatomy-archive/stairs'); from refit_lib import *; from head_levels import levels
from scipy.spatial.transform import Rotation as R
from scipy.signal import savgol_filter
H='/home/user/motion-anatomy-archive'; F=f'{H}/viewer_stairs/motion.json'; M=json.load(open(F)); M2=json.load(open(f'{H}/viewer_stairs2/motion.json'))
MODEL=f'{SIM}/CMC/stairs/subject_stairs_adjusted.osim'
W={'ASIS':10,'PSIS':10,'Knee_Lat':10,'Ankle_Lat':10,'Heel':20,'Toe_Tip':5,'Toe_Lat':20,'Toe_Med':20,'Thigh':1,'Shank':1}; w=lambda n:next((v for p,v in W.items() if p in n),0)
T,C,rms=ik(MODEL,M,w,unlock=('subtalar_angle_r','subtalar_angle_l')); E=M['events']; t0,P=E['RFS1'],E['RFS2']-E['RFS1']; ph=(T-t0)/P
print('marker RMS cm',rms.mean().round(2),rms.max().round(2),'subtalar',[np.degrees(C['subtalar_angle_'+s][[0,20,40,60]]).round(0) for s in 'rl'])
# --- 4 seam: half of the end-start difference is eased out over the first and last 18 % of the cycle
at=lambda v,x:np.interp(t0+x*P,T,v); st=M['meta']['stairs']; adv={'pelvis_tx':2*st['tread_m'],'pelvis_ty':-2*st['riser_m']}; WIN=.18
for c,v in C.items():
    d=at(v,1)-at(v,0)-adv.get(c,0); s0=np.where(ph<WIN,(1+np.cos(np.pi*np.clip(ph/WIN,0,1)))/2,0); s1=np.where(ph>1-WIN,(1+np.cos(np.pi*np.clip((1-ph)/WIN,0,1)))/2,0)
    if abs(d)>1e-4 and c in('ankle_angle_r','ankle_angle_l','knee_angle_l','hip_flexion_l','pelvis_tx','pelvis_ty'): print('  seam',c,round(float(np.degrees(d) if 'pelvis' not in c else 100*d),1))
    C[c]=v+d/2*s0-d/2*s1
# --- 2 upper body from the measured subject of descent II
E2=M2['events']; T2=np.array(M2['time']); p2=(T2-E2['RFS1'])/(E2['RFS2']-E2['RFS1'])
def harm(p,v,q,n=2):
    A=lambda x:np.stack([np.ones_like(x),x-.5]+[f(2*np.pi*k*x) for k in range(1,n+1) for f in (np.cos,np.sin)],1); k=(p>=-.01)&(p<=1.01); c=np.linalg.lstsq(A(p[k]),v[k],rcond=None)[0]; c[1]=0; return A(q%1)@c
_,C2,_=ik(f'{SIM}/CMC/stairs2/subject_stairs2_adjusted.osim',M2,lambda n:next((v for p,v in {'ASIS':10,'PSIS':10,'Knee':10,'Ankle':10,'Heel':10,'Toe1':10,'Meta5':5,'C7':10,'Kyph':3,'Shoulder':8,'Elbow':8,'Wrist':8}.items() if p in n),0))
for c in [f'{a}_{s}' for a in ('arm_flex','arm_add','arm_rot','elbow_flex') for s in 'rl']: C[c]=harm(p2,C2[c],ph)
tor=np.unwrap(R.from_quat(np.array(M2['bodies']['torso'])[:,:4]).as_euler('ZXY'),axis=0); tor-=[0,tor[:,1].mean(),tor[:,2].mean()]     # her trunk in the room: lean, side bend, turn
want=np.stack([harm(p2,tor[:,k],ph) for k in range(3)],1); C['pro_sup_r']=C['pro_sup_l']=np.full(len(T),np.radians(35.))                            # palms towards the thighs (not measured in either)
m=osim.Model(MODEL); cs=m.updCoordinateSet()
for i in range(cs.getSize()): cs.get(i).setDefaultLocked(False)
m.finalizeConnections(); s=m.initSystem(); L=['lumbar_extension','lumbar_bending','lumbar_rotation']
for f in range(len(T)):
    for c,v in C.items(): cs.get(c).setValue(s,float(v[f]),False)
    def tang(x):
        for c,a in zip(L,x): cs.get(c).setValue(s,float(a),False)
        m.realizePosition(s); q=m.getBodySet().get('torso').getTransformInGround(s).R().convertRotationToQuaternion(); return R.from_quat([q.get(1),q.get(2),q.get(3),q.get(0)]).as_euler('ZXY')
    x=np.zeros(3)
    for _ in range(6):
        e=want[f]-tang(x); J=np.stack([(tang(x+d)-tang(x))/1e-4 for d in np.eye(3)*1e-4],1); x=x+np.linalg.solve(J,e)
    for k,c in enumerate(L): C[c][f]=x[k]
B,MU,MK=pose_export(MODEL,T,C)
# --- 1 sole: lowest point of the loaded foot rests on its tread
lev=np.array(st['levels_y']); gap=[]
for sd in 'rl':
    c=np.array(B['calcn_'+sd]); Fy=np.array(M['grf'][sd]['F'])[:,1]; pit=R.from_quat(c[:,:4]).as_matrix()[:,1,0]
    gap+=[c[i,5]-lev[np.argmin(abs(lev-c[i,5]))] for i in np.where((Fy>350)&(abs(pit)<np.sin(np.radians(8))))[0]]
dy=float(np.median(gap)); print('sole gap cm',round(100*dy,2),'range',np.round(100*np.array([min(gap),max(gap)]),1))
for n in B: B[n]=[q[:5]+[round(q[5]-dy,5),q[6]] for q in B[n]]
for n in MU: MU[n]=[[round(v-dy,4) if k%3==1 else v for k,v in enumerate(f)] for f in MU[n]]
for n in MK: MK[n]=[[p[0],round(p[1]-dy,4),p[2]] for p in MK[n]]
M['bodies'],M['muscles'],M['model_markers']=B,MU,MK
for n in M['exp_markers']: M['exp_markers'][n]=[None if p is None else [p[0],round(p[1]-dy,4),p[2]] for p in M['exp_markers'][n]] if not M['meta'].get('refit') else M['exp_markers'][n]
M.pop('bodies_fixed',None); toe_bend(M)
nod=harm(p2,head_from_cheeks(M2),ph); print('head down deg',nod.min().round(0),nod.max().round(0)); M['head']={'q':np.round(R.from_rotvec(np.radians(-nod)[:,None]*np.array([0,0,1.])).as_quat(),5).tolist(),**levels(f'{H}/viewer_stairs/muscles_skin.json')}
M['upper_body']={'borrowed':True,'note':'몸통·팔·고개는 계단 내려가기 II의 다른 사람을 측정한 값을 같은 시점(%)에 맞춰 옮긴 것. 다리의 힘과 근육 계산에는 쓰지 않음.'}
M['meta']['refit']={'marker_rms_cm':round(float(rms.mean()),2),'sole_cm':round(100*dy,2)}
# --- viewer: the staircase goes on above and below, and the camera glides down with it instead of copying every bob of the pelvis
st['extra']=[4,4]; p=np.array(M['bodies']['pelvis']); u=(np.array(M['time'])-t0)/P; w=(u>=0)&(u<1); dx,dy_=2*st['tread_m'],-2*st['riser_m']
M['meta']['cam_path']=dict(x0=round(float((p[w,4]-dx*u[w]).mean()),3),dx=round(dx,4),y0=round(float((p[w,5]-dy_*u[w]).mean())-.12,3),dy=round(dy_,4)); M['meta']['cam_z']=round(float(p[w,6].mean()),3)
M['meta']['foot_data']=M['meta']['foot_data'].replace('몸통·팔은 마커가 없어 계산은 골반에 고정, 화면의 몸통·팔 움직임은 합성(측정 아님·활성도 없음, 끌 수 있음)','다리 자세는 측정한 마커에 다시 맞춤(평균 오차 %.1f cm) · 몸통·팔은 이 사람의 마커가 없어 계산은 골반에 고정, 화면의 몸통·팔·고개는 계단 내려가기 II의 다른 사람을 측정한 값을 옮긴 것(활성도 없음) · 발가락 꺾임은 가정'%rms.mean())
json.dump(M,open(sys.argv[1] if len(sys.argv)>1 else F,'w'),separators=(',',':'),ensure_ascii=False)
