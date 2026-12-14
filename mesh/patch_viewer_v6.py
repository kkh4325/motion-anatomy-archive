# -*- coding: utf-8 -*-
"""v5 -> v6 viewer patch: muscle-group highlight, key moments, patient mode, hash links, inline-data loader."""
import pathlib,sys
SRC=pathlib.Path('viewer/index_v5_backup.html'); DST=pathlib.Path('viewer/index.html')
h=SRC.read_text(encoding='utf-8')
R=[]
def rep(old,new):
    R.append((old,new))

# R1 meta description
rep(r'''재생·속도·구간 반복·시점 전환·카메라 따라가기가 된다. 보행 카드의 동반 페이지.''',
    r'''재생·속도·구간 반복·시점 전환·카메라 따라가기가 되고, 근육군 강조(엉덩이 펴기·골반 옆 잡기·무릎 펴기·종아리 등 13군), 보행의 핵심 순간 버튼 6개, 쉬운 말과 큰 글씨로 설명하는 환자 설명 모드, 지금 장면을 그대로 여는 링크 복사(#으로 시작하는 주소)가 있다. 보행 카드의 동반 페이지.''')

# R2 CSS
rep(r'''@media (max-width:760px){#info{width:auto;right:12px}#side{display:none}#bar{bottom:8px}}
</style>''',
r'''@media (max-width:760px){#info{width:auto;right:12px}#side{display:none}#bar{bottom:8px}}
/* v6: patient mode, groups, key moments, links */
#teach{top:12px;left:12px;width:390px;display:none;font-size:15px;line-height:1.5}
#teach h2{font-size:22px;margin:0 0 2px;letter-spacing:-.01em}
#teach .ph{font-size:13px;color:var(--text2);margin:0 0 6px}
#teach p{margin:6px 0}
#teach .mus{font-size:14px;margin-top:6px}
#teach .mus b{color:#a63a1e}
#teach .kmrow{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
#teach .kmrow button{font-size:14px;padding:7px 10px}
#teach .foot{font-size:12px;color:var(--text2);margin-top:10px;line-height:1.45}
#teach .foot a,#teach .foot span.lnk{color:var(--accent);cursor:pointer;text-decoration:none}
body.simple #info,body.simple #side,body.simple .tech{display:none!important}
body.simple #teach{display:block}
body.simple #bar button,body.simple #bar select{font-size:14px;padding:7px 12px}
body.simple #readout{font-size:14px}
#kmbar{display:inline-flex;flex-wrap:wrap;gap:6px}
[data-km].on{background:#a63a1e!important;border-color:#a63a1e!important;color:#fff}
#grp{max-width:240px}
#toast{position:fixed;left:50%;bottom:128px;transform:translateX(-50%);background:#1b1f24;color:#fff;padding:8px 14px;border-radius:8px;font-size:13px;display:none;z-index:30;max-width:90vw}
#linkbox{display:none;position:fixed;left:50%;top:42%;transform:translate(-50%,-50%);background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px;box-shadow:0 8px 30px rgba(0,0,0,.2);z-index:31;width:min(600px,92vw);font-size:13px}
#linkbox input{width:100%;font:inherit;padding:6px 8px;border:1px solid var(--line);border-radius:6px;margin:8px 0}
@media (max-width:760px){#teach{width:auto;right:12px;font-size:14px;max-height:46vh;overflow:auto}#teach h2{font-size:19px}body.simple #kmbar{display:none}}
</style>''')

# R3 teach panel
rep(r'''<div id="side" class="panel">''',
r'''<div id="teach" class="panel">
 <h2 id="tTitle">걷기 한 걸음</h2>
 <div class="ph" id="tPhase"></div>
 <p id="tDesc"></p>
 <div class="mus" id="tMus"></div>
 <div class="kmrow" id="tKm"></div>
 <div class="foot">색이 밝을수록(주황) 그 근육이 더 세게 일하는 순간입니다. 회색은 지금 쉬고 있거나 강조에서 뺀 근육이고, 회갈색 몸통·팔 근육은 이 뷰어에 측정 자료가 없어 모양만 따라 움직입니다. 마우스를 올리면 근육 이름이 나옵니다.<br>자료: Rajagopal 2016 모델 + 피험자 1명의 측정 보행 · 근육 모양 BodyParts3D © DBCLS (CC BY-SA 2.1 JP) · <a href="https://claude.ai/artifact/Wivv31sHkRrzmZKoKXwM7v">보행 카드</a> · <span class="lnk" id="tBack">분석 모드로</span></div>
</div>
<div id="side" class="panel">''')

