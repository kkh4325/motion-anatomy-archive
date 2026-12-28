# -*- coding: utf-8 -*-
"""v14: measured head and neck movement. Switched on by motion.head (pitch/head_motion.py), so viewers without it behave exactly as in v13.
motion.head = {q: rotation of the head in the trunk frame per frame, fr: share of each of eight neck joints, piv: joint centres (trunk frame, bottom to top),
lb / ls: level 0 (trunk) .. 8 (skull) of the trunk bone vertices / muscle vertices, uint8 = level/8*255, base64}.
Backs up v13 to viewer/index_v13_backup.html. The other viewers are regenerated with trunk/merge_motion.py <trial> --html-only."""
import pathlib,shutil
V=pathlib.Path('/home/user/gait-card/viewer'); P=V/'index.html'; B=V/'index_v13_backup.html'
if not B.exists(): shutil.copy(P,B)
h=B.read_text(encoding='utf-8')
def rep(old,new,n=1):
    global h
    c=h.count(old); assert c==n,(c,old[:120]); h=h.replace(old,new)
rep("mesh.userData.bp3d=true;g.add(mesh);}","mesh.userData.bp3d=true;g.add(mesh);if(bn.body==='torso')NECKB={geo,P0:geo.attributes.position.array.slice(),N0:nn.slice()};}")
rep("let bp3dBones=false;const modelUpper=[];","let NECKB=null;let bp3dBones=false;const modelUpper=[];")
rep("const _qa=new THREE.Quaternion(),_qb=new THREE.Quaternion();\n","""const _qa=new THREE.Quaternion(),_qb=new THREE.Quaternion();
// ---------- v14: head and neck from the measured head markers (motion.head); vertices are moved inside the trunk frame before the trunk itself is placed
const HEAD=motion.head||null;let _hT=null,_hB=null,_hS=null;
function hU8(s){return Uint8Array.from(atob(s),c=>c.charCodeAt(0));}
function neckTransforms(fi,u){const A=HEAD.q[fi],B=HEAD.q[fi+1],q=new THREE.Quaternion(A[0],A[1],A[2],A[3]).slerp(new THREE.Quaternion(B[0],B[1],B[2],B[3]),u),I=new THREE.Quaternion(),Q=new THREE.Quaternion(),t=new THREE.Vector3(),T=[[1,0,0,0,0,1,0,0,0,0,1,0]];
 for(let k=0;k<HEAD.piv.length;k++){const p=new THREE.Vector3(...HEAD.piv[k]);t.add(p.clone().applyQuaternion(Q));Q.multiply(I.clone().slerp(q,HEAD.fr[k]));t.sub(p.applyQuaternion(Q));const r=[];quatToR(Q,r);T.push([r[0],r[1],r[2],t.x,r[3],r[4],r[5],t.y,r[6],r[7],r[8],t.z]);}return T;}
function neckWarp(list,P0,N0,P,N,round){for(let j=0;j<list.k.length;j++){const o=list.k[j]*3,l=list.l[j],i=Math.min(7,Math.floor(l)),f=l-i,a=_hT[i],b=_hT[i+1],x=P0[o],y=P0[o+1],z=P0[o+2],nx=N0[o],ny=N0[o+1],nz=N0[o+2];
  for(let d=0;d<3;d++){const e=d*4,m0=a[e]+(b[e]-a[e])*f,m1=a[e+1]+(b[e+1]-a[e+1])*f,m2=a[e+2]+(b[e+2]-a[e+2])*f;P[o+d]=m0*x+m1*y+m2*z+a[e+3]+(b[e+3]-a[e+3])*f;const n=m0*nx+m1*ny+m2*nz;N[o+d]=round?Math.max(-127,Math.min(127,Math.round(n))):n;}}}
function neckList(s,ok){const L=hU8(s),k=[],l=[];for(let i=0;i<L.length;i++)if(L[i]&&(!ok||ok(i))){k.push(i);l.push(L[i]/255*8);}return {k,l};}
function updateNeck(fi,u){if(!HEAD)return;_hT=neckTransforms(fi,u);
 if(NECKB){if(!_hB)_hB=neckList(HEAD.lb);const g=NECKB.geo.attributes;neckWarp(_hB,NECKB.P0,NECKB.N0,g.position.array,g.normal.array,false);g.position.needsUpdate=true;g.normal.needsUpdate=true;if(!NECKB.bs){NECKB.geo.computeBoundingSphere();NECKB.geo.boundingSphere.radius+=0.15;NECKB.bs=1;}}
 if(MSd){if(!_hS){const ti=MSd.bodies.indexOf('torso');_hS={A:neckList(HEAD.ls,i=>MSd.BA[i]===ti),B:neckList(HEAD.ls,i=>MSd.BB[i]===ti),PA:MSd.PA.slice(),PB:MSd.PB.slice(),NA:MSd.NA8.slice(),NB:MSd.NB8.slice()};}
  neckWarp(_hS.A,_hS.PA,_hS.NA,MSd.PA,MSd.NA8,true);neckWarp(_hS.B,_hS.PB,_hS.NB,MSd.PB,MSd.NB8,true);}}
""")
rep("}updateSkinMuscles();updateSkinAct(t);","}updateNeck(fi,u);updateSkinMuscles();updateSkinAct(t);")
P.write_text(h,encoding='utf-8'); print('v14 written',len(h))
