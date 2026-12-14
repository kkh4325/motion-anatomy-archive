"""Patch viewer v4 -> v5: trunk/arm skinned muscles + BodyParts3D torso/arm bones (muscles_skin.json), knee collision push-out
(collision.json), Korean muscle names, toggles. Each old string must occur exactly once."""
import re,sys
src=open('/home/user/gait-card/viewer/index_v4_backup.html',encoding='utf-8').read()
def rep(old,new,count=1):
    global src
    n=src.count(old); assert n==count,(n,old[:80]); src=src.replace(old,new)
# ---- data loading ----
rep("const [scene,motion,MM]=await Promise.all([fetch('scene.json').then(r=>r.json()),fetch('motion.json').then(r=>r.json()),fetch('muscles_mesh.json').then(r=>r.ok?r.json():null).catch(()=>null)]);",
    "const optJ=f=>fetch(f).then(r=>r.ok?r.json():null).catch(()=>null);\nconst [scene,motion,MM,MS,CO]=await Promise.all([fetch('scene.json').then(r=>r.json()),fetch('motion.json').then(r=>r.json()),optJ('muscles_mesh.json'),optJ('muscles_skin.json'),optJ('collision.json')]);")
# ---- Korean names ----
rep("const bodyNames=Object.keys(motion.bodies);const musNames=Object.keys(motion.muscles);",
    "const bodyNames=Object.keys(motion.bodies);const musNames=Object.keys(motion.muscles);\n"
    "const KO={addbrev:'단내전근',addlong:'장내전근',addmagDist:'대내전근(원위)',addmagIsch:'대내전근(좌골)',addmagMid:'대내전근(중간)',addmagProx:'대내전근(근위)',bflh:'대퇴이두근(장두)',bfsh:'대퇴이두근(단두)',edl:'장지신근',ehl:'장무지신근',fdl:'장지굴근',fhl:'장무지굴근',gaslat:'외측 비복근',gasmed:'내측 비복근',glmax1:'대둔근(상부)',glmax2:'대둔근(중부)',glmax3:'대둔근(하부)',glmed1:'중둔근(전부)',glmed2:'중둔근(중부)',glmed3:'중둔근(후부)',glmin1:'소둔근(전부)',glmin2:'소둔근(중부)',glmin3:'소둔근(후부)',grac:'박근',iliacus:'장골근',perbrev:'단비골근',perlong:'장비골근',piri:'이상근',psoas:'대요근',recfem:'대퇴직근',sart:'봉공근',semimem:'반막양근',semiten:'반건양근',soleus:'가자미근',tfl:'대퇴근막장근',tibant:'전경골근',tibpost:'후경골근',vasint:'중간광근',vaslat:'외측광근',vasmed:'내측광근'};\n"
    "function koName(n){const b=n.replace(/_[rl]$/,'');const s=n.endsWith('_l')?'왼쪽 ':n.endsWith('_r')?'오른쪽 ':'';return KO[b]?s+KO[b]:n;}")
# ---- BodyParts3D bones for torso + arms, after the model bone loop ----
rep("  const mesh=new THREE.Mesh(geo,boneMat);mesh.castShadow=true;mesh.receiveShadow=true;g.add(mesh);}}\n",
    "  const mesh=new THREE.Mesh(geo,boneMat);mesh.castShadow=true;mesh.receiveShadow=true;g.add(mesh);}}\n"
    "// BodyParts3D torso / arm bones (registered to this model) replace the coarse hat/arm geometry when available\n"
    "let bp3dBones=false;const modelUpper=[];\n"
    "if(MS&&MS.bones){try{const sb=Uint8Array.from(atob(MS.bin_base64),c=>c.charCodeAt(0)).buffer;MS._buf=sb;const O=MS.offsets;\n"
    " const bP=new Float32Array(sb,O.bP,MS.bonesNV*3),bN=new Int8Array(sb,O.bN,MS.bonesNV*3),bI=new Uint32Array(sb,O.bI,MS.bonesNIdx);\n"
    " for(const bn of MS.bones){const g=bodyGroups[bn.body];if(!g)continue;const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(bP.subarray(bn.vOff*3,(bn.vOff+bn.nV)*3),3));\n"
    "  const nn=new Float32Array(bn.nV*3);for(let i=0;i<bn.nV*3;i++)nn[i]=bN[bn.vOff*3+i]/127;geo.setAttribute('normal',new THREE.BufferAttribute(nn,3));\n"
    "  const idx=new Uint32Array(bn.nI);for(let i=0;i<bn.nI;i++)idx[i]=bI[bn.iOff+i]-bn.vOff;geo.setIndex(new THREE.BufferAttribute(idx,1));\n"
    "  g.children.forEach(c=>{if(!c.userData.bp3d){c.visible=false;modelUpper.push(c);}});const mesh=new THREE.Mesh(geo,boneMat);mesh.castShadow=true;mesh.receiveShadow=true;mesh.userData.bp3d=true;g.add(mesh);}\n"
    " bp3dBones=true;}catch(e){console.error('bp3d bones failed',e);}}\n")
