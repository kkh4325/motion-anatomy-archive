"""Measured EMG of the outside leg during a fast change of direction: ankle/cut_emg.json (a summary; the raw data stay outside the repository).
Source: Scherpereel K, Molinaro D, Inan O, Shepherd M, Young A. Sci Data 2023;10:924, doi 10.1038/s41597-023-02840-6; data doi 10.35090/gatech/70296, CC BY 4.0, "cutting left-fast / right-fast".
The planted foot is the contact with the largest horizontal impulse. Envelope: 20-450 Hz, rectified, 12 Hz low pass. 100 = the peak of the same person's mean stride while running at 2.5 m/s.
Both legs are averaged, then the median and quartiles over persons are kept; persons without force data in the running file have no reference and are left out.
usage: python3 -I ankle/read_cut_emg.py DIR [get]      get: first download only the needed files (about 600 MB of the 13 GB archive) into DIR"""
import glob,io,json,os,re,sys,urllib.request,warnings,zipfile; import numpy as np; warnings.filterwarnings('ignore'); import pandas as pd
from scipy.signal import butter,sosfiltfilt
from multiprocessing import Pool
D=os.path.join(os.path.abspath(sys.argv[1]),''); H=os.path.dirname(os.path.abspath(__file__)); MU=['TA','MGAS','VL','RF','BF','GRAC','GMED','GMAX']; X=np.linspace(-60,160,221)  # % of stance
bp=butter(4,[20,450],'band',fs=2000,output='sos'); lp=butter(2,12,fs=2000,output='sos')
class R(io.RawIOBase):
    def __init__(s,u):
        s.u=u; s.p=0; r=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':'bytes=0-0'}),timeout=40); s.u=r.geturl()
        if r.status!=206: raise SystemExit('no range')
        s.n=int(r.headers['Content-Range'].split('/')[1])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p={0:o,1:s.p+o,2:s.n+o}[w]; return s.p
    def readinto(s,b):
        if s.p>=s.n: return 0
        e=min(s.n,s.p+len(b))-1
        d=urllib.request.urlopen(urllib.request.Request(s.u,headers={'Range':f'bytes={s.p}-{e}'}),timeout=50).read(); b[:len(d)]=d; s.p+=len(d); return len(d)
B='https://repository.gatech.edu/server/api/core/bitstreams/%s/content'
def op(i): return zipfile.ZipFile(io.BufferedReader(R(B%i),1<<20))
def get(s):
    z=op('03f9679f-28ce-4d8b-b195-4b3b1aa4adc9')
    for i in z.infolist():
        if i.filename[:4] in s and re.search(r'(cutting_1_(left|right)-fast|normal_walk_1_2-5)_(emg|grf)\.csv$',i.filename):
            b=D+os.path.basename(i.filename)
            if not os.path.exists(b) or os.path.getsize(b)!=i.file_size: open(b,'wb').write(z.read(i))
def env(b):
    e=pd.read_csv(b+'emg.csv'); t=e.iloc[:,0].values; return t,{c:sosfiltfilt(lp,np.abs(sosfiltfilt(bp,np.nan_to_num(e[c].values-np.nanmean(e[c].values))))) for c in e.columns[1:]}
def con(b,mn=.12):
    g=pd.read_csv(b+'grf.csv'); t=g.iloc[:,0].values; o=[]
    for L in 'RL':
        F=g[[x for x in g.columns if x.startswith(L)][:3]].fillna(0).values; e=np.flatnonzero(np.diff(np.r_[0,(F[:,1]>30).astype(int),0]))
        for a,z in zip(e[::2],e[1::2]):
            z=min(z,len(t)-1)
            if t[z]-t[a]>mn: I=F[a:z].sum(0)*.005; o.append((t[a],t[z],L,np.hypot(I[0],I[2])))
    return sorted(o)
def one(s):
    out={}; b=D+s+'_normal_walk_1_2-5_'; t,E=env(b); C=con(b,.15); ref={}
    for L in 'RL':
        cs=[c for c in C if c[2]==L]; st=[c[0] for c in cs]
        for m in MU: ref[L+m]=np.mean([np.interp(np.linspace(a,z,200),t,E[L+m]) for a,z in zip(st,st[1:]) if .5<z-a<1.1] or [np.full(200,np.nan)],0).max()
    for sd,L in(('left','R'),('right','L')):
        b=f'{D}{s}_cutting_1_{sd}-fast_'; t,E=env(b); C=con(b); k=[c for i,c in enumerate(C) if c[2]==L and c[3]>50 and i and C[i-1][2]!=L and c[1]-c[0]<.45 and c[3]==max(q[3] for q in C if abs(q[0]-c[0])<1.5)]
        out[L]=dict(n=len(k),st=np.mean([c[1]-c[0] for c in k]) if k else None,**{m:np.mean([np.interp(c[0]+X/100*(c[1]-c[0]),t,E[L+m]) for c in k],0)/ref[L+m]*100 if k else None for m in MU})
    return s,out
if __name__=='__main__':
    os.makedirs(D,exist_ok=True)
    if 'get' in sys.argv[2:]: Pool(6).map(get,[('AB01','AB02'),('AB03','AB05'),('AB06','AB07'),('AB08','AB09'),('AB10','AB11'),('AB12','AB13')])
    S=sorted({os.path.basename(f)[:4] for f in glob.glob(D+'*2-5_emg.csv')}); R=dict(Pool(4).map(one,S)); st=round(1000*np.mean([R[s][L]['st'] for s in S for L in 'RL' if R[s][L]['n']])); print(len(S),{s:(R[s]['R']['n'],R[s]['L']['n']) for s in S},'stance ms',st)
    P={}; g=[int(np.argmin(abs(X-v))) for v in range(-50,151,10)]; print('% stance',list(range(-50,151,10)))
    for m in MU:
        a=np.array([np.nanmean([R[s][L][m] for L in 'RL' if R[s][L]['n']],0) for s in S]); ok=np.isfinite(a).all(1)&(a.max(1)<1500); P[m]=dict(mean=np.median(a[ok],0).round(1).tolist(),q25=np.percentile(a[ok],25,0).round(1).tolist(),q75=np.percentile(a[ok],75,0).round(1).tolist(),n=int(ok.sum())); print(m,int(ok.sum()),np.median(a[ok],0)[g].astype(int))
    json.dump(dict(source='doi 10.35090/gatech/70296, CC BY 4.0 (Scherpereel 2023)',unit='percent of the peak of the mean stride when running at 2.5 m/s',stance_ms=st,x_percent_of_stance=X.tolist(),emg=P),open(H+'/cut_emg.json','w'),separators=(',',':'))
