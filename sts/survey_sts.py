# -*- coding: utf-8 -*-
"""Survey the Gait120 (Boo 2025, CC BY 4.0) SitToStand trials to choose one for the archive.
usage: python3 -I sts/survey_sts.py <dir with S0xx folders> <Subject_Demographics.xlsx>"""
import sys,glob,os,numpy as np,openpyxl
D,X=sys.argv[1:3]
mass={r[0]:r[4] for r in list(openpyxl.load_workbook(X).active.values)[1:]}
def trc(p):
    L=open(p,encoding='latin1').read().splitlines(); n=[x for x in L[3].split('\t')[2:] if x.strip()]
    rows=[l.split('\t') for l in L[5:] if l.strip()]
    A=np.array([[float(v) if v.strip() else np.nan for v in (r+['']*(2+3*len(n)))[:2+3*len(n)]] for r in rows]); return A[:,1],{k:A[:,2+3*i:5+3*i]/1000 for i,k in enumerate(n)}
def mot(p):
    L=open(p).read().splitlines(); i=[k for k,l in enumerate(L) if l.strip()=='endheader'][0]; h=L[i+1].split(); return h,np.array([[float(v) for v in l.split()] for l in L[i+2:] if l.strip()])
print('trial       dur  dt0   plates Fy0/BW Fyend/BW peak  off%  shareR(end) shareR(max) pelvY(sit) gaps knee-start lean stance')
for p in sorted(glob.glob(f'{D}/S*/MotionCapture/SitToStand/TRC/*/Step01.trc')):
    s=p.split('/')[-6]; k=p.split('/')[-2]; t,M=trc(p); q=p.replace('/TRC/','/MOT/').replace('.trc','.mot')
    if not os.path.exists(q): print(s,k,'no mot'); continue
    h,G=mot(q); np_=sum(x.endswith('_vy') for x in h); BW=mass[s]*9.81
    Fy=sum(G[:,h.index(x)] for x in h if x.endswith('_vy')); iy=[h.index(x) for x in h if x.endswith('_vy')]
    pz=sum(G[:,h.index(x)]*G[:,h.index(x.replace('_pz','_vy'))] for x in h if x.endswith('_pz'))/np.maximum(Fy,1)
    zR=np.nanmean((M['RHEE'][:,2]+M['RTOE'][:,2])/2 if False else M['RANK'][:,0]); a=lambda n:np.nanmean(M[n],0)
    fwd=a('RTOE')-a('RHEE')+a('LTOE')-a('LHEE'); ax='x' if abs(fwd[0])>abs(fwd[2]) else ('+z' if fwd[2]>0 else '-z')
    # lateral share using the axis from left to right ankle
    lat=a('RANK')-a('LANK'); lat[1]=0; w=np.linalg.norm(lat); lat/=w
    px=sum(G[:,h.index(x)]*G[:,h.index(x.replace('_px','_vy'))] for x in h if x.endswith('_px'))/np.maximum(Fy,1)
    sh=((np.c_[px,0*px,pz]-a('LANK'))@lat)/w; ie=Fy>0.9*Fy.max()
    pel=(M['LASI']+M['RASI']+M['LPSI']+M['RPSI'])/4
    print(f"{s} {k} {t[-1]-t[0]:.2f} {G[0,0]-t[0]:+.3f} {np_} {Fy[0]/BW:.2f} {Fy[-1]/BW:.3f} {Fy.max()/BW:.2f} {100*(np.argmax(Fy)/len(Fy)):.0f}% {np.median(sh[-200:]):.2f} {np.median(sh[ie]):.2f} {pel[0,1]:.3f} {int(sum(np.isnan(v).sum() for v in M.values()))} fwd {ax} ankW {w:.2f}")