# ---- collision data + skinned muscles, inserted before the line-style section ----
rep("// line style (thin cylinders) for comparison\n",
r"""// ---------- knee collision: signed-distance grids of femur / tibia / patella (body frames) ----------
let COd=null;if(CO&&MMd&&CO.nV===MMd.nV){try{const cb=Uint8Array.from(atob(CO.bin_base64),c=>c.charCodeAt(0)).buffer;delete CO.bin_base64;
 COd={bones:CO.bones.map(b=>({name:b.name,lo:b.lo,h:b.h,dims:b.dims,g:new Int16Array(cb,b.off,b.dims[0]*b.dims[1]*b.dims[2])})),CAND:new Uint8Array(cb,CO.candOff,CO.nV*2),DEP:new Float32Array(cb,CO.depOff,CO.nV*2),on:true,pushed:0};}catch(e){console.error('collision load failed',e);}}
const _sd=new Float64Array(4);
function sampleSDF(bn,x,y,z,grad){const R=_bR[bn.name],p=_bP[bn.name];if(!R)return false;const dx=x-p[0],dy=y-p[1],dz=z-p[2];
 const lx=R[0]*dx+R[3]*dy+R[6]*dz,ly=R[1]*dx+R[4]*dy+R[7]*dz,lz=R[2]*dx+R[5]*dy+R[8]*dz;const h=bn.h,D=bn.dims,gx=(lx-bn.lo[0])/h,gy=(ly-bn.lo[1])/h,gz=(lz-bn.lo[2])/h;
 if(gx<0||gy<0||gz<0||gx>=D[0]-1||gy>=D[1]-1||gz>=D[2]-1)return false;
 const i=Math.floor(gx),j=Math.floor(gy),k=Math.floor(gz),fx=gx-i,fy=gy-j,fz=gz-k,G=bn.g,sx=D[1]*D[2],sy=D[2],b=i*sx+j*sy+k;
 const c000=G[b],c001=G[b+1],c010=G[b+sy],c011=G[b+sy+1],c100=G[b+sx],c101=G[b+sx+1],c110=G[b+sx+sy],c111=G[b+sx+sy+1];
 const c00=c000+(c001-c000)*fz,c01=c010+(c011-c010)*fz,c10=c100+(c101-c100)*fz,c11=c110+(c111-c110)*fz,c0=c00+(c01-c00)*fy,c1=c10+(c11-c10)*fy;_sd[0]=(c0+(c1-c0)*fx)*1e-4;
 if(grad){let ddx=c1-c0,ddy=(c01-c00)*(1-fx)+(c11-c10)*fx,ddz=((c001-c000)*(1-fy)+(c011-c010)*fy)*(1-fx)+((c101-c100)*(1-fy)+(c111-c110)*fy)*fx;const gn=Math.hypot(ddx,ddy,ddz)||1;ddx/=gn;ddy/=gn;ddz/=gn;
  _sd[1]=R[0]*ddx+R[1]*ddy+R[2]*ddz;_sd[2]=R[3]*ddx+R[4]*ddy+R[5]*ddz;_sd[3]=R[6]*ddx+R[7]*ddy+R[8]*ddz;}return true;}
function measurePen(){if(!COd||!MMd)return null;let n=0,worst=0;const per={},mP=MMd.mPos;for(let k=0;k<MMd.nV;k++)for(let s=0;s<2;s++){const c=COd.CAND[k*2+s];if(c===255)continue;if(!sampleSDF(COd.bones[c],mP[k*3],mP[k*3+1],mP[k*3+2],false))continue;const pen=COd.DEP[k*2+s]-_sd[0];if(pen>0.001){n++;if(pen>worst)worst=pen;const L=MMd.LN[MMd.LID[k]].name+'>'+COd.bones[c].name;per[L]=(per[L]||0)+1;}}return {n,worst,per};}
// ---------- trunk / shoulder / arm muscles (BodyParts3D): two-body linear blend skinning ----------
let skinMesh=null,MSd=null;
if(MS&&MS.meshes&&MS.nV){try{const sb=MS._buf||Uint8Array.from(atob(MS.bin_base64),c=>c.charCodeAt(0)).buffer;const O=MS.offsets,nV=MS.nV;
 const PA=new Float32Array(sb,O.PA,nV*3),PB=new Float32Array(sb,O.PB,nV*3),NA8=new Int8Array(sb,O.NA,nV*3),NB8=new Int8Array(sb,O.NB,nV*3),WA=new Uint8Array(sb,O.WA,nV),BA=new Uint8Array(sb,O.BA,nV),BB=new Uint8Array(sb,O.BB,nV),IDX=new Uint32Array(sb,O.IDX,MS.nIdx);
 const sPos=new Float32Array(nV*3),sNor=new Float32Array(nV*3),sAct=new Float32Array(nV).fill(-1),sBelly=new Float32Array(nV).fill(1),sUv=new Float32Array(nV*2);
 for(let k=0;k<nV;k++){sUv[k*2]=(PA[k*3]+PA[k*3+2])*5;sUv[k*2+1]=PA[k*3+1]*5;}
 MS.meshes.forEach(me=>{if(me.tendon)for(let k=me.vOff;k<me.vOff+me.nV;k++)sBelly[k]=0;});
 const sGeo=new THREE.BufferGeometry();sGeo.setAttribute('position',new THREE.BufferAttribute(sPos,3));sGeo.setAttribute('normal',new THREE.BufferAttribute(sNor,3));sGeo.setAttribute('uv',new THREE.BufferAttribute(sUv,2));sGeo.setAttribute('aAct',new THREE.BufferAttribute(sAct,1));sGeo.setAttribute('aBelly',new THREE.BufferAttribute(sBelly,1));sGeo.setIndex(new THREE.BufferAttribute(IDX,1));
 ['position','normal'].forEach(n=>sGeo.attributes[n].setUsage(THREE.DynamicDrawUsage));
 skinMesh=new THREE.Mesh(sGeo,volMat);skinMesh.frustumCulled=false;skinMesh.castShadow=true;skinMesh.receiveShadow=true;sc.add(skinMesh);
 MSd={nV,PA,PB,NA8,NB8,WA,BA,BB,sPos,sNor,sGeo,bodies:MS.bodyNames,meshes:MS.meshes};delete MS.bin_base64;delete MS._buf;}catch(e){console.error('skin muscles failed',e);skinMesh=null;MSd=null;}}
function updateSkinMuscles(){if(!MSd||!skinMesh.visible)return;const {nV,PA,PB,NA8,NB8,WA,BA,BB,sPos,sNor,sGeo,bodies}=MSd;const RS=bodies.map(b=>_bR[b]),PS=bodies.map(b=>_bP[b]);
 for(let k=0;k<nV;k++){const o=k*3,wa=WA[k]/255,wb=1-wa,Ra=RS[BA[k]],pa=PS[BA[k]],Rb=RS[BB[k]],pb=PS[BB[k]];if(!Ra||!Rb)continue;
  const ax=PA[o],ay=PA[o+1],az=PA[o+2],bx=PB[o],by=PB[o+1],bz=PB[o+2];
  let x=wa*(Ra[0]*ax+Ra[1]*ay+Ra[2]*az+pa[0]),y=wa*(Ra[3]*ax+Ra[4]*ay+Ra[5]*az+pa[1]),z=wa*(Ra[6]*ax+Ra[7]*ay+Ra[8]*az+pa[2]);
  if(wb>0){x+=wb*(Rb[0]*bx+Rb[1]*by+Rb[2]*bz+pb[0]);y+=wb*(Rb[3]*bx+Rb[4]*by+Rb[5]*bz+pb[1]);z+=wb*(Rb[6]*bx+Rb[7]*by+Rb[8]*bz+pb[2]);}
  sPos[o]=x;sPos[o+1]=y<0.002?0.002:y;sPos[o+2]=z;const nax=NA8[o],nay=NA8[o+1],naz=NA8[o+2],nbx=NB8[o],nby=NB8[o+1],nbz=NB8[o+2];
  const nx=wa*(Ra[0]*nax+Ra[1]*nay+Ra[2]*naz)+wb*(Rb[0]*nbx+Rb[1]*nby+Rb[2]*nbz),ny=wa*(Ra[3]*nax+Ra[4]*nay+Ra[5]*naz)+wb*(Rb[3]*nbx+Rb[4]*nby+Rb[5]*nbz),nz=wa*(Ra[6]*nax+Ra[7]*nay+Ra[8]*naz)+wb*(Rb[6]*nbx+Rb[7]*nby+Rb[8]*nbz);
  const nn=Math.hypot(nx,ny,nz)||1;sNor[o]=nx/nn;sNor[o+1]=ny/nn;sNor[o+2]=nz/nn;}
 sGeo.attributes.position.needsUpdate=true;sGeo.attributes.normal.needsUpdate=true;}
// line style (thin cylinders) for comparison
""")
# ---- body R/p update factored out of updateMeshMuscles ----
rep("const _bR={},_bP={};\nfunction updateMeshMuscles(){if(!MMd)return;const {nV,VD,LID,LN,PI_,NI_,NL_,mPos,mNor,mAct,mGeo}=MMd;\n for(const b of bodyNames){const g=bodyGroups[b];if(!g)continue;_bR[b]=_bR[b]||new Float32Array(9);quatToR(g.quaternion,_bR[b]);_bP[b]=[g.position.x,g.position.y,g.position.z];}\n",
    "const _bR={},_bP={};\nfunction updateBodyRP(){for(const b of bodyNames){const g=bodyGroups[b];if(!g)continue;_bR[b]=_bR[b]||new Float32Array(9);quatToR(g.quaternion,_bR[b]);_bP[b]=[g.position.x,g.position.y,g.position.z];}}\n"
    "function updateMeshMuscles(){if(!MMd)return;const {nV,VD,LID,LN,PI_,NI_,NL_,mPos,mNor,mAct,mGeo}=MMd;const col=COd&&COd.on;\n")
