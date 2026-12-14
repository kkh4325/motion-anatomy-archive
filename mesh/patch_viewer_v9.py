# -*- coding: utf-8 -*-
"""v9: per-muscle picker + layer peeling.
- Every muscle mesh (80 OpenSim leg muscles collapsed to 32 anatomical meshes per side incl. Achilles, 145 BodyParts3D trunk/arm/foot
  meshes) gets a depth class 1 superficial / 2 intermediate / 3 deep (textbook layering, approximate).
- Peel control (0 all / 1 strip superficial / 2 strip to deep) and a picker panel (search, region chips, 'show only picked' /
  'hide picked', side filter, click-to-pick in the 3D view). Hidden muscles are collapsed to a point (no draw, no shadow, no hover);
  optional 'ghost' renders stripped muscles with a 30 % screen-door dither (also in the shadow pass) so deep muscles are seen through.
- Deep-link tokens: L1 / L2, ghost, iso.<key>.<key>…, hide.<key>… ; hover tooltips show the layer; top-muscle list ignores hidden ones.
Backs up v8 to viewer/index_v8_backup.html. Walking/running/stairs viewers are regenerated from this template by trunk/merge_motion.py."""
import pathlib,shutil
V=pathlib.Path('/home/user/gait-card/viewer'); P=V/'index.html'; B=V/'index_v8_backup.html'
if not B.exists(): shutil.copy(P,B)
h=B.read_text(encoding='utf-8')
def rep(old,new,n=1):
    global h
    c=h.count(old); assert c==n,(c,old[:100]); h=h.replace(old,new)
# ---------------- CSS
rep("#linkbox input{width:100%;font:inherit;padding:6px 8px;border:1px solid var(--line);border-radius:6px;margin:8px 0}\n",
"#linkbox input{width:100%;font:inherit;padding:6px 8px;border:1px solid var(--line);border-radius:6px;margin:8px 0}\n"
"/* v9: muscle picker / layer peeling */\n"
"#pick{left:12px;bottom:150px;width:350px;max-height:min(56vh,calc(100% - 320px));overflow:auto;display:none;font-size:12px;z-index:6}\n"
"#pick .pkhead{display:flex;align-items:center;gap:6px;margin-bottom:4px}#pick .pkhead b{flex:1;font-size:13px}\n"
"#pick .pkrow{display:flex;flex-wrap:wrap;gap:4px;align-items:center;margin:4px 0;color:var(--text2)}\n"
"#pick .pkrow button,#pick select{font-size:11px;padding:3px 8px;border-radius:999px}\n"
"#pick .chips{display:flex;flex-wrap:wrap;gap:3px}#pick h4{font-size:11px;margin:8px 0 3px;color:var(--text2);text-transform:none;letter-spacing:0}\n"
"#pick .chip{font-size:11px;padding:3px 8px;border-radius:999px;background:#f4f6f9}#pick .chip.on{background:#a63a1e;color:#fff;border-color:#a63a1e}\n"
"#pick .chip i{font-style:normal;opacity:.65;margin-left:4px;font-size:10px}#pick .chip.d2 i{color:#1f6fd0}#pick .chip.d3 i{color:#7a2fb0}#pick .chip.on i{color:#fff}\n"
"#pick input[type=text]{width:100%;font:inherit;padding:4px 7px;border:1px solid var(--line);border-radius:6px;margin:4px 0}\n"
"#pick .pksum{font-size:11px;color:var(--text2);margin:4px 0;line-height:1.4}#pick .pkfoot{font-size:10.5px;color:var(--text2);margin-top:8px;line-height:1.4}\n"
"[data-peel].on,[data-pmode].on{background:var(--accent);color:#fff;border-color:var(--accent)}\n"
"body.simple #pick{font-size:14px}body.simple #pick .chip{font-size:13px;padding:5px 10px}body.simple #pick .pkrow button{font-size:13px;padding:5px 10px}\n"
"@media (max-width:760px){#pick{right:12px;width:auto;max-height:44vh;bottom:120px}}\n")
# ---------------- HTML: button + panel
rep('<button id="linkBtn" title="지금 보고 있는 순간·근육군·시점으로 바로 열리는 링크를 복사">링크 복사</button>',
    '<button id="linkBtn" title="지금 보고 있는 순간·근육군·시점으로 바로 열리는 링크를 복사">링크 복사</button>\n'
    '  <button id="pickBtn" title="특정 근육만 보거나 겉 근육을 벗겨 깊은 근육을 봅니다">근육 고르기·벗기기</button>')
