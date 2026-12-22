"""Figure digitizer: axis-frame + tick detection, colour-mask curve tracking, resampling, QA overlays."""
import numpy as np, json, sys
from PIL import Image, ImageDraw

def load(path):
    return np.asarray(Image.open(path).convert('RGB'))

def runs_1d(mask, minlen):
    """[(start,end)] runs of True with length>=minlen (end exclusive)."""
    d=np.diff(np.concatenate(([0],mask.astype(np.int8),[0])))
    s=np.flatnonzero(d==1); e=np.flatnonzero(d==-1)
    keep=(e-s)>=minlen
    return list(zip(s[keep],e[keep]))

def find_segments(dark, axis, minlen):
    """Long dark runs along rows (axis=0 -> horizontal segments) or columns (axis=1 -> vertical)."""
    segs=[]
    if axis==0:
        for y in range(dark.shape[0]):
            for s,e in runs_1d(dark[y],minlen): segs.append([y,s,e])
    else:
        for x in range(dark.shape[1]):
            for s,e in runs_1d(dark[:,x],minlen): segs.append([x,s,e])
    # merge consecutive lines (thickness)
    segs.sort(); merged=[]
    for p,s,e in segs:
        if merged and p-merged[-1][1]<=2 and abs(s-merged[-1][2])<40 and abs(e-merged[-1][3])<40:
            m=merged[-1]; m[1]=p; m[2]=min(m[2],s); m[3]=max(m[3],e); m[4]+=1
        else: merged.append([p,p,s,e,1])
    return [dict(pos=(a+b)/2,thick=b-a+1,s=s,e=e) for a,b,s,e,n in merged]

def find_frames(img, region=None, dark_thr=110, hmin=400, vmin=300):
    """Find (left y-axis, bottom x-axis) pairs. region=(x0,y0,x1,y1) to limit search. Returns list of dict."""
    x0,y0,x1,y1=region if region else (0,0,img.shape[1],img.shape[0])
    sub=img[y0:y1,x0:x1]; g=sub.min(axis=2); dark=g<dark_thr
    H=find_segments(dark,0,hmin); V=find_segments(dark,1,vmin)
    frames=[]
    for v in V:
        for h in H:
            if abs(v['pos']-h['s'])<35 and abs(v['e']-h['pos'])<35:
                frames.append(dict(x0=v['pos']+x0,y0=v['s']+y0,x1=h['e']+x0,y1=h['pos']+y0,vx=v['pos']+x0,hy=h['pos']+y0))
    # dedupe
    out=[]
    for f in sorted(frames,key=lambda f:(f['y1'],f['x0'])):
        if not any(abs(f['x0']-o['x0'])<20 and abs(f['y1']-o['y1'])<20 for o in out): out.append(f)
    return out

def ticks_y(img, fr, side='left', strip=(6,45), minpx=10, dark_thr=120):
    """Tick centres (pixel rows) along the left axis: short dark runs just outside (left) of the axis line."""
    x=int(round(fr['vx'])); g=img.min(axis=2)
    xs=slice(x-strip[1],x-strip[0]) if side=='left' else slice(x+strip[0],x+strip[1])
    cnt=(g[int(fr['y0'])-5:int(fr['y1'])+6, xs]<dark_thr).sum(axis=1)
    rows=np.flatnonzero(cnt>=minpx)+int(fr['y0'])-5
    return cluster(rows)

def ticks_x(img, fr, strip=(6,45), minpx=10, dark_thr=120):
    y=int(round(fr['hy'])); g=img.min(axis=2)
    cnt=(g[y+strip[0]:y+strip[1], int(fr['x0'])-5:int(fr['x1'])+6]<dark_thr).sum(axis=0)
    cols=np.flatnonzero(cnt>=minpx)+int(fr['x0'])-5
    return cluster(cols)

def cluster(idx, gap=6):
    if len(idx)==0: return []
    groups=[[idx[0]]]
    for i in idx[1:]:
        if i-groups[-1][-1]<=gap: groups[-1].append(i)
        else: groups.append([i])
    return [float(np.mean(g)) for g in groups]

def calib(ticks, values):
    """linear fit pixel->value"""
    t=np.array(ticks,float); v=np.array(values,float)
    assert len(t)==len(v), (len(t),len(v))
    a,b=np.polyfit(t,v,1); return lambda p: a*np.asarray(p,float)+b

COLORS={
 'red':   lambda R,G,B: (R>150)&(G<130)&(B<130)&((R-np.maximum(G,B))>60),
 'blue':  lambda R,G,B: (B>130)&(R<130)&((B-R)>60),
 'green': lambda R,G,B: (G>100)&(R<150)&(B<150)&((G-np.maximum(R,B))>35),
 'black': lambda R,G,B: (np.maximum(np.maximum(R,G),B)<95)&((np.maximum(np.maximum(R,G),B)-np.minimum(np.minimum(R,G),B))<45),
 'grey':  lambda R,G,B: (R>105)&(R<190)&((np.maximum(np.maximum(R,G),B)-np.minimum(np.minimum(R,G),B))<18),
 'darkgrey': lambda R,G,B: (R>60)&(R<150)&((np.maximum(np.maximum(R,G),B)-np.minimum(np.minimum(R,G),B))<18),
}

def mask_of(img, color):
    R=img[...,0].astype(int);G=img[...,1].astype(int);B=img[...,2].astype(int)
    return COLORS[color](R,G,B) if isinstance(color,str) else color(R,G,B)

def col_clusters(colmask, gap=5):
    ys=np.flatnonzero(colmask)
    if len(ys)==0: return []
    groups=[[ys[0]]]
    for y in ys[1:]:
        if y-groups[-1][-1]<=gap: groups[-1].append(y)
        else: groups.append([y])
    return [(float(np.mean(g)),len(g),g[0],g[-1]) for g in groups]

