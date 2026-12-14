import re
p='/home/user/gait-card/viewer/index.html'; s=open('/home/user/gait-card/viewer/index_v3_backup.html').read()
def rep(old,new,count=1):
    global s; n=s.count(old); assert n==count,('count',n,old[:70]); s=s.replace(old,new); print('ok',old[:60].replace('\n',' '))
rep("const [scene,motion]=await Promise.all([fetch('scene.json').then(r=>r.json()),fetch('motion.json').then(r=>r.json())]);",
    "const [scene,motion,MM]=await Promise.all([fetch('scene.json').then(r=>r.json()),fetch('motion.json').then(r=>r.json()),fetch('muscles_mesh.json').then(r=>r.ok?r.json():null).catch(()=>null)]);")
rep('<select id="musStyle" title="근육 표시"><option value="vol" selected>입체 근육</option><option value="line">선(경로)</option><option value="off">근육 숨김</option></select>',
    '<select id="musStyle" title="근육 표시"><option value="mesh">실제 근육 메시 (BodyParts3D)</option><option value="vol">입체 근육 (절차적)</option><option value="line">선(경로)</option><option value="off">근육 숨김</option></select>')
rep("let tcur=range[0],playing=true,speed=1,lastTs=null,src='cmc',musStyle='vol';","let tcur=range[0],playing=true,speed=1,lastTs=null,src='cmc',musStyle=MM?'mesh':'vol';")
rep("let thickScale=1;const _rad","let thickScale=1,cordMode=false;const _rad")
rep(" for(let i=0;i<=NA;i++){const s=S[i]/L;let w=0;if(s>sp&&s<1-sd){const uu=(s-sp)/bellyFrac;w=Math.pow(Math.sin(Math.PI*uu),PW);}let r=rt+(r0-rt)*w;if(i===0||i===NA)r*=0.35;R[i]=r;W[i]=w;}",
    " for(let i=0;i<=NA;i++){const s=S[i]/L;let w=0;if(s>sp&&s<1-sd){const uu=(s-sp)/bellyFrac;w=Math.pow(Math.sin(Math.PI*uu),PW);}let r=rt+(r0-rt)*w;if(cordMode){r=0.0028*thickScale;w=0;}if(i===0||i===NA)r*=0.35;R[i]=r;W[i]=w;}")