# ---- push-out inside the vertex loop (before writing mPos) ----
rep("  mPos[k*3]=x;mPos[k*3+1]=y;mPos[k*3+2]=z;const nn=Math.hypot(nX,nY,nZ)||1;mNor[k*3]=nX/nn;mNor[k*3+1]=nY/nn;mNor[k*3+2]=nZ/nn;\n",
    "  if(col&&COd.CAND[k*2]!==255){for(let it=0;it<3;it++){let moved=false;for(let s=0;s<2;s++){const c=COd.CAND[k*2+s];if(c===255)continue;const dep=COd.DEP[k*2+s];if(!sampleSDF(COd.bones[c],x,y,z,false)||_sd[0]>=dep-1e-4)continue;sampleSDF(COd.bones[c],x,y,z,true);const amt=dep-_sd[0];x+=amt*_sd[1];y+=amt*_sd[2];z+=amt*_sd[3];const bw=Math.min(1,amt*120);nX+=bw*_sd[1];nY+=bw*_sd[2];nZ+=bw*_sd[3];moved=true;if(it===0)COd.pushed++;}if(!moved)break;}}\n"
    "  mPos[k*3]=x;mPos[k*3+1]=y;mPos[k*3+2]=z;const nn=Math.hypot(nX,nY,nZ)||1;mNor[k*3]=nX/nn;mNor[k*3+1]=nY/nn;mNor[k*3+2]=nZ/nn;\n")
