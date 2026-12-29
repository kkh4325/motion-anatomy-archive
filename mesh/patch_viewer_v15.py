# -*- coding: utf-8 -*-
"""v15: two movements of the same person in one viewer (META.alt), a box that follows the hands (motion.box), measured EMG of both legs (motion.emg.left) and an SO-vs-EMG panel for trials without CMC.
Both movements share the model, so scene, meshes and skins stay; swapMotion() replaces the time series in place. The time constants become variables. Viewers without these fields behave exactly as in v14.
Backs up v14 to viewer/index_v14_backup.html. The other viewers are regenerated with trunk/merge_motion.py <trial> --html-only."""
import pathlib,shutil
V=pathlib.Path('/home/user/gait-card/viewer'); P=V/'index.html'; B=V/'index_v14_backup.html'
if not B.exists(): shutil.copy(P,B)
h=B.read_text(encoding='utf-8')
def rep(old,new,n=1):
    global h
    c=h.count(old); assert c==n,(c,old[:120]); h=h.replace(old,new)
rep("const T=motion.time,N=T.length,dt=T[1]-T[0],T0=T[0],T1=T[N-1];","let T=motion.time,N=T.length,dt=T[1]-T[0],T0=T[0],T1=T[N-1]; // v15: variables, a second movement can replace the first")
rep("const EV=motion.events||{};const RFS1=","const EV=motion.events||{};let RFS1=")
rep(";const RFS2=EV.RFS2??",";let RFS2=EV.RFS2??"); rep("(T0+1.1);const period=RFS2-RFS1;","(T0+1.1);let period=RFS2-RFS1;")
rep("const STF=(META.stance_frac!=null)","let STF=(META.stance_frac!=null)")
# box
rep("// ---------- bones ----------\n","""// ---------- v15: box carried in the hands (a drawing)
let boxM=null;if(motion.box){const X=motion.box;boxM=new THREE.Group();const b=new THREE.Mesh(new THREE.BoxGeometry(X.d,X.h,X.w),new THREE.MeshStandardMaterial({color:0xc79a63,roughness:0.85,metalness:0,transparent:true,opacity:0.72,depthWrite:false}));b.castShadow=true;b.renderOrder=4;boxM.add(b);boxM.add(new THREE.LineSegments(new THREE.EdgesGeometry(b.geometry),new THREE.LineBasicMaterial({color:0x7a5a31})));sc.add(boxM);}
function updateBox(fi,u){if(!boxM)return;const a=motion.box.P[fi],c=motion.box.P[fi+1]||a;boxM.position.set(a[0]+(c[0]-a[0])*u,a[1]+(c[1]-a[1])*u,a[2]+(c[2]-a[2])*u);}
// ---------- bones ----------
""")
rep("updateBall(fi,u);\n","updateBall(fi,u);updateBox(fi,u);\n")
# desktop: keep the whole body above the control bar (only where the meta asks for it: the feet and the floor matter in lifting)
rep("if(!compact){camFit.rs=1;camFit.dx=0;camFit.dy=0;applyCam();return;}","if(!compact){camFit.rs=1;camFit.dx=0;camFit.dy=0;if(META.fit_bar){const f=Math.max(0.35,Math.min(1,document.getElementById('bar').getBoundingClientRect().top/H));camFit.rs=Math.min(1.9,0.98/f);camFit.dy=-(0.5-f/2)*0.6306;}applyCam();return;}")
# measured left leg
rep("const ch=EMGMAP[base];if(!ch)return null;let tt=t;","const ch=EMGMAP[base];if(!ch)return null;if(mo.side==='l'&&emg&&emg.left)return emg.left[ch]?sample(emg.left[ch],t):null;let tt=t;")
rep("(ONESHOT?'· EMG 없는 근육은 회갈색 · 왼쪽은 오른쪽 값을 그대로(대칭 가정)'","(emg&&emg.left?'· EMG 없는 근육은 회갈색 · 양쪽 다리 모두 측정값'+(META.emg_unit?' · '+META.emg_unit:''):ONESHOT?'· EMG 없는 근육은 회갈색 · 왼쪽은 오른쪽 값을 그대로(대칭 가정)'")
# EMG panel without CMC: compare with SO
rep("""<span class="h">CMC</span>';""","""<span class="h">'+(META.no_cmc?'SO':'CMC')+'</span>';const AC=META.no_cmc&&SOA?SOA:motion.activation;""")
rep("ms.map(n=>motion.activation[n]?sample(motion.activation[n],t):null)","ms.map(n=>AC[n]?sample(AC[n],t):null)")
rep("nodeValue='근육 활성도 (추정) ';}","nodeValue=hasEMG?'EMG 측정 vs SO 추정 ':'근육 활성도 (추정) ';}")
# second movement: row of buttons, state token, swap
rep("""<div id="bar" class="panel">\n""","""<div id="bar" class="panel">\n <div class="row r0" id="altRow" style="display:none"></div>\n""")
rep("body.m #bar .r2 .sp{display:none}","body.m #bar .r2 .sp{display:none}\n#altRow button{flex:1 1 0;font-weight:600;white-space:nowrap}#altRow button.on{background:var(--accent);color:#fff;border-color:var(--accent)}")
rep("function buildToken(){const s=[];if(simple)","function buildToken(){const s=[];if(ALT&&altKey!==ALT[0].key)s.push('lift'+altKey);if(simple)")
rep("if(seg==='simple'||seg==='patient'||seg==='full')st.mode=seg;","if(seg==='simple'||seg==='patient'||seg==='full')st.mode=seg;else if((m=seg.match(/^lift([a-z]+)$/)))st.lift=m[1];")
rep("let _skinLoading=false,_coLoading=false;","""// ---------- v15: a second movement of the same person
const ALT=(META.alt&&META.alt.length>1)?META.alt:null;let altKey=ALT?META.lift:null,_altBusy=false;const altCache={};
const KEEP=['bodies','muscles','model_markers','exp_markers','grf','activation','box','time','ball'];
function snap(M){const o={meta:M.meta,events:M.events,skin_act:M.skin_act,activation_so:M.activation_so,emg:M.emg};for(const k of KEEP)o[k]=M[k];return o;}
if(ALT)altCache[altKey]=JSON.parse(JSON.stringify({meta:motion.meta,events:motion.events})),altCache[altKey]=Object.assign(snap(motion),altCache[altKey],{skin_act:{...motion.skin_act},activation_so:{...motion.activation_so},emg:{...motion.emg}});
function altUI(){const r=document.getElementById('altRow');if(!ALT){r.remove();return;}r.style.display='';r.innerHTML=ALT.map(a=>`<button data-alt="${a.key}" class="${a.key===altKey?'on':''}" aria-pressed="${a.key===altKey}">${a.ko}</button>`).join('');r.querySelectorAll('button').forEach(b=>b.onclick=()=>switchLift(b.dataset.alt).then(()=>pushHash()));}
async function switchLift(key){if(!ALT||key===altKey||_altBusy)return;const a=ALT.find(x=>x.key===key);if(!a)return;if(!altCache[key]){_altBusy=true;toast('다른 동작을 불러오는 중…');const M=await ld(a.file,'d_motion_'+key);_altBusy=false;if(!M){toast('불러오지 못했습니다');return;}altCache[key]=snap(M);}swapMotion(altCache[key]);altKey=key;altUI();}
function swapMotion(M){const pct=gaitPct(tcur),km=curKm&&curKm.id,grp=curGroup;for(const k of KEEP)motion[k]=M[k];Object.assign(EV,M.events);Object.assign(META,M.meta);if(SKA)Object.assign(SKA,M.skin_act);if(SOA)Object.assign(SOA,M.activation_so);if(hasEMG)Object.assign(emg,M.emg);
 T=motion.time;N=T.length;dt=T[1]-T[0];T0=T[0];T1=T[N-1];RFS1=EV.RFS1;RFS2=EV.RFS2;period=RFS2-RFS1;STF=+META.stance_frac;
 for(const mo of musObjs){const fr=motion.muscles[mo.name];mo.res=new Float32Array(N*(NA+1)*3);for(let f=0;f<N;f++)resample(fr[f],mo.res,f*(NA+1)*3);}
 KM.splice(0,KM.length,...META.km);PH.splice(0,PH.length,...META.phases.map(p=>[p.abbr,p.ko,p.start,p.end]));Object.assign(PHD,META.phd);for(const [g,o] of Object.entries(META.groups||{}))if(GROUPS[g])Object.assign(GROUPS[g],o);
 tcur=RFS1+pct/100*period;setRange(document.getElementById('loop').value);buildGroupUI();setSubline();document.getElementById('status').textContent=META.status_text||'';curKm=km?KM.find(k=>k.id===km)||null:null;setGroup(grp);for(const me of (MSd?MSd.meshes:[]))me._a=undefined;
 setTime(curKm?timeAtPct(curKm.pct):timeAtPct(pct));markKm();_teachKey='';updateTeach(true);requestAnimationFrame(layoutBand);}
let _skinLoading=false,_coLoading=false;""")
rep("applyState(parseState());document.getElementById('loading').remove();","altUI();{const st=parseState();if(ALT&&st.lift&&st.lift!==altKey)await switchLift(st.lift);applyState(st);}document.getElementById('loading').remove();if(ALT&&!compact)setTimeout(()=>{for(const a of ALT)if(!altCache[a.key])ld(a.file,'d_motion_'+a.key).then(M=>{if(M&&!altCache[a.key])altCache[a.key]=snap(M);});},2500);")
rep("if(location.hash===_ourHash)return;applyState(parseState());","if(location.hash===_ourHash)return;const st=parseState();if(ALT&&(st.lift||ALT[0].key)!==altKey)switchLift(st.lift||ALT[0].key).then(()=>applyState(st));else applyState(st);")
rep("window.__viewer={","window.__viewer={switchLift,get lift(){return altKey;},")
# trunk group: name the muscles that carry no value (latissimus, deep intercostal-side muscles, transversus in the lifts) apart from the coloured ones; grey means "no data", not "at rest"
rep("const sk=[];if(MSd)for(const n of G.skin){const me=MSd.meshes.find(m=>baseName(m.name)===n);if(me&&!sk.includes(me.ko))sk.push(me.ko);}",
    "const sk=[],nd=[],lt=[],sp=curGroup==='trunk'&&SKA&&!G.noact&&!G.lit;if(MSd)for(const n of G.skin){const me=MSd.meshes.find(m=>baseName(m.name)===n&&(SKA&&SKA[m.name]||litEntry(m)))||MSd.meshes.find(m=>baseName(m.name)===n);if(!me||(sp&&me.tendon))continue;const L=!sp||SKA[me.name]?sk:litEntry(me)?lt:nd;if(!L.includes(me.ko))L.push(me.ko);}")