# mesh muscles block after volMesh creation
rep("const volMesh=new THREE.Mesh(volGeo,volMat);volMesh.frustumCulled=false;volMesh.castShadow=true;volMesh.receiveShadow=true;sc.add(volMesh);",
r"""const volMesh=new THREE.Mesh(volGeo,volMat);volMesh.frustumCulled=false;volMesh.castShadow=true;volMesh.receiveShadow=true;sc.add(volMesh);
// ---------- real muscle meshes (BodyParts3D) bound to the OpenSim paths ----------
const NS=NA+1;let meshMesh=null,MMd=null;
function lerp3(arr,i,f){const g=1-f,o=i*3,q=o+3;return [arr[o]*g+arr[q]*f,arr[o+1]*g+arr[q+1]*f,arr[o+2]*g+arr[q+2]*f];}
function quatToR(q,r){const x=q.x,y=q.y,z=q.z,w=q.w;r[0]=1-2*(y*y+z*z);r[1]=2*(x*y-z*w);r[2]=2*(x*z+y*w);r[3]=2*(x*y+z*w);r[4]=1-2*(x*x+z*z);r[5]=2*(y*z-x*w);r[6]=2*(x*z-y*w);r[7]=2*(y*z+x*w);r[8]=1-2*(x*x+y*y);}
if(MM){try{const mb=Uint8Array.from(atob(MM.bin_base64),c=>c.charCodeAt(0)).buffer;delete MM.bin_base64;
 const nV=MM.nV,VD=new Float32Array(mb,0,nV*12),LID=new Uint16Array(mb,MM.lineIdxOff,nV),IDX=new Uint32Array(mb,MM.idxOff,MM.nIdx);
 const LN=MM.lineNames.map(n=>{const L=MM.lines[n];const Ro=new THREE.Matrix3().set(...MM.restBodies[L.origin].R.flat()),Ri=new THREE.Matrix3().set(...MM.restBodies[L.insertion].R.flat());
  return {name:n,restL:L.restL,restT:L.restT.flat(),restN:L.restN.flat(),restB:L.restB.flat(),n0:L.n0_local,origin:L.origin,insertion:L.insertion,mo:musObjs.find(m=>m.name===n)||null,frames:new Float32Array(NS*12),ratio:1,Ro,Ri,po:MM.restBodies[L.origin].p,pi:MM.restBodies[L.insertion].p};});
 const PI_=new Float32Array(nV*3),NI_=new Float32Array(nV*3),NL_=new Float32Array(nV*3),mUv=new Float32Array(nV*2);
 const _v=new THREE.Vector3(),_n=new THREE.Vector3(),_t=new THREE.Vector3(),_RiT=new THREE.Matrix3();
 for(let k=0;k<nV;k++){const o=k*12,L=LN[LID[k]];const s=VD[o+3],uu=VD[o+4],ww=VD[o+5];
  _v.set(VD[o],VD[o+1],VD[o+2]).applyMatrix3(L.Ro).add(_t.set(L.po[0],L.po[1],L.po[2]));_n.set(VD[o+9],VD[o+10],VD[o+11]).applyMatrix3(L.Ro);
  _RiT.copy(L.Ri).transpose();_v.sub(_t.set(L.pi[0],L.pi[1],L.pi[2])).applyMatrix3(_RiT);PI_[k*3]=_v.x;PI_[k*3+1]=_v.y;PI_[k*3+2]=_v.z;
  _t.copy(_n).applyMatrix3(_RiT);NI_[k*3]=_t.x;NI_[k*3+1]=_t.y;NI_[k*3+2]=_t.z;
  const i=Math.min(NS-2,Math.floor(s*(NS-1))),f=s*(NS-1)-i;const T=lerp3(L.restT,i,f),N=lerp3(L.restN,i,f),B=lerp3(L.restB,i,f);
  NL_[k*3]=_n.x*N[0]+_n.y*N[1]+_n.z*N[2];NL_[k*3+1]=_n.x*B[0]+_n.y*B[1]+_n.z*B[2];NL_[k*3+2]=_n.x*T[0]+_n.y*T[1]+_n.z*T[2];
  mUv[k*2]=(Math.atan2(ww,uu)/(2*Math.PI)+0.5)*3;mUv[k*2+1]=s*2;}
 const mPos=new Float32Array(nV*3),mNor=new Float32Array(nV*3),mAct=new Float32Array(nV),mBelly=new Float32Array(nV);
 MM.meshes.forEach(me=>{for(let k=me.vOff;k<me.vOff+me.nV;k++)mBelly[k]=me.tendon?0:1;});
 const mGeo=new THREE.BufferGeometry();mGeo.setAttribute('position',new THREE.BufferAttribute(mPos,3));mGeo.setAttribute('normal',new THREE.BufferAttribute(mNor,3));mGeo.setAttribute('uv',new THREE.BufferAttribute(mUv,2));mGeo.setAttribute('aAct',new THREE.BufferAttribute(mAct,1));mGeo.setAttribute('aBelly',new THREE.BufferAttribute(mBelly,1));mGeo.setIndex(new THREE.BufferAttribute(IDX,1));
 ['position','normal','aAct'].forEach(n=>mGeo.attributes[n].setUsage(THREE.DynamicDrawUsage));
 meshMesh=new THREE.Mesh(mGeo,volMat);meshMesh.frustumCulled=false;meshMesh.castShadow=true;meshMesh.receiveShadow=true;sc.add(meshMesh);
 MMd={nV,VD,LID,LN,PI_,NI_,NL_,mPos,mNor,mAct,mGeo};}catch(e){console.error('muscle mesh load failed',e);meshMesh=null;MMd=null;}}
const _bR={},_bP={};
function updateMeshMuscles(){if(!MMd)return;const {nV,VD,LID,LN,PI_,NI_,NL_,mPos,mNor,mAct,mGeo}=MMd;
 for(const b of bodyNames){const g=bodyGroups[b];if(!g)continue;_bR[b]=_bR[b]||new Float32Array(9);quatToR(g.quaternion,_bR[b]);_bP[b]=[g.position.x,g.position.y,g.position.z];}
 for(const L of LN){const mo=L.mo;if(!mo)continue;const P=mo.P,F=L.frames,Ro=_bR[L.origin];let Lt=0;for(let i=1;i<NS;i++)Lt+=P[i].distanceTo(P[i-1]);L.ratio=Math.max(0.85,Math.min(1.2,Math.sqrt(L.restL/Math.max(1e-6,Lt))));
  for(let i=0;i<NS;i++){const a=i===0?P[0]:P[i-1],b=i===NS-1?P[NS-1]:P[i+1];let tx=b.x-a.x,ty=b.y-a.y,tz=b.z-a.z;const n=Math.hypot(tx,ty,tz)||1;F[i*12]=P[i].x;F[i*12+1]=P[i].y;F[i*12+2]=P[i].z;F[i*12+3]=tx/n;F[i*12+4]=ty/n;F[i*12+5]=tz/n;}
  let nx=Ro[0]*L.n0[0]+Ro[1]*L.n0[1]+Ro[2]*L.n0[2],ny=Ro[3]*L.n0[0]+Ro[4]*L.n0[1]+Ro[5]*L.n0[2],nz=Ro[6]*L.n0[0]+Ro[7]*L.n0[1]+Ro[8]*L.n0[2];
  for(let i=0;i<NS;i++){const tx=F[i*12+3],ty=F[i*12+4],tz=F[i*12+5];const d=tx*nx+ty*ny+tz*nz;nx-=tx*d;ny-=ty*d;nz-=tz*d;let n=Math.hypot(nx,ny,nz);if(n<1e-6){nx=-tz;ny=0;nz=tx;n=Math.hypot(nx,ny,nz)||1;}nx/=n;ny/=n;nz/=n;
   F[i*12+6]=nx;F[i*12+7]=ny;F[i*12+8]=nz;F[i*12+9]=ty*nz-tz*ny;F[i*12+10]=tz*nx-tx*nz;F[i*12+11]=tx*ny-ty*nx;}}
 for(let k=0;k<nV;k++){const o=k*12,L=LN[LID[k]];const F=L.frames;const s=VD[o+3],u=VD[o+4]*L.ratio,w=VD[o+5]*L.ratio,ax=VD[o+6],wo=VD[o+7],wi=VD[o+8],wp=1-wo-wi;
  const i=Math.min(NS-2,Math.floor(s*(NS-1))),f=s*(NS-1)-i,g=1-f,o0=i*12,o1=o0+12;let x=0,y=0,z=0,nX=0,nY=0,nZ=0;
  if(wp>0){const cx=F[o0]*g+F[o1]*f,cy=F[o0+1]*g+F[o1+1]*f,cz=F[o0+2]*g+F[o1+2]*f,tx=F[o0+3]*g+F[o1+3]*f,ty=F[o0+4]*g+F[o1+4]*f,tz=F[o0+5]*g+F[o1+5]*f,Nx=F[o0+6]*g+F[o1+6]*f,Ny=F[o0+7]*g+F[o1+7]*f,Nz=F[o0+8]*g+F[o1+8]*f,Bx=F[o0+9]*g+F[o1+9]*f,By=F[o0+10]*g+F[o1+10]*f,Bz=F[o0+11]*g+F[o1+11]*f;
   x+=wp*(cx+u*Nx+w*Bx+ax*tx);y+=wp*(cy+u*Ny+w*By+ax*ty);z+=wp*(cz+u*Nz+w*Bz+ax*tz);const nu=NL_[k*3],nw=NL_[k*3+1],nt=NL_[k*3+2];nX+=wp*(nu*Nx+nw*Bx+nt*tx);nY+=wp*(nu*Ny+nw*By+nt*ty);nZ+=wp*(nu*Nz+nw*Bz+nt*tz);}
  if(wo>0){const R=_bR[L.origin],p=_bP[L.origin],px=VD[o],py=VD[o+1],pz=VD[o+2],qx=VD[o+9],qy=VD[o+10],qz=VD[o+11];x+=wo*(R[0]*px+R[1]*py+R[2]*pz+p[0]);y+=wo*(R[3]*px+R[4]*py+R[5]*pz+p[1]);z+=wo*(R[6]*px+R[7]*py+R[8]*pz+p[2]);nX+=wo*(R[0]*qx+R[1]*qy+R[2]*qz);nY+=wo*(R[3]*qx+R[4]*qy+R[5]*qz);nZ+=wo*(R[6]*qx+R[7]*qy+R[8]*qz);}
  if(wi>0){const R=_bR[L.insertion],p=_bP[L.insertion],px=PI_[k*3],py=PI_[k*3+1],pz=PI_[k*3+2],qx=NI_[k*3],qy=NI_[k*3+1],qz=NI_[k*3+2];x+=wi*(R[0]*px+R[1]*py+R[2]*pz+p[0]);y+=wi*(R[3]*px+R[4]*py+R[5]*pz+p[1]);z+=wi*(R[6]*px+R[7]*py+R[8]*pz+p[2]);nX+=wi*(R[0]*qx+R[1]*qy+R[2]*qz);nY+=wi*(R[3]*qx+R[4]*qy+R[5]*qz);nZ+=wi*(R[6]*qx+R[7]*qy+R[8]*qz);}
  mPos[k*3]=x;mPos[k*3+1]=y;mPos[k*3+2]=z;const nn=Math.hypot(nX,nY,nZ)||1;mNor[k*3]=nX/nn;mNor[k*3+1]=nY/nn;mNor[k*3+2]=nZ/nn;
  const av=L.mo?L.mo.disp:null;mAct[k]=av==null?-1:av;}
 mGeo.attributes.position.needsUpdate=true;mGeo.attributes.normal.needsUpdate=true;mGeo.attributes.aAct.needsUpdate=true;}""")
