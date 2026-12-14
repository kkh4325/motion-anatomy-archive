# -*- coding: utf-8 -*-
"""v7: data-driven viewer (meta from motion.json), trunk activation from static optimization (skin_act), 'so' activation source,
dynamic EMG channel set, running-ready phases/key moments. Backs up v6 to viewer/index_v6_backup.html."""
import pathlib,re,shutil
V=pathlib.Path('/home/user/gait-card/viewer'); P=V/'index.html'; B=V/'index_v6_backup.html'
if not B.exists(): shutil.copy(P,B)
h=B.read_text(encoding='utf-8')
def rep(old,new,n=1):
    global h
    c=h.count(old); assert c==n,(c,old[:80]); h=h.replace(old,new)
# --- meta constants (early, before first use)
rep("let stride=0;{const f0=0,f1=Math.min(N-1,Math.round(period/dt));stride=Math.abs(pelvisX(f1)-pelvisX(f0));}",
    "const META=motion.meta||{},SKA=motion.skin_act||null,SOA=motion.activation_so||null,SKN=motion.skin_act_note||{};\n"
    "let stride=0;{const f0=0,f1=Math.min(N-1,Math.round(period/dt));stride=Math.abs(pelvisX(f1)-pelvisX(f0));}if(META.stride_m)stride=META.stride_m;")
rep("const ART_URL='https://claude.ai/artifact/7dYTJuGimxFX9G12V25d79';","const ART_URL=META.self_url||'https://claude.ai/artifact/7dYTJuGimxFX9G12V25d79';")
# --- static markup hooks
rep(' <h1>보행 3D 뷰어 <span style="font-weight:400;color:var(--text2)">· Rajagopal 2016</span></h1>',' <h1><span id="h1t">보행 3D 뷰어</span> <span style="font-weight:400;color:var(--text2)">· Rajagopal 2016</span></h1>')
rep('<h3>EMG 측정 vs CMC 추정 <span class="tag">오른쪽 10근육</span></h3>','<h3>EMG 측정 vs CMC 추정 <span class="tag" id="emgN">오른쪽 10근육</span></h3>')
rep('<option value="cmc" selected>활성도: CMC (EMG 검증 시뮬레이션)</option><option value="emg">활성도: EMG 측정값 (10근육)</option>',
    '<option value="cmc" selected>활성도: CMC (EMG 검증 시뮬레이션)</option><option value="so">활성도: 정적 최적화 SO (다리+체간, 모델 추정)</option><option value="emg">활성도: EMG 측정값 (10근육)</option>')
rep('title="BodyParts3D 체간·어깨·팔 근육 (활성도 데이터 없음)"','title="BodyParts3D 체간·어깨·팔 근육"')
m=re.search(r'<div class="foot">(.*?)</div>',h,re.S); assert m and '<br>' in m.group(1)
p0,p1=m.group(1).split('<br>',1)
assert '회갈색 몸통·팔 근육은 이 뷰어에 측정 자료가 없어 모양만 따라 움직입니다.' in p0
p0=p0.replace('회갈색 몸통·팔 근육은 이 뷰어에 측정 자료가 없어 모양만 따라 움직입니다.','<span id="footTrunk">회갈색 몸통·팔 근육은 이 뷰어에 측정 자료가 없어 모양만 따라 움직입니다.</span>')
k=p1.find(' · <a href='); assert k>0,p1[-200:]
p1t,p1b=p1[:k],p1[k:]
assert p1b.count('<a href="https://claude.ai/artifact/Wivv31sHkRrzmZKoKXwM7v">보행 카드</a>')==1
p1b=p1b.replace('<a href="https://claude.ai/artifact/Wivv31sHkRrzmZKoKXwM7v">보행 카드</a>','<a id="footCard" href="https://claude.ai/artifact/Wivv31sHkRrzmZKoKXwM7v">보행 카드</a>')
h=h[:m.start(1)]+p0+'<br><span id="footData">'+p1t+'</span>'+p1b+h[m.end(1):]
# --- parse/apply state: 'so' source
rep("src(cmc|emg|none)","src(cmc|emg|so|none)")
# --- groups / key moments / phases: overrides from meta
rep("const GORDER=['hipext','hipflex','hipabd','hipadd','kneeext','kneeflex','pf','df','shock','swing','trunk','arm','foot'];",
    "const GORDER=['hipext','hipflex','hipabd','hipadd','kneeext','kneeflex','pf','df','shock','swing','trunk','arm','foot'];\n"
    "if(META.groups)for(const [g,o] of Object.entries(META.groups)){if(GROUPS[g])Object.assign(GROUPS[g],o);}\n"
    "if(SKA){GROUPS.trunk.noact=false;if(!(META.groups&&META.groups.trunk)){GROUPS.trunk.ko='몸통 세우기 (척추기립근·복근) — 모델 추정(SO)';GROUPS.trunk.desc='걷는 동안 몸통이 흔들리지 않게 세워 주는 허리·배 근육입니다. 이 뷰어의 몸통 근육 색은 측정값이 아니라 정적 최적화(SO)로 추정한 값입니다.';}}")