# R4 control bar rows
rep(r'''<select id="loop"><option value="cycle" selected>''', r'''<select id="loop" class="tech"><option value="cycle" selected>''')
rep(r''' <div class="row">
  <select id="src" title="활성도 소스">''',
r''' <div class="row">
  <select id="grp" title="고른 근육군만 색을 남기고 나머지 근육은 회색으로 보입니다"></select>
  <span id="kmbar" title="보행의 핵심 순간으로 이동 (일시정지, 해당 근육군 강조)"></span>
  <span style="flex:1"></span>
  <button data-view="side">측면</button><button data-view="front">정면</button><button data-view="back">후면</button><button data-view="iso" class="on">사선</button>
  <button id="modeBtn" title="쉬운 말 설명과 큰 글씨, 느린 재생으로 바꿉니다">환자 설명 모드</button>
  <button id="linkBtn" title="지금 보고 있는 순간·근육군·시점으로 바로 열리는 링크를 복사">링크 복사</button>
 </div>
 <div class="row tech">
  <select id="src" title="활성도 소스">''')
rep(r'''  <label class="ck"><input type="checkbox" id="ckFollow" checked>카메라 따라가기</label>
  <span style="flex:1"></span>
  <button data-view="side">측면</button><button data-view="front">정면</button><button data-view="back">후면</button><button data-view="iso" class="on">사선</button>
 </div>
</div>
<div id="tip"></div>''',
r'''  <label class="ck"><input type="checkbox" id="ckFollow" checked>카메라 따라가기</label>
 </div>
</div>
<div id="toast"></div>
<div id="linkbox"><b>이 장면을 여는 링크</b> <span style="color:var(--text2)">· 자동 복사가 막혀 있어 아래 주소를 직접 선택해 복사하세요</span><input id="linkInput" readonly><div style="text-align:right"><button id="linkClose">닫기</button></div></div>
<div id="tip"></div>''')

# R5 loader with inline-data fallback (offline bundle)
rep(r'''const optJ=f=>fetch(f).then(r=>r.ok?r.json():null).catch(()=>null);
const [scene,motion,MM,MS,CO]=await Promise.all([fetch('scene.json').then(r=>r.json()),fetch('motion.json').then(r=>r.json()),optJ('muscles_mesh.json'),optJ('muscles_skin.json'),optJ('collision.json')]);''',
r'''const optJ=f=>fetch(f).then(r=>r.ok?r.json():null).catch(()=>null);
const inl=id=>{const e=document.getElementById(id);if(!e)return null;try{return JSON.parse(e.textContent);}catch(err){console.error('inline data '+id,err);return null;}};
const ld=(f,id,req)=>{const d=inl(id);if(d)return Promise.resolve(d);return req?fetch(f).then(r=>r.json()):optJ(f);};
const [scene,motion,MM,MS,CO]=await Promise.all([ld('scene.json','d_scene',true),ld('motion.json','d_motion',true),ld('muscles_mesh.json','d_mm'),ld('muscles_skin.json','d_ms'),ld('collision.json','d_co')]);''')

# R6 vol geometry highlight attribute
rep(r'''volGeo.setAttribute('aBelly',new THREE.BufferAttribute(vBelly,1));volGeo.setAttribute('aAct',new THREE.BufferAttribute(vAct,1));volGeo.setIndex(new THREE.BufferAttribute(vIdx,1));''',
r'''volGeo.setAttribute('aBelly',new THREE.BufferAttribute(vBelly,1));volGeo.setAttribute('aAct',new THREE.BufferAttribute(vAct,1));volGeo.setIndex(new THREE.BufferAttribute(vIdx,1));
const vHi=new Float32Array(nM*VPM).fill(1);volGeo.setAttribute('aHi',new THREE.BufferAttribute(vHi,1));''')

# R7 shader
rep(r'''sh.vertexShader=sh.vertexShader.replace('#include <common>','attribute float aAct;attribute float aBelly;varying float vAct;varying float vBelly;\n#include <common>').replace('#include <begin_vertex>','#include <begin_vertex>\nvAct=aAct;vBelly=aBelly;');''',
r'''sh.vertexShader=sh.vertexShader.replace('#include <common>','attribute float aAct;attribute float aBelly;attribute float aHi;varying float vAct;varying float vBelly;varying float vHi;\n#include <common>').replace('#include <begin_vertex>','#include <begin_vertex>\nvAct=aAct;vBelly=aBelly;vHi=aHi;');''')
rep(r'''sh.fragmentShader=sh.fragmentShader.replace('#include <common>','uniform float uMode;varying float vAct;varying float vBelly;\n#include <common>')''',
r'''sh.fragmentShader=sh.fragmentShader.replace('#include <common>','uniform float uMode;varying float vAct;varying float vBelly;varying float vHi;\n#include <common>')''')
rep(r'''  vec3 col=mix(tend,mus,vBelly);
  vec4 diffuseColor = vec4( col, opacity );`)''',
r'''  vec3 col=mix(tend,mus,vBelly);
  col=mix(vec3(0.70,0.64,0.62),col,clamp(vHi,0.0,1.0));
  vec4 diffuseColor = vec4( col, opacity );`)''')