rep('<div id="toast"></div>',
'''<div id="pick" class="panel">
 <div class="pkhead"><b>근육 고르기 · 겉층 벗기기</b><button id="pickClose">닫기</button></div>
 <div class="pkrow">벗기기: <button data-peel="0" class="on">모두 표시</button><button data-peel="1">겉층 벗김</button><button data-peel="2">중간층까지 벗김</button> <label class="ck" title="벗기거나 숨긴 근육을 지우지 않고 점묘 반투명으로 남깁니다"><input type="checkbox" id="ckGhost">벗긴 근육 반투명</label></div>
 <div class="pkrow">고른 근육: <button data-pmode="iso">고른 것만 보기</button><button data-pmode="hide">고른 것 숨기기</button><button id="pickClear">선택 지우기</button><select id="pickSide" title="목록에서 근육을 누를 때 적용할 쪽"><option value="both">양쪽</option><option value="r">오른쪽만</option><option value="l">왼쪽만</option></select></div>
 <div class="pksum" id="pickSum"></div>
 <input type="text" id="pickSearch" placeholder="근육 이름 검색 (한글·영문·OpenSim 이름)">
 <div id="pickList"></div>
 <div class="pkfoot">3D 화면에서 근육을 클릭해도 고를 수 있습니다(드래그는 회전). 층 표시 겉·중·깊은 해부학 교과서의 일반적인 층 구분을 따른 근사치이며, 벗기기는 근육을 지우는 것이지 절개 단면을 보여 주는 것은 아닙니다. 체간·팔·발 근육은 활성도 자료가 없어 모양만 따라 움직입니다.</div>
</div>
<div id="toast"></div>''')
rep('근육군 강조(엉덩이 펴기·골반 옆 잡기·무릎 펴기·종아리 등 13군), 보행의 핵심 순간 버튼 6개,',
    '근육군 강조(엉덩이 펴기·골반 옆 잡기·무릎 펴기·종아리 등 13군), 근육 하나하나 고르기와 겉층·중간층 벗기기(가자미근·후경골근·소둔근·다열근 같은 깊은 근육 보기, 반투명 점묘 모드), 보행의 핵심 순간 버튼 6개,')
# ---------------- JS: names
rep("function koName(n){const b=n.replace(/_[rl]$/,'');const s=n.endsWith('_l')?'왼쪽 ':n.endsWith('_r')?'오른쪽 ':'';return KO[b]?s+KO[b]:n;}",
    "function koName(n){const b=n.replace(/_[rl]$/,'');const s=n.endsWith('_l')?'왼쪽 ':n.endsWith('_r')?'오른쪽 ':'';return KO[b]?s+KO[b]:n;}\n"
    "Object.assign(KO,{addmag:'대내전근',glmax:'대둔근',glmed:'중둔근',glmin:'소둔근',achilles:'아킬레스건'});")
# ---------------- vol geometry: ghost attribute
rep("const vHi=new Float32Array(nM*VPM).fill(1);volGeo.setAttribute('aHi',new THREE.BufferAttribute(vHi,1));",
    "const vHi=new Float32Array(nM*VPM).fill(1);volGeo.setAttribute('aHi',new THREE.BufferAttribute(vHi,1));const vGh=new Float32Array(nM*VPM);volGeo.setAttribute('aGh',new THREE.BufferAttribute(vGh,1));")
# ---------------- shader: ghost dither (screen-door) + desaturation
rep("attribute float aAct;attribute float aBelly;attribute float aHi;varying float vAct;varying float vBelly;varying float vHi;\\n#include <common>",
    "attribute float aAct;attribute float aBelly;attribute float aHi;attribute float aGh;varying float vAct;varying float vBelly;varying float vHi;varying float vGh;\\n#include <common>")
rep("'#include <begin_vertex>\\nvAct=aAct;vBelly=aBelly;vHi=aHi;'","'#include <begin_vertex>\\nvAct=aAct;vBelly=aBelly;vHi=aHi;vGh=aGh;'")
rep("'uniform float uMode;varying float vAct;varying float vBelly;varying float vHi;\\n#include <common>'",
    "'uniform float uMode;varying float vAct;varying float vBelly;varying float vHi;varying float vGh;\\nfloat bayer2(vec2 a){a=floor(a);return fract(dot(a,vec2(0.5,a.y*0.75)));}\\nfloat bayer4(vec2 a){return bayer2(0.5*a)*0.25+bayer2(a);}\\n#include <common>'")
