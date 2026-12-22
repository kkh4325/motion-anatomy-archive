# -*- coding: utf-8 -*-
"""Second digitising pass (after run_dig.py): Riddick 2019 Fig. 2, McDonald 2016 Fig. 4, Caravaggi 2009 Fig. 8 and Zelik 2015
Fig. 1, with manually set plot frames where the automatic frame finder failed. Inputs are 600-dpi renders of the figure pages
(pdftoppm -r 600 -f N -l N paper.pdf out); the PDFs themselves are not part of the repository. Writes out/digitized_partB.json."""
import sys, json, numpy as np; sys.path.insert(0,'.'); import dig
S=(sys.argv[1] if len(sys.argv)>1 else 'png600').rstrip('/')+'/'; OUT='out/'
B={}
# ---------- Riddick 2019 Fig. 2 (no axis frame: the shaded early/late-stance backgrounds give the data area; y labels 0..0.8)
img=dig.load(S+'riddick2019_p4-04.png'); X0,X100=1998,3022
panels={'SOL':(466,1245),'FDB':(1546,2325),'AH':(2576,3365)}; rid={}
for mus,(y0,y1) in panels.items():
    fr=dict(x0=X0,y0=y0,x1=X100,y1=y1,vx=X0,hy=y1); ycal=dig.calib([y1,y0],[0,0.8]); out={}
    for cond,col in [('down','red'),('up','blue'),('level','black')]:
        xs,ys=dig.track(img,fr,col,start='auto',margin=3,maxjump=40,badfrac=0.3)
        out[cond]=np.round(dig.resample(xs,ys,None,ycal,X0,X100,101,9),3).tolist()
    rid[mus]=out
B['riddick2019_fig2']=rid
# ---------- McDonald 2016 Fig. 4 (shod running, FFS black / RFS grey; minor y ticks every 0.2 %; zero line and legend masked)
img=dig.load(S+'mcdonald2016_p8-08.png'); zero=1890
ycal=dig.calib([2128,2009,1890,1770,1650,1532],[-0.4,-0.2,0,0.2,0.4,0.6])
img2=img.copy(); img2[650:950,3700:4560]=255; img2[zero-5:zero+6,2100:4540]=255
fr=dict(x0=2112,y0=690,x1=4532,y1=2139,vx=2112,hy=2139); tx=sorted(dig.ticks_x(img,fr)); x0,x100=tx[0],tx[-1]
ypx=lambda v: float(np.polyval(np.polyfit([-0.4,0.6],[2128,1532],1),v))
xsG,ysG=dig.track(img2,fr,'grey',start_y=ypx(0.78),margin=8,maxjump=30)
xsB,ysB=dig.track(img2,fr,'black',start_y=ypx(0.16),margin=8,maxjump=30)
ysF=ysB.copy(); i=0           # where the grey RFS curve is drawn over the black FFS curve the black is hidden: fill from grey
while i<len(ysF):
    if np.isnan(ysF[i]):
        j=i
        while j<len(ysF) and np.isnan(ysF[j]): j+=1
        if j-i>15: ysF[i:j]=ysG[i:j]
        i=j
    else: i+=1
B['mcdonald2016_fig4']={'FFS':np.round(dig.resample(xsB,ysF,None,ycal,x0,x100,101,9),3).tolist(),'RFS':np.round(dig.resample(xsG,ysG,None,ycal,x0,x100,101,9),3).tolist()}
# ---------- Caravaggi 2009 Fig. 8 (total PA tension, solid black, left axis 0-1.6 BW; legend and inward ticks masked)
img=dig.load(S+'caravaggi2009_p5-5.png'); img2=img.copy(); img2[5142:5520,603:1250]=255
fr=dict(x0=603,y0=5142,x1=2712,y1=6048,vx=603,hy=6048); ycal=dig.calib([6048,5142],[0,1.6])
xs,ys=dig.median_curve(img2,fr,'black',margin=10,yrange=(5162,6028),xrange=(625,2684))
B['caravaggi2009_fig8']={'total':np.round(dig.resample(xs,ys,None,ycal,603,2712,101,9),3).tolist()}
# ---------- Zelik 2015 Fig. 1 (stacked stride traces; 25 % MC scale bar = 98 px; stride bar 2909-3724 px, stance 2945-3435 px)
img=dig.load(S+'zelik2015_p5-05.png'); XB0,XS,XE,XB1=2909,2945,3435,3724; PX25=98.0
navy=lambda R,G,B:(B>120)&(R<110)&(G<110)&((B-R)>50)
fr=dict(x0=XB0,y0=450,x1=XB1,y1=2050,vx=XB0,hy=2050); zel={}
for name,(col,base) in {'FDHL':(navy,1293),'FDB':(navy,1429),'EHB':('red',1555),'EDB':('red',1691)}.items():
    xs,ys=dig.track(img,fr,col,start_y=base,margin=2,maxjump=45,badfrac=0.9,yrange=(base-260,base+60))
    ok=~np.isnan(ys); xv=xs[ok]; yv=ys[ok]; bl=np.percentile(yv,99)          # baseline = the trace's lowest point
    val=lambda xq: (bl-np.interp(xq,xv,yv))/PX25*25.0
    stance=val(np.linspace(XS,XE,101))
    sw_px=np.concatenate([np.linspace(XE,XB1,290),np.linspace(XB0,XS,37)])   # swing wraps: toe-off -> bar end, bar start -> foot strike
    swing=np.interp(np.linspace(0,1,101),np.linspace(0,1,len(sw_px)),val(sw_px))
    zel[name]={'stance':np.round(dig.smooth(stance,5),2).tolist(),'swing':np.round(dig.smooth(swing,5),2).tolist()}
B['zelik2015_fig1']=zel; B['zelik2015_geom']={'stance_frac':round((XE-XS)/(XB1-XB0),3),'stride_px':[XB0,XB1],'stance_px':[XS,XE],'px_per_25pct_MC':PX25}
json.dump(B,open(OUT+'digitized_partB.json','w')); print('saved',OUT+'digitized_partB.json')
