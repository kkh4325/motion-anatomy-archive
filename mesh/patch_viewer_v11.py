# -*- coding: utf-8 -*-
"""v11: literature activation patterns for the intrinsic foot muscles + a synthetic plantar fascia band.
- Loads literature_foot.json (optional; inline id d_lit in offline bundles) written by mesh/build_literature_foot.py: group-mean
  curves read off published figures (Kelly 2015 walk/run, Zelik 2015 walk, Riddick 2019 single step up/down; plantar fascia
  strain McDonald 2016 run / tension Caravaggi 2009 walk), stored per phase (101 samples over stance, 101 over swing).
- When the activation source is CMC / EMG / SO, BodyParts3D foot meshes with a literature entry (abductor hallucis, flexor
  digitorum brevis, extensor hallucis / digitorum brevis) and the plantar fascia band are coloured from those curves, mapped on
  this subject's own stance / swing split (META.stance_frac, left side half a cycle later). Every label, tooltip, side-panel
  row ('(문헌)'), legend and attribution line says these are literature means of other people, not this subject's data.
- '발 문헌 패턴' checkbox (state token nolit) turns it off; phases without data (stairs swing) fall back to the no-data colour.
- The plantar fascia band (bind_skin.py: five slips, calcaneal tubercle -> metatarsal heads -> proximal phalanges, skinned to
  calcn + toes) is drawn half-way between tendon ivory and the activation colour (sBelly 0.45) so it reads as a pale band.
Backs up v10 to viewer/index_v10_backup.html. The other five viewers are regenerated with trunk/merge_motion.py <trial> --html-only."""
import pathlib,shutil,re
V=pathlib.Path('/home/user/gait-card/viewer'); P=V/'index.html'; B=V/'index_v10_backup.html'
if not B.exists(): shutil.copy(P,B)
h=B.read_text(encoding='utf-8')
def rep(old,new,n=1):
    global h
    c=h.count(old); assert c==n,(c,old[:120]); h=h.replace(old,new)
# ---------------- HTML: checkbox
rep('<label class="ck" title="BodyParts3D 체간·어깨·팔 근육"><input type="checkbox" id="ckTrunk" checked>체간·상지·발 근육</label>',
    '<label class="ck" title="BodyParts3D 체간·어깨·팔 근육"><input type="checkbox" id="ckTrunk" checked>체간·상지·발 근육</label>\n  <label class="ck" id="ckLitWrap" style="display:none" title="발 안쪽 작은 근육과 족저근막의 색을 논문에 실린 다른 사람들의 평균 패턴으로 표시(이 사람 측정값 아님)"><input type="checkbox" id="ckLit" checked>발 문헌 패턴</label>')
rep("['켜고 끄기',['#thick','#ckTrunk','#ckCol',","['켜고 끄기',['#thick','#ckTrunk','#ckLit','#ckCol',")
# ---------------- load
rep("const [scene,motion,MM,MS0,CO0]=await Promise.all([ld('scene.json','d_scene',true),ld('motion.json','d_motion',true),ld('muscles_mesh.json','d_mm'),LAZY?null:ld('muscles_skin.json','d_ms'),LAZY?null:ld('collision.json','d_co')]);",
    "const [scene,motion,MM,MS0,CO0,LIT0]=await Promise.all([ld('scene.json','d_scene',true),ld('motion.json','d_motion',true),ld('muscles_mesh.json','d_mm'),LAZY?null:ld('muscles_skin.json','d_ms'),LAZY?null:ld('collision.json','d_co'),ld('literature_foot.json','d_lit')]);\nconst LIT=(LIT0&&LIT0.schema&&LIT0.muscles)?LIT0:null;let litOn=!!LIT; // v11: literature foot patterns (other people's means)")
rep("const META=motion.meta||{},SKA=motion.skin_act||null,SOA=motion.activation_so||null,SKN=motion.skin_act_note||{};",
    "const META=motion.meta||{},SKA=motion.skin_act||null,SOA=motion.activation_so||null,SKN=motion.skin_act_note||{};\nconst STF=(META.stance_frac!=null)?+META.stance_frac:(()=>{const to=(EV.r_TO||[]).find(x=>x>RFS1&&x<RFS2);return to?(to-RFS1)/period:0.62;})(); // v11: this subject's stance fraction (literature curves are stretched to it)")
