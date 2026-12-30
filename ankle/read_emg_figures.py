"""Muscle activity read from printed figures: ankle/emg_figures.json (numbers only; the PDFs and the figures stay outside the repository).
gehring : Gehring 2013, Fig. 3, doi 10.1016/j.jbiomech.2012.09.016 - six muscles of one player whose ankle was sprained during a 180 degree side-step cut (black line) and the range of the same
          player's 16 uninjured cuts (grey band), -200 to 300 ms from heel strike, percent of the mean amplitude of the uninjured cuts.
oliveira: Oliveira 2013, Fig. 4B, doi 10.1016/j.neuroscience.2012.10.027 - 22 men, 90 degree side-step cut. The figure gives five muscle groups (weights) and when each is active for every man;
          activity = weights x median timing. Percent of the peak of each muscle; x: -1 = start of the recording, 0 = foot contact, 1 = toe-off.
maniar  : Maniar 2019, Fig. 1, doi 10.1016/j.jbiomech.2018.10.021 - eight men, 45 degree side-step cut, mean measured activity (grey), 0 to 100 % of stance, percent of the peak.
usage: python3 -I ankle/read_emg_figures.py FOLDER   with g-002.png (pdfimages -png, Gehring page 3), m-000.png (Maniar page 21), o6.svg (pdftocairo -svg, Oliveira page 6)"""
import json,os,re,sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion,gaussian_filter1d as gf
D=os.path.abspath(sys.argv[1]); H=os.path.dirname(os.path.abspath(__file__)); RAW={}
def trace(dark,ys,w=14.):
    """the curve through each column: dynamic programming over the middle of the dark runs"""
    C=[]
    for c in dark.T:
        e=np.flatnonzero(np.diff(np.r_[0,c.astype(int),0])); C.append([(.5*(a+b-1),b-a) for a,b in zip(e[::2],e[1::2]) if b-a>=2] or [])
    best=[]; P=[]
    for i,r in enumerate(C):
        if not r: best.append(best[-1] if best else {}); P.append(None); continue
        prev=best[-1] if best else {}; cur={}
        for y,h in r:
            k=min(((cst+min(abs(y-py)-0*h,60)**1.0,py) for py,cst in prev.items()),default=(0,None)); cur[y]=k[0]+(0 if h>=3 else 3)
        best.append(cur); P.append(r)
    out=np.full(len(C),np.nan); y=min(best[-1],key=best[-1].get)
    for i in range(len(C)-1,-1,-1):
        if P[i] is None: continue
        y=min(best[i],key=lambda v:best[i][v]+min(abs(v-y),60)) if i<len(C)-1 else y; out[i]=y
    return out
def gehring():
    A=np.array(Image.open(D+'/g-002.png').convert('L')).astype(int); X=np.arange(-200,301,5); R={}
    AX=(83.5,552.4,1021.); ZX=(240.7,710.1,1177.8); YZ=((229.5,14.5),(499.5,284.)); pm=.788                           # axes: -200 ms, heel strike, 0 and 200 %, pixels per ms
    for k,(cx,cy) in dict(TA=(0,0),PL=(1,0),SOL=(2,0),GASLAT=(0,1),VL=(1,1),BF=(2,1)).items():
        ax,zx=AX[cx],ZX[cx]; y0,y2=YZ[cy]; f=lambda y:(y0-y)/(y0-y2)*200; a=int(ax)+4; b=int(zx+300*pm)-1; r0=int(y2)+38; S=A[r0:int(y0)-1,a:b]; xs=np.arange(a,b); ms=(xs-zx)/pm
        d=S<80
        for z in (zx,): d[:,(xs>z-2.6)&(xs<z+2.6)]=False                                                              # the solid line at heel strike hides 4 ms of the curve
        for z in (57,102,160):
            q=(abs(ms-z)<4); n=(S[:,q]<80); d[:,q]=n&(np.array([[n[max(0,i-3):i+4,j].sum()>=3 for j in range(n.shape[1])] for i in range(n.shape[0])]))
        y=trace(d,None); g=np.isfinite(y); y=np.interp(xs,xs[g],y[g])+r0
        gr=(S>165)&(S<212); lo=np.full(len(xs),np.nan); hi=lo.copy()
        for q in range(len(xs)):
            w=np.flatnonzero(gr[:,q])
            if len(w)>4 and abs(xs[q]-zx)>4: lo[q]=w.max()+r0; hi[q]=w.min()+r0
        it=lambda v:np.interp(X,ms[np.isfinite(v)],gf(v[np.isfinite(v)],1.))
        R[k]=dict(injury=f(np.interp(X,ms,y)).clip(0).round(1).tolist(),low=f(it(lo)).clip(0).round(1).tolist(),high=f(it(hi)).round(1).tolist()); RAW[k]=(xs,y,ms)
    return dict(ms=X.tolist(),muscles=R)
