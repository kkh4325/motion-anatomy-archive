"""Part A of the figure digitizing (Kelly 2015/2016/2018, McDonald 2016, Caravaggi 2009, Zelik 2015 geometry).
Usage: python3 -I run_dig.py <dir with 600-dpi page PNGs>   (pages rendered with pdftoppm -r 600; the PDFs are not in the repository)
Writes out/digitized_partA.json and QA overlays out/*.png. See README.md for the frame/tick choices."""
import sys, os, json, numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import dig
S=(sys.argv[1] if len(sys.argv)>1 else 'png600').rstrip('/')+'/'; OUT='out/'; os.makedirs(OUT,exist_ok=True)
import os; os.makedirs(OUT,exist_ok=True)
RES={}
def fr_of(x0,y0,x1,y1): return dict(x0=x0,y0=y0,x1=x1,y1=y1,vx=x0,hy=y1)
def ycal_from_ticks(img,fr,vals,name):
    t=dig.ticks_y(img,fr)
    if len(t)!=len(vals):
        print(f'  [{name}] y ticks {len(t)} != {len(vals)} -> {np.round(t).astype(int).tolist()}; using axis ends')
        return dig.calib([fr['y1'],fr['y0']],[vals[0],vals[-1]]), t
    return dig.calib(sorted(t,reverse=True),vals), t
def xcal_from_ticks(img,fr,vals,name):
    t=dig.ticks_x(img,fr)
    if len(t)!=len(vals):
        print(f'  [{name}] x ticks {len(t)} != {len(vals)} -> {np.round(t).astype(int).tolist()}; using axis ends')
        return dig.calib([fr['x0'],fr['x1']],[vals[0],vals[-1]]), [fr['x0'],fr['x1']]
    return dig.calib(sorted(t),vals), t
def to_to_panel(img,fr,curves,yvals,name,fc=None,smooth_w=9):
    """curves: list of (label,color,method). x: TO..FC..TO. returns dict label->{swing:[101],stance:[101]}"""
    ycal,ty=ycal_from_ticks(img,fr,yvals,name)
    if fc is None:
        sh=dig.shade_columns(img,fr); fc=sh[0] if sh else None
    print(f'  [{name}] frame {int(fr["x0"])},{int(fr["y0"])}-{int(fr["x1"])},{int(fr["y1"])} FC px {fc} ({(fc-fr["x0"])/(fr["x1"]-fr["x0"])*100:.1f}% of TO-TO) yticks {len(ty)}')
    out={}; ov=[]
    for lab,col,meth in curves:
        xs,ys=(dig.median_curve if meth=='median' else dig.track)(img,fr,col,**({} if meth=='median' else dict(start='low')))
        n_ok=int((~np.isnan(ys)).sum()); 
        sw=dig.resample(xs,ys,None,ycal,fr['x0']+4,fc,101,smooth_w); st=dig.resample(xs,ys,None,ycal,fc,fr['x1']-4,101,smooth_w)
        out[lab]=dict(swing=np.round(sw,2).tolist(),stance=np.round(st,2).tolist())
        print(f'    {lab:5s} {col:6s} ok cols {n_ok}/{len(xs)}  stance peak {st.max():.1f} @ {st.argmax()}%  swing peak {sw.max():.1f} @ {sw.argmax()}%  min {min(st.min(),sw.min()):.1f}')
        ov.append((xs,ys,col))
    dig.overlay(img,fr,ov,OUT+name+'.png')
    return out
def stance_panel(img,fr,curves,yvals,xvals,name,smooth_w=9,margin=6,track_kw=None):
    ycal,ty=ycal_from_ticks(img,fr,yvals,name); xcal,tx=xcal_from_ticks(img,fr,xvals,name)
    x0=float(np.interp(xvals[0],xcal(np.array(sorted(tx))),sorted(tx))) if len(tx)==len(xvals) else fr['x0']
    x100=float(np.interp(xvals[-1],xcal(np.array(sorted(tx))),sorted(tx))) if len(tx)==len(xvals) else fr['x1']
    print(f'  [{name}] frame {int(fr["x0"])},{int(fr["y0"])}-{int(fr["x1"])},{int(fr["y1"])} yticks {len(ty)} xticks {len(tx)} x0px {x0:.0f} x100px {x100:.0f}')
    out={}; ov=[]
    for lab,col,meth in curves:
        kw=dict(margin=margin); 
        if meth!='median': kw.update(track_kw or {})
        xs,ys=(dig.median_curve if meth=='median' else dig.track)(img,fr,col,**kw)
        n_ok=int((~np.isnan(ys)).sum()); st=dig.resample(xs,ys,None,ycal,x0,x100,101,smooth_w)
        out[lab]=dict(stance=np.round(st,3).tolist())
        print(f'    {lab:8s} {col:6s} ok cols {n_ok}/{len(xs)}  peak {st.max():.3f} @ {st.argmax()}%  min {st.min():.3f}  start {st[0]:.3f} end {st[-1]:.3f}')
        ov.append((xs,ys,col))
    dig.overlay(img,fr,ov,OUT+name+'.png')
    return out