# ---------------- skin init: fascia band = pale blend of tendon ivory and the activation colour
rep(" MS.meshes.forEach(me=>{if(me.tendon)for(let k=me.vOff;k<me.vOff+me.nV;k++)sBelly[k]=0;});",
    " MS.meshes.forEach(me=>{if(me.tendon||me.fascia){const b=me.fascia?0.45:0;for(let k=me.vOff;k<me.vOff+me.nV;k++)sBelly[k]=b;}});")
# ---------------- literature helpers + activation
rep("function skinActOf(me){if(!SKA||!(src==='cmc'||src==='so'))return null;const a=SKA[me.name];return a?sample(a,tcur):null;}",
r"""// ---------- v11: literature patterns for the intrinsic foot muscles and the plantar fascia band (group means of other people) ----------
function litEntry(me){if(!LIT||!litOn||!me)return null;if(me.fascia)return (LIT.fascia&&LIT.fascia.stance)?LIT.fascia:null;const e=LIT.muscles&&LIT.muscles[baseName(me.name)];return (e&&e.stance&&!e.nomesh)?e:null;}
function litRaw(e,t,side){let p=gaitPct(side==='l'?t-period/2:t)/100;let arr,f;if(p<STF){arr=e.stance;f=p/STF*100;}else{arr=e.swing;f=(p-STF)/(1-STF)*100;}if(!arr)return null;const i=Math.min(99,Math.max(0,Math.floor(f))),g=Math.min(1,Math.max(0,f-i));const a=arr[i],b=arr[i+1];if(a==null||b==null)return null;return a*(1-g)+b*g;}
function litValOf(me){if(src==='none')return null;const e=litEntry(me);if(!e)return null;const v=litRaw(e,tcur,me.side);return v==null?null:Math.max(0,Math.min(1,v/(e.full||1)));}
function litText(me,simple){const e=litEntry(me);if(!e)return null;const v=litRaw(e,tcur,me.side);const S=(LIT.sources&&LIT.sources[e.src])||{};const who=`${S.short||e.src}${S.n?` ${S.n}명`:''} 평균`;
 if(v==null)return simple?`이 구간(유각기)은 문헌 자료가 없습니다 · 이 사람 측정 아님`:`문헌 패턴 없음(유각기) · ${who} · 이 피험자 측정 아님`;
 const pct=Math.round(Math.max(0,Math.min(1,v/(e.full||1)))*100),fine=(e.full||1)>10?0:2;
 if(me.fascia)return simple?`지금 당김 ${pct}% (${who}, ${e.unit} ${v.toFixed(fine)} · 이 사람 측정 아님)`:`족저근막 ${e.unit} ${v.toFixed(2)} (색 최대 ${e.full}) · ${who} · ${e.cond} · 이 피험자 측정 아님`;
 return simple?`지금 힘 ${pct}% (${who} · 이 사람 측정 아님)`:`문헌 EMG ${v.toFixed(fine)}${fine===0?' %':''} · ${who} · ${e.cond}${e.approx?' · 근사 환산':''} · 이 피험자 측정 아님`;}
function skinActOf(me){if(!SKA||!(src==='cmc'||src==='so'))return null;const a=SKA[me.name];return a?sample(a,tcur):null;}""")
rep("function updateSkinAct(t){if(!MSd||!SKA)return;const show=(src==='cmc'||src==='so');let ch=false;for(const me of MSd.meshes){const arr=show?SKA[me.name]:null;const v=arr?sample(arr,t):-1;",
    "function updateSkinAct(t){if(!MSd||!(SKA||LIT))return;const show=(src==='cmc'||src==='so');let ch=false;for(const me of MSd.meshes){const arr=(show&&SKA)?SKA[me.name]:null;let v=arr?sample(arr,t):-1;if(!arr&&src!=='none'){const e=litEntry(me);if(e){const lv=litRaw(e,t,me.side);if(lv!=null)v=Math.max(0,Math.min(1,lv/(e.full||1)));}}")