rep("`float a=clamp(vAct,0.0,1.0);float ae=pow(a,0.7);","`if(vGh>0.5&&bayer4(gl_FragCoord.xy)>0.30)discard;float a=clamp(vAct,0.0,1.0);float ae=pow(a,0.7);")
rep("  col=mix(vec3(0.70,0.64,0.62),col,clamp(vHi,0.0,1.0));","  col=mix(vec3(0.70,0.64,0.62),col,clamp(vHi,0.0,1.0));if(vGh>0.5)col=mix(col,vec3(0.80,0.76,0.74),0.45);")
rep("volMat.customProgramCacheKey=()=>'muscleVol3';","volMat.customProgramCacheKey=()=>'muscleVol4';")
# shadow pass: same dither so ghosts cast light shadows and hidden (collapsed) muscles none
rep("const volMesh=new THREE.Mesh(volGeo,volMat);volMesh.frustumCulled=false;volMesh.castShadow=true;volMesh.receiveShadow=true;sc.add(volMesh);",
    "const volMesh=new THREE.Mesh(volGeo,volMat);volMesh.frustumCulled=false;volMesh.castShadow=true;volMesh.receiveShadow=true;sc.add(volMesh);\n"
    "const ghDepth=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking});ghDepth.onBeforeCompile=sh=>{sh.vertexShader=sh.vertexShader.replace('#include <common>','attribute float aGh;varying float vGh;\\n#include <common>').replace('#include <begin_vertex>','#include <begin_vertex>\\nvGh=aGh;');\n"
    " sh.fragmentShader=sh.fragmentShader.replace('#include <common>','varying float vGh;\\nfloat bayer2(vec2 a){a=floor(a);return fract(dot(a,vec2(0.5,a.y*0.75)));}\\nfloat bayer4(vec2 a){return bayer2(0.5*a)*0.25+bayer2(a);}\\n#include <common>').replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\\nif(vGh>0.5&&bayer4(gl_FragCoord.xy)>0.30)discard;');};ghDepth.customProgramCacheKey=()=>'ghDepth1';volMesh.customDepthMaterial=ghDepth;")
# ---------------- leg mesh: vis/ghost arrays
rep("const mPos=new Float32Array(nV*3),mNor=new Float32Array(nV*3),mAct=new Float32Array(nV),mBelly=new Float32Array(nV),mHi=new Float32Array(nV).fill(1);",
    "const mPos=new Float32Array(nV*3),mNor=new Float32Array(nV*3),mAct=new Float32Array(nV),mBelly=new Float32Array(nV),mHi=new Float32Array(nV).fill(1);const mGh=new Float32Array(nV),mVis=new Uint8Array(nV).fill(1);")
rep("mGeo.setAttribute('aHi',new THREE.BufferAttribute(mHi,1));mGeo.setIndex(new THREE.BufferAttribute(IDX,1));",
    "mGeo.setAttribute('aHi',new THREE.BufferAttribute(mHi,1));mGeo.setAttribute('aGh',new THREE.BufferAttribute(mGh,1));mGeo.setIndex(new THREE.BufferAttribute(IDX,1));")
rep("meshMesh=new THREE.Mesh(mGeo,volMat);meshMesh.frustumCulled=false;meshMesh.castShadow=true;meshMesh.receiveShadow=true;sc.add(meshMesh);",
    "meshMesh=new THREE.Mesh(mGeo,volMat);meshMesh.frustumCulled=false;meshMesh.castShadow=true;meshMesh.receiveShadow=true;meshMesh.customDepthMaterial=ghDepth;sc.add(meshMesh);")
rep("MMd={nV,VD,LID,LN,PI_,NI_,NL_,mPos,mNor,mAct,mGeo,mHi};","MMd={nV,VD,LID,LN,PI_,NI_,NL_,mPos,mNor,mAct,mGeo,mHi,mGh,mVis,meshes:MM.meshes};")
rep(" for(let k=0;k<nV;k++){const o=k*12,L=LN[LID[k]];const F=L.frames;const s=VD[o+3],u=VD[o+4]*L.ratio,",
    " for(let k=0;k<nV;k++){if(MMd.mVis[k]===0){mPos[k*3]=0;mPos[k*3+1]=-9;mPos[k*3+2]=0;continue;}const o=k*12,L=LN[LID[k]];const F=L.frames;const s=VD[o+3],u=VD[o+4]*L.ratio,")
# ---------------- skin mesh: vis/ghost arrays
rep("const sPos=new Float32Array(nV*3),sNor=new Float32Array(nV*3),sAct=new Float32Array(nV).fill(-1),sBelly=new Float32Array(nV).fill(1),sUv=new Float32Array(nV*2),sHi=new Float32Array(nV).fill(1);",
    "const sPos=new Float32Array(nV*3),sNor=new Float32Array(nV*3),sAct=new Float32Array(nV).fill(-1),sBelly=new Float32Array(nV).fill(1),sUv=new Float32Array(nV*2),sHi=new Float32Array(nV).fill(1);const sGh=new Float32Array(nV),sVis=new Uint8Array(nV).fill(1);")
rep("sGeo.setAttribute('aHi',new THREE.BufferAttribute(sHi,1));sGeo.setIndex(new THREE.BufferAttribute(IDX,1));",
    "sGeo.setAttribute('aHi',new THREE.BufferAttribute(sHi,1));sGeo.setAttribute('aGh',new THREE.BufferAttribute(sGh,1));sGeo.setIndex(new THREE.BufferAttribute(IDX,1));")