rep(r'''totalEmissiveRadiance+=vec3(1.0,0.32,0.04)*ae*ae*0.35*vBelly;');};
volMat.customProgramCacheKey=()=>'muscleVol2';''',
r'''totalEmissiveRadiance+=vec3(1.0,0.32,0.04)*ae*ae*0.35*vBelly*clamp(vHi,0.0,1.0);');};
volMat.customProgramCacheKey=()=>'muscleVol3';''')

# R8 mesh muscles highlight attribute
rep(r''' const mPos=new Float32Array(nV*3),mNor=new Float32Array(nV*3),mAct=new Float32Array(nV),mBelly=new Float32Array(nV);''',
r''' const mPos=new Float32Array(nV*3),mNor=new Float32Array(nV*3),mAct=new Float32Array(nV),mBelly=new Float32Array(nV),mHi=new Float32Array(nV).fill(1);''')
rep(r'''mGeo.setAttribute('aBelly',new THREE.BufferAttribute(mBelly,1));mGeo.setIndex(new THREE.BufferAttribute(IDX,1));''',
r'''mGeo.setAttribute('aBelly',new THREE.BufferAttribute(mBelly,1));mGeo.setAttribute('aHi',new THREE.BufferAttribute(mHi,1));mGeo.setIndex(new THREE.BufferAttribute(IDX,1));''')
rep(r''' MMd={nV,VD,LID,LN,PI_,NI_,NL_,mPos,mNor,mAct,mGeo};''', r''' MMd={nV,VD,LID,LN,PI_,NI_,NL_,mPos,mNor,mAct,mGeo,mHi};''')

# R9 skin muscles highlight attribute
rep(r''' const sPos=new Float32Array(nV*3),sNor=new Float32Array(nV*3),sAct=new Float32Array(nV).fill(-1),sBelly=new Float32Array(nV).fill(1),sUv=new Float32Array(nV*2);''',
r''' const sPos=new Float32Array(nV*3),sNor=new Float32Array(nV*3),sAct=new Float32Array(nV).fill(-1),sBelly=new Float32Array(nV).fill(1),sUv=new Float32Array(nV*2),sHi=new Float32Array(nV).fill(1);''')
rep(r'''sGeo.setAttribute('aBelly',new THREE.BufferAttribute(sBelly,1));sGeo.setIndex(new THREE.BufferAttribute(IDX,1));''',
r'''sGeo.setAttribute('aBelly',new THREE.BufferAttribute(sBelly,1));sGeo.setAttribute('aHi',new THREE.BufferAttribute(sHi,1));sGeo.setIndex(new THREE.BufferAttribute(IDX,1));''')
rep(r''' MSd={nV,PA,PB,NA8,NB8,WA,BA,BB,sPos,sNor,sGeo,bodies:MS.bodyNames,meshes:MS.meshes};''',
r''' MSd={nV,PA,PB,NA8,NB8,WA,BA,BB,sPos,sNor,sGeo,sHi,bodies:MS.bodyNames,meshes:MS.meshes};''')