# ---- Kelly 2015 Fig 4, EMG row (AH red, FDB blue, QP green), y 0..100 %max, x TO..FC..TO
img=dig.load(S+'kelly2015_p5-5.png')
K15={}
for name,fr in [('kelly2015_walk',fr_of(1051,2298,1976,2954)),('kelly2015_run278',fr_of(2166,2296,3082,2955)),('kelly2015_run389',fr_of(3277,2300,4204,2952))]:
    K15[name]=to_to_panel(img,fr,[('AH','red','median'),('FDB','blue','median'),('QP','green','median')],[0,20,40,60,80,100],name)
RES['kelly2015']=K15
# ---- Kelly 2016 Fig 4 (3.89 m/s): FDB, AH (y 0..80), MG, SOL (y 0..60); blue solid = shod, red dashed = barefoot
img=dig.load(S+'kelly2016_p5-5.png')
K16={}
for name,fr,yv in [('kelly2016_FDB',fr_of(723,1409,2401,2251),[0,20,40,60,80]),('kelly2016_AH',fr_of(723,2434,2400,3277),[0,20,40,60,80]),('kelly2016_MG',fr_of(2713,1408,4392,2252),[0,15,30,45,60]),('kelly2016_SOL',fr_of(2713,2433,4391,3277),[0,15,30,45,60])]:
    K16[name]=to_to_panel(img,fr,[('shod','blue','median'),('barefoot','red','median')],yv,name)
RES['kelly2016']=K16
# ---- Kelly 2018 Fig 3 (2.8 m/s barefoot): MG, SOL, FDB, AH; solid = habitual(RFS); FC = dotted line
img=dig.load(S+'kelly2018_p7-07.png')
K18={}
for name,fr in [('kelly2018_MG',fr_of(3006,907,4278,1842)),('kelly2018_SOL',fr_of(3006,2011,4278,2944)),('kelly2018_FDB',fr_of(3006,3110,4278,4047)),('kelly2018_AH',fr_of(3006,4214,4278,5149))]:
    m=dig.mask_of(img,'black'); sub=m[int(fr['y0'])+10:int(fr['y1'])-10,int(fr['x0'])+20:int(fr['x1'])-20]; cnt=sub.sum(axis=0); fc=int(np.argmax(cnt))+int(fr['x0'])+20
    K18[name]=to_to_panel(img,fr,[('habitual','black','track')],[0,40,80],name,fc=fc)
RES['kelly2018']=K18
# ---- McDonald 2016 Fig 4 (shod running): FFS black, RFS grey; y -0.4..2.0 step .4; x 0..100 step 10
img=dig.load(S+'mcdonald2016_p8-08.png')
RES['mcdonald2016_fig4']=stance_panel(img,fr_of(2112,1427,4532,2139),[('FFS','black','median'),('RFS','grey','median')],[-0.4,0,0.4,0.8,1.2,1.6,2.0],list(range(0,101,10)),'mcdonald2016_fig4',margin=10)
# ---- McDonald 2016 Fig 3 combined strain row: barefoot, shod, insert; y -1,0,1,2
img=dig.load(S+'mcdonald2016_p7-07.png')
M3={}
for name,fr in [('mcdonald2016_fig3_barefoot',fr_of(590,793,1816,1416)),('mcdonald2016_fig3_shod',fr_of(2012,793,3238,1416)),('mcdonald2016_fig3_insert',fr_of(3431,793,4656,1416))]:
    M3[name]=stance_panel(img,fr,[('combined','black','median')],[-1,0,1,2],list(range(0,101,10)),name,margin=10)
RES['mcdonald2016_fig3']=M3
# ---- Caravaggi 2009 Fig 8: total PA tension (solid black, left axis 0..1.6 step .2), x 0..100 step 10
img=dig.load(S+'caravaggi2009_p5-5.png')
RES['caravaggi2009_fig8']=stance_panel(img,fr_of(603,5142,2712,6048),[('total','black','track')],[0,0.2,0.4,0.6,0.8,1.0,1.2,1.4,1.6],list(range(0,101,10)),'caravaggi2009_fig8',margin=10,track_kw=dict(start='auto',maxjump=40))
json.dump(RES,open(OUT+'digitized_partA.json','w'),indent=0)
print('saved')