rep("skinMesh=new THREE.Mesh(sGeo,volMat);skinMesh.frustumCulled=false;skinMesh.castShadow=true;skinMesh.receiveShadow=true;sc.add(skinMesh);",
    "skinMesh=new THREE.Mesh(sGeo,volMat);skinMesh.frustumCulled=false;skinMesh.castShadow=true;skinMesh.receiveShadow=true;skinMesh.customDepthMaterial=ghDepth;sc.add(skinMesh);")
rep("MSd={nV,PA,PB,NA8,NB8,WA,BA,BB,sPos,sNor,sGeo,sHi,sAct,bodies:MS.bodyNames,meshes:MS.meshes};","MSd={nV,PA,PB,NA8,NB8,WA,BA,BB,sPos,sNor,sGeo,sHi,sAct,sGh,sVis,bodies:MS.bodyNames,meshes:MS.meshes};")
rep(" for(let k=0;k<nV;k++){const o=k*3,wa=WA[k]/255,wb=1-wa,Ra=RS[BA[k]],pa=PS[BA[k]],Rb=RS[BB[k]],pb=PS[BB[k]];if(!Ra||!Rb)continue;",
    " for(let k=0;k<nV;k++){if(MSd.sVis[k]===0){sPos[k*3]=0;sPos[k*3+1]=-9;sPos[k*3+2]=0;continue;}const o=k*3,wa=WA[k]/255,wb=1-wa,Ra=RS[BA[k]],pa=PS[BA[k]],Rb=RS[BB[k]],pb=PS[BB[k]];if(!Ra||!Rb)continue;")
# ---------------- procedural tubes + lines
rep("   vBelly[k]=W[i];vAct[k]=mo.disp==null?-1:mo.disp;}}}",
    "   vBelly[k]=W[i];vAct[k]=mo.disp==null?-1:mo.disp;}}\n if(mo.vis===0){for(let k=base;k<base+VPM;k++){vPos[k*3]=0;vPos[k*3+1]=-9;vPos[k*3+2]=0;}}}")
rep(" if(mo.hi===false)ls.mat.color.setHex(0xd9d4d0);else if(mo.disp==null)ls.mat.color.setHex(0x9a8a88);",
    " const lv=mo.vis!==0;for(const s of ls.segs)s.visible=lv;ls.mat.transparent=mo.vis===2;ls.mat.opacity=mo.vis===2?0.3:1;\n if(mo.hi===false)ls.mat.color.setHex(0xd9d4d0);else if(mo.disp==null)ls.mat.color.setHex(0x9a8a88);")
# ---------------- hover: skip ghosts, show layer
rep("skinHit=(skinMesh&&skinMesh.visible)?ray.intersectObject(skinMesh,false)[0]:null;","skinHit=(skinMesh&&skinMesh.visible)?ray.intersectObject(skinMesh,false).find(x=>MSd.sGh[x.face.a]<0.5):null;")
rep("if(meshMesh&&meshMesh.visible){const h=ray.intersectObject(meshMesh,false)[0];if(h&&(!skinHit||h.distance<skinHit.distance))","if(meshMesh&&meshMesh.visible){const h=ray.intersectObject(meshMesh,false).find(x=>MMd.mGh[x.face.a]<0.5);if(h&&(!skinHit||h.distance<skinHit.distance))")
rep("if(!hit&&volMesh.visible){hit=ray.intersectObject(volMesh,false)[0];","if(!hit&&volMesh.visible){hit=ray.intersectObject(volMesh,false).find(x=>vGh[x.face.a]<0.5);")
rep("tip.innerHTML=simple?`<b>${(me.side==='l'?'왼쪽 ':me.side==='r'?'오른쪽 ':'')+me.ko}</b><br>","tip.innerHTML=simple?`<b>${(me.side==='l'?'왼쪽 ':me.side==='r'?'오른쪽 ':'')+me.ko}</b> <span style=\"opacity:.7\">· ${layerKo(me.name)}</span><br>")
rep("`<b>${(me.side==='l'?'왼쪽 ':me.side==='r'?'오른쪽 ':'')+me.ko}</b> <span style=\"opacity:.7\">${me.en}</span><br>","`<b>${(me.side==='l'?'왼쪽 ':me.side==='r'?'오른쪽 ':'')+me.ko}</b> <span style=\"opacity:.7\">${me.en} · ${layerKo(me.name)}</span><br>")
rep("tip.innerHTML=simple?`<b>${koName(mo.name)}</b>`+(mo.disp!=null","tip.innerHTML=simple?`<b>${koName(mo.name)}</b> <span style=\"opacity:.7\">· ${layerKo(mo.key)}</span>`+(mo.disp!=null")
rep("`<b>${koName(mo.name)}</b> <span style=\"opacity:.7\">${mo.name}</span>`+(mo.act!=null","`<b>${koName(mo.name)}</b> <span style=\"opacity:.7\">${mo.name} · ${layerKo(mo.key)}</span>`+(mo.act!=null")
# ---------------- click to pick
rep("canvas.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,b:e.button,sh:e.shiftKey};canvas.setPointerCapture(e.pointerId);});",
    "canvas.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY,t0:performance.now(),b:e.button,sh:e.shiftKey};canvas.setPointerCapture(e.pointerId);});")