# R10 v6 block (groups, key moments, patient mode, link state)
V6=r'''// ---------- v6: muscle-group highlight, key moments, patient mode, link state ----------
const ART_URL='https://claude.ai/artifact/7dYTJuGimxFX9G12V25d79';
const ARM_SKIN=['delt_ant','delt_mid','delt_post','pec_maj_clav','pec_maj_stern','pec_maj_abd','pec_min','biceps_long','biceps_short','triceps_long','triceps_lat','triceps_med','brachialis','coracobr','brachiorad','anconeus','supinator','fcr','palm_long','fdp','fpl','ecrl','ecrb','ed','edm','ei','apl','epb','epl','pron_quad','trap_up','trap_mid','trap_low','rhomb_maj','rhomb_min','lev_scap','supraspin','infraspin','teres_maj','teres_min','subscap','serr_ant','lat_dorsi'];
const GROUPS={
 hipext:{ko:'엉덩이 펴기 (대둔근·햄스트링)',short:'엉덩이 펴기',leg:['glmax1','glmax2','glmax3','bflh','semimem','semiten','addmagIsch'],skin:[],desc:'발이 닿은 뒤 몸을 앞으로 밀고, 상체가 앞으로 꺾이지 않게 엉덩이를 펴는 근육입니다.'},
 hipflex:{ko:'다리 앞으로 당기기 (장요근·대퇴직근)',short:'다리 앞으로 당기기',leg:['iliacus','psoas','recfem','sart','tfl','addlong','addbrev'],skin:['pectineus'],desc:'다리를 들어 앞으로 보내 다음 걸음을 내는 엉덩이 앞쪽 근육입니다.'},
 hipabd:{ko:'골반 옆 잡기 (중둔근·소둔근)',short:'골반 옆 잡기',leg:['glmed1','glmed2','glmed3','glmin1','glmin2','glmin3','tfl','piri'],skin:[],desc:'한 다리로 설 때 골반이 반대쪽으로 처지지 않게 옆에서 잡아 주는 근육입니다. 약하면 걸을 때 몸이 옆으로 기웁니다.'},
 hipadd:{ko:'다리 모으기 (내전근)',short:'다리 모으기',leg:['addbrev','addlong','addmagDist','addmagIsch','addmagMid','addmagProx','grac'],skin:['pectineus'],desc:'다리를 몸 가운데로 모으고 골반을 안정시키는 허벅지 안쪽 근육입니다.'},
 kneeext:{ko:'무릎 펴기 (대퇴사두근)',short:'무릎 펴기',leg:['recfem','vasint','vaslat','vasmed'],skin:[],desc:'체중이 실릴 때 무릎이 꺾이지 않게 버티고 무릎을 펴는 허벅지 앞 근육입니다.'},
 kneeflex:{ko:'무릎 굽히기·다리 감속 (햄스트링)',short:'무릎 굽히기·감속',leg:['bflh','bfsh','semimem','semiten','grac','sart','gasmed','gaslat'],skin:['popliteus'],desc:'무릎을 굽히고, 앞으로 뻗는 다리의 속도를 줄여 부드럽게 내려놓게 하는 허벅지 뒤 근육입니다.'},
 pf:{ko:'발끝으로 밀기 (종아리)',short:'발끝 밀기',leg:['gasmed','gaslat','soleus','tibpost','perlong','perbrev','fdl','fhl'],skin:['plantaris'],desc:'발뒤꿈치를 들고 몸을 앞으로 밀어내는 종아리 근육입니다. 걷는 속도의 대부분이 여기서 나옵니다.'},
 df:{ko:'발 들기 (전경골근)',short:'발 들기',leg:['tibant','edl','ehl'],skin:[],desc:'발끝이 바닥에 걸리지 않게 들어 올리고, 발뒤꿈치가 닿은 뒤 발이 탁 떨어지지 않게 잡아 주는 정강이 앞 근육입니다.'},
 shock:{ko:'충격 흡수 (대퇴사두근·전경골근·엉덩이)',short:'충격 흡수',leg:['recfem','vasint','vaslat','vasmed','tibant','glmax1','glmax2','glmax3','bflh','semimem','semiten'],skin:[],desc:'발뒤꿈치가 닿을 때 몸무게를 받아 내는 근육들입니다. 정강이 앞 근육은 발을, 허벅지 앞 근육은 무릎을, 엉덩이 근육은 상체를 붙잡습니다.'},
 swing:{ko:'다리 앞으로 보내기 (장요근·대퇴직근·전경골근)',short:'다리 보내기',leg:['iliacus','psoas','recfem','sart','tfl','tibant','edl','ehl'],skin:[],desc:'발이 땅에서 떠난 뒤 다리를 앞으로 당기고 발끝을 들어 다음 걸음을 준비하는 근육들입니다.'},
 trunk:{ko:'몸통 세우기 (척추기립근·복근) — 측정 자료 없음',short:'몸통 세우기',leg:[],skin:['iliocost_lum','longissimus','spinalis','semispinalis_th','multifidus','quad_lumb','rect_abd','ext_obl','int_obl','trans_abd','lat_dorsi','serr_post_inf','serr_post_sup','linea_alba'],desc:'걷는 동안 몸통이 흔들리지 않게 세워 주는 근육입니다. 이 뷰어에는 몸통 근육의 측정 자료가 없어 색은 변하지 않고 모양만 뼈를 따라 움직입니다.',noact:true},
 arm:{ko:'팔·어깨 (삼각근·승모근 등) — 측정 자료 없음',short:'팔·어깨',leg:[],skin:ARM_SKIN,desc:'걷는 리듬에 맞춰 팔을 흔들고 어깨를 잡아 주는 근육입니다. 이 뷰어에는 측정 자료가 없어 모양만 뼈를 따라 움직입니다.',noact:true},
 foot:{ko:'발 안쪽 작은 근육 — 측정 자료 없음',short:'발 안쪽 근육',leg:[],skin:['abd_hal','fdb','abd_dm_foot','edb','ehb','fdmb_foot','dors_int_foot'],desc:'발바닥 아치를 받치는 작은 근육들입니다. 측정 자료가 없어 모양만 따라 움직입니다.',noact:true}};
const GORDER=['hipext','hipflex','hipabd','hipadd','kneeext','kneeflex','pf','df','shock','swing','trunk','arm','foot'];
const KM=[
 {id:'heel',pct:3,ko:'발뒤꿈치 닿기',group:'shock',view:'side',desc:'발뒤꿈치가 땅에 닿고 체중이 이 다리로 옮겨오기 시작합니다. 정강이 앞 근육이 발이 탁 떨어지지 않게 잡고, 허벅지 앞 근육이 무릎이 꺾이지 않게 버티며, 엉덩이 근육이 상체를 붙잡습니다.'},
 {id:'stand',pct:25,ko:'한 다리로 서기',group:'hipabd',view:'front',desc:'반대 다리가 공중에 있는 동안 이 다리 하나로 섭니다. 엉덩이 옆 근육(중둔근)이 골반이 반대쪽으로 처지지 않게 잡아 줍니다. 이 근육이 약하면 걸을 때 몸이 옆으로 기웁니다.'},
 {id:'push',pct:52,ko:'발끝으로 땅 밀기',group:'pf',view:'side',desc:'발뒤꿈치가 들리고 종아리 근육이 가장 세게 일하며 몸을 앞으로 밀어냅니다. 이 피험자도 발목을 미는 힘(모멘트)과 가자미근 근전도가 이 지점에서 최대였습니다.'},
 {id:'lift',pct:74,ko:'발 들어 앞으로 보내기',group:'swing',view:'side',desc:'발이 땅에서 떠나 앞으로 나갑니다. 엉덩이 앞 근육이 다리를 당기고, 정강이 앞 근육이 발끝을 들어 바닥에 걸리지 않게 합니다. 무릎은 이때 가장 많이 굽혀집니다.'},
 {id:'brake',pct:90,ko:'내려놓기 전 속도 줄이기',group:'kneeflex',view:'side',desc:'앞으로 뻗은 다리가 다음 걸음을 준비합니다. 허벅지 뒤 근육(햄스트링)이 브레이크처럼 다리의 속도를 줄여 발을 부드럽게 내려놓게 합니다.'},
 {id:'trunk',pct:50,ko:'몸통 세우기',group:'trunk',view:'back',desc:'반대쪽 발뒤꿈치가 닿는 순간입니다. 근전도 문헌에서 척추기립근은 양쪽 발이 닿을 때마다 짧게 켜져 몸통의 흔들림을 잡습니다. 이 뷰어의 몸통 근육은 측정 자료가 없어 색이 변하지 않고 모양만 따라 움직입니다.'}];
const PHD={IC:'발뒤꿈치가 땅에 닿습니다. 체중을 받을 준비를 하는 순간입니다.',LR:'체중이 이 다리로 옮겨옵니다. 무릎이 살짝 굽혀지며 충격을 흡수하고, 허벅지 앞·정강이 앞 근육이 버팁니다.',MSt:'한 다리로 서서 몸이 발 위를 지나갑니다. 골반을 옆에서 잡아 주는 엉덩이 근육이 일합니다.',TSt:'발뒤꿈치가 들리고 종아리 근육이 몸을 앞으로 밀어냅니다.',PSw:'반대 발이 땅에 닿고, 이 다리는 체중을 넘겨 주고 떠날 준비를 합니다.',ISw:'발이 땅에서 떨어져 앞으로 나갑니다. 엉덩이 앞 근육이 다리를 당기고 정강이 근육이 발끝을 듭니다.',MSw:'다리가 몸 앞으로 지나갑니다. 발끝은 바닥에 걸리지 않게 들려 있습니다.',TSw:'다음 걸음을 위해 다리를 뻗고 속도를 줄입니다. 허벅지 뒤 근육이 브레이크 역할을 합니다.'};
let curGroup='',curKm=null,simple=false,_teachKey='',_ourHash=null,_applying=false;
const ck=id=>{const e=document.getElementById(id);return !!(e&&e.checked);};
const baseName=n=>n.replace(/_[rl]$/,'');
function setGroup(gid){curGroup=GROUPS[gid]?gid:'';const G=GROUPS[curGroup]||null;const legSet=G?new Set(G.leg):null,skinSet=G?new Set(G.skin):null;
 for(const mo of musObjs){mo.hi=!G||legSet.has(baseName(mo.name));vHi.fill(mo.hi?1:0,mo.idx*VPM,(mo.idx+1)*VPM);}volGeo.attributes.aHi.needsUpdate=true;
 if(MMd){const {nV,LID,LN,mHi,mGeo}=MMd;for(let k=0;k<nV;k++){const mo=LN[LID[k]].mo;mHi[k]=(!mo||mo.hi)?1:0;}mGeo.attributes.aHi.needsUpdate=true;}
 if(MSd){const {sHi,sGeo,meshes}=MSd;for(const me of meshes){sHi.fill((!G||skinSet.has(baseName(me.name)))?1:0,me.vOff,me.vOff+me.nV);}sGeo.attributes.aHi.needsUpdate=true;}
 const sel=document.getElementById('grp');if(sel)sel.value=curGroup;_teachKey='';updateTeach(simple);if(musStyle==='line')setTime(tcur);}
function timeAtPct(p){let t=RFS1+p/100*period;while(t<range[0])t+=period;while(t>range[1])t-=period;return Math.max(range[0],Math.min(range[1],t));}
function markKm(){document.querySelectorAll('[data-km]').forEach(b=>b.classList.toggle('on',!!curKm&&b.dataset.km===curKm.id));}
function gotoKm(km,opts){opts=opts||{};if(!km)return;curKm=km;setGroup(km.group);if(km.view)setView(km.view);if(!opts.keepPlay)setPlaying(false);setTime(timeAtPct(km.pct));markKm();updateTeach(true);pushHash();}
function updateTeach(force){if(!simple&&!force)return;const pct=gaitPct(tcur),ph=phaseOf(pct);const key=ph[0]+'|'+curGroup+'|'+(curKm?curKm.id:'');if(key===_teachKey&&!force)return;_teachKey=key;
 const G=GROUPS[curGroup]||null,km=curKm;
 document.getElementById('tTitle').textContent=km?km.ko:(G?G.short:'걷기 한 걸음 (오른발 기준)');
 document.getElementById('tPhase').textContent=`지금 위상: ${ph[1]} (${ph[0]}) · 오른발 주기 ${pct.toFixed(0)}%`;
 document.getElementById('tDesc').textContent=km?km.desc:(G?G.desc+' '+PHD[ph[0]]:PHD[ph[0]]);
 let mus='';if(G){const names=[...new Set(G.leg.map(b=>KO[b]||b))];const sk=[];if(MSd)for(const n of G.skin){const me=MSd.meshes.find(m=>baseName(m.name)===n);if(me&&!sk.includes(me.ko))sk.push(me.ko);}
  mus=`<b>강조한 근육</b> ${[...names,...sk].join(', ')}`+(G.noact?' <span style="color:var(--text2)">(측정 자료 없음 · 모양만 따라감)</span>':'');}
 document.getElementById('tMus').innerHTML=mus;}
function setMode(s){simple=!!s;document.body.classList.toggle('simple',simple);const b=document.getElementById('modeBtn');b.textContent=simple?'분석 모드로':'환자 설명 모드';b.classList.toggle('on',simple);
 if(simple&&speed>0.5){speed=0.25;document.getElementById('speed').value='0.25';}_teachKey='';updateTeach(true);if(!simple)updateSide(tcur);}
function buildGroupUI(){const sel=document.getElementById('grp');sel.innerHTML='<option value="">근육군 강조: 없음 (전체 표시)</option>'+GORDER.map(g=>`<option value="${g}">${GROUPS[g].ko}</option>`).join('');
 const btns=KM.map(k=>`<button data-km="${k.id}" title="${k.desc.replace(/"/g,'&quot;')}">${k.ko}</button>`).join('');document.getElementById('kmbar').innerHTML=btns;document.getElementById('tKm').innerHTML=btns;
 document.querySelectorAll('[data-km]').forEach(b=>b.onclick=()=>gotoKm(KM.find(k=>k.id===b.dataset.km)));}
function parseState(){const st={};try{for(const [k,v] of new URLSearchParams(location.search))st[k]=v;}catch(e){}
 const h=decodeURIComponent((location.hash||'').replace(/^#/,''));if(h){for(const seg of h.split('-')){let m;
  if(seg==='simple'||seg==='patient'||seg==='full')st.mode=seg;else if(seg==='play'||seg==='pause')st.play=seg==='play'?'1':'0';else if(seg==='all'||seg==='cycle')st.loop=seg;
  else if(seg==='notrunk')st.trunk='0';else if(seg==='nocol')st.col='0';else if(seg==='nobone')st.bone='0';else if(seg==='nogrf')st.grf='0';
  else if((m=seg.match(/^km([a-z]+)$/)))st.km=m[1];else if((m=seg.match(/^p(\d{1,3})$/)))st.pct=m[1];else if((m=seg.match(/^g([a-z]+)$/)))st.group=m[1];
  else if((m=seg.match(/^v(side|front|back|iso)$/)))st.view=m[1];else if((m=seg.match(/^s(\d{1,3})$/)))st.speed=String(+m[1]/100);
  else if((m=seg.match(/^src(cmc|emg|none)$/)))st.src=m[1];else if((m=seg.match(/^st(mesh|vol|line|off)$/)))st.style=m[1];}}
 return st;}
function buildToken(){const s=[];if(simple)s.push('simple');if(curKm)s.push('km'+curKm.id);else s.push('p'+Math.round(gaitPct(tcur))%100);
 if(curGroup&&!(curKm&&curKm.group===curGroup))s.push('g'+curGroup);const vb=document.querySelector('[data-view].on');if(vb&&!(curKm&&curKm.view===vb.dataset.view)&&vb.dataset.view!=='iso')s.push('v'+vb.dataset.view);
 if(speed!==1)s.push('s'+Math.round(speed*100));s.push(playing?'play':'pause');if(src!=='cmc')s.push('src'+src);if(musStyle!=='mesh')s.push('st'+musStyle);
 if(MSd&&!ck('ckTrunk'))s.push('notrunk');if(COd&&!ck('ckCol'))s.push('nocol');if(!ck('ckBone'))s.push('nobone');if(!ck('ckGrf'))s.push('nogrf');if(document.getElementById('loop').value==='all')s.push('all');return s.join('-');}
function pageUrl(){const inArt=/claude\.ai|claudeusercontent/.test(location.hostname)||/claude\.ai/.test(document.referrer||'');if(inArt)return ART_URL;return location.href.split('#')[0].split('?')[0];}
function pushHash(){if(_applying)return;const tok=buildToken();_ourHash='#'+tok;if(location.hash!==_ourHash){try{location.hash=tok;}catch(e){}}}
function applyState(st){_applying=true;try{
 if(st.mode)setMode(st.mode==='simple'||st.mode==='patient');
 if(st.style&&['mesh','vol','line','off'].includes(st.style)&&!(st.style==='mesh'&&!MM)){musStyle=st.style;document.getElementById('musStyle').value=musStyle;applyStyle();}
 if(st.src&&['cmc','emg','none'].includes(st.src)){const e=document.getElementById('src');e.value=st.src;e.onchange({target:e});}
 const setCk=(id,v)=>{const e=document.getElementById(id);if(!e||e.checked===v)return;e.checked=v;if(e.onchange)e.onchange({target:e});};
 if(st.trunk!=null)setCk('ckTrunk',st.trunk!=='0');if(st.col!=null)setCk('ckCol',st.col!=='0');if(st.bone!=null)setCk('ckBone',st.bone!=='0');if(st.grf!=null)setCk('ckGrf',st.grf!=='0');
 if(st.loop==='all'||st.loop==='cycle'){document.getElementById('loop').value=st.loop;setRange(st.loop);}
 if(st.speed!=null){const v=+st.speed;if([0.1,0.25,0.5,1].includes(v)){speed=v;document.getElementById('speed').value=String(v);}}
 const km=st.km?KM.find(k=>k.id===st.km):null;if(km)gotoKm(km,{keepPlay:true});
 if(st.group!=null&&(!km||st.group!==km.group)){if(!km){curKm=null;markKm();}setGroup(st.group);}
 if(st.view)setView(st.view);
 if(!km&&st.pct!=null){const p=+st.pct;if(!isNaN(p)){curKm=null;markKm();setTime(timeAtPct(Math.max(0,Math.min(100,p))));}}
 if(st.t!=null){const t=+st.t;if(!isNaN(t))setTime(Math.max(range[0],Math.min(range[1],t)));}
 if(st.play!=null)setPlaying(st.play==='1'||st.play==='true'||st.play==='play');else if(km||st.pct!=null||st.t!=null)setPlaying(false);
 _teachKey='';updateTeach(true);}finally{_applying=false;}}
function toast(msg){const t=document.getElementById('toast');t.textContent=msg;t.style.display='block';clearTimeout(toast._h);toast._h=setTimeout(()=>t.style.display='none',2200);}
function wireV6(){document.getElementById('grp').onchange=e=>{curKm=null;markKm();setGroup(e.target.value);pushHash();};
 document.getElementById('modeBtn').onclick=()=>{setMode(!simple);pushHash();};document.getElementById('tBack').onclick=()=>{setMode(false);pushHash();};
 document.getElementById('linkClose').onclick=()=>{document.getElementById('linkbox').style.display='none';};
 document.getElementById('linkBtn').onclick=()=>{pushHash();const url=pageUrl()+'#'+buildToken();const fail=()=>{const b=document.getElementById('linkbox');b.style.display='block';const i=document.getElementById('linkInput');i.value=url;i.focus();i.select();};
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(url).then(()=>toast('링크를 복사했습니다 · 열면 지금 이 순간·근육군·시점으로 시작합니다'),fail);}else fail();};
 addEventListener('hashchange',()=>{if(location.hash===_ourHash)return;applyState(parseState());});}
'''
rep(r'''// line style (thin cylinders) for comparison''', V6+r'''// line style (thin cylinders) for comparison''')