def oliveira():
    s=open(D+'/o6.svg').read(); C=[];B=[];V=[]
    for q in re.findall(r'<path ([^>]*?)/>',s):
        d=re.search(r'\bd="([^"]*)"',q).group(1); T=re.search(r'matrix\(([^)]*)\)',q); T=list(map(float,T.group(1).split(','))) if T else [1,0,0,1,0,0]
        for u in d.split('M ')[1:]:
            n=np.array(list(map(float,re.findall(r'-?[\d.]+',u)))); n=n[:len(n)//2*2].reshape(-1,2); p=np.c_[T[0]*n[:,0]+T[2]*n[:,1]+T[4],T[1]*n[:,0]+T[3]*n[:,1]+T[5]]; (x0,y0),(x1,y1)=p.min(0),p.max(0)
            if 'rgb(56.69' in q and len(p)>35 and x0>470: C.append(p)
            elif 'fill="rgb(13.7' in q and 300<x0 and x1<475 and 425<y1<592 and 6<x1-x0<9.5 and len(p)<8: B.append((x0,x1,y0,y1))
            elif 'dasharray' in q and x1-x0<1 and x0>480: V.append((x0,y0,y1))
    B=np.array(sorted({tuple(np.round(b,1)) for b in B})); bl=np.array([454.6,487.6,520.6,553.1,586.1]); xc=V[0][0]; X=np.arange(-1,1.0001,.05); N=['TA','PL','SOL','GASMED','VM','VL','RF','BF','ST','ADD','GMED','GMAX','TFL','ESP','RAB','EOB']
    W=np.zeros((5,16)); r=B[:,3]
    for x0,x1,y0,y1 in B: W[int(np.argmin(abs(bl-y1))),int(round((x0-313)/9.87))]=y1-y0
    T=[]; n=[]
    for k in range(5):
        c=[q for q in C if bl[k]-20<q[:,1].min() and q[:,1].max()<bl[k]+1.5]; n.append(len(c)); a=min(q[:,0].min() for q in c); b=max(q[:,0].max() for q in c); gx=np.where(X<0,xc+X*(xc-a),xc+X*(b-xc))
        L=[]
        for q in c:
            i=np.argsort(q[:,0],kind='stable'); L.append(np.interp(gx,q[i,0],bl[k]-q[i,1],left=np.nan,right=np.nan))
        T.append(gf(np.nanmedian(L,0).clip(0),1.))
    T=np.array(T); E=W.T@T; print('Oliveira curves per group',n); return dict(x=X.round(2).tolist(),before_per_stance=round((xc-a)/(b-xc),3),curves_per_group=n,muscles={m:(100*e/e.max()).round(1).tolist() for m,e in zip(N,E)})
def maniar():
    I=np.array(Image.open(D+'/m-000.png').convert('RGB')).astype(int); A=I.mean(2); R={}; X=np.arange(0,101,2)
    for k,(cx,cy) in dict(BF=(0,0),MH=(1,0),VM=(2,0),VL=(3,0),RF=(0,1),SOL=(1,1),GASMED=(2,1),GASLAT=(3,1),TA=(0,2),PL=(1,2)).items():
        x0=(78,391,704,1018)[cx]; y0=(30,265,500)[cy]; h=158; w=188; g=(abs(A[y0-2:y0+h,x0+1:x0+w]-150)<14)&(np.ptp(I[y0-2:y0+h,x0+1:x0+w],axis=2)<8); g=binary_erosion(g,np.ones((3,3))); v=[]
        for q in range(g.shape[1]):
            r=np.flatnonzero(g[:,q]); v.append(1-(r.min()-3)/(h-2) if len(r)>3 else np.nan)
        v=np.array(v); ok=np.isfinite(v); xs=np.linspace(0,100,len(v)); from scipy.signal import medfilt
        v=gf(medfilt(np.interp(xs,xs[ok],v[ok]),9),3); R[k]=(100*np.interp(X,xs,v)/v.max()).round(1).tolist()
    return dict(percent_of_stance=X.tolist(),muscles=R)
if __name__=='__main__':
    G=gehring(); M=maniar(); O=oliveira(); ms=np.array(G['ms'])
    for k,v in G['muscles'].items(): i=np.array(v['injury']); w=(ms>=45)&(ms<=130); print(k,'0-45 min',i[(ms>=0)&(ms<=45)].min(),'peaks ms',[int(ms[j]) for j in range(1,len(i)-1) if i[j]>i[j-1] and i[j]>=i[j+1] and i[j]>40 and ms[j]>=0],i[::10].astype(int))
    for k,v in M['muscles'].items(): print(k,np.array(v)[::5].astype(int))
    S=json.load(open(H+'/cut_emg.json')); o=np.array(O['x'])*100; xs=np.linspace(2,98,49); row=lambda a:np.round(np.interp(np.arange(0,101,10),xs,a)).astype(int)
    for k in O['muscles']:
        c={'Ol':np.interp(xs,o,O['muscles'][k])}; mk={'ST':'MH'}.get(k,k)
        if mk in M['muscles']: c['Ma']=np.interp(xs,M['percent_of_stance'],M['muscles'][mk])
        sk={'ADD':'GRAC'}.get(k,k)
        if sk in S['emg']: a=np.array(S['emg'][sk]['mean']); c['Sc']=np.interp(xs,S['x_percent_of_stance'],100*a/a.max())
        ks=list(c); print(k,{a+'-'+b:round(np.corrcoef(c[a],c[b])[0,1],2) for i,a in enumerate(ks) for b in ks[i+1:]}); [print('   ',a,row(c[a])) for a in ks]
    im=Image.open(D+'/g-002.png').convert('RGB'); px=im.load()
    for xs,y,_ in RAW.values():
        for a,b in zip(xs,y): px[int(a),int(round(b))]=(255,0,0); px[int(a),min(558,int(round(b))+1)]=(255,0,0)
    im.save(D+'/check_g.png')
    json.dump(dict(gehring=G,oliveira=O,maniar=M),open(H+'/emg_figures.json','w'),separators=(',',':'))