rep("canvas.addEventListener('pointerup',()=>drag=null);","canvas.addEventListener('pointerup',e=>{const d=drag;drag=null;if(d&&d.b===0&&!d.sh&&Math.hypot(e.clientX-d.x0,e.clientY-d.y0)<6&&performance.now()-d.t0<1500)clickPick(e);});")
# ---------------- side panel: ignore hidden
rep("let vals=musObjs.filter(m=>m.disp!=null).map(m=>({name:m.name,disp:m.disp}));","let vals=musObjs.filter(m=>m.disp!=null&&m.vis!==0).map(m=>({name:m.name,disp:m.disp}));")
rep("const a=SKA[me.name];if(!a||SKN[me.name])continue;","const a=SKA[me.name];if(!a||SKN[me.name]||me._vis===0)continue;")
# ---------------- teach panel summary
rep(" document.getElementById('tMus').innerHTML=mus;}"," const ps=pickSummary();if(ps)mus+=(mus?'<br>':'')+'<b>보기 설정</b> '+ps;document.getElementById('tMus').innerHTML=mus;}")
# ---------------- tokens
rep("else if((m=seg.match(/^src(cmc|emg|so|none)$/)))st.src=m[1];else if((m=seg.match(/^st(mesh|vol|line|off)$/)))st.style=m[1];}}",
    "else if((m=seg.match(/^src(cmc|emg|so|none)$/)))st.src=m[1];else if((m=seg.match(/^st(mesh|vol|line|off)$/)))st.style=m[1];\n"
    "  else if((m=seg.match(/^L([12])$/)))st.peel=m[1];else if((m=seg.match(/^(iso|hide)\\.([a-z0-9_.]+)$/))){st.pmode=m[1];st.pick=m[2].split('.');}}}")
# 'ghost' must be matched before the group token regex ^g([a-z]+)$ (which would otherwise read it as group 'host')
rep("else if(seg==='nobone')st.bone='0';else if(seg==='nogrf')st.grf='0';","else if(seg==='nobone')st.bone='0';else if(seg==='nogrf')st.grf='0';else if(seg==='ghost')st.ghost='1';")
rep("if(document.getElementById('loop').value==='all')s.push('all');return s.join('-');}",
    "if(document.getElementById('loop').value==='all')s.push('all');if(peel)s.push('L'+peel);if(ghost)s.push('ghost');if(pickMode!=='none'&&sel.size)s.push(pickMode+'.'+[...sel].join('.'));return s.join('-');}")
rep(" _teachKey='';updateTeach(true);}finally{_applying=false;}}",
    " if(st.peel!=null||st.ghost!=null||st.pmode){if(st.peel!=null)peel=Math.max(0,Math.min(2,+st.peel));if(st.ghost!=null)ghost=st.ghost==='1';if(st.pmode){pickMode=st.pmode;sel.clear();for(const k of st.pick)if(MUS[k])sel.add(k);}applyVis();}\n"
    " _teachKey='';updateTeach(true);}finally{_applying=false;}}")