# setTime integration
rep("  if(musStyle==='vol')updateTube(mo,fi,u);else if(musStyle==='line'){updateTube(mo,fi,u);updateLine(mo,lineSegs[mo.idx]);}}\n if(musStyle==='vol'){volGeo.attributes.position.needsUpdate=true;volGeo.attributes.normal.needsUpdate=true;volGeo.attributes.aBelly.needsUpdate=true;volGeo.attributes.aAct.needsUpdate=true;}",
    "  if(musStyle==='vol'||musStyle==='mesh')updateTube(mo,fi,u);else if(musStyle==='line'){updateTube(mo,fi,u);updateLine(mo,lineSegs[mo.idx]);}}\n if(musStyle==='vol'||musStyle==='mesh'){volGeo.attributes.position.needsUpdate=true;volGeo.attributes.normal.needsUpdate=true;volGeo.attributes.aBelly.needsUpdate=true;volGeo.attributes.aAct.needsUpdate=true;}\n if(musStyle==='mesh')updateMeshMuscles();")
rep(" for(const mo of musObjs){const a=motion.activation[mo.name];"," cordMode=(musStyle==='mesh');\n for(const mo of musObjs){const a=motion.activation[mo.name];")
rep("document.getElementById('musStyle').onchange=e=>{musStyle=e.target.value;volMesh.visible=musStyle==='vol';lineGroup.visible=musStyle==='line';setTime(tcur);};",
    "function applyStyle(){volMesh.visible=(musStyle==='vol'||musStyle==='mesh');if(meshMesh)meshMesh.visible=(musStyle==='mesh');lineGroup.visible=(musStyle==='line');}\ndocument.getElementById('musStyle').onchange=e=>{musStyle=e.target.value;applyStyle();setTime(tcur);};\nif(!MM)document.getElementById('musStyle').querySelector('[value=mesh]').disabled=true;document.getElementById('musStyle').value=musStyle;applyStyle();")