def track(img, fr, color, start='auto', margin=4, maxjump=60, badfrac=0.5, xrange=None, yrange=None, start_y=None, prefer='nearest'):
    """Column-by-column tracker. Returns (xs, ys) in pixels with NaN where lost.
    start: 'auto' (largest cluster in first valid col), 'low' (closest to x-axis), 'high'. start_y: pixel row hint."""
    m=mask_of(img,color)
    X0=int(fr['x0'])+margin if xrange is None else xrange[0]; X1=int(fr['x1'])-margin if xrange is None else xrange[1]
    Y0=int(fr['y0'])+margin if yrange is None else yrange[0]; Y1=int(fr['y1'])-margin if yrange is None else yrange[1]
    H=Y1-Y0; xs=np.arange(X0,X1); ys=np.full(len(xs),np.nan)
    prev=None; previ=0; slope=0.0
    for i,x in enumerate(xs):
        col=m[Y0:Y1,x]
        if col.sum()>badfrac*H: continue  # vertical line / dashed divider
        cl=col_clusters(col)
        if not cl: continue
        if prev is None:
            if start_y is not None: c=min(cl,key=lambda c:abs(c[0]+Y0-start_y))
            elif start=='low': c=max(cl,key=lambda c:c[0])
            elif start=='high': c=min(cl,key=lambda c:c[0])
            else: c=max(cl,key=lambda c:c[1])
            if start_y is not None and abs(c[0]+Y0-start_y)>maxjump*2: continue
        else:
            gap=i-previ
            pred=prev+slope*gap
            c=min(cl,key=lambda c:abs(c[0]+Y0-pred))
            if abs(c[0]+Y0-pred)>maxjump*(1+0.15*(gap-1)): continue
        y=c[0]+Y0
        if prev is not None: slope=0.5*slope+0.5*(y-prev)/(i-previ)
        prev=y; previ=i; ys[i]=y
    return xs,ys

def median_curve(img, fr, color, margin=4, badfrac=0.5, xrange=None, yrange=None):
    m=mask_of(img,color)
    X0=int(fr['x0'])+margin if xrange is None else xrange[0]; X1=int(fr['x1'])-margin if xrange is None else xrange[1]
    Y0=int(fr['y0'])+margin if yrange is None else yrange[0]; Y1=int(fr['y1'])-margin if yrange is None else yrange[1]
    xs=np.arange(X0,X1); ys=np.full(len(xs),np.nan); H=Y1-Y0
    for i,x in enumerate(xs):
        col=m[Y0:Y1,x]; n=col.sum()
        if n==0 or n>badfrac*H: continue
        ys[i]=np.median(np.flatnonzero(col))+Y0
    return xs,ys

def fill_nan(ys):
    ys=ys.copy(); ok=~np.isnan(ys)
    if ok.sum()<2: return ys
    idx=np.arange(len(ys)); ys[~ok]=np.interp(idx[~ok],idx[ok],ys[ok]); return ys

def smooth(v, w=9):
    if w<=1: return v
    k=np.ones(w)/w; pad=np.pad(v,(w//2,w//2),mode='edge'); return np.convolve(pad,k,mode='valid')

def resample(xpix, ypix, xcal, ycal, x_from, x_to, n=101, smooth_w=9):
    """map pixel curve to values and resample onto n points between x_from..x_to (pixel positions)."""
    y=fill_nan(ypix); y=smooth(y,smooth_w); vals=ycal(y); xv=np.asarray(xpix,float)
    xs=np.linspace(x_from,x_to,n); return np.interp(xs,xv,vals)

def shade_columns(img, fr, lo=185, hi=240, frac=0.5, margin=6):
    """columns inside frame where most pixels are light grey (shaded region). returns (first,last) px or None"""
    X0=int(fr['x0'])+margin; X1=int(fr['x1'])-margin; Y0=int(fr['y0'])+margin; Y1=int(fr['y1'])-margin
    sub=img[Y0:Y1,X0:X1].astype(int); mx=sub.max(axis=2); mn=sub.min(axis=2)
    grey=(mx-mn<12)&(mn>lo)&(mx<hi)
    f=grey.mean(axis=0); cols=np.flatnonzero(f>frac)
    if len(cols)==0: return None
    return (cols[0]+X0, cols[-1]+X0)

def overlay(img, fr, curves, out, pad=120, scale=0.35, labels=None):
    """curves: list of (xs,ys,colorname). writes a downscaled crop with curves drawn."""
    x0=max(0,int(fr['x0'])-pad); y0=max(0,int(fr['y0'])-pad); x1=min(img.shape[1],int(fr['x1'])+pad); y1=min(img.shape[0],int(fr['y1'])+pad)
    im=Image.fromarray(img[y0:y1,x0:x1]).convert('RGB'); d=ImageDraw.Draw(im)
    pal={'red':(255,0,255),'blue':(0,200,255),'green':(255,140,0),'black':(255,0,255),'grey':(0,180,0),'darkgrey':(0,180,0)}
    for xs,ys,c in curves:
        col=pal.get(c,(255,0,255)); pts=[(x-x0,y-y0) for x,y in zip(xs,ys) if not np.isnan(y)]
        for p in pts: d.ellipse([p[0]-2,p[1]-2,p[0]+2,p[1]+2],fill=col)
    d.rectangle([fr['x0']-x0,fr['y0']-y0,fr['x1']-x0,fr['y1']-y0],outline=(0,255,0),width=3)
    im=im.resize((int(im.width*scale),int(im.height*scale)),Image.LANCZOS); im.save(out)