rep("""(curGroup==='trunk'&&SKA)?' <span style="color:var(--text2)">(허리·배 근육 색은 모델 추정 · 측정 아님)</span>':'');}""",
    """(curGroup==='trunk'&&SKA)?(src==='cmc'||src==='so'?' <span style="color:var(--text2)">(허리·배 근육 색은 모델 추정 · 측정 아님)</span>':' <span style="color:var(--text2)">(지금 고른 활성도에는 허리·배 자료 없음)</span>'):'')+(lt.length?`<br><b>문헌 평균</b> ${lt.join(', ')} <span style="color:var(--text2)">(다른 사람들의 평균 · 이 사람 측정 아님)</span>`:'')+(nd.length?`<br><b>자료 없음</b> ${nd.join(', ')} <span style="color:var(--text2)">(회갈색 = 쉬는 것이 아니라 값이 없음)</span>`:'');}""")
rep("'· 체간(허리·배) 근육 색 = 정적 최적화 SO 추정(모델) · 팔·발 근육은 회갈색(자료 없음)'","'· 체간(허리·배) 근육 색 = 정적 최적화 SO 추정(모델) · '+(LITARM&&litOn?'':'광배근·')+'팔·발 근육은 회갈색(자료 없음, 쉬는 것 아님)'")
rep("추정한 값이고, 팔 근육은 자료가 없어 회갈색입니다.'","추정한 값이고, '+(LITARM?'':'광배근과 ')+'팔 근육은 자료가 없어 회갈색입니다.'")
rep("':' · 활성도 자료 없음(모양만 따라감)'):''}","':(SKA&&SKA[b+'_r'])?' · 색: 모델 추정(측정 아님)':' · 활성도 자료 없음(모양만 따라감)'):''}")
rep("for(const me of (MSd?MSd.meshes:[]))me._a=undefined;setTime(tcur);};\ndocument.getElementById('colorMode')","for(const me of (MSd?MSd.meshes:[]))me._a=undefined;setTime(tcur);_teachKey='';updateTeach(false);};\ndocument.getElementById('colorMode')")
# "no data" colour: was a dusty pink that read as a working muscle beside the red ones; now a true grey-brown. The help line said grey = resting, but resting muscles are dark red
rep("none=vec3(0.55,0.33,0.31);","none=vec3(0.40,0.37,0.34);")
rep("회색은 지금 쉬고 있거나 강조에서 뺀 근육이고, ","어두운 빨강은 지금 거의 쉬는 근육, 옅은 회색은 강조에서 뺀 근육입니다. ")
# literature layer for one trunk muscle of the lifts (latissimus; LIT.lift): phase means per movement, null = no source for that part
rep("const LITARM=!!(LIT&&LIT.oneshot);","const LITL=!!(LIT&&LIT.lift);const LITARM=!!(LIT&&LIT.oneshot);")
rep("function litRaw(e,t,side){","function litRaw(e,t,side){if(LITL){const p=gaitPct(t),E=LIT.edges_pct[META.lift],m=e.by[META.lift];for(let k=m.length-1;k>=0;k--)if(p>=E[k]-1e-6)return m[k];return m[0];}")
rep(" if(v==null)return simple?`이 구간"," if(LITL){const c=(e.cond_by||{})[META.lift];return v==null?(simple?'빈손으로 내려가는 동안은 자료가 없습니다':'문헌 자료 없음(빈손으로 내려가는 구간)'):simple?`지금 최대의 약 ${v.toFixed(0)}% (${who} · 이 사람 측정 아님)`:`문헌 EMG ${v.toFixed(1)} % · ${who} · ${c} · 이 사람 측정 아님`;}\n if(v==null)return simple?`이 구간")
rep("if(LIT&&!LITARM){GROUPS.foot.noact=false;","if(LIT&&!LITARM&&!LITL){GROUPS.foot.noact=false;")
rep("if(LIT&&!LITARM){document.getElementById('attrib')","if(LITL){document.getElementById('attrib').textContent+=' · 광배근 색: 문헌의 구간별 평균 근전도('+(LIT.short||'')+', 다른 사람들) — 이 사람 측정 아님';document.getElementById('footTrunk').textContent='몸통(허리·배) 근육 색은 모델 계산(정적 최적화) 추정값이고, 팔 근육은 자료가 없어 회갈색입니다. '+(LIT.disclaimer||'');}\nif(LIT&&!LITARM&&!LITL){document.getElementById('attrib')")
rep("(LITARM?' · 던지는 팔은 문헌':' · 발은 문헌')","(LITARM?' · 던지는 팔은 문헌':LITL?' · 광배근은 문헌':' · 발은 문헌')")
rep("w.lastChild.textContent='팔 문헌 패턴';}","w.lastChild.textContent='팔 문헌 패턴';}if(LITL){const w=document.getElementById('ckLitWrap');w.title='광배근의 색을 논문에 실린 다른 사람들의 구간별 평균 근전도로 표시(이 사람 측정값 아님)';w.lastChild.textContent='광배근 문헌값';}")
rep("function trunkNoteText(){let s=trunkNoteText0();","function trunkNoteText(){let s=trunkNoteText0();if(LITL){if(litOn&&src!=='none')s=s.replace('광배근·','')+' · 광배근 색 = 문헌 구간 평균('+(LIT.short||'')+', 이 사람 측정 아님)';return s;}")
rep("(다른 사람들의 평균 · 이 사람 측정 아님)</span>`:'')+(nd","(${LITL?'최대의 2~7%로 작음 · 물건을 드는 동안만 · ':''}다른 사람들의 평균 · 이 사람 측정 아님)</span>`:'')+(nd")
P.write_text(h,encoding='utf-8'); print('v15 written',len(h))