# ---- setTime: body transforms, collision counter, skin update ----
rep(" if(musStyle==='mesh')updateMeshMuscles();\n",
    " updateBodyRP();if(musStyle==='mesh'){if(COd)COd.pushed=0;updateMeshMuscles();}updateSkinMuscles();\n")
# ---- style / toggles ----
rep("function applyStyle(){volMesh.visible=(musStyle==='vol'||musStyle==='mesh');if(meshMesh)meshMesh.visible=(musStyle==='mesh');lineGroup.visible=(musStyle==='line');}",
    "function applyStyle(){volMesh.visible=(musStyle==='vol'||musStyle==='mesh');if(meshMesh)meshMesh.visible=(musStyle==='mesh');lineGroup.visible=(musStyle==='line');if(skinMesh)skinMesh.visible=(musStyle==='vol'||musStyle==='mesh')&&document.getElementById('ckTrunk').checked;}\n"
    "document.getElementById('ckTrunk').onchange=()=>{applyStyle();setTime(tcur);};if(!MSd)document.getElementById('ckTrunk').parentElement.style.display='none';\n"
    "document.getElementById('ckCol').onchange=e=>{if(COd)COd.on=e.target.checked;setTime(tcur);};if(!COd)document.getElementById('ckCol').parentElement.style.display='none';")