# R11 line colour for ghosted muscles
rep(r''' if(mo.disp==null)ls.mat.color.setHex(0x9a8a88);else ls.mat.color.copy(c0).lerp(c1,Math.max(0,Math.min(1,mo.disp)));}''',
r''' if(mo.hi===false)ls.mat.color.setHex(0xd9d4d0);else if(mo.disp==null)ls.mat.color.setHex(0x9a8a88);else ls.mat.color.copy(c0).lerp(c1,Math.max(0,Math.min(1,mo.disp)));}''')

# R12 named views
rep(r'''document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{Object.assign(sph,views[b.dataset.view]);followOff.set(0,0,0);applyCam();document.querySelectorAll('[data-view]').forEach(x=>x.classList.toggle('on',x===b));});''',
r'''function setView(v){if(!views[v])return;Object.assign(sph,views[v]);followOff.set(0,0,0);applyCam();document.querySelectorAll('[data-view]').forEach(x=>x.classList.toggle('on',x.dataset.view===v));}
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>setView(b.dataset.view));''')

# R13 setTime tail
rep(r''' document.getElementById('slider').value=((t-range[0])/(range[1]-range[0])).toFixed(4);
 updateSide(t);}''',
r''' document.getElementById('slider').value=((t-range[0])/(range[1]-range[0])).toFixed(4);
 if(curKm){let d=Math.abs(pct-curKm.pct);d=Math.min(d,100-d);if(d>6){curKm=null;markKm();_teachKey='';}}
 if(simple)updateTeach();else updateSide(t);}''')