# ---------------- groups
rep(" foot:{ko:'발 안쪽 작은 근육 — 측정 자료 없음',short:'발 안쪽 근육',leg:[],skin:['abd_hal','fdb','abd_dm_foot','edb','ehb','fdmb_foot','dors_int_foot'],desc:'발바닥 아치를 받치는 작은 근육들입니다. 측정 자료가 없어 모양만 따라 움직입니다.',noact:true}};",
    " foot:{ko:'발 안쪽 작은 근육·족저근막 — 측정 자료 없음',short:'발 안쪽 근육',leg:[],skin:['abd_hal','fdb','abd_dm_foot','edb','ehb','fdmb_foot','dors_int_foot','plantar_fascia'],desc:'발바닥 아치를 받치는 작은 근육들과 족저근막입니다. 측정 자료가 없어 모양만 따라 움직입니다.',noact:true}};")
rep("const KM=(META.km&&META.km.length)?META.km:[",
    "if(LIT){GROUPS.foot.noact=false;GROUPS.foot.lit=true;GROUPS.foot.ko='발 안쪽 작은 근육·족저근막 — 문헌 평균 패턴(측정 아님)';GROUPS.foot.desc=LIT.group_desc||'발바닥 아치를 받치는 작은 근육들과 족저근막입니다. 색은 이 사람에게서 잰 값이 아니라 논문에 실린 다른 사람들의 평균 패턴입니다.';}\nconst KM=(META.km&&META.km.length)?META.km:[")
rep("""+(G.noact?' <span style="color:var(--text2)">(측정 자료 없음 · 모양만 따라감)</span>':(curGroup==='trunk'&&SKA)?""",
    """+((G.lit&&litOn&&src!=='none')?' <span style="color:var(--text2)">(색 = 문헌 평균 패턴 · 이 사람 측정 아님)</span>':(G.noact||G.lit)?' <span style="color:var(--text2)">(측정 자료 없음 · 모양만 따라감)</span>':(curGroup==='trunk'&&SKA)?""")
# ---------------- state token
rep("else if(seg==='notrunk')st.trunk='0';","else if(seg==='notrunk')st.trunk='0';else if(seg==='nolit')st.lit='0';")
rep("if(MSd&&!ck('ckTrunk'))s.push('notrunk');","if(MSd&&!ck('ckTrunk'))s.push('notrunk');if(LIT&&!litOn)s.push('nolit');")
rep("if(st.trunk!=null)setCk('ckTrunk',st.trunk!=='0');","if(st.trunk!=null)setCk('ckTrunk',st.trunk!=='0');if(st.lit!=null)setCk('ckLit',st.lit!=='0');")
# ---------------- picker
rep("""title="${m.en} · ${DEPTH_KO[d]}${m.kind==='skin'?' · 활성도 자료 없음(모양만 따라감)':''}\"""",
    """title="${m.en} · ${DEPTH_KO[d]}${m.kind==='skin'?((LIT&&((LIT.muscles[b]&&LIT.muscles[b].stance&&!LIT.muscles[b].nomesh)||(b==='plantar_fascia'&&LIT.fascia&&LIT.fascia.stance)))?' · 색: 문헌 평균 패턴(이 사람 측정 아님)':' · 활성도 자료 없음(모양만 따라감)'):''}\"""")
rep("['발',['edb','ehb','abd_hal','fdb','abd_dm_foot','fdmb_foot','dors_int_foot']]","['발',['edb','ehb','abd_hal','fdb','abd_dm_foot','fdmb_foot','dors_int_foot','plantar_fascia']]")
# ---------------- side panel
rep("+me.ko+' (SO)'});}}vals=vals.sort((a,b)=>b.disp-a.disp).slice(0,8);",
    "+me.ko+' (SO)'});}}if(LIT&&litOn&&MSd&&src!=='none'){for(const me of MSd.meshes){if(me._vis===0)continue;const e=litEntry(me);if(!e)continue;const v=litRaw(e,t,me.side);if(v==null)continue;vals.push({name:me.name,disp:Math.max(0,Math.min(1,v/(e.full||1))),ko:(me.side==='l'?'왼쪽 ':me.side==='r'?'오른쪽 ':'')+me.ko+' (문헌)'});}}vals=vals.sort((a,b)=>b.disp-a.disp).slice(0,8);")
