"""How one player moved while spraining an ankle: ankle/gehring_body.json (numbers only; the PDF and the figures stay outside the repository).
Gehring 2013, Figs. 1 and 2, doi 10.1016/j.jbiomech.2012.09.016 - left ankle, 180 degree side-step cut at 5 m/s on artificial turf. Black line = the sprain, grey band = the same player's 16 uninjured cuts,
 every 5 ms from -200 to 300 ms after heel strike (joint moments of the sprain up to about 165 ms). Signs as printed; 'low'/'high' are the edges of the band.
usage: python3 -I ankle/read_sprain_body.py FOLDER   with g2-angles.png and g2-body.png (pdfimages -png, pages 2 and 3)"""
import importlib.util,json,os,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d as gf
from scipy.signal import medfilt
D=os.path.abspath(sys.argv[1]); H=os.path.dirname(os.path.abspath(__file__)); sp=importlib.util.spec_from_file_location('ref',H+'/read_emg_figures.py'); ref=importlib.util.module_from_spec(sp); sp.loader.exec_module(ref)
# name: picture, x of the axis, x of heel strike, y of zero, pixels per unit, top row, bottom row
PX=.785; A,B='g2-angles.png','g2-body.png'
PAN=dict(pf=(A,87.5,243.5,233.5,3.575,52,304),inv=(A,555.5,712.5,234.5,3.575,52,304),ir=(A,1023.5,1179.5,233.5,3.575,52,304),
 m_df=(A,87,241.5,571.5,.91,372,616),m_inv=(A,556,712.5,571.5,.91,372,616),m_ir=(A,1025,1179.5,571.5,.91,366,616),
 pelvis_tilt=(B,86.5,241.5,179.5,2.72,55,314),pelvis_drop=(B,557.5,713.5,225.8,3.62,55,315),pelvis_turn=(B,1025.5,1180.5,248.5,1.36,55,315),
 foot_toe_down=(B,89.5,241.5,518.5,1.087,372,626),foot_roll=(B,557.5,716.5,491.5,1.358,388,626),foot_turn=(B,1028.5,1183,536.5,1.81,388,626),
 hip=(B,361.5,518.5,939.5,2.73,738,992),knee=(B,831.5,985.5,938.3,1.697,718,970))
X=np.arange(-200,301,5); R={}; pic={A:Image.open(f'{D}/{A}').convert('RGB'),B:Image.open(f'{D}/{B}').convert('RGB')}
for k,(im,ax,zx,y0,sc,top,bot) in PAN.items():
    G=np.array(pic[im].convert('L')).astype(int); mom=k[:2]=='m_'; a=int(ax)+4; b=int(zx+(168 if mom else 300)*PX)-1; S=G[top:bot,a:b]; xs=np.arange(a,b); ms=(xs-zx)/PX; d=S<90; z0=int(round(y0))-top; L=S.shape[1]
    d[:,abs(xs-zx)<2.6]=False                                                                      # solid line at heel strike
    for z in (57,101,160):
        for j in np.flatnonzero(abs(ms-z)<4):                                                      # dotted phase lines: keep only marks as tall as the curve
            e=np.flatnonzero(np.diff(np.r_[0,d[:,j].astype(int),0])); 
            for u,v in zip(e[::2],e[1::2]):
                if v-u<5 : d[u:v,j]=False
    for j in range(L):                                                                             # the zero line is 2 px thin, the curve 4-5 px
        if 0<=z0<d.shape[0]:
            w=d[max(0,z0-7):z0+8,j]; 
            if w.sum()<=3: d[max(0,z0-3):z0+4,j]=False
    if k=='foot_toe_down': d[(z0+30):,ms>250]=False                                               # a stray mark of the axis labels
    y=ref.trace(d,None); g=np.isfinite(y); y=np.interp(xs,xs[g],y[g])+top; y=medfilt(y,9); val=(y0-y)/sc; o={'sprain':[None if q>ms[-1]+(3 if mom else 9) else round(float(v),1) for q,v in zip(X,np.interp(X,ms,gf(val,1.)))]}
    gr=(S>165)&(S<212); lo=np.full(L,np.nan); hi=lo.copy()
    for j in range(L):
        c=gr[:,j]; c=c&np.r_[False,c[:-1]]&np.r_[c[1:],False]; e=np.flatnonzero(np.diff(np.r_[0,(S[:,j]<218).astype(int),0]))
        e=max(zip(e[::2],e[1::2]),key=lambda q:c[q[0]:q[1]].sum(),default=(0,0)); w=e[0]+np.flatnonzero(c[e[0]:e[1]])      # the grey block, also across the zero line and the curve
        if len(w)>4 and abs(xs[j]-zx)>4: lo[j]=(y0-w.max()-top)/sc; hi[j]=(y0-w.min()-top)/sc
    for nm,v in (('low',lo),('high',hi)):
        f=np.isfinite(v); o[nm]=np.interp(X,ms[f],gf(medfilt(v[f],9),1.5)).round(1).tolist()
    R[k]=o; px=pic[im].load()
    for x_,y_ in zip(xs,y): px[int(x_),int(round(y_))]=(255,0,0); px[int(x_),int(round(y_))+1]=(255,0,0)
    for nm in ('low','high'):
        for x_,y_ in zip(zx+X*PX,y0-np.array(o[nm])*sc): px[int(min(x_,pic[im].width-1)),int(round(y_))]=(0,90,255); px[int(min(x_,pic[im].width-1)),int(round(y_))+1]=(0,90,255)
    s=np.array([np.nan if v is None else v for v in o['sprain']]); p=(X>=0)&(X<=300); print(k,'at -200,-100,0,30,60,100,160,200,250,300:',[o['sprain'][int((q+200)/5)] for q in (-200,-100,0,30,60,100,160,200,250,300)],'max',np.nanmax(s[p]),'at',X[p][np.nanargmax(s[p])],'band 160',o['low'][72],o['high'][72])
for k,v in pic.items(): v.save(f'{D}/check_{k}')
json.dump(dict(ms=X.tolist(),curves=R),open(H+'/gehring_body.json','w'),separators=(',',':'))