# R14 play button / slider via setPlaying
rep(r'''const playBtn=document.getElementById('play');playBtn.onclick=()=>{playing=!playing;playBtn.textContent=playing?'❚❚':'▶';};
document.getElementById('slider').oninput=e=>{playing=false;playBtn.textContent='▶';setTime(range[0]+(+e.target.value)*(range[1]-range[0]));};''',
r'''const playBtn=document.getElementById('play');function setPlaying(v){playing=!!v;playBtn.textContent=playing?'❚❚':'▶';}playBtn.onclick=()=>setPlaying(!playing);
document.getElementById('slider').oninput=e=>{setPlaying(false);setTime(range[0]+(+e.target.value)*(range[1]-range[0]));};''')

# R15 tooltips in patient mode
rep(r'''tip.innerHTML=`<b>${(me.side==='l'?'왼쪽 ':me.side==='r'?'오른쪽 ':'')+me.ko}</b> <span style="opacity:.7">${me.en}</span><br><span style="opacity:.8">${me.tendon?'인대·건 (BodyParts3D) · 뼈 움직임을 따라감':'활성도 데이터 없음 · 모델에 이 근육이 없어 뼈 움직임만 따라감'}</span>`;return;}}''',
r'''tip.innerHTML=simple?`<b>${(me.side==='l'?'왼쪽 ':me.side==='r'?'오른쪽 ':'')+me.ko}</b><br><span style="opacity:.8">${me.tendon?'인대·힘줄':'측정 자료 없음 · 모양만 따라 움직임'}</span>`:`<b>${(me.side==='l'?'왼쪽 ':me.side==='r'?'오른쪽 ':'')+me.ko}</b> <span style="opacity:.7">${me.en}</span><br><span style="opacity:.8">${me.tendon?'인대·건 (BodyParts3D) · 뼈 움직임을 따라감':'활성도 데이터 없음 · 모델에 이 근육이 없어 뼈 움직임만 따라감'}</span>`;return;}}''')
rep(r'''  tip.innerHTML=`<b>${koName(mo.name)}</b> <span style="opacity:.7">${mo.name}</span>`+(mo.act!=null?`<br>CMC 활성도 ${mo.act.toFixed(2)}`:'')+(mo.emg!=null?`<br>EMG 포락선 ${mo.emg.toFixed(2)}`+(mo.side==='l'?' (오른쪽 EMG 반주기 이동)':''):'');}else tip.style.display='none';}''',
r'''  tip.innerHTML=simple?`<b>${koName(mo.name)}</b>`+(mo.disp!=null?`<br>지금 힘 ${(Math.max(0,Math.min(1,mo.disp))*100).toFixed(0)}%`:'')+(mo.hi===false?'<br><span style="opacity:.7">(강조에서 제외)</span>':''):`<b>${koName(mo.name)}</b> <span style="opacity:.7">${mo.name}</span>`+(mo.act!=null?`<br>CMC 활성도 ${mo.act.toFixed(2)}`:'')+(mo.emg!=null?`<br>EMG 포락선 ${mo.emg.toFixed(2)}`+(mo.side==='l'?' (오른쪽 EMG 반주기 이동)':''):'');}else tip.style.display='none';}''')

