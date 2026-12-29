# -*- coding: utf-8 -*-
"""Read the curves of Kristianslund 2011 (Fig. 1 and 2) into numbers. The figure itself is copyrighted and is not in the repository.
Input: the two embedded images of page 2 (pdfimages -png -f 2 -l 2 PDF fig -> fig-000.png, fig-001.png).
usage: python3 -I ankle/read_figures.py FIG_DIR [CHECK_DIR]  -> ankle/kristianslund_curves.json"""
import sys,json,pathlib
import numpy as np
from PIL import Image,ImageDraw
SRC=pathlib.Path(sys.argv[1]); CHK=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else None; OUT=pathlib.Path(__file__).resolve().parent/'kristianslund_curves.json'
# panel: image, x-axis pixels (t0,t1 of -50..350 ms), y pixels of two known tick values, legend box to blank (or None), start guess
P=json.load(open(pathlib.Path(__file__).resolve().parent/'figure_frames.json'))
T=np.arange(-50,351,5)
def runs(col):
    d=np.diff(np.concatenate(([0],col.astype(int),[0]))); return list(zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)))
def read(name,p):
    a=np.array(Image.open(SRC/p['img']).convert('L')).astype(int); d=a<130
    for x0,y0,x1,y1 in p.get('blank',[]): d[y0:y1,x0:x1]=False
    xa,xb=p['x']; (ya,va),(yb,vb)=p['y']; top,bot=p['clip']; X=np.arange(xa+3,xb-1)
    val=lambda y:va+(y-ya)*(vb-va)/(yb-ya); ms=lambda x:-50+(x-xa)*400/(xb-xa)
    # sprain = the unbroken line: dynamic programming for the darkest smooth path
    ink=(255-a).astype(float); ink[:top]=0; ink[bot:]=0
    for x0,y0,x1,y1 in p.get('blank',[]): ink[y0:y1,x0:x1]=0
    k=np.ones(p.get('w',5))/p.get('w',5); I=np.apply_along_axis(lambda c:np.convolve(c,k,'same'),0,ink)[top:bot,xa+3:xb-1]/255
    n,m=I.shape; R=p.get('step',12); C=np.full((n,m),-1e9); B=np.zeros((n,m),int); C[:,0]=I[:,0]
    via={int(round(xa+(t+50)*(xb-xa)/400))-xa-3:y-top for t,y in p.get('via',[])}
    for j in range(1,m):
        for s in range(-R,R+1):
            q=np.full(n,-1e9)
            if s>=0:q[s:]=C[:n-s,j-1]
            else:q[:s]=C[-s:,j-1]
            q=q-.012*abs(s); b=q>C[:,j]; C[b,j]=q[b]; B[b,j]=np.arange(n)[b]-s
        C[:,j]+=I[:,j]
        if j in via: far=abs(np.arange(n)-via[j])>4; C[far,j]=-1e9
    y=np.zeros(m,int); y[-1]=C[:,-1].argmax()
    for j in range(m-1,0,-1): y[j-1]=B[y[j],j]
    ys=np.convolve(np.pad(y.astype(float),3,'edge'),np.ones(7)/7,'valid')+top
    # controls: centre of the remaining ink in each column
    cx=[];cy=[]; th=p.get('w',5)//2+3
    for j,x in enumerate(X):
        c=d[:,x].copy(); c[:top]=c[bot:]=False
        q=y[max(0,j-4):j+5]; lo,hi=q.min()+top-th,q.max()+top+th; c[lo:hi+1]=False
        r=[(s,e) for s,e in runs(c) if e-s>=3]
        if r: cx.append(x); cy.append(np.mean([(s+e-1)/2 for s,e in r]))
    cx=np.array(cx);cy=np.array(cy); near=np.setdiff1d(X,cx); 
    # where the controls are hidden under the sprain line they equal it
    run=np.array([x for x in near if not np.any(abs(cx-x)<=p.get('gap',9))],int); cx=np.concatenate((cx,run)); cy=np.concatenate((cy,ys[run-X[0]] if len(run) else [])); o=cx.argsort(); cx,cy=cx[o],cy[o]
    c=np.interp(X,cx,cy); w=15; c=np.convolve(np.pad(c,w//2,'edge'),np.ones(w)/w,'valid')
    t=ms(X); f=lambda v:np.round(np.interp(T,t,val(v)),p.get('dec',1)).tolist()
    if CHK:
        im=Image.open(SRC/p['img']).convert('RGB'); g=ImageDraw.Draw(im); g.line(list(zip(X.tolist(),ys.tolist())),fill=(255,60,0),width=1); g.line(list(zip(X.tolist(),c.tolist())),fill=(0,110,255),width=1)
        im.crop((max(0,xa-60),max(0,top-10),xb+5,min(im.height,bot+15))).resize(((xb+5-max(0,xa-60))*3,(min(im.height,bot+15)-max(0,top-10))*3),3).save(CHK/f'chk_{name}.png')
    return dict(sprain=f(ys),control=f(c))
out=dict(source='Read from Fig. 1 and 2 of Kristianslund E, Bahr R, Krosshaug T. J Biomech 2011;44:2576-2578, doi 10.1016/j.jbiomech.2011.07.014. Approximate; control = mean of the two uninjured trials.',t_ms=T.tolist(),**{k:read(k,p) for k,p in P.items()})
OUT.write_text(json.dumps(out,separators=(',',':')))
for k in P:
    s=np.array(out[k]['sprain']);c=np.array(out[k]['control']); print(k,'sprain max',s.max(),'at',T[s.argmax()],'min',s.min(),'at',T[s.argmin()],'| control',c.min(),c.max(),'| sprain at 45,140,165:',[float(np.interp(q,T,s)) for q in(45,140,165)])