rep("const KM=[","const KM=(META.km&&META.km.length)?META.km:[")
lines=h.split('\n'); i=[k for k,l in enumerate(lines) if l.startswith('const PHD={')]; assert len(i)==1; i=i[0]; assert lines[i].endswith('};'),lines[i][-20:]
lines[i]='const PHD=Object.assign({'+lines[i][len('const PHD={'):-2]+'},META.phd||{});'
lines[i]+="\nif(SKA&&!(META.km&&META.km.length)){const k=KM.find(x=>x.id==='trunk');if(k)k.desc='반대쪽 발뒤꿈치가 닿는 순간입니다. 근전도 문헌에서 척추기립근은 양쪽 발이 닿을 때마다 짧게 켜져 몸통의 흔들림을 잡습니다. 이 뷰어의 몸통 근육 색은 측정값이 아니라 모델 계산(정적 최적화)으로 추정한 값입니다.';}"
h='\n'.join(lines)
rep("const PH=[['IC','초기 접지',0,2],","const PH=(META.phases&&META.phases.length)?META.phases.map(p=>[p.abbr,p.ko,p.start,p.end]):[['IC','초기 접지',0,2],")
rep("||PH[7];}","||PH[PH.length-1];}")
rep("'걷기 한 걸음 (오른발 기준)'","(META.cycle_title||'걷기 한 걸음 (오른발 기준)')")
rep("(G.noact?' <span style=\"color:var(--text2)\">(측정 자료 없음 · 모양만 따라감)</span>':'')",
    "(G.noact?' <span style=\"color:var(--text2)\">(측정 자료 없음 · 모양만 따라감)</span>':(curGroup==='trunk'&&SKA)?' <span style=\"color:var(--text2)\">(허리·배 근육 색은 모델 추정 · 측정 아님)</span>':'')")
rep("if(to==null)to=hs+0.62*period;","if(to==null)to=hs+(META.stance_frac||0.62)*period;")
# --- skin activation buffer + updater
rep("MSd={nV,PA,PB,NA8,NB8,WA,BA,BB,sPos,sNor,sGeo,sHi,bodies:MS.bodyNames,meshes:MS.meshes};","MSd={nV,PA,PB,NA8,NB8,WA,BA,BB,sPos,sNor,sGeo,sHi,sAct,bodies:MS.bodyNames,meshes:MS.meshes};")
rep("// ---------- v6: muscle-group highlight, key moments, patient mode, link state ----------",
    "// ---------- v7: trunk activation from static optimization (per skin mesh) ----------\n"
    "function skinActOf(me){if(!SKA||!(src==='cmc'||src==='so'))return null;const a=SKA[me.name];return a?sample(a,tcur):null;}\n"
    "function updateSkinAct(t){if(!MSd||!SKA)return;const show=(src==='cmc'||src==='so');let ch=false;for(const me of MSd.meshes){const arr=show?SKA[me.name]:null;const v=arr?sample(arr,t):-1;if(me._a!==undefined&&Math.abs(me._a-v)<0.002)continue;me._a=v;MSd.sAct.fill(v,me.vOff,me.vOff+me.nV);ch=true;}if(ch)MSd.sGeo.attributes.aAct.needsUpdate=true;}\n"
    "// ---------- v6: muscle-group highlight, key moments, patient mode, link state ----------")