rep('  <label class="ck" title="근육 두께 배율">두께 <input type="range" class="mini" id="thick" min="0.5" max="2" step="0.05" value="1"></label>\n',
    '  <label class="ck" title="근육 두께 배율">두께 <input type="range" class="mini" id="thick" min="0.5" max="2" step="0.05" value="1"></label>\n'
    '  <label class="ck" title="BodyParts3D 체간·어깨·팔 근육 (활성도 데이터 없음)"><input type="checkbox" id="ckTrunk" checked>체간·상지·발 근육</label>\n'
    '  <label class="ck" title="무릎 뼈(대퇴골·경골·슬개골) 안으로 들어간 근육 정점을 뼈 표면 밖으로 밀어냄"><input type="checkbox" id="ckCol" checked>뼈 관통 방지</label>\n')
# ---- hover ----
rep("function hover(e){const now=performance.now();if(now-hoverT<60)return;hoverT=now;if(!volMesh.visible&&!lineGroup.visible&&!(meshMesh&&meshMesh.visible)){tip.style.display='none';return;}",
    "function hover(e){const now=performance.now();if(now-hoverT<60)return;hoverT=now;if(!volMesh.visible&&!lineGroup.visible&&!(meshMesh&&meshMesh.visible)&&!(skinMesh&&skinMesh.visible)){tip.style.display='none';return;}")
rep(" let hit=null,mo=null;if(meshMesh&&meshMesh.visible){hit=ray.intersectObject(meshMesh,false)[0];if(hit)mo=MMd.LN[MMd.LID[hit.face.a]].mo;}\n",
    " let hit=null,mo=null,skinHit=(skinMesh&&skinMesh.visible)?ray.intersectObject(skinMesh,false)[0]:null;\n"
    " if(meshMesh&&meshMesh.visible){const h=ray.intersectObject(meshMesh,false)[0];if(h&&(!skinHit||h.distance<skinHit.distance)){hit=h;skinHit=null;mo=MMd.LN[MMd.LID[hit.face.a]].mo;}}\n"
    " if(skinHit){const v=skinHit.face.a,me=MSd.meshes.find(m=>v>=m.vOff&&v<m.vOff+m.nV);if(me){tip.style.display='block';tip.style.left=(e.clientX+12)+'px';tip.style.top=(e.clientY+12)+'px';tip.innerHTML=`<b>${(me.side==='l'?'왼쪽 ':me.side==='r'?'오른쪽 ':'')+me.ko}</b> <span style=\"opacity:.7\">${me.en}</span><br><span style=\"opacity:.8\">${me.tendon?'인대·건 (BodyParts3D) · 뼈 움직임을 따라감':'활성도 데이터 없음 · 모델에 이 근육이 없어 뼈 움직임만 따라감'}</span>`;return;}}\n")
