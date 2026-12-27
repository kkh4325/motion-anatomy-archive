# -*- coding: utf-8 -*-
"""Read the rectified EMG of one subject off Hase et al. 2004 (Exp Brain Res, doi:10.1007/s00221-004-1875-4), Fig 1A (sitting down, 40 cm chair, arms folded).
The PDF is not in this repository. usage: pdfimages -f 4 -l 4 -png hase2004.pdf fig1 ; python3 -I sit/ref/digitize_hase2004.py fig1-000.png sit/ref/hase2004_fig1A.json
Upper edge of the plotted bars per column (dashed grid rows and dotted event lines masked), 6 Hz low-pass. One subject, mV, not %MVC: use the shape and timing only."""
import sys, json, numpy as np
from PIL import Image; from scipy.signal import butter, filtfilt
im=np.array(Image.open(sys.argv[1]).convert('L'))>128; X0=373; Y=1350
AX={'ES':(102,299,497,.4),'VM':(549,756,965,.4),'HAM':(1016,1228,1441,.2),'TA':(None,1624,1921,.2),'GC':(1968,2179,2391,.2)}   # rows of the top grid line, middle grid line, zero line; value of the top line (TA: value of the single grid line)
pxs=(1583-X0)/3.5; cols=np.arange(X0+4,1580); t=-0.5+(cols-X0)/pxs; bad=np.zeros(len(cols),bool)
for x in (542,590,622,670): bad|=np.abs(cols-x)<4          # cue line and the three dotted event lines
out={}
for ch,(top,mid,zero,v) in AX.items():
    r0=(top if top else 1480)-(20 if top else 0); sub=im[Y+r0:Y+zero-3,cols].copy()
    for g in (top,mid):
        if g: sub[g-r0-4:g-r0+5]=False
    if ch=='VM': sub[:zero-r0-60,(t>-0.05)&(t<0.4)]=False   # the printed label (a) lies over this stretch
    h=np.array([zero-(r0+np.argmax(c)) if c.any() else 0 for c in sub.T],float); h[bad]=np.interp(cols[bad],cols[~bad],h[~bad])
    k=v/(zero-(top if top else mid)); b,a=butter(4,6/(pxs/2)); out[ch]=filtfilt(b,a,h*k)
tg=np.arange(-0.45,2.96,0.05)
json.dump({'source':'Hase K, et al. Exp Brain Res 2004, doi:10.1007/s00221-004-1875-4, Fig 1A (one subject), read off by sit/ref/digitize_hase2004.py','units':'mV, upper edge of the rectified trace, 6 Hz low-pass','time_s_from_cue':tg.round(2).tolist(),
 'events_read_off_s':{'hip_flexion_onset':0.36,'hip_flexion_max_about_seat_contact':1.5},'channels':{c:np.interp(tg,t,x).clip(0).round(4).tolist() for c,x in out.items()}},open(sys.argv[2],'w'),indent=0)
for c,x in out.items(): print(c,' '.join(f'{np.interp(s,t,x):.2f}' for s in np.arange(-0.4,3,0.2)))