# --- EMG map: running channel set
rep("const emg=motion.emg;const hasEMG=!!emg;","const emg=motion.emg;const hasEMG=!!emg;if(hasEMG&&emg.channels&&emg.channels.GASLAT){EMGMAP.gaslat='GASLAT';EMGMAP.gasmed='GASMED';}")
# --- setTime: SO source + skin activation
rep("mo.disp=src==='cmc'?mo.act:src==='emg'?mo.emg:null;","mo.so=(SOA&&SOA[mo.name])?sample(SOA[mo.name],t):null;mo.disp=src==='cmc'?mo.act:src==='emg'?mo.emg:src==='so'?mo.so:null;")
rep("updateBodyRP();if(musStyle==='mesh'){if(COd)COd.pushed=0;updateMeshMuscles();}updateSkinMuscles();","updateBodyRP();if(musStyle==='mesh'){if(COd)COd.pushed=0;updateMeshMuscles();}updateSkinMuscles();updateSkinAct(t);")
# --- side panel
rep("function updateSide(t){const vals=musObjs.filter(m=>m.disp!=null).sort((a,b)=>b.disp-a.disp).slice(0,8);",
    "function updateSide(t){let vals=musObjs.filter(m=>m.disp!=null).map(m=>({name:m.name,disp:m.disp}));if(SKA&&MSd&&(src==='so'||src==='cmc')){for(const me of MSd.meshes){const a=SKA[me.name];if(!a||SKN[me.name])continue;vals.push({name:me.name,disp:sample(a,t),ko:(me.side==='l'?'왼쪽 ':me.side==='r'?'오른쪽 ':'')+me.ko+' (SO)'});}}vals=vals.sort((a,b)=>b.disp-a.disp).slice(0,8);")
rep("src==='cmc'?'CMC 활성도 상위 근육':src==='emg'?'EMG 상위 근육 (정규화)':'활성도 표시 안 함'","src==='cmc'?'CMC 활성도 상위 근육'+(SKA?' (체간은 SO)':''):src==='emg'?'EMG 상위 근육 (정규화)':src==='so'?'SO 활성도 상위 근육 (다리+체간)':'활성도 표시 안 함'")
rep('${koName(m.name)}</span><span class="bar','${m.ko||koName(m.name)}</span><span class="bar')
rep("const rows=[['GMAX',['glmax1_r','glmax2_r','glmax3_r']],['GMED',['glmed1_r','glmed2_r','glmed3_r']],['RF',['recfem_r']],['VL',['vaslat_r']],['VM',['vasmed_r']],['BF',['bflh_r']],['MH',['semimem_r','semiten_r']],['GAS',['gasmed_r','gaslat_r']],['SOL',['soleus_r']],['TA',['tibant_r']]];",
    "const rows=Object.keys(emg.channels).map(ch=>[ch,Object.keys(EMGMAP).filter(b=>EMGMAP[b]===ch).map(b=>b+'_r')]).filter(r=>r[1].length);")
# --- source switch
rep("document.getElementById('src').onchange=e=>{src=e.target.value;document.getElementById('srcName').textContent=src==='cmc'?'CMC 활성도':src==='emg'?'EMG 포락선':'없음';document.getElementById('legendNote').textContent=src==='emg'?'· EMG 없는 근육은 회갈색 · 왼쪽은 반주기 이동':'· 힘줄은 상아색';setTime(tcur);};",
    "function trunkNoteText(){if(!SKA)return '· 체간·상지·발 근육은 회갈색(활성도 데이터 없음)';return (src==='cmc'||src==='so')?'· 체간(허리·배) 근육 색 = 정적 최적화 SO 추정(모델) · 팔·발 근육은 회갈색(자료 없음)':'· 체간·팔·발 근육은 회갈색(이 소스에는 자료 없음)';}\n"
    "document.getElementById('src').onchange=e=>{src=e.target.value;document.getElementById('srcName').textContent=src==='cmc'?'CMC 활성도':src==='emg'?'EMG 포락선':src==='so'?'SO 활성도 (정적 최적화)':'없음';document.getElementById('legendNote').textContent=src==='emg'?'· EMG 없는 근육은 회갈색 · 왼쪽은 반주기 이동':src==='so'?'· 힘줄은 상아색 · 다리·체간 모두 SO 추정':'· 힘줄은 상아색';document.getElementById('trunkNote').textContent=trunkNoteText();for(const me of (MSd?MSd.meshes:[]))me._a=undefined;setTime(tcur);};")