rep("  tip.innerHTML=`<b>${mo.name}</b>`+(mo.act!=null?",
    "  tip.innerHTML=`<b>${koName(mo.name)}</b> <span style=\"opacity:.7\">${mo.name}</span>`+(mo.act!=null?")
# ---- top list with Korean names ----
rep('<div class="mrow"><span class="n">${m.name}</span>','<div class="mrow"><span class="n" title="${m.name}">${koName(m.name)}</span>')
rep(".mrow .n{width:76px;",".mrow .n{width:104px;")
# ---- texts ----
rep("근육 메시: BodyParts3D © DBCLS (CC BY-SA 2.1 JP) · OpenSim 근육 경로를 따라 변형","근육·몸통/팔 뼈 메시: BodyParts3D © DBCLS (CC BY-SA 2.1 JP) · 하지 근육은 OpenSim 경로를 따라 변형, 체간·상지 근육은 뼈 움직임을 따름")
rep("document.getElementById('subline').innerHTML=`자유 속도 보행 ${(stride/period).toFixed(2)} m/s · 근육 ${nM}개 ·",
    "document.getElementById('subline').innerHTML=`자유 속도 보행 ${(stride/period).toFixed(2)} m/s · 근육 ${nM}개${MSd?` + 체간·상지·발 ${MSd.meshes.filter(m=>!m.tendon).length}개`:''} ·")
rep("<span id=\"legendNote\">· 힘줄은 상아색</span></div>",
    "<span id=\"legendNote\">· 힘줄은 상아색</span> <span id=\"trunkNote\" style=\"display:none\">· 체간·상지·발 근육은 회갈색(활성도 데이터 없음)</span></div>")
rep("if(MM)document.getElementById('attrib').style.display='';","if(MM||MSd)document.getElementById('attrib').style.display='';if(MSd)document.getElementById('trunkNote').style.display='';")
rep("근육이 짧아지면 부피 일정 가정으로 굵어집니다. 흰 끈은",
    "근육이 짧아지면 부피 일정 가정으로 굵어집니다. 무릎 주변에서는 대퇴골·경골·슬개골의 부호 거리장(SDF)으로 매 프레임 뼈 안으로 들어간 정점을 뼈 표면까지 밀어내어 관통을 막습니다(휴식 자세에서 이미 뼈에 묻힌 깊이까지는 허용). 체간·어깨·팔·발의 근육과 모델에 없는 하지 구조(치골근·슬와근·족척근·장경인대·서혜인대·백선 등), 몸통·팔 뼈도 BodyParts3D 메시이며, 이 모델에는 해당 근육 경로가 없어 활성도 없이(회갈색, 인대·건은 상아색) 가장 가까운 두 뼈의 움직임을 거리 가중으로 따라갑니다. 흰 끈은")
rep('뼈 메시와 부피가 있는 입체 근육 80개를 BodyParts3D 실제 해부 메시로 보여주고(OpenSim 경로 감싸기를 따라 변형)',
    '뼈 메시와 하지 근육 80개를 BodyParts3D 실제 해부 메시로 보여주고(OpenSim 경로 감싸기를 따라 변형, 무릎 뼈 관통 방지), 체간·어깨·팔·발 근육 140여 개와 몸통·팔 뼈도 BodyParts3D 메시로 함께 표시하며')
rep("window.__viewer={setTime,setPlaying:v=>{playing=v;},musObjs,motion,scene};",
    "window.__viewer={setTime,setPlaying:v=>{playing=v;},musObjs,motion,scene,measurePen,setCam:o=>{Object.assign(sph,o.sph||{});if(o.off)followOff.set(o.off[0],o.off[1],o.off[2]);applyCam();},get COd(){return COd;},get MSd(){return MSd;},setStyle:s=>{musStyle=s;document.getElementById('musStyle').value=s;applyStyle();setTime(tcur);}};")
open('/home/user/gait-card/viewer/index.html','w',encoding='utf-8').write(src)
print('patched, bytes',len(src.encode()))
