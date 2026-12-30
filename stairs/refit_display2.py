# -*- coding: utf-8 -*-
"""Display changes of stair descent II (viewer_stairs2), whose feet, trunk and arms were measured: toes stay flat while the heel rises (assumed, display only), the head nods as
measured by the cheek markers, and the viewer rests at the end instead of jumping back up at once.   usage: python3 stairs/refit_display2.py"""
import json,numpy as np,sys
from scipy.spatial.transform import Rotation as R
from refit_lib import toe_bend,head_from_cheeks
from head_levels import levels
H='/home/user/motion-anatomy-archive/viewer_stairs2/'; M=json.load(open(H+'motion.json'))
if M['meta'].get('refit'): sys.exit('already done')
toe_bend(M); from scipy.ndimage import gaussian_filter1d as gf
v=head_from_cheeks(M); i=np.arange(len(v)); ok=np.isfinite(v); nod=gf(np.interp(i,i[ok],v[ok]),4); print('head down deg',nod.min().round(0),nod.max().round(0))
M['head']={'q':np.round(R.from_rotvec(np.radians(-nod)[:,None]*np.array([0,0,1.])).as_quat(),5).tolist(),**levels(H+'muscles_skin.json')}; M['meta']['refit']={'toes':'assumed','head':'measured'}
p=np.array(M['bodies']['pelvis']); m=M['meta']; m['hold']=1.0; m['cam_x']=round(float(p[:,4].min()+p[:,4].max())/2+.05,3); m['cam_y']=.86; m['cam_z']=0.   # a still camera: the way down is what is seen
m['foot_data']=m['foot_data'].replace('몸통·팔 움직임은 마커 측정값','몸통·팔·고개 움직임은 마커 측정값, 발가락 꺾임은 가정')
json.dump(M,open(H+'motion.json','w'),separators=(',',':'),ensure_ascii=False)