rep(" document.getElementById('topTitle').textContent=src==='cmc'?'CMC 활성도 상위 근육'+(SKA?' (체간은 SO)':''):src==='emg'?'EMG 상위 근육 (정규화)':src==='so'?'SO 활성도 상위 근육 (다리+체간)':'활성도 표시 안 함';",
    " document.getElementById('topTitle').textContent=(src==='cmc'?'CMC 활성도 상위 근육'+(SKA?' (체간은 SO)':''):src==='emg'?'EMG 상위 근육 (정규화)':src==='so'?'SO 활성도 상위 근육 (다리+체간)':'활성도 표시 안 함')+((LIT&&litOn&&src!=='none')?' · 발은 문헌':'');")
# ---------------- tooltips
rep("${me.tendon?'인대·힘줄':skinActOf(me)!=null?","${me.tendon?'인대·힘줄':litEntry(me)?litText(me,true):me.fascia?'족저근막(합성 띠) · 자료 없음':skinActOf(me)!=null?")
rep("${me.tendon?'인대·건 (BodyParts3D) · 뼈 움직임을 따라감':skinActOf(me)!=null?","${me.tendon?'인대·건 (BodyParts3D) · 뼈 움직임을 따라감':litEntry(me)?litText(me,false):me.fascia?'족저근막 — 합성 띠(BodyParts3D에 메시 없음, 발뼈 치수로 만듦) · 문헌 자료 없음 또는 꺼짐 · 뼈 움직임을 따라감':skinActOf(me)!=null?")
# ---------------- legend note, checkbox wiring, attribution, subline
rep("function trunkNoteText(){if(!SKA)return '· 체간·상지·발 근육은 회갈색(활성도 데이터 없음)';",
    "function trunkNoteText(){let s=trunkNoteText0();if(LIT&&litOn&&src!=='none')s=s.replace('체간·상지·발 근육은','체간·상지 근육은').replace('팔·발 근육은','팔 근육은').replace('체간·팔·발 근육은','체간·팔 근육은')+' · 발 안쪽 근육·족저근막 색 = 문헌 평균 패턴('+(LIT.short||'다른 피험자')+', 측정 아님)';return s;}\nfunction trunkNoteText0(){if(!SKA)return '· 체간·상지·발 근육은 회갈색(활성도 데이터 없음)';")
rep("document.getElementById('ckTrunk').onchange=()=>{applyStyle();setTime(tcur);};if(!MSd)document.getElementById('ckTrunk').parentElement.style.display='none';",
    "document.getElementById('ckTrunk').onchange=()=>{applyStyle();setTime(tcur);};if(!MSd)document.getElementById('ckTrunk').parentElement.style.display='none';\ndocument.getElementById('ckLit').onchange=e=>{litOn=!!e.target.checked;for(const me of (MSd?MSd.meshes:[]))me._a=undefined;document.getElementById('trunkNote').textContent=trunkNoteText();setTime(tcur);_teachKey='';updateTeach(true);pushHash();};if(LIT)document.getElementById('ckLitWrap').style.display='';")
rep("if(!SOA){const o=document.querySelector('#src [value=so]');",
    "if(LIT){document.getElementById('attrib').textContent+=' · 발 안쪽 근육·족저근막 색: 문헌 평균 패턴('+(LIT.short||'')+', 다른 피험자) — 이 피험자 측정 아님 · 족저근막 띠는 BodyParts3D 발뼈 치수로 만든 합성 메시';document.getElementById('footTrunk').textContent+=' 발바닥 작은 근육과 족저근막의 색은 이 사람이 아니라 논문에 실린 다른 사람들의 평균 패턴입니다.';}\nif(!SOA){const o=document.querySelector('#src [value=so]');")
rep("${MSd?` + 체간·상지·발 ${MSd.meshes.filter(m=>!m.tendon).length}개`:''}","${MSd?` + 체간·상지·발 ${MSd.meshes.filter(m=>!m.tendon&&!m.fascia).length}개${MSd.meshes.some(m=>m.fascia)?' + 족저근막 띠':''}`:''}")
rep("META,SKA,SOA,skinActOf,","META,SKA,SOA,skinActOf,get LIT(){return LIT;},get litOn(){return litOn;},get STF(){return STF;},litValOf,litEntry,litRaw,")
assert 'baseName' in h
P.write_text(h,encoding='utf-8'); print('viewer/index.html v11 written',len(h))