# R16 start
rep(r'''setRange('cycle');applyCam();setTime(range[0]);document.getElementById('loading').remove();''',
r'''setRange('cycle');applyCam();setTime(range[0]);buildGroupUI();wireV6();applyState(parseState());document.getElementById('loading').remove();''')

# R17 API
rep(r'''window.__viewer={setTime,setPlaying:v=>{playing=v;},musObjs,motion,scene,measurePen,setCam:o=>{Object.assign(sph,o.sph||{});if(o.off)followOff.set(o.off[0],o.off[1],o.off[2]);applyCam();},get COd(){return COd;},get MSd(){return MSd;},setStyle:s=>{musStyle=s;document.getElementById('musStyle').value=s;applyStyle();setTime(tcur);}};''',
r'''window.__viewer={setTime,setPlaying,musObjs,motion,scene,measurePen,setCam:o=>{Object.assign(sph,o.sph||{});if(o.off)followOff.set(o.off[0],o.off[1],o.off[2]);applyCam();},get COd(){return COd;},get MSd(){return MSd;},setStyle:s=>{musStyle=s;document.getElementById('musStyle').value=s;applyStyle();setTime(tcur);},
 setGroup,gotoKm,setMode,setView,applyState,parseState,buildToken,timeAtPct,GROUPS,KM,get state(){return {simple,group:curGroup,km:curKm&&curKm.id,pct:gaitPct(tcur),playing,speed,hash:location.hash};}};''')

for i,(o,n) in enumerate(R):
    c=h.count(o)
    if c!=1:
        print('REPLACEMENT',i,'count',c,'\n',o[:160]); sys.exit(1)
    h=h.replace(o,n)
DST.write_text(h,encoding='utf-8')
print('ok',len(R),'replacements ->',DST,len(h),'bytes')
