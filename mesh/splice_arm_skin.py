# -*- coding: utf-8 -*-
"""Put only the arm part of a rebuilt muscles_skin.json into the existing one (after fix_arm_registration.py). bind_skin.py samples points at random, so a rebuild
also moves trunk and foot vertices by fractions of a millimetre; muscles that touch no arm body and the torso bones keep their existing bytes.
usage: python3 mesh/splice_arm_skin.py <existing muscles_skin.json> <rebuilt muscles_skin.json>   (writes the first file)"""
import json,base64,sys
ARM=('humerus','ulna','radius','hand'); isarm=lambda b: b.startswith(ARM)
P,Q=sys.argv[1:3]; A,B=[json.load(open(p)) for p in (P,Q)]
for k in A:
    if k!='bin_base64': assert A[k]==B[k],k
a,b=bytearray(base64.b64decode(A['bin_base64'])),base64.b64decode(B['bin_base64']); assert len(a)==len(b); O=A['offsets']; nV,nB=A['nV'],A['bonesNV']
W={'PA':12,'PB':12,'NA':3,'NB':3,'WA':1,'BA':1,'BB':1}; assert O['PB']-O['PA']==12*nV and O['NB']-O['NA']==3*nV and O['BA']-O['WA']==nV and O['bN']-O['bP']==12*nB and O['bI']-O['bN']==3*nB
def put(o,w,v,n): a[o+w*v:o+w*(v+n)]=b[o+w*v:o+w*(v+n)]
ms=[m for m in A['meshes'] if any(isarm(x) for x in m['bodies'])]; bs=[m for m in A['bones'] if isarm(m['body'])]
for m in ms:
    for k,w in W.items(): put(O[k],w,m['vOff'],m['nV'])
for m in bs: put(O['bP'],12,m['vOff'],m['nV']); put(O['bN'],3,m['vOff'],m['nV'])
A['bin_base64']=base64.b64encode(bytes(a)).decode(); json.dump(A,open(P,'w')); print(P,'arm meshes',len(ms),'of',len(A['meshes']),'| arm bones',len(bs),'of',len(A['bones']))