# ---------------- v9 block (before the line-style section)
rep("// line style (thin cylinders) for comparison\n", r'''// ---------- v9: muscle picker + layer peeling ----------
const DEPTH={glmax:1,tfl:1,sart:1,recfem:1,vaslat:1,vasmed:1,grac:1,addlong:1,bflh:1,semiten:1,gasmed:1,gaslat:1,tibant:1,perlong:1,edl:1,achilles:1,
 glmed:2,bfsh:2,semimem:2,vasint:2,addbrev:2,addmag:2,soleus:2,perbrev:2,ehl:2,glmin:3,iliacus:3,psoas:3,piri:3,tibpost:3,fdl:3,fhl:3,
 trap_up:1,trap_mid:1,trap_low:1,lat_dorsi:1,scm:1,rect_abd:1,ext_obl:1,linea_alba:1,ing_lig:1,delt_ant:1,delt_mid:1,delt_post:1,pec_maj_clav:1,pec_maj_stern:1,pec_maj_abd:1,biceps_long:1,biceps_short:1,triceps_long:1,triceps_lat:1,brachiorad:1,anconeus:1,fcr:1,palm_long:1,ecrl:1,ed:1,edm:1,it_band:1,abd_hal:1,fdb:1,abd_dm_foot:1,edb:1,ehb:1,
 rhomb_maj:2,rhomb_min:2,lev_scap:2,serr_post_sup:2,serr_post_inf:2,splen_cap:2,splen_cerv:2,iliocost_lum:2,longissimus:2,spinalis:2,int_obl:2,pec_min:2,serr_ant:2,supraspin:2,infraspin:2,teres_maj:2,teres_min:2,triceps_med:2,brachialis:2,coracobr:2,ecrb:2,apl:2,epb:2,epl:2,pectineus:2,plantaris:2,fdmb_foot:2,
 semispinalis_th:3,multifidus:3,quad_lumb:3,intercost_ext:3,trans_abd:3,subscap:3,supinator:3,fdp:3,fpl:3,ei:3,pron_quad:3,quad_fem:3,popliteus:3,dors_int_foot:3};
const DEPTH_KO=['','겉층','중간층','깊은층'];
const LEG_EN={addbrev:'adductor brevis',addlong:'adductor longus',addmag:'adductor magnus',bflh:'biceps femoris long head',bfsh:'biceps femoris short head',edl:'extensor digitorum longus',ehl:'extensor hallucis longus',fdl:'flexor digitorum longus',fhl:'flexor hallucis longus',gaslat:'gastrocnemius lateral head',gasmed:'gastrocnemius medial head',glmax:'gluteus maximus',glmed:'gluteus medius',glmin:'gluteus minimus',grac:'gracilis',iliacus:'iliacus',perbrev:'peroneus brevis',perlong:'peroneus longus',piri:'piriformis',psoas:'psoas major',recfem:'rectus femoris',sart:'sartorius',semimem:'semimembranosus',semiten:'semitendinosus',soleus:'soleus',tfl:'tensor fasciae latae',tibant:'tibialis anterior',tibpost:'tibialis posterior',vasint:'vastus intermedius',vaslat:'vastus lateralis',vasmed:'vastus medialis',achilles:'Achilles tendon'};
const REGIONS=[['엉덩이·골반',['glmax','glmed','glmin','piri','tfl','iliacus','psoas','quad_fem']],['허벅지 앞',['recfem','vaslat','vasmed','vasint','sart']],['허벅지 안쪽',['addlong','addbrev','addmag','grac','pectineus']],['허벅지 뒤',['bflh','bfsh','semimem','semiten','popliteus','it_band']],['종아리 뒤',['gasmed','gaslat','soleus','plantaris','tibpost','fdl','fhl','achilles']],['정강이 앞·바깥',['tibant','edl','ehl','perlong','perbrev']],['발',['edb','ehb','abd_hal','fdb','abd_dm_foot','fdmb_foot','dors_int_foot']],['허리·등',['trap_up','trap_mid','trap_low','lat_dorsi','rhomb_maj','rhomb_min','lev_scap','splen_cap','splen_cerv','serr_post_sup','serr_post_inf','iliocost_lum','longissimus','spinalis','semispinalis_th','multifidus','quad_lumb']],['배·가슴',['rect_abd','ext_obl','int_obl','trans_abd','linea_alba','ing_lig','pec_maj_clav','pec_maj_stern','pec_maj_abd','pec_min','serr_ant','intercost_ext','scm']],['어깨·위팔',['delt_ant','delt_mid','delt_post','supraspin','infraspin','teres_maj','teres_min','subscap','biceps_long','biceps_short','coracobr','brachialis','triceps_long','triceps_lat','triceps_med']],['아래팔',['brachiorad','anconeus','supinator','pron_quad','fcr','palm_long','fdp','fpl','ecrl','ecrb','ed','edm','ei','apl','epb','epl']]];
const collapseBase=b=>b.replace(/^addmag(Prox|Mid|Dist|Isch)$/,'addmag').replace(/^(glmax|glmed|glmin)[123]$/,'$1');
const MUS={};function regMus(key,base,side,ko,en,kind){if(!MUS[key])MUS[key]={key,base,side,ko,en,depth:DEPTH[base]||1,kind};return MUS[key];}
if(MMd)for(const me of MMd.meshes){const b=baseName(me.name);regMus(me.name,b,me.side||(me.name.endsWith('_l')?'l':'r'),KO[b]||b,LEG_EN[b]||b,'leg');}
for(const mo of musObjs){const b=collapseBase(baseName(mo.name));mo.key=b+'_'+mo.side;regMus(mo.key,b,mo.side,KO[b]||b,LEG_EN[b]||b,'leg');}
if(MSd)for(const me of MSd.meshes){const b=baseName(me.name);regMus(me.name,b,me.side||'',me.ko||b,me.en||b,'skin');}
let peel=0,ghost=false,pickMode='none';const sel=new Set();
function layerKo(key){const M=MUS[key];return DEPTH_KO[M?M.depth:1];}
function visOf(key){const M=MUS[key];const d=M?M.depth:1;const inS=sel.has(key);let v;if(pickMode==='iso'&&sel.size)v=inS?1:0;else{v=d>peel?1:0;if(pickMode==='hide'&&inS)v=0;}return (v===0&&ghost)?2:v;}
function applyVis(){
 if(MMd){const {meshes,mVis,mGh,mGeo}=MMd;for(const me of meshes){const v=visOf(me.name);mVis.fill(v===0?0:1,me.vOff,me.vOff+me.nV);mGh.fill(v===2?1:0,me.vOff,me.vOff+me.nV);}mGeo.attributes.aGh.needsUpdate=true;}
 for(const mo of musObjs){const v=visOf(mo.key);mo.vis=v;vGh.fill(v===2?1:0,mo.idx*VPM,(mo.idx+1)*VPM);}volGeo.attributes.aGh.needsUpdate=true;
 if(MSd){const {meshes,sVis,sGh,sGeo}=MSd;for(const me of meshes){const v=visOf(me.name);me._vis=v;sVis.fill(v===0?0:1,me.vOff,me.vOff+me.nV);sGh.fill(v===2?1:0,me.vOff,me.vOff+me.nV);}sGeo.attributes.aGh.needsUpdate=true;}
 updatePickUI();_teachKey='';setTime(tcur);if(simple)updateTeach(true);}
function musKo(k){const M=MUS[k];if(!M)return k;return (M.side==='l'?'왼쪽 ':M.side==='r'?'오른쪽 ':'')+M.ko;}
function pickSummary(){const p=[];if(peel)p.push(peel===1?'겉층 벗김':'겉층·중간층 벗김(깊은층만)');if(pickMode!=='none'&&sel.size){const ns=[...sel].map(musKo);p.push((pickMode==='iso'?'고른 것만 보기: ':'숨김: ')+(ns.length>8?ns.slice(0,8).join(', ')+` 외 ${ns.length-8}개`:ns.join(', ')));}if(ghost&&(peel||(pickMode!=='none'&&sel.size)))p.push('벗긴 근육은 반투명');return p.join(' · ');}
function keysOf(base,side){return Object.values(MUS).filter(m=>m.base===base&&(side==='both'||m.side===side||m.side==='')).map(m=>m.key);}
function chipClick(base){const side=document.getElementById('pickSide').value;const ks=keysOf(base,side);if(!ks.length)return;const all=ks.every(k=>sel.has(k));ks.forEach(k=>all?sel.delete(k):sel.add(k));if(pickMode==='none'&&sel.size)pickMode='iso';if(!sel.size&&pickMode==='iso')pickMode='none';applyVis();pushHash();}
function buildPickUI(){const list=document.getElementById('pickList');const have=new Set(Object.values(MUS).map(m=>m.base));const used=new Set();let h='';
 const chip=b=>{const ms=Object.values(MUS).filter(m=>m.base===b);const m=ms[0];const d=m.depth;return `<button class="chip d${d}" data-base="${b}" data-s="${(m.ko+' '+m.en+' '+b).toLowerCase()}" title="${m.en} · ${DEPTH_KO[d]}${m.kind==='skin'?' · 활성도 자료 없음(모양만 따라감)':''}">${m.ko}<i>${DEPTH_KO[d][0]}</i></button>`;};
 for(const [rn,bs] of REGIONS){const ok=bs.filter(b=>have.has(b));if(!ok.length)continue;ok.forEach(b=>used.add(b));h+=`<h4>${rn}</h4><div class="chips">${ok.map(chip).join('')}</div>`;}
 const rest=[...have].filter(b=>!used.has(b)).sort();if(rest.length)h+=`<h4>기타</h4><div class="chips">${rest.map(chip).join('')}</div>`;
 list.innerHTML=h;list.querySelectorAll('.chip').forEach(c=>c.onclick=()=>chipClick(c.dataset.base));updatePickUI();}
function updatePickUI(){document.querySelectorAll('[data-peel]').forEach(b=>b.classList.toggle('on',+b.dataset.peel===peel));document.querySelectorAll('[data-pmode]').forEach(b=>b.classList.toggle('on',b.dataset.pmode===pickMode&&sel.size>0));
 const g=document.getElementById('ckGhost');if(g)g.checked=ghost;const sum=document.getElementById('pickSum');if(sum){const s=pickSummary();sum.textContent=s||'모든 근육 표시 중 · 목록에서 근육을 누르면 그 근육만 보입니다(양쪽/한쪽 선택 가능). 벗기기 단추는 겉층→중간층 순서로 근육을 걷어 냅니다.';}
 document.querySelectorAll('#pickList .chip').forEach(c=>{const ks=keysOf(c.dataset.base,'both');const n=ks.filter(k=>sel.has(k)).length;c.classList.toggle('on',n>0);const i=c.querySelector('i');const M=MUS[ks[0]];if(i&&M)i.textContent=n>0&&n<ks.length?(sel.has(M.base+'_r')?'R':'L'):DEPTH_KO[M.depth][0];});}
function pickAt(e){const m=new THREE.Vector2((e.clientX/innerWidth)*2-1,-(e.clientY/innerHeight)*2+1);ray.setFromCamera(m,cam);const hits=[];
 if(meshMesh&&meshMesh.visible)for(const h of ray.intersectObject(meshMesh,false)){const mo=MMd.LN[MMd.LID[h.face.a]].mo;if(mo)hits.push({d:h.distance,gh:MMd.mGh[h.face.a]>0.5,key:mo.key});}
 if(skinMesh&&skinMesh.visible)for(const h of ray.intersectObject(skinMesh,false)){const v=h.face.a,me=MSd.meshes.find(x=>v>=x.vOff&&v<x.vOff+x.nV);if(me)hits.push({d:h.distance,gh:MSd.sGh[v]>0.5,key:me.name});}
 if(volMesh.visible)for(const h of ray.intersectObject(volMesh,false)){const mo=musObjs[Math.floor(h.face.a/VPM)];hits.push({d:h.distance,gh:vGh[h.face.a]>0.5,key:mo.key});}
 if(lineGroup.visible){const h=ray.intersectObjects(lineGroup.children,false)[0];if(h)hits.push({d:h.distance,gh:false,key:musObjs[h.object.userData.m].key});}
 hits.sort((a,b)=>a.d-b.d);return hits.find(x=>!x.gh)||hits[0]||null;}
function clickPick(e){const p=pickAt(e);if(!p||!MUS[p.key])return;const M=MUS[p.key];let added;if(sel.has(p.key)){sel.delete(p.key);added=false;if(!sel.size&&pickMode==='iso')pickMode='none';}else{sel.add(p.key);added=true;if(pickMode==='none')pickMode='iso';}
 applyVis();pushHash();const pk=document.getElementById('pick');if(pk.style.display!=='block')pk.style.display='block';
 toast(added?`${musKo(p.key)} 선택 (${DEPTH_KO[M.depth]}) · ${pickMode==='iso'?'고른 근육만 보는 중':'숨김 목록에 추가'} · 다시 클릭하면 해제, 패널의 '선택 지우기'로 복귀`:`${musKo(p.key)} 선택 해제`);}
function wireV9(){const pk=document.getElementById('pick');document.getElementById('pickBtn').onclick=()=>{pk.style.display=pk.style.display==='block'?'none':'block';};document.getElementById('pickClose').onclick=()=>pk.style.display='none';
 document.querySelectorAll('[data-peel]').forEach(b=>b.onclick=()=>{peel=+b.dataset.peel;applyVis();pushHash();});
 document.querySelectorAll('[data-pmode]').forEach(b=>b.onclick=()=>{pickMode=(pickMode===b.dataset.pmode)?'none':b.dataset.pmode;applyVis();pushHash();if(!sel.size)toast('먼저 목록이나 3D 화면에서 근육을 고르세요');});
 document.getElementById('pickClear').onclick=()=>{sel.clear();pickMode='none';applyVis();pushHash();};
 document.getElementById('ckGhost').onchange=e=>{ghost=e.target.checked;applyVis();pushHash();};
 document.getElementById('pickSearch').oninput=e=>{const q=e.target.value.trim().toLowerCase();document.querySelectorAll('#pickList .chip').forEach(c=>c.style.display=(!q||c.dataset.s.includes(q))?'':'none');document.querySelectorAll('#pickList h4').forEach(hd=>{const ch=hd.nextElementSibling;hd.style.display=[...ch.children].some(c=>c.style.display!=='none')?'':'none';});};}
// line style (thin cylinders) for comparison
''')
# ---------------- start + API
rep("setRange('cycle');applyCam();setTime(range[0]);buildGroupUI();wireV6();applyState(parseState());document.getElementById('loading').remove();",
    "setRange('cycle');applyCam();setTime(range[0]);buildGroupUI();wireV6();buildPickUI();wireV9();applyState(parseState());document.getElementById('loading').remove();")
rep(" setGroup,gotoKm,setMode,setView,applyState,parseState,buildToken,timeAtPct,GROUPS,KM,get state(){return {simple,group:curGroup,km:curKm&&curKm.id,pct:gaitPct(tcur),playing,speed,hash:location.hash};}};",
    " setGroup,gotoKm,setMode,setView,applyState,parseState,buildToken,timeAtPct,GROUPS,KM,MUS,DEPTH,applyVis,pickAt,get pick(){return {peel,ghost,mode:pickMode,sel:[...sel]};},setPick:o=>{if(o.peel!=null)peel=o.peel;if(o.ghost!=null)ghost=o.ghost;if(o.mode)pickMode=o.mode;if(o.sel){sel.clear();o.sel.forEach(k=>sel.add(k));}applyVis();},get state(){return {simple,group:curGroup,km:curKm&&curKm.id,pct:gaitPct(tcur),playing,speed,hash:location.hash};}};")
P.write_text(h,encoding='utf-8'); print('viewer/index.html v9 written',len(h),'bytes; v8 backup',B.exists())
