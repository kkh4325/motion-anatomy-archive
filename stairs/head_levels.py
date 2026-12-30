"""Neck levels for the viewer's head movement (viewer v14 `motion.head`): which vertebra every trunk vertex belongs to, and the eight pivots.
Same rules as pitch/head_motion.py, for the viewers whose trunk mesh also holds the shoulder blades."""
import json,base64,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
FR=[.08,.09,.10,.10,.10,.09,.30,.14]                                      # C7-T1 ... C1-2, C0-1
def levels(skin):
    s=json.load(open(skin)); b=base64.b64decode(s['bin_base64']); O=s['offsets']; tb=[x for x in s['bones'] if x['body']=='torso'][0]; assert tb['vOff']==0
    P=np.frombuffer(b,np.float32,tb['nV']*3,O['bP']).reshape(-1,3); I=np.frombuffer(b,np.uint32,tb['nI'],O['bI']+4*tb['iOff']).reshape(-1,3)
    n,l=connected_components(coo_matrix((np.ones(2*len(I)),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),(len(P),)*2),False)
    first=[np.where(l==i)[0][0] for i in range(n)]; order=np.argsort(first); cv=order[:7]; top=P[l==cv[0]][:,1].max(); cy=[P[l==c][:,1].mean() for c in cv]; assert all(np.diff(cy)<0),'first seven parts must be C1..C7'
    lev=np.zeros(len(P))
    for k,c in enumerate(cv): lev[l==c]=7-k
    for i in range(n):
        p=P[l==i]
        if i in cv: continue
        if p[:,1].mean()>cy[0] or (p[:,1].min()>cy[2]-.02 and p[:,0].mean()>.02): lev[l==i]=8
        elif p[:,1].min()>cy[3] and abs(p[:,2].mean())<.01 and p[:,0].mean()>0: lev[l==i]=5
    ctr=lambda c:(lambda p:np.array([np.median(p[p[:,0]>np.median(p[:,0])][:,0]),p[:,1].mean(),0.]))(P[l==c]); C=[ctr(order[7])]+[ctr(c) for c in cv[::-1]]
    piv=[(C[i]+C[i+1])/2 for i in range(7)]+[np.array([C[7][0],top,0.])]
    nV=s['nV']; PA=np.frombuffer(b,np.float32,nV*3,O['PA']).reshape(-1,3); PB=np.frombuffer(b,np.float32,nV*3,O['PB']).reshape(-1,3); BA=np.frombuffer(b,np.uint8,nV,O['BA']); BB=np.frombuffer(b,np.uint8,nV,O['BB']); ti=s['bodyNames'].index('torso')
    yk=np.r_[piv[0][1]-.012,[c[1] for c in C[1:]],top+.012]; lv=np.zeros(nV)
    for Q,B in ((PA,BA),(PB,BB)): lv=np.maximum(lv,np.where(B==ti,np.interp(Q[:,1],yk,np.arange(9)),0))
    for m in s['meshes']:
        if m['name'][:-2] not in ('scm','splen_cap','splen_cerv','lev_scap','trap_up','semispinalis_th','trap_mid','longissimus','spinalis'): lv[m['vOff']:m['vOff']+m['nV']]=0
    u8=lambda a:base64.b64encode(np.round(a/8*255).astype(np.uint8).tobytes()).decode()
    return {'fr':FR,'piv':np.round(piv,5).tolist(),'lb':u8(lev),'ls':u8(lv)}
if __name__=='__main__':
    import sys; h=levels(sys.argv[1]); print(h['piv'])