# --- tooltips for skin meshes
rep("${me.tendon?'인대·힘줄':'측정 자료 없음 · 모양만 따라 움직임'}",
    "${me.tendon?'인대·힘줄':skinActOf(me)!=null?`지금 힘 ${(Math.max(0,Math.min(1,skinActOf(me)))*100).toFixed(0)}% (모델 추정)`:'측정 자료 없음 · 모양만 따라 움직임'}")
rep("${me.tendon?'인대·건 (BodyParts3D) · 뼈 움직임을 따라감':'활성도 데이터 없음 · 모델에 이 근육이 없어 뼈 움직임만 따라감'}",
    "${me.tendon?'인대·건 (BodyParts3D) · 뼈 움직임을 따라감':skinActOf(me)!=null?`SO 활성도 ${skinActOf(me).toFixed(2)} · 정적 최적화 추정(측정 아님)${SKN[me.name]?' · '+SKN[me.name]:''}`:(SKA?'활성도 자료 없음(모델에 없는 근육) · 뼈 움직임만 따라감':'활성도 데이터 없음 · 모델에 이 근육이 없어 뼈 움직임만 따라감')}")
# --- start-up texts
rep("document.getElementById('subline').innerHTML=`자유 속도 보행 ${(stride/period).toFixed(2)} m/s · 근육 ${nM}개",
    "document.getElementById('subline').innerHTML=`${META.subline_prefix||`자유 속도 보행 ${(stride/period).toFixed(2)} m/s`} · 근육 ${nM}개")
rep('<a href="https://claude.ai/artifact/Wivv31sHkRrzmZKoKXwM7v">보행 카드로</a>`;','<a href="${META.card_url||\'https://claude.ai/artifact/Wivv31sHkRrzmZKoKXwM7v\'}">${META.card_label||\'보행 카드로\'}</a>`;')
rep("if(MM||MSd)document.getElementById('attrib').style.display='';if(MSd)document.getElementById('trunkNote').style.display='';",
    "if(MM||MSd)document.getElementById('attrib').style.display='';if(MSd){document.getElementById('trunkNote').style.display='';document.getElementById('trunkNote').textContent=trunkNoteText();}\n"
    "if(META.title){document.getElementById('h1t').textContent=META.title;document.title=META.doc_title||META.title;}if(META.cycle_title)document.getElementById('tTitle').textContent=META.cycle_title;if(META.foot_data)document.getElementById('footData').textContent=META.foot_data;if(META.card_url){const fc=document.getElementById('footCard');if(fc){fc.href=META.card_url;fc.textContent=(META.card_label||'보행 카드로').replace(/로$/,'');}}\n"
    "if(SKA){document.getElementById('attrib').textContent+=' · 체간 근육 색: 요추·복부 근육 다발(Bruno 2015 · Allaire 2020 척추 모델, ross-wilkinson 저장소 MIT)을 이식해 정적 최적화(SO)로 추정한 활성도 — 측정값 아님';document.getElementById('footTrunk').textContent='몸통(허리·배) 근육 색은 측정값이 아니라 모델 계산(정적 최적화)으로 추정한 값이고, 팔 근육은 자료가 없어 회갈색입니다.';}\n"
    "if(!SOA){const o=document.querySelector('#src [value=so]');if(o)o.remove();}if(hasEMG){const n=Object.keys(emg.channels).length;document.getElementById('emgN').textContent='오른쪽 '+n+'근육';document.querySelector('#src [value=emg]').textContent='활성도: EMG 측정값 ('+n+'근육)';}else{document.getElementById('emgN').textContent='EMG 없음';}")
rep("' · 활성도: OpenSim 4.6 CMC + 표면 EMG 10채널'","` · 활성도: OpenSim 4.6 CMC${hasEMG?` + 표면 EMG ${Object.keys(emg.channels).length}채널`:''}${SKA?' + 체간 SO 추정':''}`")
rep("window.__viewer={setTime,setPlaying,musObjs,motion,scene,measurePen,","window.__viewer={setTime,setPlaying,musObjs,motion,scene,measurePen,META,SKA,SOA,skinActOf,get src(){return src;},")
rep("if(st.src&&['cmc','emg','none'].includes(st.src))","if(st.src&&['cmc','emg','so','none'].includes(st.src)&&(st.src!=='so'||SOA))")
P.write_text(h,encoding='utf-8'); print('v7 written',len(h),'bytes (v6',B.stat().st_size,')')