# hover
rep(" const hit=volMesh.visible?ray.intersectObject(volMesh,false)[0]:ray.intersectObjects(lineGroup.children,false)[0];\n if(hit){const mo=volMesh.visible?musObjs[Math.floor(hit.face.a/VPM)]:musObjs[hit.object.userData.m];",
    " let hit=null,mo=null;if(meshMesh&&meshMesh.visible){hit=ray.intersectObject(meshMesh,false)[0];if(hit)mo=MMd.LN[MMd.LID[hit.face.a]].mo;}\n if(!hit&&volMesh.visible){hit=ray.intersectObject(volMesh,false)[0];if(hit)mo=musObjs[Math.floor(hit.face.a/VPM)];}\n if(!hit&&lineGroup.visible){hit=ray.intersectObjects(lineGroup.children,false)[0];if(hit)mo=musObjs[hit.object.userData.m];}\n if(hit&&mo){")
rep("hoverT=now;if(!volMesh.visible&&!lineGroup.visible){tip.style.display='none';return;}","hoverT=now;if(!volMesh.visible&&!lineGroup.visible&&!(meshMesh&&meshMesh.visible)){tip.style.display='none';return;}")
# attribution + explanation
rep('<div class="legendbar">근육 색 = ','<div class="legendbar" id="attrib" style="display:none">근육 메시: BodyParts3D © DBCLS (CC BY-SA 2.1 JP) · OpenSim 근육 경로를 따라 변형</div>\n <div class="legendbar">근육 색 = ')
rep("document.getElementById('status').textContent=","if(MM)document.getElementById('attrib').style.display='';\ndocument.getElementById('status').textContent=")
rep("입체 근육은 그 경로를 따라 만든 방추형 튜브로,","근육 표면은 BodyParts3D(DBCLS, CC BY-SA 2.1 JP)의 실제 해부 메시를 뼈별 상사변환(ICP)으로 이 모델의 뼈대에 맞춘 뒤, 각 정점을 OpenSim 근육 경로의 국소 좌표(경로 위치·반경 방향 오프셋)로 묶어 매 프레임 경로를 따라 휘고, 양끝은 기시·정지 뼈에 고정되도록 변형합니다. 근육이 짧아지면 부피 일정 가정으로 굵어집니다. 흰 끈은 OpenSim 경로(힘줄 구간 포함). '입체 근육 (절차적)' 모드는 그 경로를 따라 만든 방추형 튜브로,")
rep('근육 80개(근육 힘 파라미터로 굵기 결정, 경로 감싸기 반영)를 보여주고','근육 80개를 BodyParts3D 실제 해부 메시로 보여주고(OpenSim 경로 감싸기를 따라 변형)')
open(p,'w').write(s); print('written',len(s))
